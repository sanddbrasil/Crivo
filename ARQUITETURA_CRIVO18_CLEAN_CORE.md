# CRIVO 18.2.0 SEMANTIC HARDENED CLEAN CORE — arquitetura implementada

## 1. Princípio autoritativo

O CRIVO 18.2.0 usa um fluxo determinístico em que cada camada tem responsabilidade definida:

```text
Documento
  → extração/estrutura documental
  → SourceObservation
  → entidades e resultados/efeitos canônicos
  → reconciliação estatística + metodologia
  → Claims
  → FinalAuditContract / contrato científico autoritativo
  → ExportDecision
  → UI/Markdown/PDF/JSON como projeções
```

Relatórios e UI não constituem fontes paralelas de verdade. O `report_contract` referencia o contrato final em vez de carregar uma cópia profunda.

## 2. Clean Core e plugins

A importação padrão de `crivo.orchestration.pipeline` não carrega Ollama, `crivo.engine`, `crivo.ai.service`, RAG, committee, hardware manager, auditoria de periódico nem áudio. O núcleo determinístico usa `crivo.clean_core.api` e `crivo.clean_core.model_profile`.

Funcionalidades históricas podem permanecer no código para compatibilidade, mas ficam fora da superfície padrão e do processo Clean Core. A UI só expõe superfícies legadas quando `CRIVO_ENABLE_LEGACY_PLUGINS=1` é definido explicitamente.

## 3. IA sob demanda

```text
núcleo determinístico
  → item científico realmente não resolvido
  → Gemini, se nuvem autorizada/configurada
  → Groq como fallback técnico text-only, se configurado
  → proposta retorna ao CRIVO
  → validação/gate/contrato continuam autoritativos
```

`offline` não usa nuvem. `autonomous_on_demand` e `advanced` usam a mesma configuração tipada; o preset não depende de uma flag criada pela UI. Ollama não é dependência obrigatória e não participa da rota automática.

## 4. Semântica de forest plots

Rótulos `Favours/Favors A/B` são tratados apenas como **direção do eixo**. Eles podem registrar candidatos/direcionalidade visual, mas não resolvem, sozinhos, a função semântica de comparador. O comparador só é resolvido quando há evidência explícita no caption, contraste, descrição de braços, SoF/PICO ou outra fonte rastreável; caso contrário permanece `unresolved`.

## 5. Quatro estados independentes

- `processing_status`: `complete | partial | failed`
- `integrity_status`: `valid | degraded | invalid`
- `scientific_status`: `definitive | provisional | unresolved`
- `export_status`: `definitive_allowed | diagnostic_only | blocked_integrity`

Cada issue bloqueante possui `axis`. Falha de processamento ou incerteza científica não invalida automaticamente a integridade documental. Códigos bloqueantes não classificados permanecem fail-closed e o verificador rejeita novos códigos estáticos sem eixo deliberado.

## 6. Risco de viés

Triagem lexical é `risk_screening`, não avaliação formal. Quando um instrumento formal não foi aplicado, `risk_framework.overall` permanece `Não avaliado formalmente`. A triagem pode localizar evidências e lacunas, mas não simula RoB 2, ROBINS-I, ROBIS, AMSTAR 2 ou QUADAS.

## 7. Persistência SQLite

- `PRAGMA foreign_keys=ON` é aplicado e verificado em **cada conexão**.
- `save_analysis()` grava payload, análise, contrato e `article_index` em **uma transação**.
- falha do índice provoca rollback completo.
- `article_index` contém `risk_screening_overall` com migration correspondente.
- `payload_store` é content-addressed/comprimido; índices e cache guardam referências.
- `file_hash` é canônico e divergências entre argumento/payload são rejeitadas antes da persistência.
- conexões são fechadas explicitamente, inclusive para compatibilidade com locking do Windows.

## 8. Generalização

Parsers e reporting do core não contêm ontologias do corpus de desenvolvimento. Intervenções e outcomes são extraídos estruturalmente a partir da fonte; testes adversariais usam entidades arbitrárias (`Drug A`, `Intervention X`, `Symptom Score`). O gate de hardcodes percorre todo o pacote `crivo/` e busca também formas regex/variantes dos termos que causaram overfitting anteriormente.

## 9. Reporting data-driven

Narrativas de estudo de braço único são construídas a partir do contrato/inventário da execução. Não há texto fixo de cognição, biomarcadores, Flanker, creatina ou follow-up específico. Banners distinguem bloqueios de processamento, integridade, científicos e não classificados; o total de bloqueios não é rotulado genericamente como falha de integridade.

## 10. StageTrace

O tracing é decomposto por estágios reais, incluindo extração, validação/design/ledger, metodologia/estatística/claims, finalização/contrato, runtime guard/rebuild e persistência. `coverage` é calculado a partir dos tempos instrumentados; não é mais fixado artificialmente em 1.0 por um único cronômetro monolítico.

## 11. Release científico externo

O verificador local é um **gate estrutural/operacional**, não uma validação científica universal. `external_corpus.release_gate()` exige cobertura mínima, acurácia de delineamento, limite de `false_definitive_rate`, estratos por desenho e ausência de expectativas gold faltantes. O primeiro release cientificamente validado continua condicionado a corpus humano externo multi-desenho.
