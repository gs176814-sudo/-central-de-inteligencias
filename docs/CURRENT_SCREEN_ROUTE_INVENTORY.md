> **Atualização 31/12/2026 — PR #224:** o chat da Visão Geral aceita pedidos diretos como “BNB/BRL, procure oportunidades no gráfico e nos candles”. O backend reconhece o par/timeframe, resolve a fonte pública entre Binance Spot, OKX Spot e Kraken Spot (ou respeita a fonte explicitada), chama o pipeline de análise e devolve evidências e síntese dos sete papéis. O Radar/análise guiada manual continua acessível na página manager. CI: 624 unitários + E2E Chromium aprovados. A validação visual/autenticada do CEO permanece pendente.  
>
# Inventário do dashboard, telas e rotas — estado observado

**Data da inspeção:** 31/12/2026
**Base inspecionada:** main após PR #224; inventário estático atualizado em 31/12/2026.
**Fontes:** central/web/index.html e central/server.py.
**Estado:** inventário estático do código; não equivale a validação visual/E2E.

## 1. Navegação atualmente implementada

O menu contém 12 páginas, nesta ordem. A navegação principal está agrupada visualmente em sete áreas; os destinos originais permanecem preservados:

| Ordem | ID da página | Rótulo atual | Conteúdo/âncora encontrada |
|---|---|---|---|
| 1 | manager | Radar e análise guiada | guidedWorkflow, guidedResults; o chat foi movido para Visão Geral na PR #174 |
| 2 | overview | Visão geral + Gerente-Geral | managerChatPanel, managerChatMessages, managerChatForm, recentList, agentSummary |
| 3 | market | Inteligência de mercado | spotMarketPanel, futuresContextPanel, optionsContextPanel, marginContextPanel, mt5BridgePanel, manualCsvPanel, backtestPanel, economicCalendarPanel, globalNewsPanel, binanceAccountPanel |
| 4 | brokers | Corretoras | connectorStatusSummary e cartões de plataformas |
| 5 | operations | Operações | guidedProposalDashboard, paperTradingPanel, paperTrades, auditTimelinePanel |
| 6 | intelligence | Equipe de IA | agentRuntimePanel, agentRuntimeCards, aiAgentsPanel, aiAgentsResult; cartões agrupados por grupos reais na PR #175 |
| 7 | tasks | Tarefas | taskList e taskModal |
| 8 | agents | Cadastro de agentes | agentList e agentModal |
| 9 | approvals | Aprovações | approvalList e approvalModal |
| 10 | memory | Memória | memoryList e memoryModal |
| 11 | projects | Projetos | projectList e projectModal |
| 12 | settings | Configurações | preferências e informações de sistema |

As páginas têm IDs HTML correspondentes às chaves de navegação. A interface inclui modais de tarefa, agente, aprovação, memória e projeto. A página inicial ativa é `overview`. Desde PR #174, o único chat persistente do Gerente-Geral está dentro da Visão Geral; a página `manager` contém somente Radar e análise guiada, sem duplicar formulário/IDs.

### Navegação contextual adicionada após o inventário inicial

- **Visão Geral:** centro de comando com o chat persistente do Gerente-Geral incorporado no topo, atalhos para Radar/análise guiada, Mercado, Plataformas, Equipe de IA e Operações. Métricas internas permanecem separadas de métricas de mercado. PR #174 moveu o chat sem duplicar estado ou formulário.
- **Mercado:** navegação horizontal por âncoras para Spot, Futures, Options, Margin, MT5, CSV, backtest, calendário e notícias. PR #176 adicionou cabeçalhos/seções Mercado, Derivativos, Fontes, Estudo, Contexto e Conta, preservando dez painéis/IDs.
- **Operações:** âncoras para propostas, paper trading/risco e auditoria; atalho para a página de aprovações internas.
- **Equipe de IA:** âncoras para últimas execuções e orquestração/provedores; atalhos para cadastro de agentes, tarefas e projetos. O resumo exibe `market_data_source` e `source` separadamente. PR #175 agrupa os cartões pelos rótulos reais Grupo 1, Grupo 2 e Gerência-Geral, com estado vazio explícito.
- **Plataformas:** âncoras para os oito cartões do catálogo: Binance Spot, USD-M Futures, Options, Cross Margin, MT5, IQ Option, Quotex e outras.

