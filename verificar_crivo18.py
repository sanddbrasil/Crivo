from __future__ import annotations

"""Adversarial release verifier for CRIVO 18.2 Semantic Hardened Clean Core.

The verifier checks behavioral properties, not merely the presence of features. A green
result means the packaged code passed the structural/runtime gates below on the current
machine. It does not replace external human-gold scientific validation.
"""

import argparse
import ast
import builtins
import importlib.util
import json
import os
import re
import sqlite3
import subprocess
import symtable
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
CRIVO = ROOT / "crivo"

SCIENTIFIC_CORE_DIRS = {
    "clean_core", "evidence", "pipeline_v13", "validation", "appraisal", "reviews",
    "reporting", "orchestration", "pdf", "scientific_reasoning", "methodology",
}

CORPUS_PATTERNS: dict[str, re.Pattern[str]] = {
    "omega-3": re.compile(r"(?i)\bomega\s*[- ]?\s*3\b"),
    "creatine": re.compile(r"(?i)\bcreatine(?:\s+monohydrate)?\b"),
    "DASS": re.compile(r"(?i)\bDASS\b"),
    "BDI": re.compile(r"(?i)\bBDI\b"),
    "EPA": re.compile(r"(?i)\bEPA\b"),
    "DHA": re.compile(r"(?i)\bDHA\b"),
    "LCn3/LCPUFA": re.compile(r"(?i)\b(?:LCn3|LCPUFA)\b"),
    "Flanker": re.compile(r"(?i)\bFlanker\b"),
    "visual probe": re.compile(r"(?i)\bvisual\s+probe\b"),
    "N-back": re.compile(r"(?i)\bn\s*[- ]?\s*back\b"),
    "digit-symbol": re.compile(r"(?i)\bdigit\s*[- ]?\s*symbol\b"),
    "lexical decision": re.compile(r"(?i)\blexical\s+decision\b"),
    "development oils": re.compile(r"(?i)\b(?:olive|fish|orange)\s+oil\b"),
    "aspartame": re.compile(r"(?i)\baspartame\b"),
    "Plotdigitizer": re.compile(r"(?i)\bPlotdigitizer\b"),
    "June 2024 search phrase": re.compile(r"(?i)searched\s+until\s+june\s+2024"),
    "fixed 8-week single-arm rule": re.compile(r"(?i)\bbaseline\b.{0,80}\b(?:8|eight)[- ]?week"),
    "fixed serum sample status": re.compile(r"(?i)bounded_by_(?:explicit_)?baseline_to_8_week_serum"),
    "fixed compliance threshold": re.compile(r"(?i)protocol\s+compliance\s*[≥>]\s*80%"),
}


def ok(label: str) -> None:
    print(f"[OK] {label}")


def note(label: str) -> None:
    print(f"[INFO] {label}")


def fail(label: str) -> None:
    print(f"[FAIL] {label}")
    raise SystemExit(1)


def corpus_hardcodes() -> list[str]:
    hits: list[str] = []
    for path in CRIVO.rglob("*.py"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        for label, pattern in CORPUS_PATTERNS.items():
            if pattern.search(text):
                hits.append(f"{path.relative_to(CRIVO)}: {label}")
    return sorted(set(hits))


def silent_exception_passes() -> list[str]:
    hits: list[str] = []
    for path in CRIVO.rglob("*.py"):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError as exc:
            hits.append(f"syntax:{path.relative_to(ROOT)}:{exc.lineno}")
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler) and len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                hits.append(f"{path.relative_to(ROOT)}:{node.lineno}")
    return hits


def broad_exception_handlers(*, scientific_core_only: bool) -> list[str]:
    hits: list[str] = []
    for path in CRIVO.rglob("*.py"):
        rel = path.relative_to(CRIVO)
        is_core = bool(rel.parts and rel.parts[0] in SCIENTIFIC_CORE_DIRS)
        if scientific_core_only != is_core:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler) and isinstance(node.type, ast.Name) and node.type.id == "Exception":
                hits.append(f"{rel}:{node.lineno}")
    return hits


