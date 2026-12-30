# Central de Inteligências

Plataforma web em evolução, especializada em inteligência de mercado e trading. O CEO mantém o controle das decisões. A aplicação deve apresentar evidências, hipóteses, incertezas, riscos e condições de invalidação — sem prometer resultados.

**Painel:** https://central-de-inteligencias-2vea.onrender.com  
**Repositório:** https://github.com/gs176814-sudo/-central-de-inteligencias
**Mapa mental e catálogo de testes:** https://github.com/gs176814-sudo/-central-de-inteligencias/blob/main/docs/MAPA_MENTAL_DA_CENTRAL.md

## Estado real do MVP

## Estado da interface — 30/12/2026

- PR #153 integrada e publicada: navegação principal agrupada em sete áreas visuais, mantendo os 12 destinos existentes.
- PR #154 integrada: Visão Geral reorganizada como centro de comando orientado ao mercado, com atalhos funcionais para Mercado, Plataformas, Equipe de IA e Operações. Métricas internas permanecem identificadas separadamente.
- PR #155 integrada: navegação por âncoras para nove módulos da Inteligência de Mercado (Spot, Futures, Options, Margin, MT5, CSV, backtest, calendário e notícias).
- PR #156 integrada: navegação para propostas, paper trading/risco e auditoria, além de atalho para aprovações internas.
- PR #157 integrada: navegação para últimas execuções e orquestração da Equipe de IA, com atalhos para agentes, tarefas e projetos.
- PR #159 integrada: navegação por âncoras para os oito cartões de plataforma, preservando seus estados e capacidades atuais.
- PR #162 integrada: regressões garantem persistência do rótulo de fonte e separação estatística de fontes; CI run `52729804991` aprovado (406 testes). A correção também preservou no painel a descrição dos provedores de IA independentes.
- PR #163 integrada: Visão Geral é a página inicial; Gerente-Geral permanece disponível no menu e como atalho destacado.
- PR #164 integrada: previsões passam a persistir `market_data_source` estruturado; avaliação histórica escolhe MT5/CSV por esse campo e mantém fallback para registros antigos; painel mostra tipo e rótulo da fonte.
- CI PR #163 run `52730027175` aprovado; CI PR #164 run `52730133917` aprovado.
- PR #167 integrada: backtest SMA e walk-forward aceitam até 999 candles fechados; a consulta Binance solicita no máximo 1.000 linhas incluindo a vela em formação descartada. CI run `52730942744` aprovado.
- PR #170 integrada: histórico de previsões paginado em blocos de 50; API fornece contagem total e resumo estatístico sobre os 1.000 registros mais recentes. CI run `52732415474` aprovado.
- PR #173 integrada: avaliação histórica usa cursor persistido no banco, retomada após reload/restart e atualização condicional; CI completo run `52749070033` aprovado (418 testes).
- PR #174 integrada: chat persistente do Gerente-Geral aparece na Visão Geral; Radar/análise guiada permanecem em tela própria.
- PR #175 integrada: painéis dos sete papéis agrupados por grupos reais do runtime, com estados vazios explícitos.
- PR #176 integrada: Inteligência de Mercado reorganizada em seções funcionais, preservando os dez painéis existentes.
- PR #177 integrada: CI por filtros de caminho; documentação isolada não executa automaticamente a suíte Python.
- PR #178 integrada: navegação mobile/tablet preserva os grupos, rótulos e alvos de toque; CI completo run `52752587790` aprovado (422 testes).
- PR #179 integrada: CI seleciona módulos afetados por diff com fallback fail-safe para suíte completa; run `52758523782` aprovado (432 testes em 4,371s). O catálogo atualizado tem 36 módulos.
- PR #180 integrada: walk-forward seleciona parâmetros pela mediana e estabilidade dos blocos internos anteriores ao OOS; CI run `52758998383` aprovou 433 testes em 6,809s. Publicada no Render: deploy `dep-dcqgdd3l550s73bnr41g` `live`, commit `59b4d9af04bbb8ea769c7a90e01fec0f04b58c40`; logs confirmam startup e HTTP 200 em `/` e `/health`.
- PR #182 integrada: seletor ignora Markdown/RST/AsciiDoc conhecido em diffs mistos e executa a suíte dedicada ao próprio seletor; CI run `52759765320` aprovou 12 testes direcionados. PR #182 não altera runtime e não exige deploy. PR #183 foi encerrada como duplicata da #182.
- PR #185 integrada em `cb359ed4ae5a6256d85702fb82456388e42c4902`: workflow GitHub Actions agenda avaliação de previsões a cada 15 minutos e aceita execução manual, com limite de três por chamada e sem ordens. CI run `52761854283` aprovou 440 testes em 3,893s. Ativação depende do secret Actions `CENTRAL_CEO_TOKEN` com o mesmo valor do `CEO_TOKEN` do Render; sem o secret, o workflow não chama a API.
- PR #186 integrada em `bb5ecb502f7a11ac1d93d06fff4ebb81b44fbf95`: resumo de performance histórica agora separa provedores de IA e mostra a dimensão na UI. CI direcionado `52763220741` aprovado (142 testes selecionados); catálogo atual 36 módulos/441 testes. Deploy Render manual pendente.
- PR #187 integrada em `6e12246632f2a134e18556c6fc37236dc1ef2da9`: Volume e Liquidez diferencia OHLCV, tick volume MT5 e Trade Tape; proíbe inferir agressão sem dados verificáveis e trata absorção como hipótese. Reforça os critérios do Analista Técnico. CI direcionado `52764202262` aprovou 74 testes; não adicionou novos métodos. Deploy Render manual pendente.
- PR #188 integrada em `8939d4c8e3b5e9281268944a6cdddb0135288056`: Radar só libera candidatos com candles frescos e livro Spot consistente, spread/depth válidos e timestamp verificável; registra motivos de exclusão por símbolo. CI completo `52765470290`: 445 testes aprovados em 5,106s. Deploy Render pendente.
- PR #184 integrada: monitor automático de paper trades usa spread do livro Spot somente quando o snapshot local chega entre -5s e +30s do candle gatilho; fora da janela registra fallback para spread de entrada. CI run `52761015620` aprovou 440 testes em 7,429s. Publicada no Render `dep-dcqgimnb9u1s73cnd250` `live`, commit `f4faf28708f83ef7d12b0bb69d10a129d1d96289`; logs confirmam startup e HTTP 200.
- Catálogo atual: 36 módulos e 435 métodos de teste. Última suíte completa: #180 com 433 testes; validação posterior do seletor: #182 com 12 testes específicos. Não repetir suíte completa sem novo impacto técnico.