Os atalhos usam o handler compartilhado `data-page`; os links de seção apontam para IDs existentes. PRs #154–#157 não alteraram APIs nem regras de negócio. PR #178 preservou rótulos dos grupos no menu mobile/tablet, com scroll-snap e alvos de toque de 40–42 px.

## 2. Diferença entre navegação atual e arquitetura proposta

A arquitetura da informação em docs/INFORMATION_ARCHITECTURE.md propõe oito áreas de primeiro nível. A navegação atual tem doze. Não se deve remover páginas antes de mapear ações, permissões, dados e dependências.

| Navegação atual | Destino proposto | Tratamento |
|---|---|---|
| Radar + análise guiada | Mercado | Página `manager` concentra o fluxo guiado e o Radar; acesso permanece em menu e atalho na Visão Geral |
| Chat do Gerente-Geral | Visão Geral | Chat persistente único dentro da página `overview` desde PR #174; não duplicar formulário ou conversa |
| Visão geral | Visão Geral | Consolidar panorama, alertas e atividade real |
| Inteligência de mercado | Mercado | Manter análise, macro/notícias, calendário, backtest e contextos de mercado |
| Corretoras | Plataformas | Renomear e organizar status por capacidade |
| Operações | Operações | Preservar propostas, paper trades, risco e auditoria |
| Equipe de IA | Equipe de IA | Preservar painel runtime e resultados multiagente |
| Tarefas | Equipe de IA / subárea Trabalho | Não remover CRUD nem histórico |
| Cadastro de agentes | Equipe de IA / subárea Gestão | Diferenciar cadastro de papel executado no runtime |
| Aprovações | Operações ou Trabalho, conforme tipo | Separar aprovação de tarefa interna da aprovação financeira |
| Memória | Configurações / subárea Memória | Separar memória da aplicação de notas internas de engenharia |
| Projetos | Equipe de IA / subárea Projetos | Preservar CRUD, estados e dependências |
| Configurações | Configurações | Preservar preferências e governança |

## 3. Rotas de API observadas

### Sessão e sistema
- POST /api/session/login
- GET /api/session/status
- POST /api/session/logout
- GET /health
- GET /api/system/diagnostics

### Mercado e análise
- GET /api/market/analysis
- GET /api/market/agents
- POST /api/market/agents
- GET /api/market/report
- GET /api/market/futures
- GET /api/market/options
- GET /api/market/margin
- GET /api/market/calendar
- GET /api/market/news
- GET /api/market/macro

### Fontes e conectores
- GET /api/connectors/status
- GET /api/exchange/binance/spot/status
- GET /api/exchange/binance/spot/account
- POST /api/connectors/mt5/snapshot
- GET /api/market/mt5/latest
- GET /api/market/mt5/snapshots
- POST /api/market/import/csv
- GET /api/market/manual/snapshots

### Estratégias, previsões e aprendizado
- POST /api/market/backtest
- POST /api/market/backtest/walk-forward
- GET /api/market/forecasts
- POST /api/market/forecasts/evaluate
- POST /api/learning/observations
- GET /api/learning/observations
- GET /api/learning/summary
- POST /api/learning/observations/{record_id}/resolve

### Operações, risco e auditoria
- GET /api/paper/trades
- POST /api/paper/trades/monitor
- POST /api/paper/risk/size
- POST /api/paper/trades
- POST /api/market/proposals/{proposal_id}/paper-trade
- POST /api/paper/trades/{trade_id}/close
- GET /api/market/proposals
- POST /api/market/proposals/{proposal_id}/decision
- GET /api/audit/events

### Gerente-Geral e memória
- GET /api/chat/history
- POST /api/chat — chat persistente; pares BASE/QUOTE explícitos acionam análise read-only automática, candles/gráfico e revisão dos sete papéis; demais mensagens seguem o chat de IA com contexto persistido.
- GET /api/assistant-memory
- GET /api/assistant-memory/{memory_key}
- GET /api/assistant-memory/{memory_key}/history
- POST /api/assistant-memory
- GET /api/snapshot
- PUT /api/snapshot

### Recursos genéricos
- GET /api/{resource}
- POST /api/{resource}
- PUT /api/{resource}/{record_id}
- DELETE /api/{resource}/{record_id}

As rotas genéricas são usadas para recursos CRUD; antes de reorganizar telas, verificar no frontend os nomes de recurso e o mapeamento de cada formulário. A presença de rota não prova que cada fluxo esteja funcional em produção.

## 4. Componentes e lacunas observáveis

