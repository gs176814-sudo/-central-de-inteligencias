# Pendências da Central de Inteligências

**Revisão:** 30/12/2026 — PRs #132–#144 integradas; PR #144 CI aprovado (398 testes); Render live  
**Regra:** não compartilhar tokens, senhas, chaves de API ou connection strings no chat, em issues ou no repositório. Inserir credenciais somente nos painéis oficiais.

## Estado atual — evidência técnica

- Main contém PRs #127–#145 integradas. PR #140 foi encerrada sem merge e substituída pela PR #141.
- PR #142 integrada por squash em `8bdc81d3cc668d423a30bbbc4b07a37031c13f97`; CI `52661151240` aprovado (394 testes).
- Render: deploy mais recente `dep-dcq6qbd9el5s7381sd80`, status `live`, commit `e608555675f2216ccb9aaae082c8d9ede40cf430`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200.
- PRs #137–#144 estão publicadas; PR #145 integrada e aguarda deploy. AutoDeploy desligado; deploy manual.
- Neon não foi alterado. Nenhuma credencial, permissão de trading ou ordem real foi usada.
- CI e health checks não substituem validação funcional visual/E2E pelo CEO.

## Histórico de publicações e evidências anteriores

- Render publicado no estado que inclui PR #127 e reconciliação documental (deploy `dep-dcq4v8o473hc739s2b80` live). Main agora inclui PR #128 no commit `3aff5bb8e0ca30579c2211b09c7887b8aa89c996`; PR #128 já publicada no deploy `dep-dcq5iq3l550s73ak38d0`. AutoDeploy desligado.
- PR #115 integrada: tema claro/escuro e quatro cores de destaque, preferências persistidas.
- PR #116 integrada: Central de Corretoras com status/capacidades por plataforma.
- PR #118 integrada: painel dos sete papéis baseado na última execução persistida; não representa monitoramento em tempo real.
- PR #120 integrada: atalhos IQ Option/Quotex abrem importação CSV com origem pré-selecionada.
- CI PR #127: run `52644313794` e pós-merge `52644538387`, ambos sucesso, 369 testes.
- PR #128 integrada: run `52646807121` sucesso; corrige rótulo do provedor no painel dos sete agentes para refletir o provedor efetivo. Main commit `3aff5bb8e0ca30579c2211b09c7887b8aa89c996`; publicação Render pendente.
- PR #130 foi integrada por squash em `25a1d1f06d1d181ad4b9402f3bde4c33c8e5698e`; CI pós-merge `52650411321` concluído com sucesso (`unit-tests`). PR #129 encerrada sem merge como substituída, com branch/histórico preservados. Deploy Render `dep-dcq5iq3l550s73ak38d0` está `live`, commit implantado `9fd58a6b289f4b89d44a6965e35b2e11f1b6fd27`; logs confirmam inicialização, `HEAD /` HTTP 200, `/health` HTTP 200 e `/` HTTP 200. PR #128 e PR #130 estão publicadas. AutoDeploy continua desligado; validação funcional visual/E2E do CEO permanece adiada.
- Render: deploy `dep-dcq4v8o473hc739s2b80` live; logs pós-deploy confirmaram inicialização, `GET /health` HTTP 200 e `GET /` HTTP 200.
- A evidência acima não substitui teste funcional visual pelo CEO nem E2E autenticado.

## Entregas concluídas — Macro e Notícias (PR #127 integrada no main)

- [x] Séries oficiais BCB SGS: Meta Selic, USD/BRL e IBC-Br, com data da observação, unidade, status e falhas por série.
- [x] Publicações institucionais RSS/Atom do BCB, Federal Reserve e BCE, com horário de consulta e status individual.
- [x] Calendário Copom/FOMC/BLS com horário/fuso, fontes e classificação heurística identificada; reunião de estratégia do FOMC em outubro não é tratada como decisão de taxa.
- [x] Contexto macro, notícias e próximos eventos incorporados ao ciclo de análise multiagente.
- Escopo e limitações documentados em `docs/MACRO_NEWS_SCOPE.md`; a capacidade deixa de ser pendência de implementação. Manutenção de fontes permanece rotina operacional.

## Histórico de engenharia e entregas