- Deploy Render mais recente `dep-dcqgdd3l550s73bnr41g` está `live`, commit `59b4d9af04bbb8ea769c7a90e01fec0f04b58c40`, inclui a PR #180. Build/deploy succeeded; logs confirmam startup e HTTP 200 em `/` e `/health`. AutoDeploy desligado; o head atual `7760189...` só acrescenta documentação.
- AutoDeploy permanece desligado; publicação é manual. O deploy atual inclui as PRs de runtime #173–#180.
- Alterações de interface são incrementais e preservam IDs, formulários e rotas existentes. A tabela operacional `runtime_state` é criada de modo idempotente pela inicialização da aplicação para persistir o cursor da PR #173; não houve alteração manual de snapshots, credenciais ou permissões financeiras.
- Validação visual/E2E manual do CEO permanece adiada.

A aplicação está publicada no Render (plano gratuito) e o backend FastAPI suporta PostgreSQL/Neon e SQLite para desenvolvimento local.

Funcionalidades já implementadas no código:

- Painel responsivo em português para projetos, agentes, tarefas, memória e aprovações.
- API protegida por token Bearer, com limite de tamanho de requisição, trilha de auditoria e controle de concorrência por revisão de snapshot.
- Backup/exportação e importação JSON no navegador.
- Dados públicos da Binance Spot: candles, indicadores técnicos descritivos, níveis recentes e livro de ofertas quando disponível.
- Relatório determinístico com sete papéis de análise, incluindo revisão cética.
- Contexto macroeconômico oficial via BCB SGS (Meta Selic, USD/BRL e IBC-Br), publicações institucionais do BCB/Fed/BCE e calendário Copom/FOMC/BLS; timestamps, idade/frescor dos indicadores, fontes e limites preservados. Escopo: `docs/MACRO_NEWS_SCOPE.md`.
- Calendário econômico oficial: reuniões e decisões do Copom e FOMC, além das divulgações do BLS via ICS; horários com fuso de origem e conversão para Brasília, com impacto heurístico explicitamente identificado.
- Contexto público Binance USD-M Futures e Binance Options; Cross Margin somente leitura e condicional; ponte local MetaTrader 5 read-only e importação CSV manual para IQ Option, Quotex e outras fontes. A análise técnica e guiada agora permite selecionar explicitamente Binance Spot, MT5 ou CSV e propaga a fonte escolhida sem fallback silencioso. MT5/CSV continuam informativos; propostas e paper trading permanecem restritos ao fluxo Binance Spot. Para IQ Option/Quotex, o uso é contexto direcional e propostas CALL/PUT permanecem bloqueadas sem payout, expiração, regra de liquidação e feed compatível. Consulte [instruções](docs/MANUAL_MARKET_DATA_IMPORT.md).
- Equipe hierárquica de sete papéis LLM em dois grupos de três, seguida obrigatoriamente pelo Gerente-Geral; roteamento por função para Gemini, Groq, SambaNova e OpenRouter Free, conforme chaves e disponibilidade configuradas.
- Chat persistente com o Gerente-Geral no painel inicial: histórico por conversa armazenado em tabela própria, autenticação pela sessão segura existente, roteamento para o provedor configurado e identificação do provedor/modelo na resposta. O gerente recebe contexto somente leitura do snapshot persistido (projetos, tarefas, agentes, aprovações, memória e três previsões recentes), identificado como dado histórico e não tempo real. O chat não possui ferramentas para alterar sistemas externos nem executar operações; não utiliza automaticamente a assinatura ChatGPT do CEO.
- Validador determinístico independente recalcula SMA20, SMA50, RSI14, suporte/resistência, volume relativo, spread, profundidade e atualidade das fontes. Revisor Cético e Síntese usam gates estruturados; qualquer falha, inconclusão ou divergência bloqueia proposta e força `sem_entrada`.
- Gemini usa `gemini-3.5-flash-lite` por padrão; o Google restringiu o acesso aos modelos 2.5 para projetos que já os utilizavam e recomenda 3.5 Flash-Lite ou 3.8 Flash para novos projetos. Falhas HTTP 401/402/403/404 e erros transitórios elegíveis acionam o fallback OpenRouter Free, sem ativar cobrança.
- Backtest histórico SMA20/SMA50 long-only com taxas, slippage e spread explícitos, curva de patrimônio, drawdown e benchmark buy-and-hold. Walk-forward expanding-window seleciona parâmetros por mediana e estabilidade de validações internas anteriores e avalia blocos OOS externos posteriores; a grade SMA é pequena, o limite atual é 999 candles fechados e a validação interna reduz a dependência de um único retorno, mas ainda pode sobreajustar; a amostra segue limitada a 999 candles.
- Central de Corretoras com verificação on-demand de feeds públicos Spot/Futures/Options e distinção explícita entre disponibilidade pontual, último uso histórico e conectores CSV/MT5 não conectados; sizing e PnL incluem taxas, slippage e spread. Fechamento manual usa snapshot atual do livro Spot; monitor automático usa snapshot próximo ao candle gatilho (-5s/+30s) e registra fallback para spread de entrada quando atrasado ou indisponível. Binance depth não fornece histórico bid-ask do instante do gatilho.
- Diário de previsões com avaliação 1h/4h/12h/24h e resumo por ativo/timeframe/fonte/regime/direção/horizonte. Acurácia e retornos médios/medianos ficam ocultos abaixo de n=30; grupos n≥30 exibem IC95% Wilson; n≥100 continua descritivo, não calibrado. Retornos são brutos, não PnL líquido.
- Consulta privada de conta Binance não está operacionalmente disponível: tentativa anterior retornou HTTP 451. Não contornar restrições nem configurar chave privada enquanto a elegibilidade não for esclarecida oficialmente.

