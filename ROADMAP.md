> ## Estado confirmado — 30/12/2026 (após PR #188)
>
> - PR #145 integrada e publicada: spread atual do livro Spot é consultado no fechamento manual de paper trade; fallback auditável.
> - PR #149 integrada e publicada: Binance Spot é a fonte padrão explícita; source=auto permanece opt-in legado; MT5/CSV selecionados não fazem fallback silencioso.
> - PR #150 integrada: arquitetura da informação em docs/INFORMATION_ARCHITECTURE.md.
> - PR #151 integrada: reconciliação do roadmap e matriz de plataformas.
> - PR #152 integrada: inventário estático das 12 páginas e rotas FastAPI em docs/CURRENT_SCREEN_ROUTE_INVENTORY.md.
> - PR #153 integrada e publicada: navegação agrupada em sete áreas, preservando 12 destinos.
> - PR #154 integrada: Visão Geral orientada ao mercado com quatro atalhos operacionais.
> - PR #155 integrada: navegação por âncoras em nove áreas da Inteligência de Mercado.
> - PR #156 integrada: navegação por propostas, paper trading/risco e auditoria; atalho para aprovações.
> - PR #157 integrada: navegação por execução/orquestração da Equipe de IA; atalhos para agentes, tarefas e projetos.
> - PR #159 integrada: navegação por âncoras para oito cartões de plataforma.
> - PR #160 integrada: reconciliação documental; PR #161 confirma o deploy #159 como live.
> - PR #162 integrada: testes de regressão de persistência e separação por fonte; CI run `52729804991` aprovado (406 testes).
> - PR #163 integrada: Visão Geral é a página inicial e contém atalho destacado para o Gerente-Geral; CI run `52730027175` aprovado.
> - PR #164 integrada: previsões persistem `market_data_source`; avaliação usa esse tipo estruturado para MT5/CSV e mantém fallback pelo rótulo antigo; painel exibe tipo e rótulo; CI run `52730133917` aprovado.
> - Render deploy `dep-dcqduf7lot8c7381mva0`, commit `3abd5e667c6f8eccd758bda36c5a5c41069db652`, status `live`; logs confirmam startup, `GET /` HTTP 200 e `GET /health` HTTP 200. AutoDeploy desligado.
> - Linhagem de fonte de novas previsões e roteamento de avaliação estão cobertos; registros antigos não são retroativamente preenchidos e permanecem compatíveis pelo campo `source`.
> - **PR #173:** cursor persistente de avaliação com retomada após reload/restart; CI completo aprovado (418 testes).
> - **PR #174:** chat do Gerente-Geral integrado à Visão Geral; Radar/análise guiada separados.
> - **PR #175:** cartões dos sete papéis agrupados pelos estágios reais do runtime.
> - **PR #176:** Inteligência de Mercado organizada por função, preservando os painéis existentes.
> - **PR #177:** CI acionado por caminhos relevantes; alterações somente documentais não disparam a suíte Python.
> - **PR #178:** navegação mobile/tablet mantém rótulos dos grupos, rolagem com snap e alvos de toque 40–42 px.
- **PR #180:** walk-forward com validação interna por mediana/estabilidade e bloco OOS externo preservado; merge `6dd2efe6195c727cf01d59599afbf32f40a528fc`; CI run `52758998383` aprovou 433 testes.
- **PR #179:** CI seleciona testes pelo impacto do diff, preserva fallback fail-safe para suíte completa e mantém execução manual integral; merge `3984bc71be7e5694d244f694096d7217e2266141`.
> - **CI completo mais recente:** PR #185 run `52761854283`, 440 testes, `OK` (3,893s). **Validações direcionadas:** PR #186 run `52763220741`, 142 testes, e PR #187 run `52764202262`, 74 testes, ambos `OK`. Catálogo atual: 36 módulos/445 métodos.
> - **Render:** deploy `dep-dcqgs07b9u1s73cobg80` para commit `820ee3033aeb6f249413bb194de64aa543773722` está `update_in_progress`; build, `Application startup complete`, `HEAD /` 200 e health checks 200 observados. Deploy duplicado `dep-dcqgs8ol691s73aa28n0` está `queued`. Ambos incluem PRs #186/#187, mas não PR #188; próximo deploy necessário após conclusão.
> - Validação visual/E2E manual do CEO permanece adiada; nenhuma ordem real ou permissão de trading foi habilitada.

# ROADMAP — Central de Inteligências

**Ativação pendente:** adicionar o secret GitHub Actions `CENTRAL_CEO_TOKEN` (mesmo valor de Render `CEO_TOKEN`); não compartilhar o token no chat. PRs #186/#187 estão no deploy em andamento; PR #188 exige o próximo deploy manual.

