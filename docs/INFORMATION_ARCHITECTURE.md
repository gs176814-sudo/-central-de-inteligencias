# Arquitetura da informação e mapa de telas — Central de Inteligências

**Estado:** baseline arquitetural parcialmente implementado; não representa aceitação visual/E2E final.
**Data:** 30/12/2026
**Base:** requisitos históricos do CEO, mapa mental interno e implementação verificada até PR #178.
**Restrição:** orçamento R$ 0; sem execução financeira real; validação visual/E2E do CEO permanece adiada.

## 1. Objetivo

Organizar a Central como plataforma operacional de inteligência de mercado e trading multi-plataforma. A interface deve permitir ao CEO compreender o estado do mercado, a fonte dos dados, o trabalho dos sete papéis de IA, os riscos e as decisões pendentes sem transformar o produto em chatbot genérico.

Separar claramente inteligência/análise, conectividade/origem dos dados, simulação/operações, governança/aprovações/auditoria e gestão do trabalho interno dos agentes.

## 2. Navegação principal proposta

| Ordem | Área | Objetivo | Conteúdo central |
|---|---|---|---|
| 1 | Visão Geral | Entender o estado da Central rapidamente | Chat do Gerente-Geral, panorama de mercado, alertas, feeds, agentes, propostas e paper trades |
| 2 | Mercado | Investigar ativo, estrutura e contexto | Radar, análise técnica, candles, volume, spread, profundidade, macro/notícias e cenários |
| 3 | Plataformas | Selecionar e inspecionar fontes | Binance Spot/Futures/Options/Margin, MT5, IQ Option, Quotex e futuras integrações avaliadas |
| 4 | Equipe de IA | Inspecionar os sete papéis e entregas | Estado real da última execução, provedor/modelo efetivo, latência, resultado resumido e divergências |
| 5 | Estratégias | Avaliar métodos sem confundir simulação com evidência | Backtests, walk-forward, parâmetros, amostras, limitações e avaliação de previsões |
| 6 | Operações | Gerir risco e simulações | Propostas, aprovações, paper trades, sizing, custos, PnL líquido, exposição e drawdown |
| 7 | Histórico | Rastrear decisões e resultados | Diário de previsões, decisões, eventos, alterações e trilha de auditoria |
| 8 | Configurações | Administrar preferências e governança | Tema, acento, sessão, integrações, limites, memória e informações do sistema |

Não criar itens de navegação duplicados para Cadastro de agentes, Memória, Projetos ou Tarefas. Esses recursos devem aparecer como subáreas contextuais da Equipe de IA ou de Configurações.

## 3. Visão Geral — composição

1. Cabeçalho: ambiente (produção/simulação), sessão CEO, última atualização e estado geral.
2. Gerente-Geral: chat persistente único incorporado à Visão Geral pela PR #174; Radar/análise guiada ficam em página própria. Análises mostram fonte, timeframe e horário.
3. Panorama de mercado: ativo, preço, variação, timeframe, origem, timestamp e frescor. Não preencher métricas ausentes com estimativas.
4. Fontes e plataformas: estado por capacidade (público, read-only, condicional, CSV/ponte aguardando, indisponível ou não suportado).
5. Equipe de IA: sete papéis com estado da última execução persistida; não simular atividade em tempo real.
6. Risco e operações: propostas aguardando aprovação, paper trades e métricas disponíveis. Separar carteira simulada de conta real.
7. Alertas: dados obsoletos, falha de conector, especialista indisponível, divergência material e bloqueio de gate.

## 4. Mercado — subáreas

### Radar
- Lista de ativos e condições observáveis; fonte selecionada sempre visível. A página de Mercado foi reorganizada em grupos funcionais pela PR #176; o Radar permanece na página de análise guiada.
- Atualmente o radar permanece Binance Spot-only.
- Não apresentar “oportunidade” sem critérios, timestamp e dados suficientes.

### Análise técnica
- Seleção explícita de plataforma/fonte, ativo e timeframe.
- Binance Spot é o default quando a fonte é omitida nos endpoints de análise/agentes após PR #149.
- source=auto é modo legado opt-in, nunca fallback silencioso.
- Mostrar candles, estrutura HH/HL/LH/LL, pivôs, suportes/resistências, volume, spread e profundidade quando disponíveis.
- Exibir dados ausentes e limitações; não alegar fluxo agressor, footprint ou absorção sem dados próprios.