- [x] **PR #131 — gate de recompensa líquida no sizing:** integrada por squash (`11340c9bf4a41ba1c665a1ba76f74b1d680072c2`); CI `52653540965` aprovado. Publicada no Render no deploy `dep-dcq5r53rjlhs73f83e0g`, commit `70419dd1bfdc3c1c75d376d0502ad19f3a5c0626`; `live`, inicialização completa e endpoints `/`, `/health` HTTP 200.
- [x] **PR #132 — drawdown da liquidação final:** integrada por squash em `28ef55060dc957a92e12753744a2880dc350ab67`; CI PR `52654783317` e pós-merge `52655156863` aprovados. Publicada no Render no deploy `dep-dcq5ub59el5s73futs10`, `live`; logs `/` e `/health` HTTP 200.
- [x] **PR #143 — status on-demand de conectores:** integrada por squash em `726da379421aee6458d1fc1c641bec873e0ebdcd`; CI final `52662706521` aprovado (397 testes). A execução anterior `52662274579` falhou e foi corrigida antes do merge. Verifica feeds públicos Spot/Futures/Options; Margin permanece não verificado sem credencial; MT5/IQ Option/Quotex exibem apenas último uso no diário, sem inferir conexão ativa. Publicada no Render.
- [x] **PR #144 — frescor de feeds:** integrada por squash em `0a415e2c362be7ec34d66fd6441c0b732e8fcc2c`; CI `52663297732` aprovado (398 testes). Spot mostra timestamp da última vela e stale acima de 2h; Futures mostra timestamps de mark/open interest; Options mostra timestamp do índice subjacente. Publicada no Render no deploy `dep-dcq6qbd9el5s7381sd80`, commit `e608555675f2216ccb9aaae082c8d9ede40cf430`, `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200.
- [x] **PR #145 — spread atual na saída manual do paper trade:** integrada por squash em `5a03d88cc48a5d2b219dda0c0b86f412f961580f`; CI `52664504495` aprovado. Fechamento manual consulta o livro Spot atual e registra spread/fonte/horário; se indisponível, usa spread de entrada com fallback explícito. Deploy pendente.
- [ ] **PR #148 — fonte padrão explícita:** aberta após PR #145 integrar; CI `52725991131` queued. Defaults de analysis/agents mudam para Binance Spot; `source=auto` fica opt-in legado. PRs #146 e #147 encerradas sem merge como substituídas.
- [x] **PR #133 — texto da inteligência de mercado:** integrada por squash em `d26e32619dfdc9a4f2e3eaf784ea3c23ffc9e00f`; CI PR `52654710909` aprovado. Corrige aviso sobre macro/notícias e esclarece que paper trading segue restrito à Binance Spot; publicada no deploy `dep-dcq5ub59el5s73futs10`.

