# RELATÓRIO DE IMPLEMENTAÇÃO — CRIVO 18.2.0 SEMANTIC HARDENED CLEAN CORE

A implementação corrente é a 18.2.0. Ela preserva o hardening estrutural da 18.1.0 e adiciona reconciliação semântica, proveniência por campo e gate positivo de definitividade. O relatório autoritativo desta fase é `RELATORIO_CORRECAO_SEMANTICA_CRIVO18_2_0.md`.

## Síntese

- Forest plot: `Favours/Favors` não resolve comparador.
- Parsers/reporting sem ontologias do corpus de desenvolvimento.
- SQLite com schema atual, foreign keys por conexão e writes atômicos.
- Release gate externo exige cobertura/acurácia/false-definitive.
- Quatro eixos de estado independentes e issues com eixo explícito.
- StageTrace por estágios reais.
- Zero `except Exception` amplo no núcleo científico; 39 permanecem apenas em fronteiras/plugins opcionais.
- Clean Core padrão não importa Ollama/RAG/committee/journal/hardware/AI service.
- Gemini/Groq ficam fora do núcleo e são usados somente sob autorização/configuração.
- Reporting data-driven e mensagens agrupadas com rastreabilidade.
- Final contract serializa `effects` e `primary_results`.
- Suíte adversarial inclui smoke end-to-end de braço único e revisão sistemática.

Consulte também `ARQUITETURA_CRIVO18_CLEAN_CORE.md`, `RELATORIO_TESTES_CRIVO18_1_0.md` e `MATRIZ_FECHAMENTO_RISCOS_18_1_0.csv`.
