# RELATÓRIO DE TESTES — CRIVO 18.2.0 SEMANTIC HARDENED CLEAN CORE

## Suíte automatizada

- `python -m pytest -q`: **48 passed**.
- `python verificar_crivo18.py`: **VERIFICAÇÃO ESTRUTURAL/OPERACIONAL APROVADA**.
- hardcodes do corpus no runtime: gate aprovado.
- `except/pass` silencioso: 0.
- `except Exception` amplo no núcleo científico: 0; 39 handlers permanecem somente em fronteiras/plugins opcionais.

## Regressões novas da 18.2

- scaffolding documental não pode virar entidade científica;
- fingerprint numérico igual não cria identidade de outcome/intervenção;
- Summary of Findings requer identidade semântica antes de merge numérico;
- resultado definitivo exige validação positiva e proveniência completa;
- claim com identidades mistas é restrita;
- claim estruturada não pode ligar outcome incorreto;
- camada definitiva vazia não faz fallback para todos os resultados;
- status de IA respeita escalonamento canônico;
- relatório principal contém somente resultados definitivos;
- violação semântica pré-canônica não é classificada como crash de processamento;
- `false_definitive_rate` usa o denominador de conclusões promovidas;
- sentinelas de ausência em português/inglês são tratadas como não resolvidas;
- cache local diferencia privacy mode.

## Smoke real

O contrato completo da execução de teste foi salvo externamente como `CRIVO_18_2_0_OMEGA_SMOKE_CONTRACT_FINAL.json`. A execução permaneceu bloqueada de forma conservadora porque ainda havia conflito numérico e escalonamento visual/verificador necessário, não por contaminação de entidades ou por claim promovida indevidamente.