- [x] **PR #127 — Macro e Notícias:** integrada no main e publicada no Render; CI PR e pós-merge passaram com 369 testes. O baseline não é mais pendência de implementação.
- [x] **PR #128 — provedor efetivo no painel:** integrada no commit `3aff5bb8e0ca30579c2211b09c7887b8aa89c996`; CI run `52646807121` aprovado.
- [x] Publicar PR #128 e PR #130 no Render; deploy `dep-dcq5iq3l550s73ak38d0` live, com inicialização e `/` + `/health` HTTP 200 confirmados nos logs.
- [x] Reaplicar o escopo da PR #129 sobre a main atual em branch nova, sem force-push/rebase da branch original: PR #130 criada a partir de `018688551bc36b456d4e057387775216d4ce6f2a`; comparação 2 à frente/0 atrás.
- [x] CI `52649759415` da PR #130 aprovado (`unit-tests`); diff limitado a `central/market_intelligence.py` e `tests/test_order_book.py`, comparação 2 à frente/0 atrás e GitHub `mergeable=true`.
- [x] CEO autorizou e PR #130 foi integrada por squash em `25a1d1f06d1d181ad4b9402f3bde4c33c8e5698e`; PR #129 encerrada como substituída, branch/histórico preservados.
- [x] CI pós-merge `52650411321` concluído com sucesso.
- [x] CEO autorizou deploy manual; Render `dep-dcq5iq3l550s73ak38d0` live, AutoDeploy permanece desligado.
- [x] Publicar o novo main no Render; deploy `dep-dcq4v8o473hc739s2b80` live e endpoints básicos respondendo HTTP 200. AutoDeploy continua desligado.
- [x] **PR #122 — seleção explícita de fonte:** integrada no commit `323991f20ca6928b5694ceb88b86e3b434a96e1a`. CI PR `52637263281` e pós-merge `52637496215` aprovados. Render deploy `dep-dcq4683rjlhs73f2kmhg` live; `/` e `/health` responderam HTTP 200. PRs #117 e #121 encerradas como branches obsoletas.
- [x] **PR #111 — ordenação do endpoint de auditoria:** fechada como redundante após confirmar que main já espera `updated` antes de `created`; o diff da PR alterava somente essa expectativa.
- [x] Corrigir o aviso de configuração da conta privada Binance: UI/backend orientam confirmar elegibilidade com suporte oficial antes de qualquer credencial e não contornar HTTP 451. Correção publicada no Render no commit `323991f`.
- [x] Reconciliar README, matriz de integrações e demais documentos com o código atual sobre Binance HTTP 451 e seleção explícita de fonte. Revisão documental contínua permanece necessária.
- [x] **PR #135 — curva completa do backtest:** integrada por squash em `6e26ebcb760cfd6775b651bc3d10f76923b68ea0`; CI PR `52655433681` aprovado (`unit-tests`). Remove truncamento de 200 observações; mantém limite de 500 candles e inclui teste de reconstrução independente do drawdown. Publicada no Render no deploy `dep-dcq5vcd9el5s73fv1hd0`, commit `6bd4174af69d4ba5b02c1934d891b7fb895ba769`, status `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200.
- [x] **PR #136 — integridade OHLCV no backtest:** integrada por squash em `a017dac8b403317ad0a8b5582a620e7cf41c8bd0`; CI PR `52655841606` aprovado (`unit-tests`). Valida preços OHLC finitos/positivos, coerência de high/low com open/close e volume finito/não negativo. Publicada no Render no deploy `dep-dcq60pkipgvc73d6249g`, commit `a70d9d3497f44d349768fe0e94809e875f68b8fd`, status `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200.
- [x] **PR #137 — síntese estruturada dos sete papéis:** integrada por squash em `35a7eb9d3feb12a7ec4fede0ee8171dafc71a449`; CI `52656849078` aprovado. Preserva convergências/divergências, limitações, fatos verificados e especialistas indisponíveis; gates fail-closed; UI mostra resumo sem expor raciocínio interno; fonte/plataforma selecionada é propagada à chamada multiagente. Publicada no Render no deploy `dep-dcq643rrjlhs73f93a40`, commit `cb4f882e1f3e1ce9dc7167d94167bf6b8df76c10`, `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200.
- [x] **PR #138 — spread no sizing e paper trading:** integrada por squash em `6e0fdc7e19f174f950b377a0101bdaca535171a0`; CI `52658161674` aprovado. Aplica meia-spread na entrada e saída, exige spread explícito no sizing/manual e usa spread observado no livro em proposta aprovada; mantém a premissa da entrada até o fechamento. Publicada no Render no deploy `dep-dcq68mvlot8c73f8un6g`, commit `0fe9976ad38ac649c5cd2e04b2494ae8c5646c53`, `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200.
- [x] **PR #139 — spread no backtest histórico:** integrada por squash em `110e1220268edcf3182a3131c23ca6e0a2aa6207`; CI `52658631146` aprovado. Publicada no Render no deploy `dep-dcq6ae59el5s73803c2g`, commit `e814fdcf80cc3db4dc6c2bd3b1af6cf176335c64`, `live`.
- [x] PR #140 encerrada sem merge como substituída por divergência documental. **PR #141 — walk-forward expanding-window:** integrada por squash em `daab202ccdb74d56974d5fc81a1c11cb8e09c6d8`; CI `52660103294` aprovado (390 testes). Publicada no Render no deploy `dep-dcq6feg473hc73a19qdg`, commit `6636b448c8c972cd001c40e557178056f82fd448`, `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200.
- [x] **PR #142 — métricas de previsões com gate de amostra:** integrada por squash em `8bdc81d3cc668d423a30bbbc4b07a37031c13f97`; CI `52661151240` aprovado (394 testes). Agrupa por ativo/timeframe/fonte/regime/direção/horizonte, oculta métricas abaixo de n=30 e mostra IC95% Wilson para amostras elegíveis. Publicada no Render no deploy `dep-dcq6iv88v5cc7385lvdg`, commit `d794ecdc71dc8ee1815e2d6e223e50ca11a3e636`, `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200.
- [ ] Continuar auditoria de requisitos históricos de UX, navegação, tema, agentes, corretoras, memória, tarefas, aprovações e relatórios.
- [x] Publicar o main atualizado com PR #135 no Render; deploy `dep-dcq5vcd9el5s73fv1hd0` live, commit `6bd4174af69d4ba5b02c1934d891b7fb895ba769`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200. AutoDeploy permanece desligado.

## Pendências atuais de engenharia

