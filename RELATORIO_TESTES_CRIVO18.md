# RELATÓRIO DE TESTES — CRIVO 18.2.0 SEMANTIC HARDENED CLEAN CORE

## Resultado local

- `pytest -q`: **48 passed**.
- `verificar_crivo18.py`: **VERIFICAÇÃO ESTRUTURAL/OPERACIONAL APROVADA**.
- hardcodes do corpus no runtime `crivo/`: **0 ocorrências pelos padrões adversariais do release**.
- `except/pass` silencioso: **0**.
- `except Exception` amplo no núcleo científico: **0**.
- handlers amplos em fronteiras/plugins opcionais: **39**, explicitamente reportados como fora do núcleo científico.

## Gates executados

O verificador confirmou:

- versionamento 18.2.0 e schema 18.2;
- compilação Python e ausência de símbolos globais pendentes;
- gate global de hardcodes do corpus;
- eixos explícitos de issues;
- apenas Automático / Offline / Avançado no runtime principal;
- UI padrão sem superfícies legadas;
- import isolation do Clean Core;
- paridade de schema do contrato;
- roteamento Gemini → Groq configuracional sem chamadas de rede;
- ausência de rebuild forçado do contrato;
- ausência de handlers silenciosos/amplos no núcleo científico;
- Ollama fora das dependências obrigatórias;
- launchers Windows em ASCII, CRLF e sem BOM;
- dependências `[dev]`/pytest;
- semântica `Favours/Favors` direction-only;
- intervenção genérica e rejeição de contexto de exclusão;
- SQLite schema, foreign keys, atomicidade e deduplicação;
- gate externo de cobertura/acurácia;
- quatro estados independentes;
- eixos do `analysis_gate`;
- smoke end-to-end de estudo single-arm genérico/reporting data-driven;
- smoke end-to-end de revisão sistemática e StageTrace real;
- suíte pytest completa.

## Smokes científicos sintéticos

### Single-arm genérico

Entrada deliberadamente não pertencente ao corpus de desenvolvimento:

```text
Intervention: Drug A
Outcome: Symptom Score
Follow-up: 12 weeks
Design: uncontrolled before-after
```

O parser produziu `single_arm_before_after`, extraiu `Drug A`, `Symptom Score` e `12 weeks`. O relatório apresentou as entidades da fonte e não injetou Flanker, creatina, cognição, biomarcadores ou follow-up de oito semanas.

Quando a qualidade de extração do PDF sintético de uma página foi insuficiente, o estado final permaneceu fail-closed e corretamente separado:

```text
processing_status = partial
integrity_status  = degraded
scientific_status = provisional
export_status     = diagnostic_only
```

O bloqueio foi do eixo `processing`, não de integridade.

### Revisão sistemática genérica

Uma revisão sintética de `Drug A versus placebo` percorreu a rota determinística sem `NameError` e exigiu StageTrace com pelo menos cinco estágios e coverage ≥0,98.

## Windows

Foram testadas estruturalmente as propriedades que causaram as falhas anteriores:

- fechamento explícito de SQLite;
- foreign keys por conexão;
- atomicidade de writes;
- `.bat` ASCII/CRLF/sem BOM;
- instalador com `.[dev]`/pytest;
- compatibilidade do gate de símbolos com o sentinel do Python 3.14.

**Não houve execução end-to-end nativa do pacote final em Windows neste ambiente.** A confirmação final do instalador/Streamlit deve ser feita no computador Windows do usuário.

## IA externa

Nenhuma API externa foi chamada durante esta validação. O teste de roteamento usa chaves fictícias apenas para verificar a decisão configuracional Gemini primário/Groq fallback técnico.

## Release científico

O corpus humano externo multi-desenho não foi fornecido/executado. Portanto o estado correto é:

```text
release estrutural/operacional = aprovado no ambiente atual
release científico externo     = pendente
```

O sistema não deve se declarar cientificamente validado até satisfazer `external_corpus.release_gate()` com corpus gold humano pré-especificado.

## Integridade do pacote

Após a remoção de caches/bytecode, `MANIFESTO_V18_1_0.json` foi verificado em modo `strict`: todos os arquivos distribuídos foram listados, sem arquivos ausentes, hashes divergentes ou fontes inesperadas.
