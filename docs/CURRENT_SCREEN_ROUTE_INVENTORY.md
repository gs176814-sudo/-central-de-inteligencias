# Inventário do dashboard, telas e rotas — estado observado

**Data da inspeção:** 30/12/2026
**Base inspecionada:** main após PRs #145, #149 e #150–#164.
**Fontes:** central/web/index.html e central/server.py.
**Estado:** inventário estático do código; não equivale a validação visual/E2E.

## 1. Navegação atualmente implementada

O menu contém 12 páginas, nesta ordem. A navegação principal está agrupada visualmente em sete áreas; os destinos originais permanecem preservados:

| Ordem | ID da página | Rótulo atual | Conteúdo/âncora encontrada |
|---|---|---|---|
| 1 | manager | Gerente-Geral + Radar | managerChatPanel, guidedWorkflow, guidedResults |
| 2 | overview | Visão geral | recentList, agentSummary |
| 3 | market | Inteligência de mercado | spotMarketPanel, futuresContextPanel, optionsContextPanel, marginContextPanel, mt5BridgePanel, manualCsvPanel, backtestPanel, economicCalendarPanel, globalNewsPanel, binanceAccountPanel |
| 4 | brokers | Corretoras | connectorStatusSummary e cartões de plataformas |
| 5 | operations | Operações | guidedProposalDashboard, paperTradingPanel, paperTrades, auditTimelinePanel |
| 6 | intelligence | Equipe de IA | agentRuntimePanel, agentRuntimeCards, aiAgentsPanel, aiAgentsResult |
| 7 | tasks | Tarefas | taskList e taskModal |
| 8 | agents | Cadastro de agentes | agentList e agentModal |
| 9 | approvals | Aprovações | approvalList e approvalModal |
| 10 | memory | Memória | memoryList e memoryModal |
| 11 | projects | Projetos | projectList e projectModal |
| 12 | settings | Configurações | preferências e informações de sistema |

As páginas têm IDs HTML correspondentes às chaves de navegação. A interface inclui também modais de tarefa, agente, aprovação, memória e projeto. Desde PR #163, a página inicial ativa é `overview`; o Gerente-Geral continua disponível no menu e em um atalho destacado na Visão Geral.

### Navegação contextual adicionada após o inventário inicial

- **Visão Geral:** centro de comando orientado à inteligência de mercado, com atalhos para Mercado, Plataformas, Equipe de IA e Operações. Métricas internas permanecem separadas de métricas de mercado.
- **Mercado:** navegação horizontal por âncoras para Spot, Futures, Options, Margin, MT5, CSV, backtest, calendário e notícias.
- **Operações:** âncoras para propostas, paper trading/risco e auditoria; atalho para a página de aprovações internas.
- **Equipe de IA:** âncoras para últimas execuções e orquestração/provedores; atalhos para cadastro de agentes, tarefas e projetos. O resumo de histórico exibe `market_data_source` e o rótulo humano `source` separadamente após PR #164.
- **Plataformas:** âncoras para os oito cartões do catálogo: Binance Spot, USD-M Futures, Options, Cross Margin, MT5, IQ Option, Quotex e outras.

Os atalhos usam o handler compartilhado `data-page`; os links de seção apontam para IDs existentes. PRs #154–#157 não alteram APIs nem regras de negócio.

## 2. Diferença entre navegação atual e arquitetura proposta

A arquitetura da informação em docs/INFORMATION_ARCHITECTURE.md propõe oito áreas de primeiro nível. A navegação atual tem doze. Não se deve remover páginas antes de mapear ações, permissões, dados e dependências.

| Navegação atual | Destino proposto | Tratamento |
|---|---|---|
| Gerente-Geral + Radar | Visão Geral + Mercado | Manter o chat na Visão Geral; mover/replicar acesso ao Radar dentro de Mercado sem duplicar estado |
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
- POST /api/chat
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

- A página market concentra Spot, Futures, Options, Margin, MT5, CSV, backtest, calendário, notícias, conta Spot e contexto macro. Há risco de sobrecarga cognitiva; dividir por subabas ou seções com navegação contextual.
- A página manager contém chat e fluxo guiado. O fluxo guiado deve manter fonte, ativo e timeframe consistentes com a análise e as propostas.
- A página overview tem pelo menos lista recente e resumo de agentes; o novo dashboard deve evitar duplicar a informação da Equipe de IA.
- A página brokers já tem resumo de status de conectores; deve mostrar feed, conta, análise, paper e execução como capacidades distintas.
- A página operations agrupa proposta guiada, paper trading e timeline de auditoria. Separar claramente simulação e histórico.
- A página intelligence possui painel dos sete papéis e área de análise multiagente. O painel representa última execução persistida, não monitoramento em tempo real.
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

Esta inspeção foi estática sobre HTML e decorators FastAPI. Não executou navegador, login, fluxo de ponta a ponta, consultas autenticadas ou mutações. Não comprova a qualidade visual mobile, acessibilidade real, persistência em produção ou comportamento completo dos formulários.