**Revisão:** 30/12/2026 — PRs #145 e #149–#188 integradas; deploy #186/#187 em progresso; PR #188 aguarda deploy seguinte; cron aguarda secret CEO  
**Produto:** plataforma web de inteligência de mercado e trading multi-plataforma.  
**Governança:** CEO decide e aprova; ChatGPT coordena arquitetura e engenharia.  
**Restrição permanente:** orçamento R$ 0; nenhuma ordem financeira real; somente análise e paper trading.

> O roadmap antigo do bot/estratégia ML foi preservado em docs/LEGACY_ROADMAP_2026-07.md. Seus resultados, fases e critérios não descrevem o estado atual da Central.

## Estado de referência

- Main contém PRs #127–#184 integradas, com PRs #146–#148 encerradas sem merge e substituídas pela PR #149. PR #140 foi encerrada sem merge e substituída pela PR #141; PR #181 e PR #183 foram encerradas sem merge.
- PR #142: squash `8bdc81d3cc668d423a30bbbc4b07a37031c13f97`; CI `52661151240` aprovado (394 testes).
- Render: deploy mais recente `dep-dcqgimnb9u1s73cnd250`, status `live`, commit `f4faf28708f83ef7d12b0bb69d10a129d1d96289`; logs confirmam `Application startup complete`, `GET /` HTTP 200, `GET /health` HTTP 200, `GET /api/session/status` HTTP 200 e `POST /api/paper/trades/monitor` HTTP 200.
- AutoDeploy Render desligado; publicação é manual. O deploy atualmente live inclui runtime até PR #184. PRs #179 e #182 alteram somente CI/testes e não exigem deploy.
- Neon não recebeu alteração manual nesta continuidade. A inicialização idempotente cria `runtime_state` para o cursor quando o store é iniciado; nenhum snapshot, paper trade ou proposta foi alterado. Nenhuma credencial/permissão financeira foi habilitada e nenhuma ordem real foi enviada.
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
- Nenhuma ordem real foi enviada; nenhuma credencial ou permissão de trading foi alterada. O schema operacional de cursor é criado pela inicialização idempotente do store quando o endpoint de avaliação for acionado.
- CI completo mais recente: 440 testes aprovados (PR #185, run `52761854283`). PR #186 validou 142 testes e PR #187 validou 74 testes direcionados. Catálogo main: 36 módulos/441 testes. Testes visuais/E2E do CEO continuam adiados.

## Trabalho em andamento

- [x] P0: reconciliação documental atualizada após PR #186 — README, matriz de integração, FORECAST_EVALUATION, Roadmap, CEO_ACTIONS_PENDING, mapa mental, espelho público e issue #29 alinhados; catálogo de 36 módulos/441 testes e protocolo incremental registrados.
- [x] P1: fonte explícita e linhagem histórica concluídas para novas previsões. PR #149 define Binance Spot como padrão explícito nas rotas de análise/agentes; `source=auto` permanece opt-in legado; MT5/CSV não fazem fallback silencioso. PR #162 protege persistência do rótulo e agrupamento estatístico por fonte; PR #164 persiste `market_data_source` e usa o tipo estruturado no roteamento de avaliação. Registros antigos não são retroativamente preenchidos, mas mantêm fallback pelo campo `source`. Radar permanece Binance Spot-only por escopo.
- [x] **PR #143 — status on-demand de conectores:** integrada por squash em `726da379421aee6458d1fc1c641bec873e0ebdcd`; CI `52662706521` aprovado (397 testes) e publicação concluída em deploy posterior. Verifica feeds públicos Spot/Futures/Options; Margin fica não verificado sem credencial; MT5/CSV mostram apenas último uso registrado, sem afirmar conexão ativa.
- [x] PR #174 integrou o chat do Gerente-Geral à Visão Geral; PR #175 agrupou os sete papéis; PR #176 organizou a Inteligência de Mercado; PR #178 melhorou a navegação mobile/tablet. [ ] Validar visualmente a experiência final em Android/desktop quando o CEO liberar; não confundir testes estáticos com aceite visual.
- [x] P2: provenance do spread na saída automática em paper trading. PR #184 usa livro Spot somente na janela -5s/+30s do candle gatilho, persiste timestamp/origem/defasagem e registra fallback para spread de entrada; a API depth não fornece histórico bid-ask exato, portanto essa limitação permanece explícita.
- [x] PR #186 separa a performance histórica por provedor de IA além de ativo, timeframe, fonte, regime, direção e horizonte; registros sem provedor ficam em `unknown`. CI direcionado aprovou 142 testes; deploy Render pendente.
- [x] PR #187 distingue OHLCV, tick volume MT5 e Trade Tape; bloqueia alegações de agressão sem lado/aggressor e timestamp; reforça pivôs confirmados e rompimento no fechamento. CI direcionado aprovou 74 testes.
- [x] PR #188 implementa gates de frescor e liquidez no Radar, motivos por símbolo e cards com spread/depth/idade. CI completo `52765470290` aprovou 445 testes. Deploy Render pendente.
- [x] PR #173 implementa cursor persistente para avaliação histórica: varredura cronológica em janelas de até 500, até três previsões maduras por chamada, retomada após reload/restart e proteção contra sobrescrita concorrente. PR #185 integrada adiciona cron GitHub Actions a cada 15 minutos + workflow_dispatch, limitado a três previsões por chamada; falta cadastrar o secret Actions `CENTRAL_CEO_TOKEN` (mesmo valor de Render `CEO_TOKEN`) para ativar. Sem o secret, nenhuma chamada é feita. PR #167 continua limitado a 999 candles fechados; isso não demonstra robustez estatística.
- [ ] P2: ampliar amostras OOS além do teto atual de 999 candles e avaliar estabilidade em múltiplos regimes. PR #180 substituiu o retorno agregado in-sample pela mediana/proporção positiva de blocos internos; isso reduz sensibilidade a um único período, mas não elimina múltiplos testes nem sobreajuste.
- [ ] P3: Futures, Options, Margin, MT5, IQ Option e Quotex permanecem com limites atuais; só ampliar após feed, risco, custos, payoff e paper trading específicos.
- [x] PRs #173–#187 integradas; CI #185 aprovou 440 testes; PR #186 passou 142 e PR #187 passou 74 testes direcionados. Render live inclui PR #184; deploy conjunto de #186/#187 pendente. PRs #181 e #183 foram fechadas como duplicatas; PR #182 aprovou 12 testes direcionados. PR #185 adiciona avaliação agendada, mas depende do secret `CENTRAL_CEO_TOKEN`. Catálogo: 36 módulos/445 testes. Não iniciar teste manual do CEO até autorização.

## Prioridades

### P0 — integridade e documentação
1. Manter CI, PRs, estado de produção e limitações documentados com evidência.
2. Reconciliar mensagens antigas de capacidade com conectores efetivamente disponíveis; nunca induzir credenciais nem contornar HTTP 451.
5. Manter o catálogo de 36 módulos/441 testes no mapa mental; executar testes direcionados antes da suíte completa e não repetir a bateria já aprovada no mesmo SHA.
3. Manter README, matriz, pendências do CEO, mapa mental e issues alinhados ao main e ao Render.
4. Preservar legado de execução isolado; não executar nem incorporar módulos antigos de envio de ordens.

### P1 — experiência e fluxo operacional
1. Manter a fonte explícita e a linhagem histórica conforme PRs #149, #162 e #164. Registros novos guardam tipo e rótulo; históricos antigos continuam compatíveis pelo rótulo legado. Radar permanece Spot-only por escopo.
2. Evoluir dashboard e navegação sem perder funcionalidades existentes; PRs #174–#178 concluíram a rodada atual de chat, painéis, organização do Mercado e navegação mobile; validar experiência visual final somente na etapa reservada.
3. Estados on-demand de conectores e frescor de feeds implementados nas PRs #143–#144 e publicados. Linhagem de fonte em novas previsões e avaliação por tipo está coberta pelas PRs #162 e #164.
4. Exibir convergências, divergências, fatos verificados, limitações e invalidação dos sete papéis sem expor raciocínio privado. PR #137 implementa o resumo estruturado inicial; a validação visual continua adiada.
5. Melhorar memória compartilhada, projetos, tarefas, aprovações e relatórios como sistema de colaboração — não reduzir o produto a chatbot.

### P2 — qualidade de inteligência e risco
1. Diferenciar volume de candle, tick volume, negócios executados, spread, profundidade e agressão; não afirmar absorção sem dados adequados.
2. Confrontar estrutura OHLCV (HH/HL, LH/LL, pivôs, rompimentos por fechamento, range, compressão e pavios) com indicadores, explicitando conflitos.
3. Baseline de sizing, taxas, spread, slippage e PnL líquido no ciclo proposta → paper trade → fechamento implementado nas PRs #138–#139; refinar spread de saída e impacto de mercado ainda pendente.
4. PR #142 implementa gate de n≥30, IC95% Wilson e grupos separados por ativo/timeframe/regime/fonte/direção/horizonte; ampliar amostras e validar estabilidade continua pendente.
5. PR #180 adiciona seleção por mediana/estabilidade de blocos internos anteriores ao OOS externo; ampliar amostras (atual limite 999 candles) e avaliar robustez em múltiplos regimes continuam pendentes.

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