## O que ainda não está validado ou implementado

- **Persistência em produção:** conexão PostgreSQL/Neon confirmada em 28/12/2026. O banco contém os registros-base do painel e o diário `public.market_forecasts`. Uma execução real de BTCUSDT/1h foi persistida com os sete papéis concluídos, validação independente aprovada (17 verificações, zero falhas), revisor e síntese liberados. A sincronização do snapshot local do navegador continua sendo uma verificação separada e não deve ser presumida apenas pela existência dos forecasts.
- A leitura privada de conta Binance depende de elegibilidade confirmada para conta/região. A interface não orienta criar ou inserir chaves antes dessa confirmação; não contornar HTTP 451. Se futuramente elegível, usar somente leitura e manter trade/saques desativados. O conector não envia ordens.
- A disponibilidade e a qualidade das fontes externas podem variar; falhas de notícias, macro ou livro de ofertas devem ser tratadas como dados ausentes, não como sinal de mercado.
- O calendário cobre Copom, FOMC e BLS, não todos os eventos globais; datas futuras do FOMC são provisórias, e as categorias de impacto são heurísticas editoriais da Central, não previsões de volatilidade.
- O backtest e walk-forward são simulações didáticas; a seleção de parâmetros pode sobreajustar, a amostra atual é limitada a 999 candles fechados e nenhum resultado comprova vantagem estatística ou lucro futuro.
- O ciclo de aprendizado registra hipóteses e avalia resultados descritivos; não treina automaticamente um modelo preditivo nem altera regras de operação. Intervalos de confiança não corrigem dependência temporal, viés de seleção ou mudanças de regime.
- As sete funções LLM são análises consultivas. Não possuem acesso a corretoras, contas privadas ou ferramentas de execução.
- **Execução LLM em produção:** validada em 28/12/2026 após correção de compactação do payload do Gerente-Geral. O ciclo concluiu 7/7 papéis e gravou o forecast no Neon. A validação comprova funcionamento do fluxo, não acurácia preditiva nem rentabilidade.
- Feeds e painéis de contexto de MT5, CSV, Futures, Options e Margin não equivalem a integrações operacionais completas. MT5 depende de ativação local; IQ Option/Quotex dependem de CSV. Margem, futuros e opções não possuem paper trading específico validado. A seleção explícita de fonte foi integrada na PR #122.
- Não existe execução de ordens financeiras.