### Macro e notícias
- Contexto institucional disponível: BCB SGS, feeds BCB/Fed/BCE e calendário Copom/FOMC/BLS.
- Mostrar horário de publicação, idade do dado, frescor e impacto potencial como hipótese.
- Escopo atual não equivale a cobertura mundial de imprensa nem painel quantitativo macro global.

## 5. Plataformas — modelo de status

Cada cartão deve exibir capacidades separadas, nunca um único selo genérico “conectado”:

| Capacidade | Estados permitidos |
|---|---|
| Feed de dados | disponível, stale, indisponível, não verificado |
| Conta privada | não configurada, não autorizada, disponível read-only, indisponível |
| Análise | disponível, parcial, bloqueada |
| Paper trading | disponível, não implementado, bloqueado |
| Execução real | sempre desabilitada nesta fase |

Estado inicial:
- Binance Spot: feed público e análise; paper trading Spot long-only; conta privada não operacional após HTTP 451 anterior.
- Binance USD-M Futures: contexto público read-only; sem paper trading próprio.
- Binance Options: dados públicos selecionados; payoff e paper trading específicos ainda não implementados.
- Binance Cross Margin: leitura condicional; sem saldo, dívida ou juros personalizados.
- MT5: bridge local read-only, depende de Windows/terminal e ativação manual.
- IQ Option e Quotex: importação CSV manual; não automatizar login, navegador ou operações.
- Outras plataformas: só entram após API oficial permitida, custo zero, cobertura e testes.

## 6. Equipe de IA — sete papéis

1. Macro & Notícias.
2. Analista Técnico.
3. Volume & Liquidez.
4. Gestão de Risco.
5. Revisor Cético.
6. Síntese & Relatórios.
7. Gerente-Geral.

Cada cartão apresenta dados auditáveis: papel, estado, provedor/modelo efetivo, latência, horário, resumo permitido e motivo de falha/indisponibilidade. PR #175 agrupa os resultados por Grupo 1, Grupo 2 e Gerência-Geral conforme o rótulo real do runtime; não representa atividade em tempo real. Não mostrar chain-of-thought. O ciclo atual é determinístico e hierárquico; não o descrever como sete agentes autônomos independentes.

A comparação deve destacar convergências, divergências, dados usados, confiança declarada, limitações e condição de invalidação. Não fabricar mensagens para preencher cartões.

## 7. Estratégias e validação estatística

- Separar backtest, walk-forward e diário de previsões.
- Mostrar amostra, período, ativo, timeframe, fonte, custos, spread e premissas.
- Distinguir retorno bruto de PnL líquido.
- Alertar sobre amostra pequena; métricas com n baixo não são probabilidade calibrada.
- Não destacar uma estratégia como vencedora sem validação OOS e comparação apropriada.

## 8. Operações e governança

- Abas: propostas, aprovações, paper trades, risco e auditoria.
- Proposta apresenta ativo, fonte, horário, lado, entrada, stop, alvo, sizing, custos, risco, validade e hash.
- Aprovação é específica, de uso único e sujeita a revalidação.
- Paper trade é simulação; não representar como ordem enviada.
- Execução real, saques e transferências permanecem desabilitados.
- Gates bloqueiam ações quando houver fonte stale, inconsistência, preço inválido ou risco excessivo.

## 9. Histórico, memória, projetos e tarefas

- Histórico consolidado por data, ativo, fonte, decisão e resultado.
- Memória persistente deve apresentar origem, data e versão; nunca misturar o mapa interno de engenharia com a memória do Gerente-Geral da aplicação.
- Projetos e tarefas devem ter responsável, estado, dependências, prazo, evidência e trilha de alterações.
- Aprovações internas de tarefas não podem ser confundidas com aprovação de proposta financeira.

## 10. Sistema visual e responsividade

