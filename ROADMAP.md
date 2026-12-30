> ## Estado confirmado — 30/12/2026 (após PR #157)
>
> - PR #145 integrada e publicada: spread atual do livro Spot é consultado no fechamento manual de paper trade; fallback auditável.
> - PR #149 integrada e publicada: Binance Spot é a fonte padrão explícita; source=auto permanece opt-in legado; MT5/CSV selecionados não fazem fallback silencioso.
> - PR #150 integrada: arquitetura da informação em docs/INFORMATION_ARCHITECTURE.md.
> - PR #151 integrada: reconciliação do roadmap e matriz de plataformas.
> - PR #152 integrada: inventário estático das 12 páginas e rotas FastAPI em docs/CURRENT_SCREEN_ROUTE_INVENTORY.md.
> - PR #153 integrada e publicada: navegação agrupada em sete áreas, preservando 12 destinos.
> - PR #154 integrada: Visão Geral orientada ao mercado com quatro atalhos operacionais; deploy dessa PR ficou live.
> - PR #155 integrada: navegação por âncoras em nove áreas da Inteligência de Mercado.
> - PR #156 integrada: navegação por propostas, paper trading/risco e auditoria; atalho para aprovações.
> - PR #157 integrada: navegação por execução/orquestração da Equipe de IA; atalhos para agentes, tarefas e projetos.
> - Deploy Render mais recente inclui PR #155–#157 e está em andamento; confirmar status live e logs antes de marcar publicado.
> - AutoDeploy Render desligado; publicações são manuais. Validação visual/E2E manual do CEO permanece adiada.
> - Nenhuma credencial, permissão, dado Neon ou execução financeira real foi alterada.

# ROADMAP — Central de Inteligências

**Revisão:** 30/12/2026 — PRs #132–#144 integradas; PR #144 CI aprovado (398 testes); Render live  
**Produto:** plataforma web de inteligência de mercado e trading multi-plataforma.  
**Governança:** CEO decide e aprova; ChatGPT coordena arquitetura e engenharia.  
**Restrição permanente:** orçamento R$ 0; nenhuma ordem financeira real; somente análise e paper trading.

> O roadmap antigo do bot/estratégia ML foi preservado em docs/LEGACY_ROADMAP_2026-07.md. Seus resultados, fases e critérios não descrevem o estado atual da Central.

## Estado de referência

- Main contém PRs #127–#145 integradas. PR #140 foi encerrada sem merge e substituída pela PR #141, integrada por squash.
- PR #142: squash `8bdc81d3cc668d423a30bbbc4b07a37031c13f97`; CI `52661151240` aprovado (394 testes).
- Render: deploy mais recente `dep-dcq6qbd9el5s7381sd80`, status `live`, commit `e608555675f2216ccb9aaae082c8d9ede40cf430`; logs confirmam `Application startup complete`, `GET /` HTTP 200 e `GET /health` HTTP 200.
- AutoDeploy Render desligado; publicação é manual. PRs #137–#144 estão publicadas; PR #145 integrada e aguarda deploy.
- Neon não foi alterado. Nenhuma credencial, permissão de trading ou ordem real foi usada.
- Testes manuais visuais/E2E do CEO permanecem adiados; CI e health checks comprovam apenas qualidade automatizada e saúde básica.

## Entregas integradas recentes

- **Macro e Notícias — baseline operacional concluído:** séries oficiais BCB SGS (Meta Selic, USD/BRL e IBC-Br), publicações institucionais BCB/Fed/BCE, calendário Copom/FOMC/BLS, timestamps e limites explícitos; calendário e contexto publicados são encaminhados à análise multiagente. Escopo documentado em `docs/MACRO_NEWS_SCOPE.md`. Não é cobertura mundial de imprensa nem painel quantitativo macro global.
- **PR #115:** tema claro/escuro e quatro cores de destaque, preferências persistidas no navegador.
- **PR #116:** página Central de Corretoras, com status/capacidades descritos por plataforma; não cria integração nova.
- **PR #118:** painel dos sete papéis com dados da última execução persistida; não é monitoramento em tempo real e não expõe chain-of-thought.
- **PR #120:** atalhos IQ Option e Quotex abrem a importação CSV com a plataforma correspondente pré-selecionada.
- **PR #128:** rótulos do painel dos sete agentes agora refletem o provedor efetivo (ou múltiplos provedores) informado pelo backend; regressão coberta por teste automatizado. Integrada em `3aff5bb8e0ca30579c2211b09c7887b8aa89c996`, CI run `52646807121` aprovado; deploy Render pendente.
- **PR #129/#130:** PR #130 integrada por squash em `25a1d1f06d1d181ad4b9402f3bde4c33c8e5698e`; PR #129 encerrada como substituída, branch original preservada. CI pós-merge `52650411321` aprovado; deploy Render `dep-dcq5iq3l550s73ak38d0` live.
- PRs #115/#116/#118/#120/#122 estão integradas e publicadas no deploy anterior. PR #127 integrada e publicada no Render. PR #128 integrada e publicada no Render. A validação manual pelo CEO está deliberadamente adiada.