## Entregas recentes integradas

- PR #127: Macro & Notícias institucionais.
- PR #128: provedor efetivo no painel de IA.
- PR #130: integridade do livro de ofertas.
- PR #131: gate de recompensa líquida no sizing.
- PR #132: custos da liquidação final refletidos na curva e no drawdown.
- PR #133: avisos da interface alinhados ao contexto macro/notícias e aos limites do paper trading.
- PR #135: curva completa do backtest e reconstrução auditável do drawdown.
- PR #136: validação de integridade OHLCV.
- PR #137: síntese estruturada dos sete papéis e propagação explícita da fonte.
- PR #138: spread no sizing e paper trading.
- PR #139: spread no backtest histórico.
- PR #141: walk-forward expanding-window com avaliação OOS.
- PR #142: resumo de desempenho de previsões com gate de amostra.
- PR #143: verificação on-demand e somente leitura dos feeds públicos Spot/Futures/Options; Margin não verificado sem credencial; MT5/CSV mostram somente histórico de uso.
- PR #144: timestamps de frescor Spot/Futures/Options; Spot stale quando última vela 1h está mais de 2h atrasada.
- PR #145: fechamento manual do paper trade consulta spread atual do livro Spot e registra proveniência; fallback explícito para spread de entrada se indisponível.
- PR #140 foi encerrada sem merge e substituída pela PR #141.

**Ação pendente para ativar a avaliação agendada:** adicionar `CENTRAL_CEO_TOKEN` em GitHub → Settings → Secrets and variables → Actions, com o mesmo valor do `CEO_TOKEN` do Render. Não envie o token pelo chat.

**Última publicação Render atualmente live:** deploy `dep-dcqgimnb9u1s73cnd250` (commit `f4faf28708f83ef7d12b0bb69d10a129d1d96289`), inclui PR #184. PRs #186 e #187 estão no deploy Render `dep-dcqgs07b9u1s73cobg80` (update_in_progress; build/startup e HTTP 200 observados); deploy duplicado `dep-dcqgs8ol691s73aa28n0` está queued. PR #188 não está nesse commit e aguarda novo deploy. AutoDeploy desligado.

**Última publicação Render:** deploy `dep-dcqgimnb9u1s73cnd250`, commit `f4faf28708f83ef7d12b0bb69d10a129d1d96289`, inclui PR #184. Build/deploy succeeded; logs confirmam `Application startup complete`, `/health` 200, `/` 200, `/api/session/status` 200 e `POST /api/paper/trades/monitor` 200. AutoDeploy desligado.

PR #144 integrada por squash em `0a415e2c362be7ec34d66fd6441c0b732e8fcc2c`; CI `52663297732` aprovado (398 testes); Publicada no Render no deploy `dep-dcq6qbd9el5s7381sd80`, commit `e608555675f2216ccb9aaae082c8d9ede40cf430`, `live`; logs confirmam inicialização, `GET /` HTTP 200 e `GET /health` HTTP 200. A Central de Corretoras agora mostra timestamps de feed e marca a última vela Spot como desatualizada quando passa de duas horas; Futures/Options exibem timestamps de suas fontes públicas.

## Documentação de operação

- [Matriz de integração por plataforma](docs/PLATFORM_INTEGRATION_MATRIX.md)
- [Escopo e limites da avaliação de previsões](docs/FORECAST_EVALUATION.md)
- [Roadmap](ROADMAP.md)
- [Pendências do CEO](docs/CEO_ACTIONS_PENDING.md)

**Limites permanentes:** não há execução de ordens financeiras reais; paper trading e backtests são simulações. Testes visuais/E2E do CEO permanecem adiados.