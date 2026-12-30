# Histórico de previsões — paginação e janelas estatísticas

**Implementação:** PR #170.

## Contrato da API

`GET /api/market/forecasts?limit=50&offset=0`

- `limit`: tamanho da página, 1–500; default 100.
- `offset`: deslocamento, 0–1.000.000; default 0.
- `items`: página solicitada, ordenada por `created_at DESC, id DESC`.
- `total_count`: total de registros persistidos.
- `has_more`: indica se há registros após a página.
- `summary`: contagem total e contagens da janela estatística.
- `performance_summary`: métricas descritivas sobre até os 1.000 registros mais recentes, independentemente da página.

## Interface

- A tela carrega 50 registros por vez.
- “Carregar mais” busca a próxima página e evita duplicar IDs caso novas previsões sejam inseridas durante a navegação.
- “Atualizar histórico” reinicia a paginação na primeira página.
- A contagem total não deve ser confundida com a janela usada nas métricas.
- A janela estatística está limitada aos 1.000 registros mais recentes para manter custo e latência previsíveis.

## Avaliação automática — limite separado

A paginação do histórico não altera o processamento automático de horizontes. O endpoint de avaliação continua processando no máximo três previsões por chamada e consulta uma janela limitada de registros recentes. A ampliação desse backlog exige cursor persistente, retomada segura, idempotência e controle de carga. Não aumentar o lote indiscriminadamente.

## Integridade e limitações

- Ordenação secundária por ID torna a paginação determinística quando vários registros compartilham o mesmo timestamp.
- Novos registros podem ser inseridos enquanto o usuário navega. A interface elimina duplicatas por ID; se houver deslocamento do conjunto, “Atualizar histórico” reinicia a leitura.
- A janela estatística não é todo o histórico; o total geral é informado separadamente.
- As métricas permanecem descritivas, dependentes da origem e da amostra; não são probabilidade calibrada nem evidência de vantagem.
