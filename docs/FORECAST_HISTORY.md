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

## Avaliação automática — cursor persistente e limite separado

A paginação visual do histórico não altera o processamento de horizontes. O endpoint de avaliação processa no máximo três previsões maduras por chamada e examina uma janela de até 500 registros em ordem cronológica.

A posição da varredura fica persistida no banco (tabela runtime_state, chave market_forecast_evaluation_v1), e não em uma variável do navegador. Assim, a retomada sobrevive a recargas do navegador e reinicializações do serviço. Quando há mais previsões maduras do que o limite de processamento, a próxima chamada retoma após o último registro processado; quando a janela foi completamente verificada, avança para a próxima janela e reinicia ao alcançar o fim do histórico.

A gravação usa comparação com o estado original lido para impedir que uma chamada concorrente sobrescreva uma avaliação que já foi modificada por outra. A contagem pending refere-se apenas à janela atual e vem acompanhada de pending_scope=current_scan_window; não é a contagem global do backlog.

O lote de até três previsões continua limitado deliberadamente. Não aumentar o lote indiscriminadamente nem presumir que a existência de cursor equivale a um agendador: a avaliação continua sendo acionada durante a atualização autenticada do histórico.

## Integridade e limitações

- Ordenação secundária por ID torna a paginação determinística quando vários registros compartilham o mesmo timestamp.
- Novos registros podem ser inseridos enquanto o usuário navega. A interface elimina duplicatas por ID; se houver deslocamento do conjunto, “Atualizar histórico” reinicia a leitura.
- A janela estatística não é todo o histórico; o total geral é informado separadamente.
- As métricas permanecem descritivas, dependentes da origem e da amostra; não são probabilidade calibrada nem evidência de vantagem.