## Estado atual de engenharia — 30/12/2026

- PR #127 Macro & Notícias: integrada e publicada; baseline institucional delimitado.
- PR #128 provedor efetivo: integrada e publicada; UI reflete provedor retornado pelo backend.
- PR #130 integridade do livro: integrada e publicada; snapshot e ordenação do livro Binance Spot validados.
- PR #131 recompensa líquida: integrada e publicada; sizing bloqueia recompensa não positiva após custos.
- PR #132 liquidação final: integrada e publicada; equity curve e max drawdown refletem custos da liquidação final.
- PR #133 textos da interface: integrada e publicada; avisos macro/notícias e limites atualizados.
- PR #134 matriz de plataformas: integrada; reconciliação documental.
- PR #135 curva completa: integrada e publicada; curva retorna todos os pontos da simulação.
- PR #136 integridade OHLCV: integrada e publicada; rejeita candles inválidos.
- PR #137 síntese multiagente: integrada e publicada; convergências, divergências, fatos verificados, limitações e especialistas indisponíveis estruturados, sem expor raciocínio interno; fonte selecionada propagada ao painel.
- PR #138 spread no sizing/paper trading: integrada e publicada; meia-spread por lado; proposta aprovada usa spread atual do livro; premissa de saída mantida e documentada.
- PR #139 spread no backtest: integrada e publicada; spread total explícito, meia-spread por lado e OHLC documentado como proxy mid/indicativo.
- PR #140: encerrada sem merge como substituída por divergência documental; implementação preservada na PR #141.
- PR #141 walk-forward: integrada e publicada; seleção SMA apenas em treino anterior, teste OOS em blocos posteriores não sobrepostos, benchmark por fold e limitações explícitas.
- PR #142 avaliação de previsões: integrada e publicada; grupos por ativo/timeframe/fonte/regime/direção/horizonte, gate n≥30 e IC95% Wilson.
- PR #143 status on-demand de conectores: integrada e publicada; verifica feeds públicos Spot/Futures/Options, não consulta Margin sem credencial e mostra MT5/CSV apenas como histórico de uso.
- PR #144 frescor dos feeds: integrada e publicada; Spot informa timestamp da última vela e marca stale acima de 2h; Futures informa timestamps de mark price/open interest; Options informa timestamp do índice subjacente.
- Render: deploy `dep-dcq6qbd9el5s7381sd80` `live`; commit `e608555675f2216ccb9aaae082c8d9ede40cf430`; logs confirmam inicialização e HTTP 200 em `/` e `/health`.
- Nenhuma alteração em Neon, credenciais ou permissões de trading; nenhuma ordem real foi enviada.
- Testes visuais/E2E do CEO continuam adiados.

## Trabalho em andamento

- [x] P0: reconciliação documental executada em 30/12/2026 — README, matriz de integração, FORECAST_EVALUATION, Roadmap, CEO_ACTIONS_PENDING, mapa mental e issue #29 atualizados com PRs #127–#142 e Render live.
- [ ] P1: concluir auditoria de seleção de fonte em radar, análise, agentes, histórico e relatórios. PR #146 aberta: muda o default dos endpoints para Binance Spot e preserva `source=auto` somente como opt-in legado; CI `52725467452` queued. O radar continua explicitamente Binance Spot-only por escopo.
- [x] **PR #143 — status on-demand de conectores:** integrada por squash em `726da379421aee6458d1fc1c641bec873e0ebdcd`; CI `52662706521` aprovado (397 testes). Verifica feeds públicos Spot/Futures/Options; Margin fica não verificado sem credencial; MT5/CSV mostram apenas última previsão registrada, sem afirmar conexão ativa. Deploy Render pendente.
- [ ] P1: revisar navegação, tema e layout em mobile/desktop quando o CEO liberar validação visual/E2E.
- [ ] P2: refinar o spread de saída em paper trading; hoje a premissa observada na entrada é mantida até o fechamento simulado porque não há spread histórico de saída.
- [ ] P2: ampliar amostras de backtest e avaliação de previsões somente com fontes históricas verificáveis; o backtest atual usa até 500 candles e a avaliação de previsões usa até 500 registros.
- [ ] P2: avaliar walk-forward com amostras maiores e objetivos de seleção alternativos somente após evidência; a grade atual é pequena e pode sobreajustar.
- [ ] P3: Futures, Options, Margin, MT5, IQ Option e Quotex permanecem com limites atuais; só ampliar após feed, risco, custos, payoff e paper trading específicos.
- [ ] Nenhuma PR de código aberta neste momento. Não iniciar teste manual do CEO até autorização.