- [x] P0: reconciliação documental executada em 30/12/2026 — README, matriz de integração, FORECAST_EVALUATION, Roadmap, CEO_ACTIONS_PENDING, mapa mental e issue #29 atualizados com PRs #127–#142 e Render live.
- [x] **PR #143 — status on-demand de conectores:** integrada por squash em `726da379421aee6458d1fc1c641bec873e0ebdcd`; CI `52662706521` aprovado (397 testes). Checks públicos read-only Spot/Futures/Options; Margin não consultado; MT5/IQ Option/Quotex exibem somente última previsão registrada. Publicada no Render no deploy `dep-dcq6o4p42hec73amvqm0`, commit `612a8abd79c4dcf457229f73c34d2d01214e4dd1`, `live`; logs confirmam inicialização, `GET /` HTTP 200 e `GET /health` HTTP 200.
- [ ] P1: validação visual/mobile/desktop e E2E permanece adiada a pedido do CEO.
- [ ] **PR #145 — spread dinâmico de saída no paper trade:** aberta; fechamento manual consulta o livro Spot atual, fallback para spread de entrada; monitor automático continua com premissa de entrada por não haver bid/ask histórico do candle. CI `52664504495` queued. [PR #145](https://github.com/gs176814-sudo/-central-de-inteligencias/pull/145).
- [ ] P2: walk-forward usa grade SMA pequena e até 500 candles; resultados podem sobreajustar e não demonstram robustez estatística.
- [ ] P2: resumo de previsões cobre até 500 registros; métricas abaixo de n=30 ficam ocultas, e amostras maiores continuam descritivas.
- [ ] P3: integrações Futures/Options/Margin/MT5/IQ Option/Quotex continuam nos limites de leitura atuais; execução real segue desabilitada.
- [ ] Nenhuma PR de código está aberta neste momento.

## Validação manual do CEO — adiada a pedido do CEO

Não executar nem solicitar estes testes nesta etapa. Permanecem pendentes para quando o CEO decidir retomar:
- [ ] Login/sessão e navegação autenticada no celular e PC.
- [ ] Tema, acento, Central de Corretoras, atalhos CSV e painel dos sete papéis.
- [ ] Chat com pergunta que dependa de memória persistida; confirmar recuperação correta.
- [ ] Fluxo guiado e seleção explícita da fonte/plataforma.
- [ ] Sincronização do snapshot local com Neon, sempre após exportar backup.
- [ ] Radar, gates de dados e fluxo de proposta.
- [ ] Proposta legítima válida → aprovação → paper trade; não fabricar oportunidade.
- [ ] E2E sessão + Neon + provedor IA + sete papéis + forecast + auditoria.

## Infraestrutura e dados — preservar

- Render Free; deploy manual; AutoDeploy desligado.
- Neon projeto summer-feather-93843327, branch br-falling-smoke-b6h6a632; não migrar região nem alterar configuração sem medição e necessidade.
- Consulta somente leitura em 29/12: 9 records, 1 snapshot_meta, 6 market_forecasts, 8 manager_chat_messages, 0 paper_trades, 0 trade_proposals, 9 assistant_memory_documents, 9 assistant_memory_events e 15 audit_log.
- Nenhum registro foi criado, atualizado ou apagado na varredura.
- /health não verifica banco; diagnóstico autenticado e E2E continuam necessários, mas estão adiados junto aos testes.
- Não realizar sincronização ou sobrescrita de snapshot sem backup e autorização.

## Limites de integração

- Binance Spot público: candles, indicadores e livro quando disponível; conta privada bloqueada anteriormente por HTTP 451. Não contornar.
- Binance Futures/Options: contexto público read-only, não execução.
- Cross Margin: leitura condicional; não presumir acesso a saldo, dívida ou juros personalizados.
- MT5: bridge local read-only, depende de Windows/terminal e ativação manual.
- IQ Option/Quotex: importação CSV; sem scraping, senha, sessão automatizada ou API varejista oficial confirmada.
- Nenhum conector tem autorização para enviar ordens reais.

## Ações opcionais futuras do CEO

| Ação | Quando | Observação |
|---|---|---|
| Ativar MT5 read-only | Somente se desejar | Requer Windows, terminal conectado, bridge local e token configurado no Render; não é necessário para Binance Spot público. |
| Consultar suporte Binance | Antes de qualquer leitura de conta privada | Entender HTTP 451 e elegibilidade regional; não contornar bloqueios. |
| Importar CSV IQ Option/Quotex | Quando desejar analisar esses feeds | Exportar da própria plataforma; sem prometer CALL/PUT. |
| Validar experiência final | Quando decidir retomar os testes | Usar celular e PC; compartilhar prints/erros, sem credenciais. |

## Regras permanentes

- Orçamento R$ 0; não contratar serviços nem aceitar cobranças.
- Não alterar permissões, credenciais, região ou planos.
- Não apagar, sobrescrever ou migrar dados sem backup e autorização.
- Não habilitar execução real.
- Paper trading e backtests são simulações; não representam lucro futuro ou vantagem estatística.
- Separar evidência técnica de validação funcional do CEO.
