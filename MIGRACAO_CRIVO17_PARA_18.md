# Migração CRIVO 17 → CRIVO 18.2 Semantic Hardened Clean Core

## JSON/contrato

- Use `result.final_audit_contract` como fonte autoritativa.
- Não leia `report_contract.final_audit_contract`; use referência/projeção.
- Leia `processing_status`, `integrity_status`, `scientific_status` e `export_status` separadamente.
- Cada issue pode conter `axis`; consumidores não devem inferir “integridade inválida” apenas porque `blocking=true`.
- `FinalAuditContract.to_dict()` inclui `effects` e `primary_results`.
- `risk_framework.overall` refere-se a avaliação formal; `screening_overall` refere-se à triagem.

## Runtime

- `autonomous_on_demand`: determinístico primeiro; Gemini quando nuvem autorizada/configurada; Groq somente como fallback técnico se disponível.
- `offline`: sem serviços externos.
- `advanced`: recursos externos deliberados.
- presets antigos não fazem parte da configuração operacional principal.
- Ollama/RAG/committee/hardware/journal/audio são compatibilidade/plugin e não são importados pelo Clean Core padrão.

## SQLite

Bancos são migrados para incluir `risk_screening_overall`. A conexão ativa foreign keys por sessão e `save_analysis()` é atômico. Recomenda-se backup antes da primeira abertura de um banco institucional antigo.

## Plugins legados

A UI padrão não exibe superfícies legadas. Para uma migração controlada, defina `CRIVO_ENABLE_LEGACY_PLUGINS=1`; isso não transforma esses módulos em parte do núcleo científico autoritativo.

## Release científico

O verificador local testa propriedades estruturais e operacionais. A autorização de release científico externo deve ser feita separadamente com corpus gold humano multi-desenho e o gate de `external_corpus.py`.