## Prioridades

### P0 — integridade e documentação
1. Manter CI, PRs, estado de produção e limitações documentados com evidência.
2. Reconciliar mensagens antigas de capacidade com conectores efetivamente disponíveis; nunca induzir credenciais nem contornar HTTP 451.
3. Manter README, matriz, pendências do CEO, mapa mental e issues alinhados ao main e ao Render.
4. Preservar legado de execução isolado; não executar nem incorporar módulos antigos de envio de ordens.

### P1 — experiência e fluxo operacional
1. Consolidar seleção explícita de fonte/plataforma em radar, análise, agentes, histórico e relatórios. PR #137 corrige o painel multiagente; demais fluxos ainda precisam de auditoria.
2. Evoluir dashboard e navegação sem perder funcionalidades existentes; validar mobile e desktop somente na etapa reservada.
3. Estados on-demand de conectores e frescor de feeds implementados nas PRs #143–#144; ainda falta ampliar a auditoria de seleção de fonte/cobertura nos demais fluxos.
4. Exibir convergências, divergências, fatos verificados, limitações e invalidação dos sete papéis sem expor raciocínio privado. PR #137 implementa o resumo estruturado inicial; a validação visual continua adiada.
5. Melhorar memória compartilhada, projetos, tarefas, aprovações e relatórios como sistema de colaboração — não reduzir o produto a chatbot.

### P2 — qualidade de inteligência e risco
1. Diferenciar volume de candle, tick volume, negócios executados, spread, profundidade e agressão; não afirmar absorção sem dados adequados.
2. Confrontar estrutura OHLCV (HH/HL, LH/LL, pivôs, rompimentos por fechamento, range, compressão e pavios) com indicadores, explicitando conflitos.
3. Baseline de sizing, taxas, spread, slippage e PnL líquido no ciclo proposta → paper trade → fechamento implementado nas PRs #138–#139; refinar spread de saída e impacto de mercado ainda pendente.
4. PR #142 implementa gate de n≥30, IC95% Wilson e grupos separados por ativo/timeframe/regime/fonte/direção/horizonte; ampliar amostras e validar estabilidade continua pendente.
5. PR #141 implementa walk-forward expanding-window com seleção in-sample e testes OOS posteriores; ampliar amostras e reduzir risco de overfit continua pendente.

### P3 — integrações futuras condicionais
- Binance Futures, Options e Margin: somente ampliar após dados, risco, custos, payoff e paper trading específicos.
- MT5: ponte local read-only opcional; depende de terminal Windows e ativação manual do CEO.
- IQ Option/Quotex: CSV manual; sem scraping, automação de conta ou promessa de API oficial. Sem sinal acionável binário até validar payout, expiração e liquidação.
- Outras corretoras: somente API oficial, permitida, verificável e gratuita.
- Pagamentos/Pix: adiados até o núcleo do produto estar funcional e validado.

## Validação reservada para etapa posterior

O CEO pediu para adiar os testes manuais. Não iniciar testes visuais/E2E nesta etapa. Manter pendentes:
- sessão/login e navegação autenticada;
- tema, acento, Central de Corretoras, atalhos CSV e painel dos sete papéis em celular/PC;
- chat e recuperação real da memória persistida;
- fluxo guiado e seleção de fonte;
- sincronização snapshot local/Neon com backup;
- proposta válida → paper trade, somente quando houver oportunidade legítima;
- gates de dados, risco e custos;
- E2E sessão + Neon + provedor + sete papéis + forecast + auditoria.

## Critérios de governança

- [ ] Não marcar funcionalidade concluída só porque existe um cartão, rota, seletor ou deploy.
- [ ] Distinguir implementado, integrado, implantado e validado funcionalmente.
- [ ] Não fabricar trades ou propostas para satisfazer testes.
- [ ] Não ler, copiar ou expor credenciais; não alterar dados do Neon sem necessidade, backup e autorização.
- [ ] Não ativar planos pagos, upgrades ou serviços adicionais.
- [ ] Não habilitar execução real, endpoints de ordens, saques ou permissões de negociação.