def dangling_global_symbols() -> list[str]:
    """Detect source-level globals that are referenced but never defined/imported.

    Source-AST filtering avoids Python 3.14 compiler sentinels such as
    ``__conditional_annotations__`` while still catching genuine removed helpers.
    """
    builtin_names = set(dir(builtins)) | {"__file__", "__name__", "__package__", "__spec__"}
    unresolved: list[str] = []

    def module_definitions(table: symtable.SymbolTable) -> set[str]:
        return {
            symbol.get_name()
            for symbol in table.get_symbols()
            if symbol.is_assigned() or symbol.is_imported() or symbol.is_namespace() or symbol.is_parameter()
        }

    def source_load_names(source: str) -> set[str]:
        tree = ast.parse(source)
        return {
            node.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
        }

    def inspect_scope(
        table: symtable.SymbolTable,
        module_defs: set[str],
        explicit_loads: set[str],
        relative_path: Path,
    ) -> None:
        for symbol in table.get_symbols():
            name = symbol.get_name()
            if (
                symbol.is_referenced()
                and symbol.is_global()
                and name in explicit_loads
                and name not in module_defs
                and name not in builtin_names
            ):
                unresolved.append(f"{relative_path}:{table.get_name()}:{name}")
        for child in table.get_children():
            inspect_scope(child, module_defs, explicit_loads, relative_path)

    for path in CRIVO.rglob("*.py"):
        source = path.read_text(encoding="utf-8")
        table = symtable.symtable(source, str(path), "exec")
        inspect_scope(table, module_definitions(table), source_load_names(source), path.relative_to(CRIVO))
    return sorted(set(unresolved))