- A página market concentra Spot, Futures, Options, Margin, MT5, CSV, backtest, calendário, notícias, conta Spot e contexto macro. PR #176 dividiu a página em seções funcionais e preservou todos os painéis; a validação visual de densidade e navegação permanece pendente.
- A página `manager` contém somente fluxo guiado/Radar; chat persistente do Gerente-Geral fica na página `overview` desde PR #174. O fluxo guiado deve manter fonte, ativo e timeframe consistentes com análise e propostas.
- A página overview contém o chat persistente, lista recente, resumo de agentes e atalhos executivos; evitar duplicar a informação detalhada da Equipe de IA.
- A página brokers já tem resumo de status de conectores; deve mostrar feed, conta, análise, paper e execução como capacidades distintas.
- A página operations agrupa proposta guiada, paper trading e timeline de auditoria. Separar claramente simulação e histórico.
- A página intelligence possui painel dos sete papéis e área de análise multiagente. Desde PR #175, resultados são agrupados por estágios reais do runtime; ainda representam última execução persistida, não monitoramento em tempo real.
- Tasks, agents, approvals, memory e projects têm listas e modais próprios. A reorganização deve preservar CRUD e permissões; não assumir que são apenas conteúdo visual.
- O backend possui rota GET /api/system/diagnostics e endpoint /health. Health 200 não comprova conectividade com Neon, execução dos agentes ou integridade de fluxos autenticados.

## 5. Dependências e regras para o redesign

1. Preservar todos os endpoints e ações atuais até existir equivalência funcional documentada.
2. Reutilizar componentes e lógica de estado existentes; evitar duplicar chamadas e fontes de verdade.
3. Fazer seleção de fonte/ativo/timeframe ser um contexto explícito e rastreável.
4. A falha da Binance Spot não pode provocar fallback silencioso para MT5 ou CSV; PR #149 fixa Binance Spot como default explícito.
5. Separar aprovações financeiras de aprovações internas de tarefas.
6. Não exibir status de execução dos agentes sem evidência do runtime.
7. Manter tema claro/escuro e acentos já implementados; não regressar preferências persistidas.
8. Não habilitar execução real, não adicionar serviços pagos e não alterar Neon/credenciais.
9. Validação visual/E2E manual do CEO continua adiada; usar testes automatizados e revisão estática até liberação.

## 6. Próxima sequência de implementação

1. Mapear handlers JavaScript e cada formulário para a rota e o recurso CRUD correspondente.
2. Identificar componentes compartilháveis e estados duplicados entre manager, overview, market e intelligence.
3. Definir shell de navegação de oito áreas mantendo as doze páginas atuais acessíveis durante a migração.
4. Implementar tokens e layout responsivo sem alterar regras de negócio.
5. Migrar módulos por área e acrescentar testes de regressão de navegação, seleção de fonte e preferências.
6. Só considerar a experiência concluída após critérios de aceite técnicos e validação visual do CEO quando autorizada.

## 7. Limites da inspeção

Esta inspeção foi estática sobre HTML e decorators FastAPI em main após PR #178. Não executou navegador, login, fluxo de ponta a ponta, consultas autenticadas ou mutações. PR #178 comprova a implementação do menu mobile/tablet, não a qualidade visual final em aparelhos reais, acessibilidade completa, persistência em produção ou comportamento E2E dos formulários.


## Atualização 31/12/2026 — Visão Geral e dashboard operacional

- [x] PR #225: tema azul-marinho/azul-violeta aplicado em CSS sobre a estrutura existente; navegação, IDs e handlers preservados.
- [x] PR #226: painel `centralLiveDashboard` adicionado dentro da página `overview`, antes do chat persistente do Gerente-Geral.
- [x] Componentes: métricas paper abertas/realizadas/não realizadas/taxa positiva; gráfico de fechamentos; proveniência da fonte/horário; lista de posições; atalhos para Equipe de IA e Operações.
- [x] Endpoints usados: `GET /api/paper/trades` e `GET /api/market/analysis` com fonte explícita.
- [x] Polling 60s quando a página está visível; atualização manual.
- [x] CI unitária e E2E desktop/mobile aprovadas na PR #226; Render deploy LIVE e /health HTTP 200.
- [ ] Teste visual e funcional autenticado pelo CEO em PC/Android.
- Limites: apenas paper trades; candles fechados; atualização periódica, não WebSocket; sem saldo privado/posições reais; sem execução financeira.
