# CHANGELOG — CRIVO 18 SEMANTIC HARDENED CLEAN CORE

## 18.2.0 — semantic hardening e definitividade por validação positiva

Esta versão corrige as falhas observadas na execução real da revisão de ômega-3 sem introduzir regras de domínio específicas do corpus.

### Núcleo semântico

- texto estrutural de documento (caption, Supplementary Table/Figure, GRADE assessment, subtotal, heterogeneidade e rótulos de modelo) não pode mais virar outcome/intervenção/comparador canônico;
- matching de Summary of Findings exige compatibilidade semântica antes de usar a assinatura numérica; número confirma uma identidade, mas não cria identidade;
- `EffectIdentity` inclui o papel analítico para reduzir colisões entre estudo individual, subtotal e efeito global;
- desfechos com múltiplos fragmentos `assessed with/using/by` são mantidos como observação bruta e não promovidos;
- vocabulário genérico de missingness foi ampliado em português e inglês sem adicionar ontologia de domínio.

### Definitividade e proveniência

- `definitive_result_ids` deixou de ser “todos os não excluídos”; agora cada resultado precisa provar quantitativo, identidade, interpretação, proveniência por campo, suporte semântico e âncora exata;
- `same_source_consistent` permanece provisório e não equivale a validação independente;
- proveniência passou a ser calculada por campo crítico (outcome, intervenção, comparador, medida, estimativa e IC);
- bundle/reporting preserva lista definitiva vazia e nunca faz fallback silencioso para todos os resultados.

### Claims e reporting

- linker de claims estruturadas exige assinatura outcome + intervenção + medida + estimativa;
- claims com identidades heterogêneas ou sem entailment são `restricted`;
- inconsistências da camada pré-canônica de claims são preservadas como achado em quarentena, sem serem convertidas em falha técnica depois que o contrato final as restringe;
- relatório principal mostra apenas resultados definitivos; provisórios/não resolvidos aparecem em seção diagnóstica separada;
- status de IA usa a execução canônica: `required_not_run` não pode aparecer como `complete`.

### Estados, release gate e cache

- erros `SEM-*` não são mais convertidos automaticamente em `V13-PIPELINE-ERROR`; processamento, integridade e ciência permanecem eixos independentes;
- `false_definitive_rate` agora usa como denominador apenas previsões realmente promovidas como definitivas, evitando diluição do risco pelo corpus inteiro;
- assinatura de cache local inclui `privacy_mode`;
- fingerprint do motor inclui `clean_core`, `domain` e `infrastructure`;
- cache OCR usa `APP_VERSION` em vez de versão literal antiga.

### Regressões

- suíte local: **48 testes aprovados**;
- verificador estrutural/operacional 18.2: **aprovado**;
- smoke real no artigo de ômega-3: 0 entidades canônicas contaminadas por texto estrutural, claims incompatíveis em quarentena, status de IA `required_not_run`, e apenas 1 efeito passou o gate positivo de definitividade; a exportação final continuou bloqueada por conflito numérico e capacidades/verificação ausentes, como esperado pelo fail-closed.

## 18.1.0 — hardening estrutural após auditoria adversarial

Esta versão substitui a sequência de patches 18.0.x por uma correção de arquitetura e por gates de propriedade do sistema.

### P0 corrigidos

- `Favours/Favors` deixa de resolver comparador; eixo visual registra somente direção, e comparador exige fonte explícita.
- hardcodes do corpus removidos do ledger, appraisal, claims, PDF/spatial helpers, registry logic e reporting; gate agora varre todo `crivo/` e variantes regex relevantes.
- reporting de braço único passou a ser data-driven e neutro ao domínio.
- SQLite ganhou `risk_screening_overall` no schema/migration.
- persistência passou a ser atômica numa única transação.
- `PRAGMA foreign_keys=ON` é aplicado por conexão e testado com tentativa de órfão.
- release gate externo exige cobertura do corpus e acurácia de delineamento, além do `false_definitive_rate`.

### P1/P2 corrigidos ou endurecidos

- quatro estados independentes agora usam eixos explícitos por issue.
- `analysis_gate` emite bloqueios com código + eixo (`processing`, `scientific`, `integrity`).
- StageTrace decomposto em estágios reais.
- zero `except Exception` amplo no núcleo científico definido pelo release; handlers amplos restantes ficam em fronteiras/plugins opcionais e são reportados pelo verificador.
- importação padrão do Clean Core não carrega Ollama/RAG/committee/journal/hardware/AI service.
- UI padrão esconde superfícies legadas; habilitação é explícita.
- `FinalAuditContract.to_dict()` serializa `effects` e `primary_results` declarados.
- mensagens semânticas agrupam código e referências de efeito/resultado/figura/página.
- banners e tabelas de relatório não chamam todo bloqueio de “violação crítica de integridade”.
- `file_hash` canônico é verificado antes de persistir.
- roteamento automático testado como Gemini primário + Groq fallback técnico sem chamada de rede.

### Regressões adicionadas

- forest plot com eixo `Favours/Favors` sem contraste explícito e com contraste explícito.
- intervenção arbitrária `Drug A` / `Intervention X` e rejeição de menção em critérios de exclusão.
- estudo randomizado com termos antes-depois não pode cair na rota single-arm.
- relatório genérico de braço único com outcome desconhecido.
- FK SQLite, rollback atômico, migration e hash canônico.
- release externo 1/100 deve falhar.
- import isolation do Clean Core.
- eixos do `analysis_gate`.
- smoke end-to-end de braço único e de revisão sistemática.

### Compatibilidade

O código legado opcional pode permanecer distribuído para migração, mas não é carregado pela rota padrão. `CRIVO_ENABLE_LEGACY_PLUGINS=1` habilita superfícies legadas deliberadamente.

### Limite de release

A aprovação estrutural/operacional não equivale a validação científica externa. O release científico permanece condicionado a corpus humano multi-desenho conforme `crivo.validation.external_corpus`.