def static_issue_axis_check() -> None:
    from crivo.clean_core.status import issue_axis

    codes: set[str] = set()
    for rel in ("pipeline_v13/gate.py", "pipeline_v13/contract.py"):
        tree = ast.parse((CRIVO / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func_name = node.func.id if isinstance(node.func, ast.Name) else ""
            if func_name != "_issue" or not node.args:
                continue
            first = node.args[0]
            if isinstance(first, ast.Constant) and isinstance(first.value, str):
                codes.add(first.value)
    unclassified = sorted(code for code in codes if issue_axis(code, blocking=True) == "unclassified")
    if unclassified:
        fail("códigos estáticos de issue sem eixo explícito: " + ", ".join(unclassified))


def forest_semantics_check() -> None:
    from crivo.reviews.forest_plot_parser import _infer_comparator

    comparator, status = _infer_comparator({
        "axis_labels": ["Drug A", "placebo"],
        "ocr_excerpt": "Favours Drug A     Favours placebo",
        "caption_text": "Forest plot for mortality",
    })
    if comparator or status != "axis_labels_direction_only":
        fail(f"eixo Favours/Favors ainda resolve comparador: {comparator!r}, {status!r}")

    comparator, status = _infer_comparator({
        "axis_labels": ["Drug A", "placebo"],
        "ocr_excerpt": "Favours Drug A     Favours placebo",
        "caption_text": "Drug A versus placebo for mortality.",
    })
    if comparator.casefold() != "placebo" or status != "resolved_from_explicit_contrast":
        fail(f"contraste explícito não resolveu comparador: {comparator!r}, {status!r}")


def generic_intervention_check() -> None:
    from crivo.evidence.canonical_ledger import LedgerBuilder, _extract_intervention
    from crivo.pdf.extraction import PageText
    from crivo.reviews.primary_results import _intervention

    builder = LedgerBuilder()
    _extract_intervention([
        PageText(1, "Participants received Drug A 5 mg daily for 12 weeks. Control group received Placebo."),
        PageText(2, "Participants underwent Intervention X weekly. Comparator group received standard care."),
    ], builder)
    values = [(fact.subtype, str(fact.value).casefold()) for fact in builder.facts if fact.category == "intervention"]
    if not any(kind == "primary_intervention" and "drug a" in value for kind, value in values):
        fail("extrator canônico não reconheceu intervenção arbitrária Drug A")
    if not any(kind == "comparator" and "placebo" in value for kind, value in values):
        fail("extrator canônico não reconheceu comparador arbitrário placebo")

    excluded = _intervention(
        "Eligibility and exclusion criteria: patients who previously received Drug Z were excluded. "
        "All participants received Intervention X daily for 6 months."
    )
    if str(excluded.get("name") or "").casefold() != "intervention x":
        fail(f"menção em exclusão contaminou a intervenção administrada: {excluded}")


def database_integrity_check() -> None:
    from crivo.infrastructure.database import AnalysisRepository

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "integrity.sqlite3"
        repo = AnalysisRepository(path)
        with repo.session(read_only=True) as connection:
            fk = int(connection.execute("PRAGMA foreign_keys").fetchone()[0])
            columns = {row[1] for row in connection.execute("PRAGMA table_info(article_index)").fetchall()}
        if fk != 1:
            fail("SQLite foreign_keys não está ativo em conexão normal")
        if "risk_screening_overall" not in columns:
            fail("schema article_index sem risk_screening_overall")
        try:
            repo.add_human_review(999999, "X", "review")
        except sqlite3.IntegrityError:
            pass
        else:
            fail("SQLite aceitou human_review órfão apesar da FK")

        payload = {
            "file_hash": "abc123",
            "design": "Estudo de coorte",
            "risk_framework": {"overall": "Não avaliado formalmente", "screening_overall": "Sinais mistos"},
            "canonical_ledger": {},
            "metadata": {},
        }
        analysis_id = repo.save_analysis("abc123", payload, "18.2.0", design="Estudo de coorte")
        if analysis_id <= 0:
            fail("save_analysis não retornou ID válido")
        index = repo.article_index()
        if not index or index[0].get("risk_screening_overall") != "Sinais mistos":
            fail("article_index não persistiu risk_screening_overall")

        dedup_payload = {"large": "x" * 50000, "n": 1}
        repo.save_cached_stage("a", "a", "local", "18.2.0", dedup_payload)
        repo.save_cached_stage("b", "b", "local", "18.2.0", dedup_payload)
        with repo.session(read_only=True) as connection:
            dedup_count = int(connection.execute("SELECT COUNT(*) FROM payload_store WHERE uncompressed_bytes > 1000").fetchone()[0])
        if dedup_count != 1:
            fail(f"payload_store não deduplicou payload idêntico: {dedup_count}")

        rollback_path = Path(tmp) / "rollback.sqlite3"
        failing = AnalysisRepository(rollback_path)

        def explode(_payload: dict[str, Any], *, connection: sqlite3.Connection | None = None) -> None:
            raise RuntimeError("forced index failure")

        failing.index_analysis = explode  # type: ignore[method-assign]
        try:
            failing.save_analysis("rollback", {"file_hash": "rollback"}, "18.2.0")
        except RuntimeError:
            pass
        else:
            fail("falha de indexação forçada não propagou")
        with failing.session(read_only=True) as connection:
            analyses = int(connection.execute("SELECT COUNT(*) FROM analyses").fetchone()[0])
            blobs = int(connection.execute("SELECT COUNT(*) FROM payload_store").fetchone()[0])
        if analyses or blobs:
            fail(f"save_analysis não foi atômico: analyses={analyses}, payload_store={blobs}")


def external_release_gate_check() -> None:
    from crivo.validation.external_corpus import GoldExpectation, evaluate_predictions, release_gate

    gold = [GoldExpectation(str(i), f"h{i}", "Estudo de coorte", "diagnostic_only") for i in range(100)]
    metrics = evaluate_predictions(gold, {"0": {"design": "Estudo de coorte", "export_status": "diagnostic_only"}})
    gate = release_gate(metrics)
    if gate.get("release_allowed") or metrics.coverage != 0.01:
        fail("release gate aceitou corpus externo com cobertura 1/100")

    metrics2 = evaluate_predictions(gold[:2], {
        "0": {"design": "Ensaio clínico randomizado", "export_status": "diagnostic_only"},
        "1": {"design": "Estudo de coorte", "export_status": "diagnostic_only"},
    })
    gate2 = release_gate(metrics2)
    if gate2.get("release_allowed") or "design_accuracy_below_threshold" not in gate2.get("reasons", []):
        fail("release gate ignorou erro de classificação de delineamento")


def independent_status_check() -> None:
    from crivo.clean_core.status import derive_independent_statuses

    state = derive_independent_statuses(
        execution_status="blocked",
        terminal=True,
        processing_blocking_issue_count=0,
        integrity_blocking_issue_count=0,
        scientific_blocking_issue_count=1,
        warning_issue_count=0,
        unresolved_count=1,
        decision={"status": "blocked", "definitive_export_allowed": False},
    )
    expected = {
        "processing_status": "complete",
        "integrity_status": "valid",
        "scientific_status": "provisional",
        "export_status": "diagnostic_only",
    }
    if state != expected:
        fail(f"eixos de estado continuam acoplados: {state}")



def plugin_isolation_check() -> None:
    code = r"""
import json, sys
import crivo.orchestration.pipeline
banned = [
    'ollama', 'crivo.engine', 'crivo.ai.service', 'crivo.ai.capabilities',
    'crivo.ai.rag', 'crivo.ai.committee', 'crivo.infrastructure.hardware_manager',
    'crivo.journals.audit', 'crivo.audio.briefing',
]
print(json.dumps([name for name in banned if name in sys.modules]))
"""
    completed = subprocess.run([sys.executable, "-c", code], cwd=ROOT, check=True, capture_output=True, text=True)
    loaded = json.loads(completed.stdout.strip() or "[]")
    if loaded:
        fail("import do Clean Core carregou plugins/provedores legados: " + ", ".join(loaded))


def contract_schema_check() -> None:
    from crivo.pipeline_v13.contract import SCHEMA
    from crivo.version import RESULT_SCHEMA_VERSION
    if SCHEMA != RESULT_SCHEMA_VERSION:
        fail(f"schema do contrato diverge do schema de release: {SCHEMA!r} != {RESULT_SCHEMA_VERSION!r}")


def cloud_routing_check() -> None:
    from crivo.config import PRESETS
    from crivo.orchestration import pipeline

    names = ("CRIVO_GEMINI_ENABLED", "GEMINI_API_KEY", "CRIVO_GROQ_ENABLED", "GROQ_API_KEY")
    previous = {name: os.environ.get(name) for name in names}
    try:
        os.environ["CRIVO_GEMINI_ENABLED"] = "1"
        os.environ["GEMINI_API_KEY"] = "release-verifier-placeholder"
        os.environ["CRIVO_GROQ_ENABLED"] = "1"
        os.environ["GROQ_API_KEY"] = "release-verifier-placeholder"
        models = pipeline.resolve_models("", PRESETS["autonomous_on_demand"], allow_external=True)
    finally:
        for name, value in previous.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
    if not str(models.primary or "").startswith("gemini/"):
        fail(f"roteamento automático não escolheu Gemini como primário: {models.primary!r}")
    if not str(models.fast or "").startswith("groq/"):
        fail(f"roteamento automático não registrou Groq como fallback técnico: {models.fast!r}")
    if not any(item.get("task") == "technical_text_fallback" for item in models.routing_decisions):
        fail("roteamento automático não registrou decisão de fallback técnico Groq")


def analysis_gate_axis_check() -> None:
    from crivo.orchestration.gates import build_analysis_gate

    cases = [
        (
            build_analysis_gate({"blocking": True, "score": 20}, {"blocked": False}, {"hard_block": False}, "Estudo de coorte"),
            "V13-EXTRACTION-QUALITY-BLOCKED", "processing",
        ),
        (
            build_analysis_gate({"blocking": False, "score": 90}, {"blocked": True}, {"hard_block": False}, "Desenho não resolvido"),
            "V13-DESIGN-UNRESOLVED", "scientific",
        ),
        (
            build_analysis_gate({"blocking": False, "score": 90}, {"blocked": False}, {"hard_block": True, "status": "hard block"}, "Estudo de coorte"),
            "V13-LOCAL-INTEGRITY-BLOCKED", "integrity",
        ),
    ]
    for gate, code, axis in cases:
        items = gate.get("blocking_items") or []
        if not any(item.get("code") == code and item.get("axis") == axis for item in items):
            fail(f"analysis_gate não atribuiu {code} ao eixo {axis}: {items}")


def single_arm_runtime_smoke() -> None:
    import fitz
    from crivo.orchestration.pipeline import analyze_local
    from crivo.reporting.exports import executive_markdown

    text = (
        "Before-after evaluation of Drug A\nResearch article\n"
        "This study was an uncontrolled before-after study. We enrolled 30 participants. "
        "All participants received Drug A daily for 12 weeks. There was no control group. "
        "Baseline and follow-up measurements were compared within group. "
        "Symptom Score changed from 10.0 (2.0) to 7.0 (1.5), p=0.01. "
        "The institutional review board approved the study."
    )
    document = fitz.open()
    try:
        page = document.new_page()
        page.insert_textbox(fitz.Rect(50, 50, 550, 780), text, fontsize=10)
        payload = document.tobytes()
    finally:
        document.close()

    result = analyze_local(payload, privacy_mode="offline", use_cache=False)
    inventory = (result.structured_parsing or {}).get("primary_results") or {}
    if inventory.get("design") != "single_arm_before_after":
        fail(f"smoke de braço único não ativou parser genérico: {inventory.get('design')!r}")
    if str((inventory.get("intervention") or {}).get("name") or "").casefold() != "drug a":
        fail(f"smoke genérico perdeu intervenção Drug A: {inventory.get('intervention')}")
    if str(inventory.get("timepoint") or "").casefold() != "12 weeks":
        fail(f"smoke genérico perdeu follow-up de 12 weeks: {inventory.get('timepoint')!r}")
    if str(inventory.get("primary_outcome") or "").casefold() != "symptom score":
        fail(f"smoke genérico perdeu outcome Symptom Score: {inventory.get('primary_outcome')!r}")
    report = executive_markdown(result)
    for required in ("Drug A", "Symptom Score", "12 semanas"):
        if required.casefold() not in report.casefold():
            fail(f"relatório data-driven omitiu {required!r}")
    for forbidden in ("Flanker", "creatine", "cognitiv", "biomarcador", "8 semanas"):
        if forbidden.casefold() in report.casefold():
            fail(f"relatório genérico contém narrativa de corpus: {forbidden!r}")
    if "violação(ões) críticas de integridade" in report.casefold():
        fail("relatório voltou a rotular todo bloqueio como falha de integridade")
    contract = (result.to_serializable().get("final_audit_contract") or {})
    processing = [item for item in contract.get("issues") or [] if item.get("blocking") and item.get("axis") == "processing"]
    if processing and contract.get("integrity_status") == "invalid":
        fail("bloqueio apenas de processamento invalidou a integridade documental")


def systematic_review_runtime_smoke() -> None:
    """Exercise the full deterministic review route and meaningful stage trace."""
    import fitz
    from crivo.orchestration.pipeline import analyze_local

    review_text = (
        "Systematic review and meta-analysis\n"
        "Objective: To assess Drug A versus placebo for mortality.\n"
        "Methods: We searched MEDLINE, Embase and CENTRAL. Two reviewers independently "
        "screened studies and assessed risk of bias. Random-effects meta-analysis was performed.\n"
        "Results: Ten randomized controlled trials were included. Drug A versus placebo reduced "
        "mortality, RR 0.80 (95% CI 0.70 to 0.90); moderate-quality evidence. Heterogeneity I2 = 20%.\n"
        "Conclusion: Drug A may reduce mortality compared with placebo."
    )
    document = fitz.open()
    try:
        for _ in range(3):
            page = document.new_page()
            page.insert_textbox(fitz.Rect(50, 50, 550, 780), review_text, fontsize=10)
        payload = document.tobytes()
    finally:
        document.close()

    result = analyze_local(payload, privacy_mode="offline", use_cache=False)
    design = str(result.design or "").lower()
    if "revisão sistemática" not in design and "meta-an" not in design:
        fail(f"smoke de revisão não ativou a rota de revisão: {result.design}")
    if result.errors:
        fail(f"smoke de revisão terminou com erros: {result.errors[:3]}")
    trace = (result.performance or {}).get("stage_trace") or {}
    stages = trace.get("stages") or {}
    if len(stages) < 5 or "deterministic_local_core" in stages:
        fail(f"StageTrace não decompõe o pipeline real: {sorted(stages)}")
    if float(trace.get("coverage") or 0.0) < 0.98:
        fail(f"StageTrace com cobertura insuficiente: {trace}")


def launcher_check() -> None:
    for launcher in ("INSTALAR_CRIVO18.bat", "INICIAR_CRIVO18.bat", "VERIFICAR_CRIVO18.bat"):
        raw = (ROOT / launcher).read_bytes()
        if raw.startswith(b"\xef\xbb\xbf") or any(byte > 127 for byte in raw):
            fail(f"launcher Windows não ASCII/sem BOM: {launcher}")
        if b"\n" in raw.replace(b"\r\n", b""):
            fail(f"launcher Windows contém LF sem CRLF: {launcher}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke-pdf", default="")
    args = parser.parse_args()

    from crivo.version import APP_VERSION, RESULT_SCHEMA_VERSION
    if APP_VERSION != "18.2.0" or not RESULT_SCHEMA_VERSION.startswith("18.2"):
        fail(f"versionamento esperado 18.2.0/18.2, encontrado {APP_VERSION}/{RESULT_SCHEMA_VERSION}")
    ok(f"versão {APP_VERSION}")

    completed = subprocess.run([sys.executable, "-m", "compileall", "-q", str(CRIVO)], cwd=ROOT)
    if completed.returncode:
        fail("compileall")
    ok("compilação Python")

    dangling = dangling_global_symbols()
    if dangling:
        print("Símbolos globais não definidos:", *dangling[:50], sep="\n  ")
        fail("símbolos globais pendentes")
    ok("nenhum símbolo global pendente no código Python")

    hits = corpus_hardcodes()
    if hits:
        print("Hardcodes de corpus:", *hits[:100], sep="\n  ")
        fail("hardcodes do corpus de desenvolvimento no runtime")
    ok("runtime inteiro sem regras científicas do corpus de desenvolvimento")

    static_issue_axis_check()
    ok("issues estáticas atribuídas explicitamente a eixos de estado")

    from crivo.config import PRESETS
    if set(PRESETS) != {"autonomous_on_demand", "offline", "advanced"}:
        fail("configuração única de runtime")
    ok("runtime reduzido a Automático / Offline / Avançado")

    from crivo.ui.navigation import main_pages, result_sections
    if any(item in main_pages() for item in ("Hardware", "Modo reunião", "Consultar literatura")):
        fail("plugins legados ainda aparecem na navegação padrão")
    if any(item in result_sections() for item in ("IA", "Comitê", "Revista", "Forense visual")):
        fail("plugins legados ainda aparecem no resultado padrão")
    ok("UI Clean Core padrão sem superfícies legadas opcionais")

    plugin_isolation_check()
    ok("import padrão do Clean Core não carrega Ollama/RAG/committee/journal/hardware/AI service")

    contract_schema_check()
    ok("schema do contrato alinhado ao schema da release")

    cloud_routing_check()
    ok("rota automática: Gemini primário e Groq fallback técnico, sem chamada de rede")

    reporting_source = (CRIVO / "reporting" / "contract.py").read_text(encoding="utf-8")
    if "ensure_final_audit_contract(result, force=True)" in reporting_source:
        fail("reconstrução forçada do contrato")
    ok("contrato final não é reconstruído à força no reporting")

    silent = silent_exception_passes()
    if silent:
        print("Exceções silenciosas restantes:", *silent[:50], sep="\n  ")
        fail("except/pass silencioso")
    ok("nenhum except/pass silencioso")

    core_broad = broad_exception_handlers(scientific_core_only=True)
    if core_broad:
        print("Handlers amplos no núcleo científico:", *core_broad[:100], sep="\n  ")
        fail("Exception amplo no núcleo científico")
    ok("nenhum except Exception amplo no núcleo científico")
    optional_broad = broad_exception_handlers(scientific_core_only=False)
    note(f"handlers Exception amplos restantes somente em fronteiras/plugins opcionais: {len(optional_broad)}")

    requirements = (ROOT / "requirements_crivo18.txt").read_text(encoding="utf-8").lower()
    if "ollama==" in requirements:
        fail("Ollama não pode ser dependência obrigatória do clean core")
    ok("Ollama fora das dependências obrigatórias do clean core")

    launcher_check()
    ok("launchers Windows em ASCII, CRLF e sem BOM")

    installer_source = (ROOT / "INSTALAR_CRIVO18.bat").read_text(encoding="ascii").lower()
    if '.[dev]' not in installer_source:
        fail("instalador não instala dependências de verificação [dev]")
    ok("instalador inclui dependências de verificação [dev]")

    if importlib.util.find_spec("pytest") is None:
        fail("pytest ausente; execute INSTALAR_CRIVO18.bat para instalar o extra [dev]")
    ok("pytest disponível para a suíte de regressão")

    forest_semantics_check()
    ok("Favours/Favors é direção, não comparador; contraste explícito resolve")

    generic_intervention_check()
    ok("extração de intervenção é estrutural e aceita entidades desconhecidas")

    database_integrity_check()
    ok("SQLite: schema atual, FK ativa, gravação atômica e payload deduplicado")

    external_release_gate_check()
    ok("release gate externo exige cobertura e acurácia de delineamento")

    independent_status_check()
    ok("processing/integrity/scientific/export permanecem independentes")

    analysis_gate_axis_check()
    ok("analysis_gate classifica bloqueios nos eixos corretos")

    single_arm_runtime_smoke()
    ok("rota genérica de braço único e reporting data-driven executados end-to-end")

    systematic_review_runtime_smoke()
    ok("rota de revisão sistemática e StageTrace executados end-to-end")

    test = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT)
    if test.returncode:
        fail("pytest")
    ok("testes CRIVO 18")

    if args.smoke_pdf:
        from crivo.orchestration.pipeline import analyze_local
        pdf = Path(args.smoke_pdf)
        result = analyze_local(pdf.read_bytes(), privacy_mode="offline", use_cache=False)
        payload = result.to_serializable()
        report = payload.get("report_contract") or {}
        if "final_audit_contract" in report:
            fail("report_contract voltou a duplicar final_audit_contract")
        trace = (result.performance or {}).get("stage_trace") or {}
        if float(trace.get("coverage") or 0) < 0.98 or len(trace.get("stages") or {}) < 5:
            fail("stage trace real incompleto")
        print(json.dumps({
            "smoke_pdf": pdf.name,
            "design": result.design,
            "processing_status": (payload.get("final_audit_contract") or {}).get("processing_status"),
            "integrity_status": (payload.get("final_audit_contract") or {}).get("integrity_status"),
            "stage_trace": trace,
        }, ensure_ascii=False, indent=2))
        ok("smoke PDF")

    print("\nCRIVO 18.2 SEMANTIC HARDENED CLEAN CORE: VERIFICAÇÃO ESTRUTURAL/OPERACIONAL APROVADA")
    print("RELEASE CIENTÍFICO: depende de corpus externo humano conforme external_corpus.release_gate().")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
