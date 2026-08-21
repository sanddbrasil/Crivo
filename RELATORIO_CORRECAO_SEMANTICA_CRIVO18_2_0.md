# RELATÓRIO DE CORREÇÃO SEMÂNTICA — CRIVO 18.2.0

## Objetivo

Corrigir as falhas observadas na execução real do CRIVO 18.1.0 em uma revisão sistemática de ômega-3: números corretos associados a identidades erradas, contaminação de entidades por captions/tabelas, claims superligadas, definitividade permissiva e status de IA incoerente. A correção é **genérica**; não contém regras específicas de ômega-3, cognição, LCn3 ou do artigo usado no smoke.

## Alterações implementadas

1. **Entity candidates fail-closed.** Texto estrutural de documento não é promovido a outcome, intervenção ou comparador.
2. **SoF semantic-first.** Matching numérico só é aceito depois de compatibilidade de outcome e, quando ambos resolvidos, intervenção.
3. **Identidade científica endurecida.** Papel analítico participa da identidade; fingerprints numéricos iguais não fundem estimandos diferentes.
4. **Proveniência por campo.** Cada campo crítico registra observação, página, bbox, família de fonte e método de extração.
5. **Definitividade por prova positiva.** Um resultado só entra em `definitive_result_ids` se todos os requisitos metodológicos e de proveniência forem satisfeitos.
6. **Claims atômicas/compatíveis.** Claims estruturadas são ligadas somente a resultados semanticamente compatíveis; mistura de identidades vira `restricted`.
7. **Quarentena de inconsistências pré-canônicas.** Uma claim antiga incompatível não derruba o processamento depois que o reconciliador final a bloqueou; o achado permanece auditável.
8. **Reporting estratificado.** Resultado definitivo e resultado provisório ficam em camadas diferentes; lista definitiva vazia continua vazia.
9. **IA canônica.** Se escalonamento era necessário e não rodou, o relatório mostra `required_not_run`.
10. **Estados independentes.** Violação semântica não é automaticamente falha técnica de pipeline.
11. **Release gate.** `false_definitive_rate` é calculado entre previsões definitivas, não entre todos os documentos avaliados.
12. **Cache.** Privacy mode participa da assinatura e o fingerprint cobre módulos do Clean Core antes omitidos.

## Smoke real — artigo de ômega-3

Execução offline e sem cache no PDF fornecido pelo usuário:

- tempo observado neste ambiente: **20,91 s**;
- resultados científicos estruturados: **89**;
- resultados com proveniência completa por campo: **69**;
- cobertura de suporte semântico por campo: **0,956661**;
- cobertura de âncora exata por campo: **0,956661**;
- entidades canônicas contendo `supplementary table/fig`, `GRADE assessment`, `subtotal` ou `heterogeneity`: **0**;
- claims finais: **17 restricted; 0 supported**;
- resultados definitivos pelo novo gate: **1**;
- efeito definitivo: **MMSE — omega-3 fats vs lower omega3 — MD 0,10; IC95% 0,03 a 0,16**;
- status do escalonamento de IA: **required_not_run**;
- decisão global: **blocked**, preservando fail-closed por conflito numérico e capacidades de verificação/visão ausentes.

O comportamento é intencional: a 18.2 prefere reduzir recall definitivo e manter resultados como diagnósticos a promover uma associação semântica não demonstrada.

## Limite

A aprovação estrutural/operacional não é validação científica externa. A promoção para release científico continua dependente de corpus humano multi-desenho conforme `crivo.validation.external_corpus.release_gate()`.
