# Pendências da Central de Inteligências

**Revisão:** 30/12/2026 — PR #130 CI aprovado; aguardando integração  
**Regra:** não compartilhar tokens, senhas, chaves de API ou connection strings no chat, em issues ou no repositório. Inserir credenciais somente nos painéis oficiais.

## Estado publicado — evidência técnica

- Render publicado no estado que inclui PR #127 e reconciliação documental (deploy `dep-dcq4v8o473hc739s2b80` live). Main agora inclui PR #128 no commit `3aff5bb8e0ca30579c2211b09c7887b8aa89c996`; PR #128 ainda aguarda publicação manual no Render. AutoDeploy desligado.
- PR #115 integrada: tema claro/escuro e quatro cores de destaque, preferências persistidas.
- PR #116 integrada: Central de Corretoras com status/capacidades por plataforma.
- PR #118 integrada: painel dos sete papéis baseado na última execução persistida; não representa monitoramento em tempo real.
- PR #120 integrada: atalhos IQ Option/Quotex abrem importação CSV com origem pré-selecionada.
- CI PR #127: run `52644313794` e pós-merge `52644538387`, ambos sucesso, 369 testes.
- PR #128 integrada: run `52646807121` sucesso; corrige rótulo do provedor no painel dos sete agentes para refletir o provedor efetivo. Main commit `3aff5bb8e0ca30579c2211b09c7887b8aa89c996`; publicação Render pendente.
- PR #129 foi encerrada sem merge como substituída pela PR #130 após a reconciliação segura. A branch original `fix/order-book-snapshot-integrity` e seu histórico foram preservados. PR #130 (`fix/order-book-integrity-mainline`) está aberta, baseada exatamente na main `018688551bc36b456d4e057387775216d4ce6f2a`, com HEAD `5c0e64120bab1113f6fd87381ec171209a40dfd8`; comparação 2 commits à frente/0 atrás, merge-base igual à main. CI run `52649759415` concluiu com sucesso (`unit-tests`, workflow `Python tests`). GitHub reporta `mergeable=true`. Não houve merge nem deploy; PR #130 aguarda decisão de integração. PR #130: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/130. Não houve merge nem publicação no Render.
- Render: deploy `dep-dcq4v8o473hc739s2b80` live; logs pós-deploy confirmaram inicialização, `GET /health` HTTP 200 e `GET /` HTTP 200.
- A evidência acima não substitui teste funcional visual pelo CEO nem E2E autenticado.

## Entregas concluídas — Macro e Notícias (PR #127 integrada no main)

- [x] Séries oficiais BCB SGS: Meta Selic, USD/BRL e IBC-Br, com data da observação, unidade, status e falhas por série.
- [x] Publicações institucionais RSS/Atom do BCB, Federal Reserve e BCE, com horário de consulta e status individual.
- [x] Calendário Copom/FOMC/BLS com horário/fuso, fontes e classificação heurística identificada; reunião de estratégia do FOMC em outubro não é tratada como decisão de taxa.
- [x] Contexto macro, notícias e próximos eventos incorporados ao ciclo de análise multiagente.
- Escopo e limitações documentados em `docs/MACRO_NEWS_SCOPE.md`; a capacidade deixa de ser pendência de implementação. Manutenção de fontes permanece rotina operacional.

## Engenharia em andamento

- [x] **PR #127 — Macro e Notícias:** integrada no main e publicada no Render; CI PR e pós-merge passaram com 369 testes. O baseline não é mais pendência de implementação.
- [x] **PR #128 — provedor efetivo no painel:** integrada no commit `3aff5bb8e0ca30579c2211b09c7887b8aa89c996`; CI run `52646807121` aprovado.
- [ ] Publicar PR #128 no Render e confirmar `/` e `/health` HTTP 200.
- [x] Reaplicar o escopo da PR #129 sobre a main atual em branch nova, sem force-push/rebase da branch original: PR #130 criada a partir de `018688551bc36b456d4e057387775216d4ce6f2a`; comparação 2 à frente/0 atrás.
- [x] CI `52649759415` da PR #130 aprovado (`unit-tests`); diff limitado a `central/market_intelligence.py` e `tests/test_order_book.py`, comparação 2 à frente/0 atrás e GitHub `mergeable=true`.
- [ ] Decisão do CEO sobre integrar PR #130 na main. PR #129 encerrada sem merge como substituída; branch e histórico originais preservados. Não houve deploy.
- [x] Publicar o novo main no Render; deploy `dep-dcq4v8o473hc739s2b80` live e endpoints básicos respondendo HTTP 200. AutoDeploy continua desligado.
- [x] **PR #122 — seleção explícita de fonte:** integrada no commit `323991f20ca6928b5694ceb88b86e3b434a96e1a`. CI PR `52637263281` e pós-merge `52637496215` aprovados. Render deploy `dep-dcq4683rjlhs73f2kmhg` live; `/` e `/health` responderam HTTP 200. PRs #117 e #121 encerradas como branches obsoletas.
- [x] **PR #111 — ordenação do endpoint de auditoria:** fechada como redundante após confirmar que main já espera `updated` antes de `created`; o diff da PR alterava somente essa expectativa.
- [x] Corrigir o aviso de configuração da conta privada Binance: UI/backend orientam confirmar elegibilidade com suporte oficial antes de qualquer credencial e não contornar HTTP 451. Correção publicada no Render no commit `323991f`.
- [x] Reconciliar README, matriz de integrações e demais documentos com o código atual sobre Binance HTTP 451 e seleção explícita de fonte. Revisão documental contínua permanece necessária.
- [ ] Continuar auditoria de requisitos históricos de UX, navegação, tema, agentes, corretoras, memória, tarefas, aprovações e relatórios.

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