- Temas claro/escuro e quatro acentos já implementados no código; redesign e validação visual permanecem pendentes.
- Tokens consistentes para cores, tipografia, espaçamento, elevação, bordas e estados.
- Cores nunca devem ser o único meio de comunicar status; usar rótulo e ícone/texto.
- Desktop: navegação lateral persistente, conteúdo em colunas e painéis comparativos.
- Mobile: navegação agrupada horizontal e sticky, com rótulos preservados, scroll-snap e alvos de toque de 40–42 px (PR #178); cards empilhados, tabelas com apresentação alternativa e gráficos com controles de toque.
- Implementação do menu mobile foi testada estaticamente; validação visual real em Android/desktop permanece pendente.
- Evitar tabelas largas, rolagem horizontal involuntária, excesso de cartões e painéis que escondem o fluxo principal.
- Estados vazios, carregamento, erro, stale, bloqueio e indisponibilidade devem ser desenhados explicitamente.

## 11. Regras de interação e segurança

1. Fonte, plataforma, ativo e timeframe permanecem consistentes entre radar, análise, agentes, proposta e paper trade.
2. Trocar a fonte atualiza visivelmente o contexto e invalida resultados derivados de outra fonte.
3. Falha de Binance Spot não seleciona MT5/CSV silenciosamente; PR #149 torna Binance Spot o default explícito.
4. Não exibir integração completa quando só existe feed, cartão, importação ou bridge.
5. Não exibir agente como “executando” sem evento real do runtime.
6. Não incluir segredos, tokens ou dados privados em interface, logs ou documentação.
7. Não alterar dados Neon ou permissões de corretora durante o redesign.

## 12. Fases de implementação propostas

| Fase | Entrega | Critério de conclusão |
|---|---|---|
| A | Inventário de telas, rotas e capacidades atuais | Toda tela e ação mapeada para endpoint/estado real |
| B | Shell de navegação e design tokens | Navegação agrupada em sete áreas, destinos preservados; tokens visuais e tema/acento implementados (PRs #115, #153–#159, #178) |
| C | Visão Geral e Equipe de IA | Chat integrado à Visão Geral (PR #174); sete papéis agrupados por runtime com estados vazios (PR #175); aceite visual ainda pendente |
| D | Mercado e Plataformas | Inteligência de Mercado agrupada por áreas (PR #176); fonte explícita e capacidades preservadas; integração multi-plataforma completa ainda pendente |
| E | Operações e Histórico | Separação entre proposta, aprovação, paper e auditoria |
| F | Mobile/desktop e acessibilidade | Navegação mobile/tablet refinada e testada estaticamente (PR #178); validação visual, acessibilidade e E2E do CEO ainda pendentes |

## 13. Fora do escopo

- Habilitar ordens reais ou qualquer permissão de trading.
- Contratar serviços, upgrades, planos pagos ou adicionar cartão.
- Implementar integração não oficial por scraping, sessão automatizada ou endpoints privados não documentados.
- Iniciar validação visual/E2E manual do CEO antes de liberação expressa.
- Declarar redesign concluído apenas por criar este documento.

## 14. Critérios de aceite globais

- O CEO identifica em qualquer análise qual fonte, ativo, timeframe e timestamp foram usados.
- Uma falha de fonte não muda silenciosamente a origem dos dados.
- A interface diferencia feed público, conta privada, análise, paper trading e execução real.
- Os sete papéis aparecem individualmente com estados auditáveis, sem chain-of-thought.
- A tela inicial prioriza Gerente-Geral e contexto operacional, não um chatbot isolado.
- A experiência é coerente em desktop e mobile, com acessibilidade e estados de erro explícitos.
- Nenhuma função existente é removida sem substituição equivalente e registro de decisão.


## 15. Evidências de implementação após PR #178

- **PR #174:** o chat persistente do Gerente-Geral está dentro da Visão Geral; Radar/análise guiada ficam em página própria; há exatamente um painel e um formulário de chat.
- **PR #175:** os sete papéis são agrupados pelos valores reais de role.group; grupos vazios são identificados sem inventar atividade ou resultados.
- **PR #176:** a página de Inteligência de Mercado é separada em áreas funcionais; dez painéis e seus IDs/âncoras foram preservados.
- **PR #178:** menu em mobile/tablet preserva rótulos de grupos, usa rolagem com snap e alvos de toque de 40–42 px; os destinos de navegação permanecem os mesmos.
- A suíte completa da PR #178 passou com 422 testes (CI run 52752587790). Isso comprova contratos automatizados e estrutura estática, não substitui validação visual/E2E em aparelhos reais.
- Deploy Render dep-dcqg51jl550s73bmv7ag (live) usa commit descendente do merge #178; logs confirmam startup e respostas HTTP 200 de /, /health e /api/session/status.
