> **Continuidade — 01/01/2027, após PRs #230, #231 e #232; deploy Render confirmado.**
> - PR #230 integrada: fluxo padrão de análise reduzido a até três etapas sequenciais (Analista → Revisor Cético/Risco → Gerente-Geral), com orçamento progressivo de contexto, preservação dos vetores essenciais à auditoria e interrupção segura após falha obrigatória. Limite de quatro análises/dia NÃO foi implementado; não prometer essa quota. CI run #1009 (53011652986) concluído com sucesso.
> - PR #231 integrada: prioridade explícita para price action/estrutura de preço; extratores OHLC determinísticos para tendência, zonas S/R de 20 candles, consolidação, rompimento confirmado no fechamento, engulfing, doji e possíveis hammer/shooting-star. São heurísticas, não sinais isolados. Ausência de notícias ou dados opcionais não bloqueia sozinha uma análise. Oportunidades classificadas forte/moderada/incipiente; no-entry reservado a invalidação material, dados essenciais inválidos/obsoletos, estrutura não negociável ou R:R ruim. CI run #1018 (53025300950) success. Limites: engine inicial; clustering de pivôs, zonas multi-timeframe e validação OOS/calibração estatística continuam pendentes.
> - PR #232 integrada: símbolos FX compactos como EURUSD roteados para a ponte MT5 read-only; sem timeframe explícito, varre 15m/1h/4h/1d e consolida candles fechados. IQ Option/Quotex exigem plataforma explícita e CSV da própria plataforma; não substitui com Binance/MT5. Perfil de opções binárias centrado em candles, pavios, rejeição, consolidação, falsos rompimentos e alinhamento curto; volume de atividade não é chamado de volume financeiro centralizado. Não inventa CALL/PUT, expiração, payout ou probabilidade. CI run #1035 (53028100930) success: jobs unit-tests e web-e2e com conclusão success; etapa E2E foi skipped por ausência de alterações web. Portanto não contar como execução de E2E. PR #232 pede dados EURUSD frescos da ponte MT5 e CSVs reais para IQ/Quotex.
> - Render: serviço central-de-inteligencias-2vea (srv-dco4dr4ipgvc73e945r0), plano Free, branch main, AutoDeploy off. Deploy manual dep-dcrgb3ss728c73chhvj0 finalizou LIVE em 01/01/2027 01:47:28 UTC. Build concluído e logs mostraram GET /health HTTP 200. Variável MT5_BRIDGE_TOKEN consta na lista de env vars do serviço; valor nunca registrar no mapa/chat. Outras env vars diretas incluem CENTRAL_DATABASE_URL e CENTRAL_CREDENTIAL_ENCRYPTION_KEY.
> - Neon: projeto central-de-inteligencias. (summer-feather-93843327), branch production (br-falling-smoke-b6h6a632) READY. Isso comprova existência/estado da branch, mas não comprova que o Render usa essa mesma URL nem gravação integrada Render→Neon; validar vínculo e operação ponta a ponta.
> - MT5 local: usuário instalou Python 3.11.9 x64, copiou a ponte para C:\mt5_bridge, setup.bat chegou à mensagem final e py -3.11 init_config.py concluiu com “Configuração local criada”. .env e config.json existem; novo MT5_BRIDGE_TOKEN cadastrado no Render. Ainda falta abrir MT5, fazer login manual, executar run.bat e confirmar snapshots frescos chegando à Central. Token anterior exposto no chat deve ser considerado comprometido; usar somente o token regenerado e nunca compartilhá-lo.
> - Pendências de validação continuam: MT5 local ponta a ponta; relatório CEO autenticado; vínculo Render→Neon e gravação integrada; OKX autenticada por sessão CEO; Kraken/OKX live; leitura privada Binance somente se elegível regionalmente e após confirmar chave mestra efetiva; CSVs reais IQ/Quotex; validação estatística OOS e histórico; extensão Chrome real (atualizar/parear/testar) se ainda no escopo; testnet e revisão independente antes de qualquer execução real.
> - Segurança: execução financeira real continua desabilitada. Nenhuma ordem real enviada. Não contornar bloqueios regionais. Manter custo zero/Free e não cadastrar cartão.
>
> ---
>
> **Continuidade — 31/12/2026, após PR #224.**
> - PR #224 integrada por squash: merge commit `9e5a9e80feba01f3973c43a372877838acc066f4`. O Gerente-Geral agora executa análise de mercado diretamente pelo chat quando recebe um par explícito, sem obrigar o CEO a navegar pelo assistente guiado.
> - O parser aceita pares como `BNB/BRL`, `BNB BRL`, `BNB-BRL` e símbolos compactos como `BNBUSDT`; usa 1h como padrão e respeita timeframe/corretora explicitamente informados.
> - Roteamento automático tenta Binance Spot, OKX Spot e Kraken Spot em sequência, mantendo cada consulta isolada por venue e mostrando a fonte efetivamente utilizada. Não substitui o ativo nem combina candles/livros de corretoras diferentes.
> - A resposta no chat inclui preço de referência, SMA20/SMA50, RSI, volume relativo, taker-buy quando a fonte fornece, spread, profundidade, validação OHLC, estrutura de pivôs, rompimento, leitura do último candle, suporte/resistência e síntese dos sete papéis. O fluxo manual do Radar e da análise guiada permanece disponível.
> - Segurança: somente leitura pública e análise; nenhuma ordem real, paper trade ou ação financeira é iniciada pelo chat. Sem fonte utilizável, o Gerente informa indisponibilidade e não inventa dados.
> - CI final PR #224: run #984 / `52980007576` — 624 testes unitários aprovados e E2E Chromium aprovado. A primeira execução encontrou um falso parse da preposição “do” como símbolo; parser corrigido e regressões adicionadas antes da CI final.
> - Render: deploy manual `dep-dcr683mc6qcc738ka2jg` para o merge commit `9e5a9e80feba01f3973c43a372877838acc066f4` concluído LIVE. Logs confirmam Application startup complete, GET /health HTTP 200 e ausência de error/fatal na janela do deploy.
> - Pendência do CEO: validar visualmente o chat, testar o envio de uma solicitação real (por exemplo, BNB/BRL), conferir resultado/histórico e reportar qualquer falha. A validação autenticada do relatório e do vínculo Render→Neon continua pendente.
> - Nenhuma ordem real enviada; execução financeira real permanece desabilitada.
>
> ---
>
> **Continuidade — 31/12/2026, atualização após PRs #219, #221 e #222.**
> - PR #219 integrada: OKX Spot agora possui backtest histórico e walk-forward, com até 3.000 candles fechados, paginação, mapeamento nativo do símbolo e isolamento por venue. CI final run #968 / `52975108981`: 606 testes unitários e E2E Chromium aprovados. Render deploy `dep-dcr5orss728c73f5kmb0` ficou LIVE para esse commit.
> - PR #221 integrada: ponte local Windows segura portada para a main atual, com pareamento one-time, tokens armazenados como hash, fila persistente limitada, expiração/revogação, rotas autenticadas, cliente stdlib e painel Minhas Corretoras. Somente ping; sem credenciais/saldo Binance e sem ordens. CI run #971 / `52975843025`: 619 testes unitários e E2E Chromium aprovados. PRs antigas #212 e #220 fechadas como supersedidas.
> - PR #222 integrada: avaliador histórico agora cobre Binance Spot, Kraken Spot e OKX Spot usando candles 5m da própria origem; não há fallback entre venues. MT5, CSV IQ Option/Quotex e fontes desconhecidas ficam indisponíveis sem proxy cruzado. CI run #974 / `52976426833`: unit-tests success; E2E foi skipped porque a PR não alterou arquivos web. Render deploy `dep-dcr5svui0phs73cj3lm0`, commit `fbbcbc0a272dd8314377f7ff0f3fcb19c14c4d31`, status LIVE.
> - Render: `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` confirmado na lista de variáveis do serviço. Não registrar nem expor o valor. Serviço Free, branch main, autoDeploy off; deploy manual necessário após merges. Último deploy está LIVE.
> - Auditoria de previsões no Neon production: 11 registros; 3 avaliados e 8 pendentes na consulta. Os 3 avaliados são decisões SEM ENTRADA, portanto não sustentam acurácia direcional. A amostra é insuficiente para inferir rentabilidade/calibração.
> - Pendências que dependem do CEO: sessão autenticada para validar relatório e endpoint `/api/system/diagnostics` (incluindo vínculo Render→Neon); atualizar/parear extensão/cliente local num PC real e executar ping ponta a ponta; fornecer/autorizar acesso local ao MT5 e CSVs reais; testar conta privada Binance somente se elegível regionalmente. Não solicitar tokens ou credenciais no chat.
> - Limitações: E2E de interface não foi reexecutado na PR #222 (job skipped por não haver alteração web); a ponte #221 teve E2E aprovado. Nenhuma ordem real foi enviada; execução financeira continua desabilitada.
>
> ---
>
> **Continuidade — 30/12/2026, PR #202 em validação (não integrada):**
> - **Base verificada:** main em `aa4eda9574eed82ab6783aded7ccc1d224390632`; PR #201 já integrada em `beabdb87ae73c5e4f5ff08a3f096fb6577f49fb2`. PR #201 não deve ser reaberta nem seus testes repetidos sem mudança de código.
> - **PR #202 — evidência estatística e proveniência:** https://github.com/gs176814-sudo/-central-de-inteligencias/pull/202. Implementa score conservador da seleção walk-forward (mediana − 1,4826 × MAD dos retornos internos), gate de evidência OOS (<5 folds ou <30 trades = insuficiente), rótulo permanente descritivo/não validado, proveniência explícita do spread assumido e avaliação por origem estruturada.
> - **Correção de avaliação histórica:** fontes MT5/CSV e desconhecidas não podem usar Binance como proxy. Cada horizonte não suportado permanece pending até amadurecer e então recebe unavailable; fonte estruturada prevalece sobre rótulo humano. Legado só usa fallback quando o rótulo identifica Binance Spot explicitamente.
> - **Limite de dados documentado:** avaliador automático de candles só cobre Binance Spot. MT5/CSV ainda não persistem a série futura necessária para os horizontes 1h/4h/12h/24h; não marcar como suporte concluído.
> - **Testes novos adicionados (ainda aguardando CI no HEAD final):** gate de evidência OOS; spread como premissa não observada; seleção robusta contra candidato de retorno mediano instável; fonte estruturada divergente do rótulo; horizonte não amadurecido pendente; origem desconhecida não aciona Binance; fallback legado Binance preservado.
> - **Histórico de CI da PR #202:** run `52869354184` no HEAD intermediário `e94d303aef935d214a2ca2eb2ae71fa8ee6a8386` falhou em 2 assertions antigas que esperavam o texto anterior da mensagem de fonte não suportada; job web-e2e passou. Correção registrada no commit `c21d26fecb261f3d8e7756eba9a966f68d4aaba1`, atualizando o contrato do teste para a mensagem explícita de não uso de candles Binance como proxy. Run `52869469385` no HEAD `e47b24812b0bdf8aa2b00d1e134048219bf208ea` continuava em execução na última consulta, mas é anterior à correção. Run final `52869601359` no HEAD `c21d26fecb261f3d8e7756eba9a966f68d4aaba1` estava queued. Aguardar apenas esse run; não disparar execução manual duplicada.
> - **Workflow agendado de avaliação — ativação comprovada:** run `52866409489` (main, 30/12/2026) executou a chamada autenticada com secret presente; `checked=3`, `updated=1`, `scanned=8`, `pending=7` na janela atual, `cursor_persisted=true`, `errors=0`, `execution=disabled`. Relatório JSON/Markdown publicado no artifact `18289042551`. Isso substitui a pendência antiga de secret ausente; o secret não deve ser exibido nem alterado. Uma execução com 3 registros não prova backlog inteiro concluído; o cursor retoma em execuções futuras.
> - **Segurança:** mudanças somente de leitura/avaliação. `execution=disabled`; sem ordens, credenciais ou permissões financeiras alteradas.
>
> ---
>
> **Atualização de continuidade — 30/12/2026, PRs #199 e #200 integradas; deploy Render live:**
> - **PR #199 — gateway simulado e máquina de estados:** merge 4a33a295fdcc8ac25939c7d5ca11dbfa0cca5a02. Implementa fluxo simulado fail-closed, timeout pré/pós-submissão, fills parciais, cancelamento, reconciliação simulada e idempotência por ordem/evento. CI run 52841547322 aprovado no HEAD 749cfe95e46503feca8e2d9816f5dadecdc6c64c; 24 métodos de teste. Estado/auditoria continuam in-memory; sem adaptador de corretora, persistência durável, testnet ou ordem real.
> - **PR #200 — acessibilidade, responsividade, E2E e workflow de previsões:** merge 3671a2e68a9ec9543d435a992c91ebab8831421d. CI run 52842701981 aprovado: 490 testes unitários + 4 testes Chromium E2E. Cobertura inclui navegação por teclado/link de salto, navegação entre páginas e viewports desktop/mobile. Screenshots central-desktop.png e central-mobile.png no artefato central-web-visual-checks (ID 18279395442).
> - **Deploy Render:** dep-dcqnd7flot8c738sf81g, commit 3671a2e68a9ec9543d435a992c91ebab8831421d, status live. Logs confirmam startup, GET /health 200 e GET / 200. AutoDeploy permanece desligado.
> - **Workflow de avaliação automática:** agendado a cada 15 minutos e também manual (workflow_dispatch); no máximo 3 previsões por chamada, com cursor persistente, relatório JSON/Markdown e validação explícita de execution=disabled. Testes unitários verificam a configuração e o comportamento seguro.
> - **Secret ainda pendente:** o run agendado 52840883718 terminou sem erro, mas a etapa de avaliação foi ignorada porque CENTRAL_CEO_TOKEN não estava configurado no GitHub Actions. Render tem a variável CENTRAL_API_TOKEN cadastrada (valores não são exibidos). O CEO deve cadastrar em GitHub → Settings → Secrets and variables → Actions o secret CENTRAL_CEO_TOKEN com o mesmo valor do Render CENTRAL_API_TOKEN (mínimo 32 caracteres). Não compartilhar o valor no chat. Até isso ocorrer, a agenda não chama o endpoint.
> - **Limite da validação visual:** testes automatizados Chromium e capturas foram executados e inspecionados; aceite manual do CEO em dispositivo real continua distinto e não foi presumido. Nenhuma ação financeira real foi habilitada.
>
> ---
>
> **Espelho público para consulta — 30/12/2026.**
> Este arquivo é uma cópia de consulta do mapa mantido no repositório privado `gs176814-sudo/central-obsidian`.
> A fonte oficial permanece privada. Atualizações futuras do mapa devem ser refletidas neste espelho.

---
> **Atualização de continuidade — 30/12/2026, após PR #188; deploy pendente:**
> - **PR #170:** histórico de previsões paginado; interface carrega 50 por vez, API aceita até 500 por página e o resumo estatístico usa janela limitada aos 1.000 registros recentes. Merge `3abd5e667c6f8eccd758bda36c5a5c41069db652`; deploy Render registrado como live (`dep-dcqduf7lot8c7381mva0`).
> - **PR #171:** contrato de paginação, janela estatística e separação da avaliação histórica documentados. Merge `abcc278d46e97bb38c18cef4c48cc6e1f20f3a30`.
> - **PR #172:** cache de dependências Python adicionado ao CI. CI aprovado; merge `8ba8705cd83a28ab4811494302f22ac4b8e92807`. Alteração apenas de CI, sem necessidade de deploy de runtime.
> - **Espelho público de consulta:** `docs/MAPA_MENTAL_DA_CENTRAL.md` no repositório público `gs176814-sudo/-central-de-inteligencias`; a fonte canônica continua privada e o espelho é sincronizado após cada mudança relevante.
> - **Regra de sincronização:** após cada mudança relevante neste mapa, atualizar também o espelho público e verificar o link publicado.

---

> **Auditoria de continuidade do mapa — 30/12/2026, após PR #188; deploy pendente:**
> - Estado de referência confirmado: PRs #145 e #149–#188 integradas. PRs #179 e #182 alteram somente CI/testes e não exigem deploy; PR #183 foi encerrada sem merge como duplicata. PR #180 e PR #184 estão publicadas no Render `dep-dcqgimnb9u1s73cnd250` (`live`), commit `f4faf28708f83ef7d12b0bb69d10a129d1d96289`; build/deploy succeeded, `Application startup complete`, `GET /health` 200, `GET /` 200, `GET /api/session/status` 200 e `POST /api/paper/trades/monitor` 200. AutoDeploy permanece desligado.
> - **PR #173:** cursor persistente da avaliação de previsões, retomada após reload/restart, atualização condicional e escopo explícito de `pending`; integrada por squash em `70075de2f38e262340c7b9ecb70df3f694613528`. CI `52749070033` aprovado antes do merge; suíte completa executou 418 testes. Deploy manual `dep-dcqg51jl550s73bmv7ag` concluído como `live`; startup e HTTP básico verificados nos logs.
> - **Revisão final da PR #173:** os limites encontrados na revisão inicial foram corrigidos antes do merge: cursor agora fica persistido em `runtime_state`, a interface não mantém offset local, retomada sobrevive a reload/restart, atualização condicional protege contra sobrescrita concorrente e `pending_scope=current_scan_window` explicita que a contagem é da janela. Não tratar essa contagem como global.
> - PRs #150–#152 concluíram arquitetura da informação, reconciliação da matriz/roadmap e inventário estático das 12 páginas/rotas. PR #153 agrupou navegação; PRs #154–#159 adicionaram navegação contextual; PR #163 definiu Visão Geral como página inicial.
> - A validação manual visual/E2E do CEO permanece adiada por decisão explícita; é uma etapa de aceite posterior, não autorização para parar a engenharia nem evidência de conclusão funcional.
> - **PR #174 — Visão Geral/Gerente-Geral:** integrada por squash em `0ee70cde8eadcde78b5d9244ff808abce78d91f7`. O único chat persistente foi movido para a Visão Geral; Radar e análise guiada permanecem em página separada. CSS usa tokens de tema e altura compacta. Teste impede duplicação de IDs/formulários. CI aprovado no run `52750368116`.
> - **Auditoria dos sete papéis:** `central/agent_runtime.py` persiste o rótulo do grupo; a PR #175 agrupou os resultados em três blocos reais. A referência de estado continua sendo a última execução persistida, não monitoramento em tempo real.
> - **PR #175 — painéis dos sete papéis:** integrada por squash em `687bb8f31a3498b1a2919621c9a32bc8d06568be`. Os cartões são agrupados pelos rótulos reais do runtime (Grupo 1, Grupo 2 e Gerência-Geral), com contagem e estados vazios explícitos, sem fabricar agentes. Mantém provedor, modelo, latência e falha/fallback. CI aprovado no run `52751197682`.
> - **PR #176 — reorganização da Inteligência de Mercado:** integrada por squash em `c2a5f12820467ca36fe5e8439484c17ab85e5ad6`. Divide visualmente a página em Mercado, Derivativos, Fontes, Estudo, Contexto e Conta; adiciona cabeçalhos explicativos e preserva os dez painéis/IDs/rotas. Corrige o título de comunicados para não sugerir cobertura mundial de imprensa. CI aprovado no run `52751576590`.
> - **PR #177 — eficiência do CI:** integrada por squash em `1dcf383c0127220f52497b67ca05313493663f67`. Filtros de caminho executam a suíte Python em mudanças de código, testes, dependências, build ou no próprio workflow; alterações exclusivamente documentais não disparam a bateria. `workflow_dispatch` permite execução manual completa. CI do workflow aprovado no run `52752193379`.
> - **PR #178 — navegação mobile:** integrada por squash em `154d4ba2cecc22efbb3d9714691abf89c9b7b035`. Preserva rótulos dos sete grupos no menu horizontal em mobile/tablet, usa rolagem com snap e alvos de toque de 40–42 px; desktop permanece inalterado. IDs e destinos não mudam. CI run `52752587790` aprovado com 422 testes.
> - **PR #179 — seletor incremental de testes:** integrada por squash em `3984bc71be7e5694d244f694096d7217e2266141`. Seletor determinístico por diff executa módulos afetados e regressões de API; alterações transversais, workflow, dependências, servidor principal, arquivos auxiliares ou caminhos desconhecidos acionam suíte completa (fail-safe). `workflow_dispatch` mantém execução integral manual. CI run `52758523782` aprovou 432 testes em 4,371s. Sem mudança de runtime/deploy.
> - **Documentação da interface reconciliada:** `docs/CURRENT_SCREEN_ROUTE_INVENTORY.md` registra a localização real do chat, fluxo guiado, agrupamento dos sete papéis e navegação mobile; `docs/INFORMATION_ARCHITECTURE.md` separa implementação entregue de validação visual/E2E.
> - **PR #180 — seleção walk-forward por estabilidade interna:** integrada por squash em `6dd2efe6195c727cf01d59599afbf32f40a528fc`. A seleção usa mediana dos retornos em blocos internos sequenciais do treino, proporção de blocos positivos, drawdown mediano e trades; o bloco OOS externo permanece intocado. A UI exibe as métricas internas e o treino in-sample fica apenas descritivo. Teste novo comprova a seleção estável. CI `52758998383` aprovado: 433 testes, `OK`. O seletor retornou `FULL` porque a PR combinava código com `docs/BACKTESTING.md`; isso é seguro, mas gera oportunidade para ignorar caminhos documentais conhecidos em mudanças mistas.
> - **PR #181:** encerrada como duplicata da PR #180; nenhum código foi integrado por ela.
> - **PR #182 — otimização do seletor CI:** integrada em `c2cd9a2ce97712cdea6f8401f2f897bd7caa9852`. Ignora documentação em PRs mistas e direciona alterações no próprio seletor para seus testes dedicados. CI `52759765320` aprovou 12 testes em 0,001s; escopo confirmado no log: somente `test_ci_test_selection.py`. Sem mudança de runtime/deploy.
> - **PR #184 — provenance do spread na saída automática:** integrada em `4ca34c505ff092e61ef6f5cf2fee5c1710d32d7e`. Usa livro público Spot somente se o horário local de recebimento estiver entre -5s e +30s do fechamento do candle gatilho; fora da janela/falha usa spread de entrada com fallback registrado. Persiste timestamp, origem e defasagem; atualiza UI. CI `52761015620` aprovou 440 testes em 7,429s. Publicada no Render `dep-dcqgimnb9u1s73cnd250` (`live`), commit `f4faf28708f83ef7d12b0bb69d10a129d1d96289`; startup e smoke HTTP 200 confirmados. Paper trading apenas, sem ordens reais.
> - **PR #185 — avaliação periódica de previsões:** integrada em `cb359ed4ae5a6256d85702fb82456388e42c4902`. Workflow GitHub Actions a cada 15 minutos + execução manual; chama endpoint autenticado com limite 3 e cursor persistente; sem ordens. CI `52761854283` aprovou 440 testes em 3,893s. Também amplia o path filter do CI para qualquer `.github/workflows/**`, garantindo suíte completa em alterações de workflow. Ativação depende do secret Actions `CENTRAL_CEO_TOKEN` (mesmo valor de Render `CEO_TOKEN`); sem ele, o workflow emite aviso e não chama a API. Não altera runtime nem exige deploy.
> - **Ação externa pendente do CEO:** cadastrar o secret GitHub Actions `CENTRAL_CEO_TOKEN` com o mesmo valor do `CEO_TOKEN` configurado no Render. Não compartilhar o token no chat. Até isso ocorrer, a execução agendada não chama a API.
> - **Arquitetura multi-IA transversal:** requisito do CEO para atender projetos atuais e futuros, com ChatGPT como coordenador, distribuição especializada, auditoria independente e consolidação no mapa de cada projeto. Documento inicial criado em `00 - Central de Comando/Arquitetura Multi-IA Transversal.md` (commit `28a4eb1fbafac2fe54a06366a0018036c21cdf39`); os sete papéis internos da Central de Inteligências continuam sendo uma arquitetura específica do produto de trading.
> - Este mapa contém blocos históricos preservados de 29/12. Só os trechos explicitamente identificados como históricos devem ser usados para reconstruir estados antigos; não tratá-los como estado operacional atual.
> **Estado de continuidade — 30/12/2026, atualização após PR #160:** PR #145 integrada e publicada; PR #149 integrada e publicada (`0dbb4116e7e2e256d772214047c5462cb42b1ad2`, CI `52726189588` aprovado); PR #150 integrada (`5d253156a2d56584f66952fbb0aea59dee90bf54`); PR #151 integrada (`69fa10df41e5da65a15809449328b00872a880d6`); PR #152 integrada (`0fa492d48702339d43a8d27cb888f7f8dde1f044`); PR #153 integrada e publicada (`61f6dcf37437e36ee21cb5a0c30afb6748ec4796`).
>
> **PR #154 — Visão Geral:** integrada por squash em `c27c7d1b94962dae2a06b34bca2848636a037f6c`. A Visão Geral passou a ser centro de comando orientado ao mercado, com quatro atalhos funcionais para Mercado, Plataformas, Equipe de IA e Operações. Métricas internas foram mantidas separadas de métricas de mercado. Handler `data-page` preserva todos os seletores e sincroniza navegação ativa.
>
> **PR #155 — Mercado:** integrada por squash em `f77cc536a5e871c65aecf4b970978875f306b1d9`. Navegação contextual para nove painéis: Spot, Futures, Options, Margin, MT5, CSV, backtest, calendário e notícias.
>
> **PR #156 — Operações:** integrada por squash em `03c6076d3efe4093aa1c15cff295dca548762f7a`. Navegação contextual para propostas, paper trading/risco e auditoria; atalho para aprovações internas.
>
> **PR #157 — Equipe de IA:** integrada por squash em `686c7cccba586384608d36046802470b83e88675`. Navegação para últimas execuções e orquestração/provedores, com atalhos para cadastro de agentes, tarefas e projetos.
>
> **PR #158 — documentação:** integrada por squash em `2b15df6ed4ae86007a3287efc22ee1a59ebecd0f`. README, roadmap e inventário atualizados até PR #157.
>
> **PR #159 — Plataformas:** integrada por squash em `b4e226827e6c3bf7074f4cf669f27041bacafc43`. Navegação por âncoras para oito cartões: Binance Spot, Futures, Options, Cross Margin, MT5, IQ Option, Quotex e outras plataformas.
>
> **PR #160 — reconciliação documental:** integrada por squash em `9f2dc6776857b98a1f143adb5d37cce3aa82f5b0`. Corrigidos estados antigos das PRs #146–#148 (encerradas sem merge e substituídas pela #149), publicação da #143 e pendência específica de spread de saída após #145.
>
> **PR #161 — confirmação documental de publicação:** integrada por squash em `9cae54cefb64c6d4aebdd534e287ea539500f8fe`. README e roadmap registram deploy #159 como live e evidência de `GET /` HTTP 200.
>
> **PR #162 — regressões de linhagem de fonte:** integrada por squash em `9c24a331c2644381991f279c5d54a2165dc6b397`. CI run `52729804991` aprovado (406 testes): valida persistência de rótulo de fonte, separação estatística entre origens e bloqueio de avaliação cruzada. Corrigida também a descrição dos provedores de IA independentes na Visão Geral, preservando contrato de teste.
>
> **PR #163 — página inicial executiva:** integrada por squash em `ff2d6c27b5834a768ef8be17e80f1bd3b148b25d`. Visão Geral passa a ser a página ativa no carregamento; Gerente-Geral permanece no menu e ganha atalho destacado. CI run `52730027175` aprovado.
>
> **PR #164 — tipo de fonte persistido:** integrada por squash em `eba7f47ea93c0a5a762a58c9aa5b948db0aa730b`. Novas previsões persistem `market_data_source`; avaliação histórica usa esse tipo estruturado para MT5/CSV e preserva fallback para registros antigos pelo campo `source`. Painel mostra tipo e rótulo separadamente. CI run `52730133917` aprovado.
>
> **PR #165 — documentação de linhagem:** integrada por squash em `f83c2bd47b0c97ef9acda1680a886291b8be1362`. README, roadmap, inventário e documento de avaliação reconciliados; registros antigos sem `market_data_source` não são retroativamente preenchidos.
>
> **Render — deploy atual live:** `dep-dcqdnn8473hc73aojl30`, commit `eba7f47ea93c0a5a762a58c9aa5b948db0aa730b`, status `live`. Logs confirmam inicialização completa, `GET /` HTTP 200 e `GET /health` HTTP 200. AutoDeploy desligado.
>
> **PR #166 — confirmação documental do deploy:** integrada por squash em `8a296c77a1466a336edc2871c7a8199d14ac1f66`. README e roadmap agora registram o deploy #164 como live, com evidências de health e página principal.
>
> **PR #167 — amostra maior para backtest:** integrada por squash em `11d09ab37349653dd9dbeda7c43ef1342765ae84`. Backtest SMA e walk-forward aceitam até 999 candles fechados. A consulta pública Binance pede `limit=1000`, descarta a vela em formação e conserva até 999 fechados. Testes cobrem o limite, rejeição de 1000 candles fechados e ambos os caminhos; CI run `52730942744` aprovado.
>
> **PR #168 — metodologia de backtest:** integrada por squash em `a2e9b5ad4672243d4a5b81b59f836a55ade565e1`. Criado `docs/BACKTESTING.md` com premissas SMA20/SMA50, custos, execução no candle seguinte, walk-forward e limites estatísticos.
>
> **PR #169 — reconciliação final de backtest:** integrada por squash em `c2df8d64b991f5d03d0f2fcc13865cd12bac8125`. README/roadmap confirmam o deploy #167 como live; documento aponta o limite oficial de 1000 linhas da Binance Spot.
>
> **Render — deploy atual live:** `dep-dcqdq3flk1mc73auq8b0`, commit `11d09ab37349653dd9dbeda7c43ef1342765ae84`, status `live`. Logs confirmam startup completo, `GET /` HTTP 200 e `GET /health` HTTP 200. AutoDeploy desligado.
>
> **PR #170 — paginação do histórico:** integrada por squash em `3abd5e667c6f8eccd758bda36c5a5c41069db652`. Histórico de previsões agora usa `limit/offset`, ordenação estável, contagem total, `has_more` e botão “Carregar mais” de 50 registros. API aceita até 500 por página; métricas usam janela limitada aos 1.000 registros mais recentes. CI run `52732415474` aprovado.
>
> **PR #171 — documentação do histórico:** integrada por squash em `abcc278d46e97bb38c18cef4c48cc6e1f20f3a30`. Novo `docs/FORECAST_HISTORY.md` descreve contrato, paginação, janela estatística e separa avaliação automática (até 3 previsões por chamada, varredura recente limitada) da navegação do histórico.
>
> **PR #172 — cache de dependências CI:** integrada por squash em `8ba8705cd83a28ab4811494302f22ac4b8e92807`. `actions/setup-python` usa cache pip com chave de requirements/workflow; instalação prefere wheels binários e desativa checagem de versão. CI run `52732884633` aprovado. PR #172 altera apenas CI/documentação, sem novo deploy de runtime.
>
> **Render — deploy atual live:** `dep-dcqduf7lot8c7381mva0`, commit `3abd5e667c6f8eccd758bda36c5a5c41069db652`, status `live`. Logs confirmam startup, `GET /` HTTP 200 e `GET /health` HTTP 200. AutoDeploy desligado.
>
> **Pendências de engenharia ainda abertas:** avaliação automática processa até 3 previsões por chamada e varre os 500 registros mais recentes; ampliar o backlog exige cursor persistente/idempotência. Seleção walk-forward ainda pode sobreajustar; spread de saída automático não dispõe de histórico bid-ask sincronizado com o candle do gatilho. Não substituir essas lacunas por estimativas não verificáveis.
>
> **Validação manual:** testes visuais/E2E do CEO permanecem adiados. Nenhuma credencial, permissão, dado Neon ou execução financeira real foi alterada.
>
> **Render — publicação atual confirmada:** deploy `dep-dcqdkhp42hec73bctpf0`, commit `b4e226827e6c3bf7074f4cf669f27041bacafc43`, status `live`. Logs pós-deploy registram `GET /` HTTP 200 e URL primária disponível. AutoDeploy desligado. PR #160 é somente documentação e não exige novo deploy de runtime.
>
> **Estado da experiência:** navegação contextual adicionada às áreas principais; as 12 páginas e seus fluxos permanecem. Validação visual/E2E manual do CEO continua adiada. Não houve alteração de credenciais, permissões, dados Neon ou execução financeira real.
>
> **Próxima prioridade:** revisar os fluxos restantes com foco em integridade de fonte nos históricos/relatórios e melhorar a hierarquia interna dos painéis, sem ativar ordens reais nem alterar integrações sem evidência.

# Mapa mental interno de engenharia — Central de Inteligências

> **Destinatário e uso:** ChatGPT responsável por coordenar o desenvolvimento, arquitetura e continuidade do projeto.
> **Não é destinado ao Gerente-Geral de IA que existe dentro da aplicação.**
> **Revisão de varredura:** 29/12/2026, após PRs #115, #116, #118 e #120.
> **Fonte oficial deste mapa:** este arquivo no repositório `gs176814-sudo/central-obsidian`.

## Separação obrigatória

- Este mapa é a referência estratégica de engenharia do ChatGPT: arquitetura, dependências, riscos, prioridades, decisões, estado comprovado e pendências.
- O Gerente-Geral da aplicação é um dos sete papéis do produto e possui contexto/memória próprios.
- A memória persistente da aplicação no Neon não substitui este mapa.
- Não inserir este mapa no prompt ou na memória do Gerente-Geral da aplicação.
- CEO decide e aprova; ChatGPT coordena análise, arquitetura, implementação, testes e acompanhamento.
- Distinguir sempre: planejado, implementado, integrado, implantado e validado funcionalmente.
- Consultar este arquivo no início de cada nova sessão técnica e atualizá-lo depois de mudanças relevantes verificadas. Isso é sincronização operacional por turnos, não atualização automática em segundo plano.

## Mapa mental

```mermaid
mindmap
  root((MAPA INTERNO DE ENGENHARIA))
    Governança
      CEO decide e aprova
      ChatGPT coordena engenharia
      Evidência antes de concluir
      Sem custos ou upgrades
      Execução financeira real desabilitada
    Produto
      Inteligência de mercado multi-plataforma
      Análise e sinais manuais
      Propostas sujeitas à aprovação
      Paper trading
      Não é chatbot genérico
    Inteligência
      Macro e notícias
      Analista técnico e price action
      Volume e liquidez
      Gestão de risco
      Revisor cético
      Síntese e relatórios
      Gerente-Geral da aplicação
      Ciclo determinístico de sete papéis
    Dados
      OHLCV e candles fechados
      HH HL LH LL e pivôs
      Rompimentos por fechamento
      Suporte e resistência
      Volume spread e profundidade
      Fonte e timestamp
      Frescor e integridade
      Histórico e amostra estatística
    Plataformas
      Binance Spot público
      Binance Futures contexto público
      Binance Options dados públicos
      Cross Margin leitura condicional
      MT5 ponte local read-only
      IQ Option CSV
      Quotex CSV
    Operações
      Gates de dados
      Gates de risco
      Proposta hash e validade
      Aprovação CEO vinculada
      Revalidação e uso único
      Paper trade
      Auditoria
      PnL líquido e custos
      Execução real desabilitada
    Infraestrutura
      FastAPI e dashboard
      Render Free
      Neon PostgreSQL
      GitHub CI e PRs
      Chat persistente
      Memória persistente
      Sessão CEO
    Segurança
      Segredos fora do código
      Privilégio mínimo
      Sem contornar bloqueios
      Legado de ordens isolado
      Idempotência e concorrência
      Dados obsoletos bloqueiam proposta
    Validação
      369 testes CI aprovados no PR #127
      Deploy Render da versão anterior live; atualização pendente
      Health check
      Logs
      Teste funcional do CEO pendente
      Métricas ainda imaturas
    Backlog
      Validar sessão chat e memória
      Revisar sizing e slippage
      Validar proposta para paper trade
      Auditar sincronização do snapshot
      Evoluir volume e liquidez
      Atualizar documentação divergente
      Revisar código legado
      Melhorar UX mobile
      Validar MT5 opcional
      Sync Obsidian Android
```

## 1. Missão, produto e fluxo

Plataforma especializada em inteligência de mercado e trading multi-plataforma, não um chatbot genérico. Dois modos:
1. Análise e sinais para execução manual pelo CEO.
2. Propostas de operação que só avançam após aprovação explícita do CEO. Na fase atual, o avanço permitido é somente paper trading.

Fluxo esperado: selecionar plataforma/modo, ativo ou scan, timeframe e objetivo; coletar dados com fonte e timestamp; executar os seis especialistas e o Gerente-Geral; validar qualidade e risco; apresentar relatório, evidências, incertezas e invalidação; retornar SEM ENTRADA quando qualquer gate falhar. Aprovação não envia ordem real.

## 2. Arquitetura e componentes encontrados

| Camada | Arquivos/componentes | Responsabilidade observada |
|---|---|---|
| API e persistência | `central/server.py` | FastAPI, autenticação/sessão CEO, store, snapshots, auditoria, chat, memória, propostas, paper trades, forecasts e conectores |
| Interface | `central/web/index.html` | Dashboard responsivo, páginas/abas, fluxo guiado, radar, chat, propostas, simulações, auditoria e gráfico de candles |
| Runtime de agentes | `central/agent_runtime.py`, `central/analysis_workflow.py` | Orquestração hierárquica, compactação de contexto, chamadas e fallback de provedores |
| Validação independente | `central/agent_validation.py` | Recalcula indicadores e verifica unidades, timestamps, consistência e gates estruturados |
| Provedores | `central/ai_providers.py` | Roteamento por papel, compatibilidade de respostas e limites/fallbacks |
| Mercado | `central/market_intelligence.py` | Candles, indicadores, price action, livro de ofertas, spread e profundidade |
| Macro e notícias | `central/macro_intelligence.py`, `central/global_news.py` | BCB SGS 432/1/24363 (Selic, USD/BRL, IBC-Br), RSS institucional BCB/Fed/BCE, timestamps e frescor de 7/90 dias |
| Calendário | `central/economic_calendar.py` | Copom/BCB, FOMC e BLS; ICS/JSON, fusos; FOMC outubro/2027 é reunião de estratégia, sem decisão de taxa |
| Risco e simulação | `central/risk_engine.py`, `central/paper_trading.py`, `central/backtesting.py` | Dimensionamento long Spot, paper trades, custos e backtest SMA20/SMA50 |
| Propostas | `central/approval.py` e store/rotas em `central/server.py` | Modelo de aprovação, hash, validade e consumo; aprovação em memória isoladamente não é autorização de produção |
| Histórico | `central/forecast_journal.py`, `central/forecast_evaluation.py`, `central/learning_engine.py` | Diário de previsões, avaliação por horizontes e observações de aprendizado |
| Conectores | `central/binance_*.py`, `central/connectors.py`, `local/mt5_bridge/` | Dados públicos/condicionais, importação CSV e ponte MT5 read-only |
| Testes | `tests/` | 36 módulos de testes automatizados; CI do PR #127 passou com 369 testes |
| Deploy | `Dockerfile.central`, `render.yaml`, `.github/workflows/` | Container da Central, configuração Render e CI |

### Sete papéis de IA

1. Macro & Notícias.
2. Analista Técnico.
3. Volume & Liquidez.
4. Gestão de Risco.
5. Revisor Cético.
6. Síntese & Relatórios.
7. Gerente-Geral (orquestrador e camada executiva da aplicação).

Dois grupos de três especialistas alimentam a revisão/síntese e o Gerente-Geral. É um ciclo determinístico de sete papéis, não sete modelos autônomos independentes. O roteamento por papel suporta Groq, Gemini, SambaNova e OpenRouter Free; Cloudflare Workers AI aparece como opção adicional na documentação/configuração. A presença de credencial não prova que a chamada real esteja funcionando. É necessário teste pelo painel.

A validação multiagente de 28/12/2026 comprovou 7/7 papéis, 17 verificações independentes aprovadas e zero falhas em uma análise BTCUSDT/1h. Isso comprova o fluxo, não acurácia ou rentabilidade.

### Limite da análise visual

Há análise algorítmica de OHLCV, identificação de pivôs/HH-HL/LH-LL, rompimento por fechamento, corpo/pavio, compressão e renderização SVG de candles. O runtime recebe dados OHLCV compactados. Não há evidência de inspeção multimodal real da imagem do gráfico; não declarar visão computacional ou leitura visual humana do gráfico.

### Limite de volume e liquidez

O sistema possui volume de candle, spread, livro/profundidade quando a fonte oferece e contexto de Futures. Isso não equivale automaticamente a fluxo completo de negócios executados, agressão compradora/vendedora, footprint ou absorção comprovada. Hipóteses de absorção/rejeição devem continuar explicitamente rotuladas como hipóteses até haver dados adequados.

## 3. Integrações e limites

| Fonte | Estado | Limite / próxima validação |
|---|---|---|
| Binance Spot público | Implementado | Candles, cotação, indicadores e livro; monitorar frescor e disponibilidade |
| Binance USD-M Futures | Contexto público read-only | Mark/index, funding e open interest; não revela liquidez Spot nem exposição de conta |
| Binance Options | Contexto público read-only | Cadeia, mark, IV/Greeks; não calcula payoff completo nem envia ordens |
| Binance Cross Margin | Read-only condicional | Requer chave com permissão MARKET_DATA; não lê dívida/saldo/juros personalizados |
| Binance Spot conta privada | Bloqueado anteriormente por HTTP 451 | Não contornar; somente suporte oficial e elegibilidade |
| MetaTrader 5 | Ponte local read-only implementada | Depende de Windows, terminal conectado, token separado e execução manual do bridge; sem conta/posições/ordens |
| IQ Option | CSV manual implementado | Sem API pública oficial varejista confirmada; sem scraping, sessão ou senha |
| Quotex | CSV manual implementado | Sem API pública oficial varejista confirmada; sem automação de navegador ou ordens |
| Outras plataformas | Não avaliadas individualmente | API oficial, gratuita, permitida, dados verificáveis e privilégio mínimo |

MT5 envia candles fechados e bid/ask. O tick_volume não deve ser tratado como volume negociado real; liquidez fica parcial sem profundidade completa. IQ Option/Quotex exigem dados exportados pelo CEO. Para opções binárias/OTC, exigir feed e preço de liquidação da própria plataforma, payout, expiração e histórico/ticks; caso contrário, SEM ENTRADA/SEM AVALIAÇÃO.

## 4. Governança, risco e integridade

- Execução financeira real desabilitada; paper trading atual é Spot long-only.
- Propostas vinculadas a hash imutável, validade de até 10 minutos, uso único, revalidação e auditoria.
- Entrada, stop e alvo são server-owned no fluxo de criação de paper trade a partir de proposta aprovada.
- Revalidar cotação, livro, idade da fonte e drift antes do paper trade.
- Bloquear dados vencidos, preço inválido, divergência e risco excessivo.
- Distinguir retorno bruto de PnL líquido; revisar possível dupla contagem de taxa, slippage e spread no dimensionamento e no resultado.
- Drift de 0,20% é limite operacional inicial, ainda não calibrado estatisticamente.
- Diário de previsões avalia 1h/4h/12h/24h com candles de 5 minutos da fonte registrada. Retorno direcional bruto não é PnL líquido.
- Menos de 30 observações por horizonte é amostra insuficiente conforme documentação; mesmo acima disso, métrica é descritiva, não probabilidade calibrada.
- O backtest da Central é SMA20/SMA50 long-only demonstrativo; não prova vantagem nem rentabilidade.
- Os agentes são consultivos; não têm ferramentas de corretora nem autorização para executar ordens.
- Nenhuma chave, senha, token ou connection string deve ser incluída no mapa, frontend, commit ou conversa.

## 5. Varredura do repositório e documentação

### Repositório e separação do legado

- Repositório da aplicação: https://github.com/gs176814-sudo/-central-de-inteligencias
- Visibilidade confirmada na consulta: **público**.
- O container de produção usa `Dockerfile.central`, que copia somente a pasta `central/` e inicia `central.server:app`.
- A raiz ainda contém código legado de outro bot, incluindo `main.py`, `executor.py`, `config.py`, `crypto_bot.service` e módulos antigos. O arquivo `executor.py` contém chamadas CCXT de criação/cancelamento de ordens reais.
- A busca no código atual de `central/` não encontrou `order_send` nem `create_order`; o executor legado está fora do container da Central. **Não executar os arquivos legados como se fossem a Central.**
- A documentação de arquitetura também afirma que o executor legado permanece isolado e requer auditoria específica.
- A inspeção pontual de `config.py` e `.env.example` identificou variáveis de ambiente/placeholders, não valores de chaves expostos no trecho verificado. Isso não substitui varredura histórica integral de segredos. Como o repositório é público, qualquer segredo real que tenha sido commitado em qualquer momento deve ser considerado comprometido e rotacionado.
- `.gitignore` exclui `.env`, bancos locais e configuração local MT5; ainda assim, não presumir que isso apaga arquivos que já tenham entrado no histórico Git.

### Documentação que precisa ser reconciliada

- `ROADMAP.md` foi substituído por um roadmap atual da Central; o conteúdo antigo de julho/2026 foi preservado em `docs/LEGACY_ROADMAP_2026-07.md` para rastreabilidade. Não usar o documento legado como plano atual.
- `docs/CEO_ACTIONS_PENDING.md` e issue #29 foram reconciliadas até PR #171; após PR #172, este mapa registra a atualização e a PR #173 em CI falho/aberto. Manter todos os três alinhados.
- A tela `Dados, segurança e limites` em `central/web/index.html` contém texto de versão antigo que afirma que ainda não há APIs de IA nem corretoras, e marca corretoras como desativadas. Isso contradiz parcialmente os endpoints e painéis de dados públicos/CSV já existentes; atualizar os textos para descrever capacidades reais por nível, sem sugerir que execução esteja ativa.
- Correção de orientação sobre HTTP 451 e fonte padrão deve ser julgada pelo estado integrado atual: PR #149 define Binance Spot explicitamente como padrão e `source=auto` opt-in legado. Não orientar contorno de bloqueio nem solicitar credenciais no chat.
- A página inicial também afirma genericamente que corretoras ainda não estão conectadas, embora existam feeds públicos Binance, bridge MT5 e importação CSV. Substituir o aviso por status individual por plataforma e fonte.
- `docs/ARCHITECTURE_CENTRAL.md` descreve uma arquitetura futura que inclui adaptadores de execução; isso é intenção de longo prazo, não capacidade disponível hoje.
- Issue #34 permanece aberta como checklist de segurança para eventual execução real; não é autorização para implementá-la nem habilitar ordens.
- PR #111 fechada sem merge como redundante: a única expectativa de ordenação proposta já estava no main.
- README e `docs/PLATFORM_INTEGRATION_MATRIX.md` foram reconciliados após PR #122: seleção explícita Binance Spot/MT5/CSV integrada; mercados não Spot continuam limitados às capacidades documentadas.

## 6. Registro histórico de estado operacional — 29/12/2026

> **Histórico, não estado atual.** Use a fonte de verdade no cabeçalho deste mapa e a issue #29 para o estado de 30/12/2026. As informações abaixo foram preservadas para rastreabilidade.

### GitHub e CI

- Main atualizado: `8536d7b1b7d850e90aa9423ce6927afa4d92264b` (PR #127). O commit publicado no Render permanece anterior (`323991f20ca6928b5694ceb88b86e3b434a96e1a`) até o deploy manual da nova versão.
- CI do PR #127: run `52644313794`, conclusão `success`, 369 testes. Workflow pós-merge `52644538387` também concluiu com sucesso, 369 testes.
- A árvore continha 36 módulos `tests/test_*.py` na varredura anterior; CI do PR #120 passou com 357 testes. Não executar novos testes nesta etapa por decisão do CEO.
- PR #127 integrada por squash. PRs #124–#126 foram encerradas como tentativas substituídas; PR #111 foi fechada como redundante. PR #122 já integrou a seleção explícita de fonte.
- Histórico recente também contém uma execução de CI que falhou antes da execução final bem-sucedida; o estado de referência é o run de sucesso no HEAD atual.

### Render

- Serviço: https://central-de-inteligencias-2vea.onrender.com
- Dashboard: https://dashboard.render.com/web/srv-dco4dr4ipgvc73e945r0
- Serviço `srv-dco4dr4ipgvc73e945r0`, plano Free, região Oregon, branch main, Dockerfile `./Dockerfile.central`, health check `/health`.
- AutoDeploy desligado (`autoDeploy=no`); deploy manual.
- Deploy atual: `dep-dcq3k9h42hec73ad2djg`, commit `63d6b0fa950c7a4eb628be36022a15c9105e5984`, status `live`; logs confirmaram GET / e GET /health HTTP 200. Workflow Python tests do commit main: run `52631671188`, success; workflow Pages: `52631671282`, success.
- Logs consultados mostraram requisições repetidas `GET /health` com HTTP 200; consulta de warnings/erros no intervalo consultado retornou vazia.
- Limite importante: `/health` é sonda rápida e não consulta o banco. A confirmação do banco exige diagnóstico autenticado (`/api/system/diagnostics`) e teste funcional.
- Plano Free pode suspender por inatividade e não oferece SLA/monitoramento 24/7.

### Neon — leitura somente, sem alteração de dados

- Projeto: `summer-feather-93843327`; branch de produção consultada: `br-falling-smoke-b6h6a632`; banco `neondb`.
- PostgreSQL 18; região `aws-sa-east-1` (São Paulo). O serviço Render está em Oregon: há distância regional e possível latência a medir, sem migrar nada antes de medir.
- Tabelas de aplicação observadas: `assistant_memory_documents`, `assistant_memory_events`, `audit_log`, `learning_observations`, `manager_chat_messages`, `manual_market_snapshots`, `market_forecasts`, `mt5_market_snapshots`, `paper_trades`, `records`, `snapshot_meta`, `trade_proposals`.
- Contagens obtidas por SELECT somente leitura em 29/12:
  - `records`: 9
  - `snapshot_meta`: 1
  - `market_forecasts`: 6
  - `manager_chat_messages`: 8
  - `paper_trades`: 0
  - `trade_proposals`: 0
  - `assistant_memory_documents`: 9
  - `assistant_memory_events`: 9
  - `audit_log`: 15
- Nenhum registro foi criado, atualizado ou apagado nesta varredura.
- As 9 memórias e 9 eventos persistentes confirmam seed/gravação, mas ainda falta provar que uma resposta real do chat recupera e utiliza corretamente essas memórias.

### Entregas técnicas recentes

- PR #115: tema claro/escuro e quatro cores de destaque, com preferências persistidas no navegador.
- PR #116: página Central de Corretoras, com capacidades e status por plataforma; não cria conectores novos.
- PR #118: painel individual dos sete papéis baseado na última execução persistida; não é monitoramento em tempo real e não expõe chain-of-thought.
- PR #120: atalhos IQ Option/Quotex abrem importação CSV com plataforma pré-selecionada.
- PR #105: diagnósticos do Radar e lock transacional de inicialização Postgres.
- PR #106: análise de price action OHLCV e gráfico de candles.
- PR #107: normalização de respostas dos provedores sem vazamento de reasoning.
- PR #108: fechamento concorrente seguro de paper trade.
- PR #109: auditoria do ciclo de vida de paper trades.
- PR #110: timeline de auditoria CEO; CEO validou visualmente 13 eventos em 29/12.
- PR #112: vínculo de paper trade a proposta aprovada com hash, validade, revalidação, CAS e auditoria. Deploy live; rota ainda não foi exercitada com proposta válida. Atualmente há zero propostas e zero paper trades no Neon.
- PR #113: renovação deslizante de sessão e recuperação de 401; CI/deploy live; falta confirmação visual do CEO depois da correção.
- PR #114: memória persistente do assistente da aplicação, versionamento, eventos append-only, API autenticada e inclusão de até oito memórias no contexto do Gerente-Geral da aplicação. CI/deploy live; 9 documentos e 9 eventos no Neon; falta teste funcional da resposta do chat.
- PR #115, #116, #118 e #120: CI aprovado e deploy final live; validação visual/E2E do CEO permanece pendente e foi adiada.
- PR #117: aberta; propõe seleção explícita Binance Spot/MT5/CSV, sem fallback silencioso e com propostas/paper trading restritos ao fluxo Binance Spot. Não integrada.
- PR #111: fechada sem merge em 29/12, após verificar que a única alteração proposta (expectativa newest-first no teste de auditoria) já estava no main. Comentário de fechamento registrado na PR.
- App chat persiste mensagens; o contexto do snapshot é leitura histórica, não tempo real. A memória persistente é um sistema separado do snapshot e deste mapa.

## 7. Backlog técnico priorizado

### P0 — validação funcional, integridade e segurança

- [ ] CEO: abrir o site e confirmar sessão/login após PR #113; testar chat e painéis autenticados no celular.
- [ ] CEO: enviar pergunta de teste cuja resposta dependa de uma memória já gravada; confirmar que o Gerente-Geral da aplicação recupera o conteúdo correto sem inventar fatos.
- [ ] Engenharia: revisar sizing, taxa, spread e slippage no fluxo proposta → paper trade → fechamento → PnL, procurando dupla contagem e divergência de unidade.
- [ ] CEO/engenharia: validar PR #112 com proposta válida quando surgir oportunidade apropriada. Não fabricar trade nem abrir simulação sem necessidade; segunda tentativa deve ser rejeitada por uso único.
- [ ] CEO: conferir Radar e fluxo guiado na interface real; reportar erro/print se algo não aparecer.
- [ ] Engenharia: testar gates de dados vencidos, indisponíveis, inconsistentes, candle aberto, preço fora da faixa e divergência de fonte.
- [ ] CEO: exportar backup do painel antes de qualquer sincronização; comparar snapshot local e remoto, confirmar contagem/revisão, recarregar e validar novamente. Não substituir snapshot sem backup.
- [ ] Engenharia: teste ponta a ponta controlado envolvendo sessão, Neon, provedor de IA, sete papéis, persistência do forecast e auditoria. Não usar ordem real.
- [ ] Engenharia: fazer varredura histórica de segredos do repositório público e orientar rotação somente se algum segredo real for encontrado; não exibir valores no relatório.

### P1 — inteligência e evidência estatística

- [x] Macro & Notícias: baseline concluído na PR #127; BCB SGS (Selic, USD/BRL, IBC-Br), RSS institucional BCB/Fed/BCE, timestamps/frescor e contexto enviado aos sete papéis. Limites documentados: sem cobertura mundial de imprensa, séries macro quantitativas globais ou sentimento calibrado.
- [x] Calendário: Copom/BCB, FOMC e BLS integrados com fonte, horário/fuso e impacto heurístico identificado; corrigida a reunião de estratégia do FOMC em outubro/2027 para não ser tratada como decisão de juros. Manutenção de agenda continua sendo rotina, não pendência de implementação.
- [x] Volume & Liquidez: PR #187 distingue OHLCV Binance, `tick_volume` MT5 e Trade Tape; proíbe alegações de agressão sem lado/aggressor e timestamp verificáveis; livro de ofertas é liquidez passiva e absorção/rejeição são hipóteses. Teste de contrato do prompt passou no CI `52764202262`.
- [x] Analista Técnico: prompt e teste de contrato exigem pivôs confirmados e rompimentos somente no fechamento; conflitos e padrões não confirmados devem permanecer explícitos (PR #187, CI `52764202262`).
- [x] Definir avaliação por ativo, timeframe, regime, fonte e provedor de IA; PR #180 mantém separação train/validation/OOS e PR #186 separa grupos por provedor, mantendo `unknown` isolado.
- [ ] Não usar as seis previsões atuais como evidência de acurácia; aguardar amostra madura e intervalos de confiança.
- [ ] Radar: garantir que só mostre candidatos com dados frescos e gates aprovados; registrar motivo por símbolo quando indisponível.

### P2 — produto, documentação e operação

- [x] Reconciliar `ROADMAP.md` com o produto Central atual e separar/arquivar roadmap do bot legado (PRs #150–#151; legado preservado em `docs/LEGACY_ROADMAP_2026-07.md`).
- [x] Reconciliar `docs/CEO_ACTIONS_PENDING.md`, issue #29 e README com o estado técnico e as pendências manuais do CEO (reconciliações documentais até PR #172; revisar novamente após cada mudança relevante).
- [x] PR #111 encerrada sem merge como redundante após verificação do main.
- [ ] Medir latência Render Oregon ↔ Neon São Paulo e avaliar impacto; não migrar região sem evidência e aprovação.
- [ ] Melhorar fluxo guiado e UX mobile sem remover recursos existentes.
- [ ] Revisar e documentar isolamento do bot legado; nunca executar `main.py`, `executor.py` ou `crypto_bot.service` como parte da Central.
- [ ] Confirmar backups e procedimento de restauração do Neon; não presumir que retenção/branching substituem backup testado.
- [ ] Revisar limites de rate limit, fallback, quotas gratuitas e comportamento quando todos os provedores falham.
- [ ] Avaliar observabilidade/alertas sem serviço pago e sem prometer disponibilidade 24/7.

### P3 — integrações e futuro

- [ ] Validar ponte MT5 read-only quando o CEO configurar Windows/terminal.
- [ ] Manter IQ Option/Quotex via CSV até API oficial permitida e economicamente viável ser comprovada.
- [ ] Avaliar integrações adicionais somente com API oficial, custo R$ 0, dados verificáveis e privilégio mínimo.
- [ ] Backtests mais robustos, walk-forward e avaliação fora da amostra; a estratégia didática SMA20/SMA50 não é estratégia validada.
- [ ] Execução real somente em projeto futuro separado, com issue #34 como checklist inicial, revisão independente, testes sandbox, kill switch, reconciliação e autorização explícita do CEO. Não iniciar nem habilitar agora.
- [ ] Pagamentos/Pix somente depois que o núcleo estiver funcional; não iniciar agora.

## 8. Pendências do CEO

- [ ] Testar sessão, chat, memória e painéis no site, sem enviar credenciais ao ChatGPT.
- [ ] Testar Radar/fluxo guiado e compartilhar apenas resultado, mensagem de erro ou captura sem segredos.
- [ ] Fazer backup/exportação antes de validar sincronização do snapshot local com Neon.
- [ ] Configurar Easy Git e validar Obsidian Android ↔ GitHub; sincronização ainda não confirmada.
- [ ] MT5 é opcional e depende do PC Windows, terminal e configuração local.
- [ ] Binance privado: consultar suporte oficial sobre HTTP 451, se quiser acesso; nunca contornar bloqueio.
- [ ] IQ Option/Quotex: exportar CSV da própria plataforma apenas quando desejar analisar esses dados.

## 9. Regras de segurança para o trabalho técnico

- Não contratar serviços, mudar plano, adicionar cartão, aceitar cobrança ou alterar região sem autorização expressa.
- Não executar ordens financeiras reais; não habilitar permissões de negociação, saque, transferência ou margem.
- Não ler, copiar, imprimir ou solicitar segredos no chat.
- Não executar código legado da raiz como se fosse o backend da Central.
- Não alterar dados de produção para “testar”; usar testes isolados ou dados de demonstração.
- Não apagar, recriar ou migrar tabelas/snapshots sem backup e autorização.
- Mudanças de código devem ocorrer em branch/PR isolada, com diff revisado, testes, CI e deploy confirmado.
- A aprovação administrativa registrada no painel não é autorização técnica para enviar ordem.
- Se fonte ou provedor falhar, sinalizar indisponibilidade; não fabricar dados nem fazer fallback silencioso.




## Registro de trabalho — sessão 29/12/2026

- Mapa consultado antes de iniciar o trabalho; a fonte oficial é este arquivo.
- Branch de produto criada: `feat/dashboard-appearance-preferences` no repositório da aplicação.
- PR #115 integrada: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/115
- Commit integrado na main: `91ab4abe7a5d7185b0d852d935d4f6c599d4ca1b`.
- Entregas em revisão: tema claro/escuro, quatro cores de destaque (azul, violeta, verde-azulado e âmbar), preferência salva no navegador e separada da sincronização Neon; atualização das informações de capacidade dos provedores e plataformas; correção do aviso genérico de corretoras desconectadas; testes estáticos adicionados.
- CI run `52628251020` passou (355 testes). PR #115 foi squash-merged. Render deploy `dep-dcq3alnlot8c73ev416g` está `live`; logs confirmam startup completo, `HEAD /` 200, `GET /` 200 e `/health` 200. A preferência visual ainda precisa de validação manual do CEO no navegador.
- Não houve alteração em dados do Neon, credenciais, configuração de corretoras ou execução financeira.
- Validação do deploy do catálogo: Render `dep-dcq3hj0473hc739nd2s0` ficou `live`; logs confirmam `GET /` 200 e `/health` 200 após o restart. Não houve alteração em dados operacionais ou credenciais.
- PR #118 integrada: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/118 — CI run `52631087008` passou. Merge commit `b028a801200f3fcc800cfbe2f788cec130cf6813`. Acrescenta painel de última execução persistida dos sete papéis, mostrando status, provedor, modelo, latência e fallback; usa somente GET autenticado do diário e explicita que não é monitoramento em tempo real. Deploy Render `dep-dcq3hj0473hc739nd2s0` foi validado `live`, com `GET /` 200 e `/health` 200. A validação manual de tema no navegador do CEO ainda está pendente.
- PR #119 foi fechada sem merge porque sua base ficou desatualizada após a integração da PR #118. Correção reaplicada sobre o HEAD atual em PR #120: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/120 — branch `fix/manual-csv-shortcuts-rebased`, HEAD `9ea4c89cdf51be19c09cb39298af00fecd1c5599`. CI run `52631472764` estava `queued` na última consulta. A correção faz os atalhos IQ Option/Quotex selecionarem a origem CSV correspondente.


- PR #116 integrada: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/116 — CI run `52628711172` passou; squash merge commit `82bece598f5a44ddf9533032d5b85c60227b0b64`. Adiciona página Central de Corretoras, cartões para Binance Spot/Futures/Options/Margin, MT5, IQ Option e Quotex, com status por capacidade e links aos painéis existentes. Não cria novas integrações nem libera operações. Render deploy `dep-dcq3c3flot8c73ev8iig` iniciou; aguardar status live e health checks.

- Próxima etapa depois da validação: Central de Corretoras como área de produto e reorganização do dashboard; em paralelo, desenhar o painel de sete agentes com estados reais do runtime. Não exibir status decorativo.

## 11. Auditoria de produto, interface e experiência do CEO — ampliada em 29/12/2026

Esta seção compara o que o usuário já pediu, o que a interface atual realmente apresenta e o que ainda falta. Não confundir responsividade básica com redesign completo, nem painel de cadastro com integração operacional.

### Requisitos explícitos recuperados das conversas

- O CEO não gostou do design atual e pediu mudança de design e inclusão de corretoras/plataformas.
- Dashboard profissional, com o chat do Gerente-Geral na tela inicial.
- Área visual que mostre os sete agentes, com estados e atividade, não apenas texto descrevendo os grupos.
- Gráficos e painéis operacionais mais claros.
- Navegação e organização dos módulos melhores.
- Uso adequado em celular e computador.
- Tema claro e possibilidade de mudar cores fazem parte dos itens que o CEO acabou de apontar como ausentes e devem entrar no escopo de redesign.
- Manter a Central como plataforma de inteligência de mercado/trading, não transformá-la em chatbot genérico.
- Corretoras/plataformas-alvo mencionadas: Binance Spot, Futures, Options e Margin; MetaTrader 5; IQ Option; Quotex; avaliar outras integrações oficiais viáveis.
- Distinguir sempre: seleção visual da plataforma, feed de dados, leitura de conta, paper trading e execução real. Um item em um menu não significa integração completa.
- Execução real continua proibida nesta fase. O desejo futuro de automação só poderá ser avaliado depois de segurança, validação e autorização expressa.

### Requisitos históricos adicionais recuperados das conversas

- O produto deve ser um sistema funcional de colaboração e gestão de inteligências, não apenas um dashboard visual ou chatbot: backend, banco, agentes, histórico, segurança, auditoria, aprovações e expansão.
- Módulos explicitamente pedidos ao longo do projeto: painel executivo; cadastro, gestão e distribuição de agentes; comunicação entre agentes; debates e contraposições; memória compartilhada; projetos; atividades/tarefas; aprovações; relatórios; histórico de decisões; integrações externas; inteligência de mercado; gestão financeira e operacional.
- O CEO deve poder comparar análises, visualizar divergências, exigir contrapontos e receber consolidação com justificativas; não basta mostrar respostas isoladas.
- A arquitetura original deveria operar pelo navegador em computador e celular, com experiência intuitiva e profissional, evitando exigir terminal ou instalações para o uso comum. A ponte MT5 atual depende de Windows/terminal e, portanto, é uma exceção técnica que precisa ser tratada como opcional ou substituída futuramente por uma integração browser/cloud oficial permitida.
- Modelos inicialmente mencionados pelo CEO incluíam Gemini, Claude e outros; o produto atual tem roteamento técnico por provedores específicos. Não declarar Claude integrado sem implementação e teste reais.
- A exigência de orçamento R$ 0,00, sem cartão, plano pago ou serviço pago, permanece obrigatória.
- Operações externas e financeiras exigem aprovação específica do CEO. A fase atual permanece sem execução financeira real, mesmo que o conceito futuro preveja operações preparadas para aprovação.

### Auditoria do escopo funcional além do trading

| Capacidade do produto | Estado observado | Lacuna a fechar |
|---|---|---|
| Gestão e distribuição de agentes | Cadastro local e ciclo determinístico de sete papéis existem | Painel único de gestão, distribuição, saúde e execução real por papel; separar agentes de cadastro manual |
| Comunicação entre agentes | Orquestração transmite contexto estruturado no ciclo | Não há evidência de sala de debate persistente ou troca livre entre agentes; desenhar debate controlado, com rastreabilidade e limites |
| Debates e contraposições | Revisor Cético e síntese exercem contraponto no workflow | Mostrar divergências e evidências em formato executivo; não expor chain-of-thought |
| Comparação de análises | Comparação entre leituras pode ocorrer no relatório consolidado | Falta uma tela/visão dedicada para comparar pareceres, cenários, fontes, confiança e invalidação |
| Memória compartilhada | Memória persistente da aplicação no Neon e notas locais | Testar recuperação real no chat, governança, origem, versão e separação de memórias |
| Projetos e tarefas | CRUD local e snapshot persistido existem | Verificar fluxo completo, atribuição a agentes, estados, dependências, execução e histórico |
| Aprovações | Aprovações locais genéricas e aprovação de proposta de trading existem | Unificar aprovações por escopo/risco, mantendo separação entre tarefas internas e propostas financeiras |
| Relatórios e histórico de decisões | Chat, forecasts, propostas e trilha de auditoria existem | Relatório executivo exportável, timeline consolidada e comparação de decisões versus resultado |
| Gestão financeira e operacional | Paper trading e sizing parcial existem | Falta painel de risco consolidado, exposição por plataforma, custos, limites, orçamento de operação e reconciliação simulada |
| Integrações externas | Algumas fontes de mercado e provedores estão conectados | Catálogo, saúde, permissões, limites, cobertura e monitoramento de cada integração |

### Estado visual comprovado no código atual

| Requisito | Estado encontrado | Conclusão |
|---|---|---|
| Tema claro | PR #115 adicionou seletor claro/escuro e tokens de aparência | Implementado no código; validação visual pelo CEO pendente |
| Tema escuro | PR #115 adicionou seletor claro/escuro | Implementado no código; validação visual pendente |
| Troca de cor/acento | PR #115 oferece quatro cores de destaque | Implementado no código; validação visual pendente |
| Preferência de aparência persistente | PR #115 persiste preferências no navegador | Implementado no código; validar após recarga posteriormente |
| Dashboard profissional | Há cards, tabelas, avisos e painéis funcionais, mas o visual é uma interface técnica simples | Existe base; redesign solicitado pendente |
| Página inicial e Gerente-Geral | PR #163 define Visão Geral como página inicial; PR #174 incorpora o único chat persistente à própria tela inicial e mantém Radar/análise guiada separados | Implementado no código; validação visual/E2E manual pelo CEO permanece pendente |
| Área visual dos sete agentes | PR #118 implementa cartões individuais; PR #175 agrupa os resultados pelos três estágios reais do runtime e mostra estados vazios sem fabricar atividade | Implementado no código; não é monitoramento em tempo real; validação visual pendente |
| Cadastro de agentes | Tela separada permite cadastro manual; texto alerta que cadastro não significa integração | Não confundir com painel de agentes reais |
| Navegação | PR #153 agrupou os destinos; PRs #154–#159 adicionaram navegação contextual; PR #178 preservou grupos e alvos de toque em mobile/tablet | Melhorias implementadas; validação visual mobile/desktop ainda pendente |
| Responsividade | CSS tem breakpoints 900px e 560px | Existe responsividade básica; não comprova boa experiência completa em todos os aparelhos |
| Gráficos | Gráfico OHLCV de candles existe na área de análise | Implementado; falta integrar em painel executivo mais claro |
| Configurações de interface | PR #115 adiciona preferências de tema/acento persistidas; página Dados e Limites mantém controles técnicos | Preferências visuais implementadas; validar persistência e experiência visual no navegador |

### Estado real das corretoras e modalidades na interface

- PR #149 tornou Binance Spot a fonte padrão explícita em análise/agentes; `source=auto` permanece opt-in legado. MT5/CSV explicitamente selecionados não fazem fallback silencioso para Binance. A lacuna restante é unificar a seleção explícita de plataforma/mercado/ativo/timeframe no fluxo guiado, proposta e paper trade; o fluxo operacional continua limitado ao Spot validado.


O seletor do fluxo guiado no código atual habilita somente Binance Spot. MetaTrader 5 e IQ Option/Quotex aparecem desabilitados no seletor guiado, embora existam painéis separados para status MT5 e importação CSV. Futures, Options e Cross Margin têm painéis de contexto próprios, mas as opções correspondentes estão desabilitadas no seletor da análise guiada. Isso é uma diferença relevante entre ter endpoints/painéis isolados e oferecer uma operação multi-plataforma integrada.

| Plataforma/modalidade | Presença atual na interface | Capacidade comprovada | Trabalho faltante |
|---|---|---|---|
| Binance Spot | Selecionável no fluxo guiado e área de mercado | Dados públicos, análise multiagente e paper trading Spot long-only; leitura de conta privada bloqueada/condicional | Consolidar seleção da fonte, status de conexão, cobertura e experiência operacional |
| Binance USD-M Futures | Painel de contexto público; modalidade guiada desabilitada | Funding, basis e open interest em leitura pública | Integrar feed, modo, análise, risco e simulação próprios antes de liberar seleção guiada |
| Binance Options | Painel de cadeia/Greeks; modalidade guiada desabilitada | Dados públicos selecionados, sem payoff/ordens | Modelo de payoff, expiração, custos, risco e paper trading específico |
| Binance Cross Margin | Painel de contexto; modalidade guiada desabilitada | Elegibilidade/índice com chave MARKET_DATA | Somente evoluir se leitura adicional autorizada estiver disponível; modelar juros, dívida e margem antes de qualquer simulação |
| MetaTrader 5 | Painel de status da ponte; opção guiada desabilitada | Bridge local read-only para candles fechados e bid/ask | Ativação pelo CEO, feed validado, seletor guiado, mapeamento de símbolos/timeframes e teste end-to-end |
| IQ Option | Seletor de origem CSV em painel separado; opção guiada desabilitada | Importação manual de candles CSV | UX de fonte, validação, histórico, payout/expiração/liquidação e modelo específico antes de qualquer proposta |
| Quotex | Seletor de origem CSV em painel separado; opção guiada desabilitada | Importação manual de candles CSV | Mesmos gates; não automatizar conta nem contornar regras da plataforma |
| Outras corretoras | Não há catálogo ou seletor de corretoras adicionais | Não avaliado | Criar matriz de candidatos e só adicionar após API oficial, custo zero, permissões, cobertura, termos e testes |

### Redesign — escopo mínimo a construir

1. **Sistema visual:** criar tokens de tema e paletas; oferecer tema claro, escuro e preferência de cor/acento. Garantir contraste, legibilidade, estados de erro/alerta e gráficos coerentes. Persistir a preferência do usuário sem tocar em dados de trading.
2. **Dashboard inicial:** manter o Gerente-Geral acessível na primeira tela; organizar resumo do mercado, status das fontes, alertas, risco, propostas, paper trades e atividade. Não inventar métricas quando dados não existem.
3. **Painel dos sete agentes:** sete cartões/indicadores individuais com nome, papel, provedor/modelo efetivo, estado (aguardando, executando, concluído, falhou), latência e último resultado permitido. Exibir dependências entre os dois grupos e o Gerente-Geral. Não revelar chain-of-thought ou conteúdo interno privado; mostrar resumo auditável e motivo de indisponibilidade.
4. **Central de corretoras:** catálogo único com cartões e status por plataforma/mercado: não configurado, aguardando ponte/CSV, somente leitura, dados disponíveis, indisponível ou não suportado. Diferenciar Spot, margem, futuros, opções e instrumentos específicos.
5. **Fluxo guiado:** a plataforma escolhida determina apenas os mercados realmente validados. Não deixar opção visualmente selecionável se o backend não suporta a sequência completa; explicar por que está bloqueada.
6. **Painéis de mercado:** gráficos, timeframe, fonte, timestamp, frescor, spread, volume e profundidade quando disponíveis; mostrar claramente quando dados são parciais ou indisponíveis.
7. **Operações:** propostas, aprovações, paper trading, sizing, custos, PnL líquido, exposição, drawdown e auditoria em uma visão coerente; nunca misturar conta real com carteira simulada.
8. **Navegação:** reorganizar por áreas do produto: Visão Geral, Mercado, Corretoras, Equipe de IA, Estratégias/Backtest, Operações/Paper Trading, Histórico/Auditoria e Configurações. Evitar duplicidade entre Cadastro de Agentes e Equipe de IA.
9. **Mobile e desktop:** navegação apropriada a toque, tabelas com alternativas responsivas, cards sem overflow, formulários legíveis, gráfico utilizável e ações críticas com confirmação/feedback.
10. **Acessibilidade:** contraste, foco visível, navegação por teclado, labels, estados acessíveis e não depender apenas de cor para comunicar status.

### Backlog adicional de produto/UX

**Atualização:** PR #115 implementou tema/acento; PR #116 criou Central de Corretoras; PR #118 implementou painel dos sete papéis; PR #120 corrigiu atalhos CSV; PR #174 integrou o chat à Visão Geral; PR #175 agrupou os sete papéis; PR #176 reorganizou a Inteligência de Mercado; PR #178 melhorou a navegação mobile. O redesign completo e a validação manual mobile/desktop continuam separados.

#### P0 — requisito de produto e definição

- [x] Formalizar arquitetura de informação e mapa de telas (`docs/INFORMATION_ARCHITECTURE.md`, PR #150).
- [x] Inventariar páginas/rotas e reconciliar requisitos históricos de interface e plataformas (PRs #151–#152; inventário estático das 12 páginas/rotas).
- [ ] Definir o catálogo de corretoras/plataformas e a matriz de capacidade por mercado: dados, conta, análise, paper e execução (execução continua bloqueada).
- [ ] Não liberar no fluxo guiado opções cujo caminho de dados/análise/risco/paper ainda não esteja validado.

#### P1 — experiência e interface

- [x] Integrar o chat persistente do Gerente-Geral à Visão Geral sem duplicar formulário/IDs (PR #174). [ ] Concluir o redesign profissional do dashboard: hierarquia, resumo de mercado, alertas, risco e atividade com dados reais.
- [x] Implementar tema claro/escuro, quatro cores de destaque e persistência (PR #115; validação visual pendente).
- [x] Criar painel dos sete papéis com dados da última execução persistida, provedor, modelo e latência (PR #118; não é monitoramento em tempo real; validação visual pendente).
- [x] Criar página Central de Corretoras com capacidades e status por plataforma (PR #116; não representa integração nova).
- [x] Agrupar visualmente a navegação e adicionar atalhos contextuais sem remover destinos (PRs #153–#159); preservar os grupos em mobile/tablet (PR #178). [ ] Concluir a consolidação semântica das áreas e eliminar duplicidades entre gestão, cadastro, memória e tarefas.
- [x] Melhorar a navegação mobile/tablet mantendo rótulos de grupos e alvos de toque de 40–42 px (PR #178). [ ] Validar visualmente a experiência real em Android e desktop, incluindo gráficos, formulários, tabelas, overflow e acessibilidade.
- [ ] Unificar o contexto de seleção de corretora, mercado, ativo e timeframe entre radar, análise, proposta e paper trade.

#### P2 — expansão multi-plataforma

- [ ] Binance Futures: análise e paper trading próprios, somente após integrar dados e controles.
- [ ] Binance Options: payoff, risco, expiração, custos e simulação específicos.
- [ ] Binance Margin: avaliar dados de conta/juros/exposição permitidos; não liberar operação sem controles completos.
- [ ] MT5: concluir ativação da ponte local e integrar a seleção no fluxo guiado.
- [x] Corrigir atalhos IQ Option/Quotex para abrir importação CSV com origem pré-selecionada (PR #120). [ ] Validar UX depois; manter bloqueio de sinal acionável sem payout, expiração e liquidação.
- [ ] Avaliar outras corretoras por API oficial, disponibilidade no Brasil, mercados, custo e limites gratuitos.

## 12. Critérios de aceite do redesign e do catálogo de corretoras

Uma entrega de interface só pode ser marcada concluída após:
- [ ] Tema claro e escuro alternáveis e legíveis.
- [ ] Cor/acento alterável e preferência preservada após recarregar.
- [ ] Dashboard inicial apresenta Gerente-Geral, status de mercado e resumo operacional com dados reais ou estados vazios explícitos.
- [ ] Sete agentes identificados individualmente, com status vindo do runtime real, não dados decorativos.
- [ ] Catálogo mostra plataformas/mercados e seus níveis de integração verdadeiros.
- [ ] Nenhum mercado não suportado pode ser selecionado como se estivesse pronto.
- [ ] Navegação e formulários testados em largura mobile e desktop.
- [ ] Contraste, foco, mensagens de erro e estados de carregamento validados.
- [ ] Testes automatizados para preferências visuais e seleção de plataforma.
- [ ] CEO valida visualmente a experiência final no celular e no PC.

Uma integração de corretora só pode ser marcada concluída após documentação/API oficial revisada, fonte e timestamps, mapeamento de instrumentos, limites e termos, testes de falha, análise, risco, simulação, auditoria e validação funcional. Um cartão no dashboard ou uma opção no select não é integração.


## 10. Protocolo de manutenção do mapa

1. No início de cada sessão técnica, consultar este arquivo no GitHub e verificar HEAD/PRs atuais.
2. Revalidar estado por GitHub, CI, Render, Neon e testes pertinentes.
3. Mapear dependências e riscos antes de alterar código.
4. Implementar em branch/PR isolada; preservar dados e configurações.
5. Rodar testes pertinentes e revisar diff.
6. Integrar com CI aprovado e critérios de segurança satisfeitos.
7. Confirmar deploy live, health checks e logs.
8. Separar validação técnica de validação funcional do CEO.
9. Atualizar este mapa com evidências, links, hashes, contagens e pendências.
10. Nunca marcar [x] apenas por intenção, código escrito ou deploy iniciado.

**Regra de ouro:** este mapa é a bússola de engenharia do ChatGPT. A memória da aplicação é outro sistema, com outro destinatário e outra finalidade.

## 13. Catálogo único de testes e regra de execução — 30/12/2026

**Inventário da branch main após PR #188:** 36 módulos de teste e 445 métodos `test_*`. PR #186 acrescentou um teste de segmentação por provedor; PR #188 acrescentou quatro testes para gates do Radar.

**Confirmação operacional do CEO — 30/12/2026:** o ritmo de execução é contínuo: **trabalha → registra → trabalha → registra**. Cada bloco coerente concluído deve ser registrado aqui com arquivos/PR, SHA, testes escolhidos, resultado e evidência antes de avançar para a próxima frente. O mapa é o registro de continuidade; não interromper a execução para relatórios de progresso sem necessidade. Não repetir testes já aprovados para o mesmo SHA e comportamento: consultar a matriz, executar apenas o escopo afetado e ampliar somente quando a dependência técnica justificar.

### Protocolo obrigatório: trabalha → registra → trabalha → registra

1. Antes de editar, identificar arquivos, funções e contratos afetados e consultar este catálogo.
2. Mapear cada mudança para os testes existentes que já cobrem a lógica. Reutilizar/estender o caso existente quando ele cobre a mesma regra; criar novo teste somente para comportamento novo ou lacuna demonstrada.
3. Depois da alteração, executar primeiro o menor conjunto relevante (método/classe/módulo) e registrar imediatamente commit, comando, resultado e evidência.
4. Se o teste direcionado falhar, corrigir antes de ampliar a execução; não repetir testes aprovados sem mudança no código ou na hipótese testada.
5. Ampliar para módulos adjacentes quando houver interface/contrato compartilhado, autenticação, persistência, fonte de dados, estado global ou integração entre componentes afetados.
6. Executar a suíte completa antes de merge de mudanças de backend, schema, autenticação, runtime de agentes, risco, dados compartilhados ou quando o impacto não puder ser isolado.
7. Após CI completo aprovado no mesmo SHA, não rodar novamente a suíte completa apenas por ter ocorrido o merge. Verificar o status do CI já executado; repetir somente se o commit mudou, o CI falhou/cancelou, ou apareceu evidência de regressão.
8. Mudanças apenas documentais não exigem testes de runtime; mudanças apenas de workflow/CI exigem validar o próprio workflow, sem deploy da aplicação.
9. Deploy manual somente após CI aprovado quando o código de runtime mudar. Após publicar, verificar deploy e health; isso não substitui E2E manual.
10. Toda execução deve ser registrada no **Registro de execuções** abaixo. Não marcar teste como executado sem run ID/saída verificável.

### Comandos de referência

- Teste específico: `python -m unittest tests.test_<modulo>.Classe.test_nome`
- Módulo afetado: `python -m unittest tests.test_<modulo>`
- Suíte completa: usar exatamente o comando do workflow `.github/workflows/central-tests.yml` (não criar uma segunda bateria equivalente).
- Verificar workflow/CI: consultar o run associado ao SHA; não iniciar novo run se o existente já está em execução ou terminou com sucesso.

### Matriz de agrupamento dos módulos

### Matriz de seleção: qual teste rodar primeiro

| Tipo de alteração | Testes focados mínimos |
|---|---|
| Runtime de agentes/provedores | test_agent_runtime, test_ai_providers, test_agent_validation; incluir test_analysis_workflow se alterar coordenação |
| Chat/memória | test_manager_chat, test_assistant_memory, test_central_store |
| Banco, schema, store, concorrência | test_central_store e testes de API do recurso alterado |
| API de mercado/fonte de dados | test_market_api, test_market_intelligence e módulo específico da plataforma |
| Binance Spot/livro | test_market_intelligence, test_order_book, test_market_api; test_binance_account só se o conector de conta mudar |
| Futures/Margin/Options | módulo da modalidade alterada e test_market_api se a rota mudar |
| MT5/CSV | test_mt5_bridge ou test_manual_market_data; incluir test_market_api quando integrar o fluxo |
| Macro/notícias/calendário | test_macro_intelligence, test_global_news ou test_economic_calendar; incluir test_analysis_workflow se mudar o contexto dos agentes |
| Backtest/previsões | test_backtesting, test_forecast_evaluation, test_forecast_journal; incluir test_market_api/test_central_store se mudar persistência/rota |
| Risco/paper trading | test_risk_engine, test_sizing, test_paper_risk_api, test_paper_trading; incluir test_circuit_breakers ou test_take_profit conforme o componente |
| HTML/CSS/JS/navegação | test_central_web; incluir test_market_api só se o contrato/API também mudar |
| Núcleo/aprovações/permissões | test_central_core, test_central_store, test_market_api e testes do fluxo afetado |

Comandos focados:

~~~bash
python -m unittest tests.test_market_api -v
python -m unittest tests.test_central_store tests.test_market_api -v
~~~

- **Agentes, provedores e validação:** `test_agent_runtime.py`, `test_agent_validation.py`, `test_ai_providers.py`, `test_analysis_workflow.py`, `test_forecast_journal.py`.
- **Mercado, origem e conectores:** `test_market_intelligence.py`, `test_market_api.py`, `test_order_book.py`, `test_binance_account.py`, `test_binance_futures.py`, `test_binance_margin.py`, `test_binance_options.py`, `test_mt5_bridge.py`, `test_manual_market_data.py`.
- **Macro, notícias e calendário:** `test_macro_intelligence.py`, `test_global_news.py`, `test_economic_calendar.py`.
- **Previsões, avaliação e aprendizagem:** `test_forecast_evaluation.py`, `test_forecast_journal.py`, `test_learning_engine.py`, `test_attribution.py`.
- **Persistência, API, interface e memória:** `test_central_store.py`, `test_central_web.py`, `test_central_core.py`, `test_assistant_memory.py`, `test_manager_chat.py`.
- **Risco, simulação e proteção:** `test_risk_engine.py`, `test_paper_risk_api.py`, `test_paper_trading.py`, `test_sizing.py`, `test_circuit_breakers.py`, `test_take_profit.py`, `test_gate_alert.py`, `test_anomaly_alerts.py`.
- **Infraestrutura, seleção de CI e formatação:** `test_backtesting.py`, `test_ci_test_selection.py`, `test_log_format.py`.

### Relação completa dos casos existentes

### `tests/test_agent_runtime.py` — 29 testes
test_reports_unconfigured_without_secret · test_single_agent_uses_server_side_key · test_manager_payload_compacts_raw_audit_vectors_but_keeps_gate_results · test_large_snapshot_is_compacted_below_request_limit · test_transient_primary_failure_uses_openrouter_free · test_deprecated_model_404_uses_openrouter_free_fallback · test_non_transient_primary_failure_does_not_use_openrouter · test_http_413_has_specific_provider_message · test_provider_connection_check_verifies_live_call · test_provider_connection_check_reports_missing_key · test_provider_quota_headers_update_token_budget · test_generates_two_groups_of_three_and_manager_gate · test_extracts_text_from_openai_compatible_content_parts · test_rejects_malformed_provider_response_with_specific_reason · test_audit_inputs_are_forwarded_to_agent_context · test_groq_token_reset_duration_formats_are_parsed · test_daily_request_budget_blocks_when_rpd_is_exhausted · test_provider_pacer_waits_for_token_window_reset · test_primary_auth_or_payment_failure_uses_openrouter_free_fallback · test_sambanova_payment_required_is_openrouter_fallback_eligible · test_gemini_default_uses_current_flash_lite_model · test_trade_plan_requires_independent_validation_and_all_review_gates · test_trade_plan_accepts_valid_long_and_short_with_fresh_data · test_trade_plan_rejects_stale_local_observation · test_trade_plan_rejects_stale_candle_and_missing_timestamps · test_trade_plan_rejects_invalid_geometry_and_low_reward_ratio · test_manager_blocks_trade_plan_when_one_specialist_is_unavailable · test_retry_after_http_date_is_respected_and_rate_headers_are_captured · test_technical_agent_payload_receives_price_action_and_recent_ohlcv

### `tests/test_agent_validation.py` — 9 testes
test_valid_snapshot_passes_all_deterministic_checks · test_rejects_audit_windows_that_do_not_match_full_close_history · test_rejects_tampered_sma_and_rsi · test_rejects_inconsistent_spread_and_depth · test_rejects_stale_snapshot · test_future_macro_data_fails_closed · test_missing_audit_or_order_book_is_inconclusive · test_reviewer_gate_requires_explicit_clear_json · test_synthesis_gate_blocks_unresolved_divergence

### `tests/test_ai_providers.py` — 16 testes
test_role_routes_to_gemini_when_configured · test_general_manager_routes_to_groq_when_configured · test_risk_management_routes_to_gemini_when_configured · test_gemini_default_uses_current_free_tier_flash_lite · test_volume_and_liquidity_routes_to_gemini_when_configured · test_unconfigured_role_falls_back_to_groq · test_cloudflare_requires_account_id_as_well_as_token · test_recoverable_model_and_payment_http_errors_allow_free_fallback · test_compatible_call_normalizes_payload_and_never_returns_secret · test_response_text_accepts_plain_string_and_text_parts · test_response_text_ignores_reasoning_without_final_answer · test_response_text_rejects_non_text_content_parts · test_response_text_accepts_legacy_choice_text · test_response_text_accepts_object_output_text_and_refusal · test_response_text_skips_empty_choice_and_uses_next_visible_answer · test_response_text_diagnostics_describe_shape_without_leaking_reasoning

### `tests/test_analysis_workflow.py` — 7 testes
test_returns_seven_distinct_review_roles · test_does_not_claim_probability_or_enable_execution · test_marks_missing_macro_and_order_book_data · test_reports_official_macro_values_when_available · test_reports_official_news_when_macro_series_unavailable · test_reports_calendar_context_even_without_upcoming_events · test_reports_order_book_spread_and_depth_when_available

### `tests/test_anomaly_alerts.py` — 5 testes
test_volume_spike_is_never_announced · test_breakout_warning_is_never_announced · test_critical_while_active_wakes_the_loop_without_its_own_message · test_critical_while_halted_sends_one_compact_alert · test_emergency_wake_text_names_the_trigger

### `tests/test_assistant_memory.py` — 7 testes
test_memory_is_versioned_and_append_audited · test_memory_isolated_from_dashboard_snapshot_and_records · test_archived_memory_is_hidden_from_default_list · test_rejects_invalid_memory_keys_and_status · test_memory_api_requires_ceo_authentication · test_memory_api_saves_reads_and_exposes_version_history · test_memory_api_rejects_invalid_payload

### `tests/test_attribution.py` — 17 testes
test_bullish_leading_text · test_bearish_headwinds · test_mixed_and_empty_are_neutral · test_bull_and_bear_mentions_tally · test_action_maps_to_decision_agent · test_ml_gate_flags · test_small_sample_is_insufficient · test_under_target_is_accumulating · test_zero_spread_at_target_flags_review · test_positive_spread_at_target_contributes · test_spread_is_bull_avg_minus_bear_avg · test_decisive_hits_use_2pct_band · test_ml_gate_scores_only_gate_cycles · test_regime_split_records_aligned_move · test_calibration_buckets · test_corrupt_cross_symbol_rows_excluded · test_report_text_renders

### `tests/test_backtesting.py` — 15 testes
test_flat_series_has_no_trades_and_no_return · test_rising_market_enters_without_lookahead · test_rejects_invalid_costs_and_prices · test_walk_forward_accepts_999_candles_and_rejects_1000 · test_accepts_999_candles_and_rejects_1000 · test_final_liquidation_costs_are_included_in_drawdown_and_equity_curve · test_returns_complete_equity_curve_for_drawdown_audit · test_spread_reduces_net_return_and_is_reported · test_walk_forward_uses_expanding_train_and_later_test_windows · test_walk_forward_parameter_selection_does_not_see_future_test_data · test_walk_forward_selects_by_inner_validation_stability_not_full_train_return · test_walk_forward_requires_full_train_and_test_window · test_rejects_invalid_spread_assumption · test_rejects_inconsistent_ohlc_and_invalid_volume · test_rejects_unsorted_candles

### `tests/test_binance_account.py` — 4 testes
test_unconfigured_status · test_fetches_only_nonzero_balances · test_rejects_exchange_auth_failure · test_451_exposes_sanitized_exchange_reason

### `tests/test_binance_futures.py` — 7 testes
test_returns_mark_basis_funding_and_open_interest · test_negative_funding_identifies_shorts_paying_longs · test_one_failed_endpoint_returns_partial_context · test_invalid_mark_response_degrades_to_partial_when_open_interest_is_valid · test_both_endpoints_unavailable_raise_safe_error · test_rejects_invalid_symbol_before_network · test_non_finite_funding_rate_degrades_to_partial_context

### `tests/test_binance_margin.py` — 6 testes
test_returns_cross_margin_eligibility_and_price_index · test_non_marginable_pair_is_explicit_false_not_missing · test_pair_endpoint_failure_returns_partial_when_index_exists · test_rejects_invalid_symbol_before_network · test_requires_api_key_without_exposing_it · test_both_market_data_endpoints_unavailable_raise_safe_error

### `tests/test_binance_options.py` — 4 testes
test_returns_near_money_contracts_with_greeks_and_iv · test_index_failure_returns_partial_with_explicit_proxy_selection · test_rejects_invalid_underlying_before_network · test_catalog_failure_raises_safe_error

### `tests/test_central_core.py` — 6 testes
test_exact_scope_and_one_time_consumption · test_changed_quantity_cannot_reuse_approval · test_pending_and_rejected_requests_cannot_be_consumed · test_expired_request_cannot_be_approved · test_registry_rejects_duplicate_venues · test_live_submission_fails_closed_by_default

### `tests/test_central_store.py` — 52 testes
test_postgres_url_selects_postgres_backend · test_configured_store_prefers_database_url · test_persists_records_between_store_instances · test_in_memory_database_persists_between_connections · test_record_listing_supports_bounded_pagination · test_update_and_delete_are_scoped_to_resource · test_audit_log_records_mutations · test_crud_mutations_increment_snapshot_revision · test_stale_snapshot_cannot_overwrite_crud_mutations · test_rejects_unknown_resource · test_server_generated_id_cannot_be_overridden_by_record_data · test_allowed_resources_are_explicit · test_snapshot_round_trip_preserves_records_and_audits_replacement · test_stale_snapshot_revision_cannot_overwrite_newer_data · test_snapshot_rejects_duplicate_ids_without_replacing_existing_data · test_audit_events_support_newest_first_pagination_without_changing_default · test_paper_trade_lifecycle_is_recorded_in_audit_log · test_trade_proposals_persist_and_accept_only_one_terminal_decision · test_trade_proposals_reject_invalid_records_and_terminal_states · test_market_forecast_journal_persists_and_updates_without_touching_snapshot · test_market_forecast_history_supports_offset_pagination_and_total_count · test_market_forecast_history_can_be_ordered_oldest_first · test_runtime_state_persists_between_store_instances · test_market_forecast_update_is_guarded_by_expected_snapshot · test_market_forecast_rejects_invalid_kind_and_non_finite_json · test_manager_chat_routes_live_market_requests_to_guided_workflow · test_manager_chat_does_not_route_general_education_as_live_market_request · test_market_proposal_requires_ceo_decision_and_live_price_revalidation · test_private_api_responses_are_not_cacheable_and_have_security_headers · test_health_does_not_require_authentication · test_health_probe_does_not_wait_for_or_query_the_database · test_health_requires_server_authentication_secret · test_authenticated_system_diagnostics_pings_database · test_system_diagnostics_reports_database_failure_without_leaking_details · test_data_routes_reject_missing_or_invalid_token · test_oversized_request_body_is_rejected · test_api_pagination_and_limit_validation · test_snapshot_requires_authentication_and_round_trips · test_snapshot_rejects_duplicate_ids · test_web_interface_is_served_from_api_origin · test_authenticated_crud_and_audit · test_login_creates_secure_cookie_and_restores_authenticated_session · test_login_rejects_invalid_token_without_session_cookie · test_mt5_snapshots_upsert_latest_and_audit_without_unbounded_history · test_mt5_snapshot_rejects_out_of_order_older_data · test_manual_market_snapshots_upsert_per_venue_and_audit · test_manual_market_snapshot_rejects_out_of_order_import · test_manual_market_snapshot_rejects_older_candles_even_if_uploaded_later · test_paper_trade_api_requires_evidence_and_risk_then_persists_close · test_manual_close_returns_conflict_if_trade_changed_concurrently · test_authenticated_monitor_closes_virtual_trade_when_closed_candle_hits_target · test_monitor_requires_ceo_authentication

### `tests/test_central_web.py` — 31 testes
test_guided_radar_requires_freshness_and_liquidity_gates_and_reports_rejections · test_dashboard_is_standalone_and_portuguese · test_market_workspace_groups_panels_by_function_without_changing_routes · test_mobile_navigation_preserves_group_labels_and_touch_targets · test_overview_embeds_manager_chat_and_keeps_guided_workflow_separate · test_multi_agent_market_review_persists_forecast · test_external_execution_is_explicitly_disabled · test_core_workflows_are_present · test_cancel_keeps_local_data_but_keeps_backend_authenticated · test_expired_session_is_detected_and_reconnect_is_requested · test_paper_trade_ui_displays_entry_and_exit_spread_provenance · test_paper_trade_ui_displays_automatic_exit_spread_timing_provenance · test_connector_status_panel_is_explicit_about_live_and_historical_state · test_forecast_evaluation_uses_backend_persistent_cursor · test_forecast_history_shows_sample_gated_performance_summary · test_walk_forward_ui_calls_oos_endpoint_and_shows_folds · test_backtest_requires_and_passes_explicit_spread · test_paper_risk_and_manual_trade_include_quoted_spread · test_paper_trading_uses_restored_http_only_session_without_token · test_docker_entrypoint_forwards_termination_to_uvicorn · test_agent_status_uses_effective_provider_instead_of_hardcoding_groq · test_agent_execution_exposes_operational_status_not_internal_findings · test_no_remote_script_or_stylesheet_dependencies · test_paper_monitor_runs_every_minute_only_when_page_visible · test_appearance_preferences_support_light_dark_and_accent_palettes · test_integration_status_copy_matches_real_capabilities · test_broker_catalog_distinguishes_platform_capabilities_and_limits · test_agent_team_panel_reads_last_persisted_role_status · test_agent_runtime_panel_groups_roles_by_real_orchestration_stage · test_broker_catalog_selects_correct_manual_csv_venue · test_guided_analysis_uses_explicit_broker_and_manual_csv_source

### `tests/test_ci_test_selection.py` — 12 testes
test_changed_unit_module_adds_api_regression_suite · test_paper_trading_adds_store_and_api_regressions · test_dashboard_html_selects_dashboard_contract_tests · test_server_change_requires_full_suite · test_workflow_or_dependency_change_requires_full_suite · test_changed_test_module_runs_only_that_module · test_test_helper_change_requires_full_suite · test_unknown_or_unmapped_code_requires_full_suite · test_local_bridge_runs_bridge_and_api_regressions · test_documentation_does_not_force_full_suite_for_code_changes · test_selector_change_runs_its_dedicated_tests · test_dispatch_override_requires_full_suite

### `tests/test_circuit_breakers.py` — 19 testes
test_healthy_portfolio_proceeds · test_new_peak_updates_baseline · test_daily_loss_halts_and_persists · test_daily_loss_at_2_9_pct_does_not_halt · test_weekly_loss_halts_and_persists · test_new_iso_week_resets_baseline · test_consecutive_losses_halt · test_win_breaks_the_streak · test_drawdown_10pct_halves_sizing · test_recovery_restores_full_sizing · test_drawdown_20pct_halts · test_auto_start_suppressed_while_halted · test_auto_start_runs_when_not_halted · test_frozen_window_halts_without_a_watermark · test_trades_at_or_before_the_watermark_are_ignored · test_start_sets_the_watermark_to_the_newest_trade · test_breaker_check_after_start_proceeds · test_new_losses_after_start_still_halt · test_start_with_no_trades_does_not_crash

### `tests/test_economic_calendar.py` — 8 testes
test_parses_ics_with_timezone_and_folded_lines · test_parses_all_day_event · test_rejects_oversized_or_invalid_payload · test_impact_heuristic_is_explicit · test_policy_meetings_and_strategy_events_match_official_schedule · test_policy_events_have_sources_and_ids · test_calendar_filters_horizon_and_keeps_partial_sources · test_rejects_naive_now

### `tests/test_forecast_evaluation.py` — 15 testes
test_only_matured_horizons_are_selected · test_long_forecast_records_raw_and_directional_return · test_short_forecast_uses_inverse_directional_return · test_flat_price_is_neutral_not_a_directional_miss · test_no_entry_records_market_return_without_directional_hit · test_missing_candle_is_marked_unavailable_not_guessed · test_mixed_evaluated_and_unavailable_horizons_are_partial · test_missing_horizon_state_is_treated_as_pending · test_evaluator_does_not_fetch_before_any_horizon_matures · test_performance_summary_hides_accuracy_below_minimum_sample · test_performance_summary_groups_by_asset_timeframe_source_provider_regime_direction_and_horizon · test_performance_summary_does_not_count_unavailable_or_no_entry_as_directional · test_performance_summary_keeps_ai_providers_separate_for_same_market_group · test_performance_summary_keeps_sources_separate_for_same_market_group · test_non_binance_forecasts_are_not_evaluated_using_binance_proxy

### `tests/test_forecast_journal.py` — 10 testes
test_persists_provider_fallback_and_independent_gate_metadata · test_persists_exact_market_source_and_market_label · test_builds_complete_proposal_with_market_and_agent_audit · test_blocks_proposal_when_independent_validation_or_review_gates_are_missing · test_blocks_proposal_when_any_specialist_is_unavailable · test_blocks_proposal_when_manager_is_unavailable · test_records_sem_entrada_without_inventing_direction_or_levels · test_blocks_proposal_when_reference_price_or_timestamps_are_missing · test_still_records_sem_entrada_when_market_reference_data_is_missing · test_persists_manual_only_signal_without_upgrading_it_to_a_proposal

### `tests/test_gate_alert.py` — 5 testes
test_no_gate_no_alert · test_buy_gate_numbers_match_validated_barriers · test_sell_gate_flips_direction · test_gate_sends_alert_and_logs_event · test_hold_cycle_stays_silent

### `tests/test_global_news.py` — 4 testes
test_parses_rss_items · test_parses_atom_items · test_rejects_oversized_feed · test_global_reader_returns_partial_sources

### `tests/test_learning_engine.py` — 13 testes
test_create_valid_observation · test_rejects_invalid_observation · test_rejects_non_finite_reference_prices · test_rejects_non_finite_realized_prices · test_resolves_directional_outcome · test_equal_price_is_neutral_not_incorrect · test_neutral_observations_do_not_distort_directional_accuracy · test_resolved_observation_cannot_be_resolved_twice · test_summary_warns_about_small_sample · test_forecast_feedback_is_grouped_by_horizon_and_source · test_forecast_feedback_marks_small_samples_insufficient · test_trade_feedback_uses_only_matching_closed_symbol_and_interval · test_trade_feedback_empty_sample_is_explicit

### `tests/test_log_format.py` — 2 testes
test_no_source_uses_a_thousands_separator_in_percent_format · test_httpx_logger_has_its_own_warning_level

### `tests/test_macro_intelligence.py` — 5 testes
test_fetch_sgs_series_parses_official_values · test_rejects_future_sgs_observation · test_rejects_unknown_series · test_fetches_official_ibc_br_series · test_macro_snapshot_keeps_partial_data

### `tests/test_manager_chat.py` — 5 testes
test_chat_persists_user_and_manager_reply_without_changing_snapshot_revision · test_chat_history_is_isolated_by_conversation · test_chat_records_user_message_when_no_provider_is_configured · test_chat_requires_ceo_authentication · test_chat_validates_conversation_id_and_message_length

### `tests/test_manual_market_data.py` — 7 testes
test_parses_fresh_iq_option_csv · test_parses_semicolon_csv_with_decimal_comma · test_rejects_bad_ohlc_and_unsupported_columns · test_rejects_candle_spacing_that_does_not_match_timeframe · test_rejects_malformed_quoted_csv · test_rejects_too_few_rows_and_invalid_timestamp_timezone · test_marks_historical_manual_snapshot_stale

### `tests/test_market_api.py` — 46 testes
test_session_cookie_slides_forward_on_authenticated_activity · test_expired_session_cookie_is_rejected · test_automatic_monitor_uses_near_trigger_order_book_spread · test_manual_paper_close_uses_current_public_order_book_spread · test_manual_paper_close_falls_back_to_entry_spread_if_order_book_unavailable · test_approved_proposal_endpoint_creates_linked_paper_trade_once · test_approved_proposal_endpoint_rejects_modified_hash · test_manual_csv_import_and_market_analysis_fallback · test_manual_binary_options_feed_never_produces_an_entry_plan · test_manual_csv_forecast_is_evaluated_from_same_venue_candles · test_manual_csv_is_used_after_binance_and_mt5_are_unavailable · test_manual_csv_import_rejects_stale_data_and_bad_auth · test_mt5_bridge_requires_a_separate_configured_token · test_mt5_bridge_receives_allow_listed_market_snapshot · test_mt5_bridge_rejects_wrong_token_and_extra_account_fields · test_mt5_forecast_horizon_is_evaluated_from_local_closed_candles · test_mt5_technical_analysis_accepts_broker_suffix_symbols · test_mt5_snapshot_can_feed_multi_agent_review_when_binance_lacks_symbol · test_market_routes_require_ceo_authentication · test_market_analysis_route_uses_public_candle_pipeline · test_market_analysis_optional_liquidity_gate_returns_approved_freshness · test_integrated_report_route_consolidates_seven_roles · test_backtest_route_validates_and_runs_without_order_execution · test_walk_forward_route_passes_explicit_costs_and_windows · test_backtest_routes_reject_1000_closed_candles · test_connector_status_checks_public_feeds_without_private_margin_access · test_connector_status_marks_old_spot_candle_stale · test_connector_status_rejects_invalid_symbol_before_network_checks · test_llm_agent_route_passes_public_context_and_keeps_execution_disabled · test_post_agent_route_persists_forecast_and_get_lists_it · test_forecast_evaluation_route_updates_only_the_journal · test_evaluation_skips_newest_immature_forecasts_to_process_older_matured_one · test_forecast_evaluation_cursor_persists_and_reaches_records_beyond_first_500 · test_forecast_evaluation_route_requires_ceo_authentication · test_futures_context_route_is_public_data_only_and_authenticated · test_options_context_route_is_authenticated_and_read_only · test_margin_context_route_is_authenticated_and_read_only · test_market_forecast_history_endpoint_paginates_and_reports_total · test_market_forecast_history_requires_ceo_authentication · test_market_analysis_defaults_to_binance_spot_without_implicit_fallback · test_explicit_mt5_source_does_not_fall_back_to_binance · test_explicit_manual_csv_source_selects_exact_venue · test_explicit_manual_source_requires_valid_venue_and_source_mode · test_mt5_multi_agent_review_is_analysis_only_until_its_paper_workflow_exists · test_agent_review_route_passes_selected_manual_venue · test_analysis_only_source_persists_forecast_without_creating_proposal

### `tests/test_market_intelligence.py` — 18 testes
test_radar_data_gates_approve_fresh_snapshot_with_verified_spot_book · test_radar_data_gates_reject_stale_missing_or_inconsistent_market_data · test_validate_request_normalizes_symbol · test_accepts_maximum_closed_candle_limit_and_rejects_above_binance_api_limit · test_rejects_invalid_interval_and_limit · test_analysis_returns_traceable_read_only_result · test_wilder_rsi_handles_flat_and_one_directional_series · test_fetch_discards_open_candle_and_keeps_requested_closed_count · test_fetch_uses_binance_1000_row_cap_for_999_closed_candles · test_fetch_rejects_too_few_closed_candles · test_rejects_non_finite_candle_prices · test_rejects_non_finite_candle_volume · test_rejects_inconsistent_ohlc_ranges · test_rejects_non_chronological_or_duplicate_candles · test_rejects_invalid_candle_time_range · test_rejects_insufficient_candles · test_price_action_reports_structure_and_closed_candles_for_chart · test_price_action_requires_close_for_breakout

### `tests/test_mt5_bridge.py` — 4 testes
test_collect_snapshot_uses_closed_bars_only · test_rejects_unsupported_timeframe · test_post_snapshot_uses_separate_bearer_token · test_bridge_source_has_no_trading_or_account_access_calls

### `tests/test_order_book.py` — 6 testes
test_calculates_spread_and_bid_depth_imbalance · test_reports_snapshot_metadata_and_top_of_book_microprice · test_rejects_unsorted_or_duplicate_book_levels · test_rejects_crossed_book · test_rejects_non_finite_prices_and_quantities · test_rejects_empty_book

### `tests/test_paper_risk_api.py` — 4 testes
test_requires_all_simulation_assumptions_explicitly · test_spread_assumption_is_required · test_calculates_without_creating_a_trade_or_order · test_daily_loss_lockout_returns_zero_quantity

### `tests/test_paper_trading.py` — 27 testes
test_automatic_exit_spread_uses_near_trigger_snapshot_and_persists_provenance · test_automatic_exit_spread_falls_back_when_snapshot_is_late · test_automatic_exit_spread_falls_back_when_order_book_is_unavailable · test_open_and_close_trade_after_fees · test_manual_exit_spread_overrides_entry_assumption_and_is_audited · test_automatic_exit_falls_back_to_entry_spread_when_no_exit_quote_exists · test_rejects_invalid_open · test_rejects_double_close · test_paper_trade_store_persists_separately · test_summary_counts_only_closed_results · test_evidence_risk_and_slippage_are_recorded · test_rejects_spread_that_erases_net_target_distance · test_close_rejects_corrupted_spread_assumption · test_quoted_spread_is_applied_on_both_sides · test_stop_and_target_must_match_long_direction · test_timezone_is_required_for_market_evidence · test_exit_slippage_and_r_multiple_are_included · test_summary_reports_profit_factor_drawdown_and_expectancy · test_monitor_triggers_stop_on_closed_candle · test_monitor_triggers_target_and_records_reason · test_monitor_assumes_stop_first_when_both_levels_hit_same_candle · test_monitor_ignores_candles_that_closed_before_entry · test_monitor_flags_entry_older_than_available_history · test_monitor_close_update_is_idempotent_against_stale_snapshot · test_monitor_ignores_entry_candle_that_started_before_position_was_saved · test_approved_proposal_is_consumed_atomically_with_linked_paper_trade · test_approved_proposal_rejects_hash_mismatch_without_creating_trade

### `tests/test_risk_engine.py` — 7 testes
test_sizes_position_under_risk_and_exposure_caps · test_daily_loss_limit_blocks_new_risk · test_existing_exposure_limits_size · test_quoted_spread_reduces_quantity_and_net_reward · test_non_positive_net_reward_after_costs_blocks_sizing · test_rejects_wrong_long_price_order · test_rejects_non_finite_inputs

### `tests/test_sizing.py` — 8 testes
test_plain_buy_uses_risk_recommendation · test_drawdown_scale_halves_the_executed_amount · test_scale_never_drops_below_the_floor · test_gate_buy_earns_the_multiplier · test_gate_buy_respects_the_ceiling · test_gate_multiplier_stacks_on_drawdown_scale · test_sell_ignores_the_buy_gate · test_hold_style_decisions_untouched

### `tests/test_take_profit.py` — 5 testes
test_dust_below_min_notional_is_refused_before_submit · test_position_above_min_notional_is_sold · test_success_line_is_actually_written_to_the_log · test_exchange_rejection_feeds_the_execution_health_monitor · test_gate_skip_does_not_count_as_an_execution_outcome

### Registro de execuções

| Data | SHA/PR | Escopo | Resultado | Evidência |
|---|---|---|---|---|
| 30/12/2026 | PR #173, head `986a88f202463cb70f144d1bf8cad87ffbbf9ce4` | Suíte completa; 418 testes | **Aprovado** antes do merge | CI run `52749070033`; log final `Ran 418 tests`, `OK`. PR integrada por squash em `70075de2f38e262340c7b9ecb70df3f694613528`. |
| 30/12/2026 | PR #178, head `04a14c78a268ccd0d96b7d192f2df75568feccd9` | Suíte completa; 422 testes | **Aprovado** antes do merge | CI run `52752587790`; log final `Ran 422 tests`, `OK`. Merge `154d4ba2cecc22efbb3d9714691abf89c9b7b035`. Cobertura inclui as mudanças das PRs #174, #175, #176 e #178. |
| 30/12/2026 | PR #179, head `594d74ed9cf26726cc6dd77071461d455e751c40` | Suíte completa; 432 testes | **Aprovado** antes do merge | CI run `52758523782`; log final `Ran 432 tests in 4.371s`, `OK`. Merge `3984bc71be7e5694d244f694096d7217e2266141`. Inclui 10 testes de seleção de impacto. |
| 30/12/2026 | PR #180, head `e37d89fa64f4d531ba5135f48417ec9a0e98e0f0` | Suíte completa; 433 testes | **Aprovado** antes do merge | CI run `52758998383`; log final `Ran 433 tests in 6.809s`, `OK`. Merge `6dd2efe6195c727cf01d59599afbf32f40a528fc`. O seletor retornou `FULL` devido à combinação de código e documentação. |
| 30/12/2026 | PR #182 — run `52759765320` | 12 testes direcionados | **Aprovado** | Ajuste do seletor CI; sem alteração de runtime. |
| 30/12/2026 | PR #184 — run `52761015620` | Suíte completa; 440 testes | **Aprovado** | Spread de saída automática e provenance; merge `4ca34c505ff092e61ef6f5cf2fee5c1710d32d7e`. |
| 30/12/2026 | PR #185 — run `52761854283` | Suíte completa; 440 testes | **Aprovado** | Workflow de avaliação agendada e cobertura de todos os arquivos `.github/workflows/**`; merge `cb359ed4ae5a6256d85702fb82456388e42c4902`. |
| 30/12/2026 | PR #186 — run `52763220741` | 142 testes direcionados | **Aprovado** | Segmentação da performance por provedor; adicionou um método de teste; merge `bb5ecb502f7a11ac1d93d06fff4ebb81b44fbf95`. |
| 30/12/2026 | PR #187 — run `52764202262` | 74 testes direcionados | **Aprovado** | Regras de volume/tick volume/Trade Tape e análise técnica; ampliou teste existente sem novo método; merge `6e12246632f2a134e18556c6fc37236dc1ef2da9`. |

| 30/12/2026 | PR #173 integrada; deploy `dep-dcqg51jl550s73bmv7ag` | Publicação manual de runtime | **Live; smoke checks básicos aprovados** | Render marcou `live`; build e deploy succeeded; commit implantado `1d1f0d429639d02deb1e38d8f2334c354183a586`; logs registram startup completo, `/health` 200, `/` 200 e `/api/session/status` 200. Isso não comprova avaliação de forecasts autenticada nem E2E do fluxo. |
| 30/12/2026 | PR #173, commit anterior `f2cf2fa571475a83b810b58fd638036acb1b43aa` | Suíte completa; 416 testes | Falhou em 1 novo teste por falta de decorator de mock | CI run `52736491543`; corrigido antes do CI aprovado. Não repetir esse erro: o caso atualizado já está no catálogo. |

**Não duplicar:** antes de escrever qualquer teste novo, procurar o comportamento no nome e no corpo dos casos acima; se já existir, estender o teste ou adicionar uma asserção específica no mesmo caso. Teste novo exige registrar qual lacuna não é coberta pelos casos existentes.

**Limite do catálogo:** ele descreve testes automatizados existentes no repositório. Não inclui validação visual/E2E manual, que continua adiada por decisão do CEO e deve permanecer em lista separada até autorização.

---



## 14. Histórico de baseline do CI — referência, não catálogo ativo

O catálogo completo, a matriz de seleção e a política de execução ficam exclusivamente na seção 13. Esta seção preserva apenas marcos históricos para comparação; não repetir execuções antigas.

| Data | PR/run | Escopo | Resultado | Aprendizado |
|---|---|---|---|---|
| 30/12/2026 | PR #173 — runs `52749070033` e `52749377591` | 418 testes | Aprovado antes e após merge | Baseline inicial do cursor persistente. |
| 30/12/2026 | PR #174 — run `52750051296` | 419 testes | Aprovado | Chat do Gerente-Geral incorporado à Visão Geral. |
| 30/12/2026 | PR #175 — runs `52750627109`, `52750984426`, `52751197682` | 420 testes | Uma falha estática inicial; correção e pós-merge aprovados | Corrigir o caso afetado; não repetir bateria inteira durante edição pequena. |
| 30/12/2026 | PR #176 — runs `52751342980`, `52751576590` | 421 testes | Aprovado antes e após merge | Reorganização da página Inteligência de Mercado. |
| 30/12/2026 | Docs-only — run `52751619537` | 421 testes | Execução redundante | Motivou o filtro de caminhos documentais. |
| 30/12/2026 | PR #177 — runs `52751883636`, `52752193379` | 421 testes | Aprovado | Filtro de caminhos do CI passou a ignorar documentação isolada. |
| 30/12/2026 | PR #178 — run `52752587790` | 422 testes | Aprovado | Navegação mobile com grupos preservados e alvos de toque maiores. |

**Regra:** consultar a seção 13 antes de alterar código. Não manter uma segunda lista de casos nem repetir uma bateria já aprovada no mesmo SHA.

## Registro de continuidade — 30/12/2026, verificação operacional desta sessão

- Render service `srv-dco4dr4ipgvc73e945r0`: serviço ativo, plano Free, região Oregon, AutoDeploy desligado.
- Deploy `dep-dcqg51jl550s73bmv7ag`: `live`; build e deploy concluídos com sucesso; commit de runtime `1d1f0d429639d02deb1e38d8f2334c354183a586`.
- Eventos Render confirmam `build_ended=succeeded` e `deploy_ended=succeeded`. Logs posteriores mostram verificações repetidas de `GET /health` com HTTP 200 e chamadas autenticadas da aplicação `/api/chat/history` e `/api/paper/trades` com HTTP 200. Isso comprova disponibilidade básica e resposta dessas rotas, não aceite E2E integral.
- Main do repositório de código avançou para HEAD documental `8dc88c54896de406e1e39e61c7a7e2005f8c09b9`; o commit implantado continua sendo o descendente de runtime `1d1f0d4...`. Os commits posteriores verificados são documentais; não disparar deploy adicional sem mudança de runtime.
- CI integral mais recente: PR #180 run `52758998383`, 433 testes aprovados em 36 módulos. Validação mais recente do seletor: PR #182 run `52759765320`, 12 testes dedicados aprovados. A contagem atual da main é 435 métodos de teste. Não repetir suíte integral após mudanças documentais ou correções restritas ao seletor quando os testes direcionados forem suficientes.
- **Protocolo obrigatório de execução:** trabalhar → registrar no mapa → selecionar testes pela superfície de impacto → executar apenas testes novos/afetados → registrar resultado e SHA → voltar ao trabalho. A suíte completa só roda quando houver alteração ampla, falha/cancelamento, alteração transversal ou justificativa técnica documentada.
- O catálogo de testes existente é a fonte de verdade. Antes de criar teste, procurar primeiro o comportamento no catálogo e no corpo dos testes existentes; ampliar caso existente quando adequado. Não criar duplicatas para o mesmo comportamento.
- Pendências de engenharia preservadas: reduzir risco de sobreajuste do walk-forward; melhorar evidência de spread na saída automática sem fingir que existe histórico bid-ask sincronizado; avaliar necessidade real de processamento contínuo da avaliação de forecasts. Testes visuais/E2E de aceite continuam reservados ao CEO, conforme decisão anterior.

---

## Conclusão da PR #179 — 30/12/2026

- **PR #179:** integrada por squash em `3984bc71be7e5694d244f694096d7217e2266141`.
- **CI:** run `52758523782` aprovado; log final: `Ran 432 tests in 4.371s`, `OK`.
- Na conclusão da PR #179, o catálogo passou a conter 36 módulos e 432 métodos. O módulo `tests/test_ci_test_selection.py` adicionou dez casos para o seletor de impacto.
- Alterações localizadas selecionam módulos afetados e regressões de API correspondentes. Alterações transversais, workflow, servidor principal, dependências, Docker, arquivos auxiliares ou caminhos desconhecidos acionam a suíte completa.
- `workflow_dispatch` preserva a opção de execução integral deliberada. Push de squash-merge não repete CI já aprovado no merge ref; commits diretos à main continuam cobertos.
- Deploy Render não necessário: PR #179 alterou apenas CI e testes, sem runtime.

---

## Conclusão da PR #182 — 30/12/2026

- PR #182 integrada por squash em `c2cd9a2ce97712cdea6f8401f2f897bd7caa9852`.
- CI run `52759765320` aprovou 12 testes do seletor; o log confirma escopo `test_ci_test_selection.py`, `Ran 12 tests`, `OK`.
- Documentação conhecida em diffs mistos não força `FULL`; alteração de `ci_test_selection.py` seleciona sua suíte dedicada. Caminhos desconhecidos continuam `FULL`.
- PR #183 foi encerrada como duplicata e não foi integrada.
- Main agora contém 36 módulos e 435 métodos de teste; nenhuma mudança de runtime/deploy.


## Conclusão da PR #180 — 30/12/2026

- **PR #180:** integrada por squash em `6dd2efe6195c727cf01d59599afbf32f40a528fc`.
- **CI:** run `52758998383` aprovado; log final: `Ran 433 tests in 6.809s`, `OK`.
- Seleção walk-forward mudou para mediana dos retornos em blocos internos sequenciais do treino, com desempate por proporção de blocos positivos, drawdown mediano e trades. O bloco OOS externo permaneceu intocado.
- A resposta da API inclui métricas internas; a interface apresenta mediana, proporção positiva e quantidade de blocos. Retorno da janela integral de treino permanece apenas descritivo.
- O novo teste `test_walk_forward_selects_by_inner_validation_stability_not_full_train_return` comprova que o maior retorno agregado in-sample pode perder para o candidato mais estável nos blocos internos.
- O seletor de testes executou `FULL` porque o diff misturava código e documentação. A suíte completa passou; caminho documental conhecido em diff misto fica registrado como oportunidade de melhoria do seletor, sem reduzir o fallback para caminhos desconhecidos.
- O catálogo após a PR #180 continha 36 módulos e 433 métodos; PR #182 acrescenta dois casos ao módulo do seletor. A main atual contém **36 módulos e 435 métodos de teste**.
- **Deploy Render:** publicação inicial `dep-dcqgd0ajnfac73feh8m0` (`live`); deploy mais recente `dep-dcqgimnb9u1s73cnd250` (`live`), commit `f4faf28708f83ef7d12b0bb69d10a129d1d96289`. Build/deploy concluídos; logs confirmam `Application startup complete`, `GET /health` 200, `HEAD /` 200, `GET /` 200, `GET /api/session/status` 200 e `POST /api/paper/trades/monitor` 200. Isso comprova publicação e smoke checks HTTP, não validação E2E visual. Nenhuma ordem real ou permissão financeira foi habilitada.


## Continuidade operacional e disciplina de testes — 30/12/2026

### Regra de trabalho obrigatória

**Trabalhar → registrar → trabalhar → registrar.** Cada entrega ou mudança relevante deve ser registrada neste mapa antes de iniciar a próxima frente. O registro deve conter: escopo, arquivos/PR, SHA, testes selecionados, resultado, evidência e estado de publicação. Não interromper o trabalho apenas porque uma publicação está aguardando: avançar em outra frente independente e retornar à verificação do deploy em intervalos de dois minutos enquanto a sessão estiver ativa. Não declarar monitoramento em segundo plano quando não houver execução ativa.

### Catálogo único e antirrepetição

- A seção 13 deste mapa é a **fonte única de verdade** para os casos automatizados: inventário por módulo e nome de teste, histórico de execuções, SHA/PR, resultado e evidência. Não criar uma segunda lista paralela.
- Baseline atual registrado após PR #187: **36 módulos / 441 métodos de teste**.
- Execuções relevantes já registradas: PR #173 (418 testes); PR #178 (422); PR #179 (432); PR #180 (433); PR #185 (440, suíte completa aprovada); PR #186 (142 direcionados aprovados); PR #187 (74 direcionados aprovados). Runs: `52749070033`, `52752587790`, `52758523782`, `52758998383`, `52761854283`, `52763220741`, `52764202262`.
- Antes de criar teste: procurar pelo comportamento no catálogo e no corpo dos testes existentes. Se já coberto, ampliar o caso existente; criar caso novo somente quando houver lacuna demonstrável e registrar qual lacuna.
- Seleção: mudança localizada → testes do módulo afetado + regressões diretamente relacionadas; mudança transversal, servidor principal, dependências, Docker, workflow ou caminho desconhecido → suíte completa. Mudança apenas documental → não executar suíte Python. Seletor de impacto validado na PR #182.
- Não repetir suíte aprovada no mesmo SHA. Repetir apenas após mudança de código relevante, falha/cancelamento, mudança transversal ou justificativa técnica explícita. Testes manuais/E2E do CEO permanecem em lista separada e adiados até liberação.

### Estado de publicação — atualização desta continuidade

- PR #186 e PR #187 estão integradas à main; seus testes direcionados passaram. PR #186 altera analytics/API/UI; PR #187 altera regras de evidência de volume/liquidez e análise técnica.
- Render: AutoDeploy desligado. Deploy anterior `dep-dcqgimnb9u1s73cnd250` permaneceu live no commit anterior às PRs #186/#187.
- Publicação manual do HEAD `820ee3033aeb6f249413bb194de64aa543773722` foi solicitada. Build `bld-dcqgs07b9u1s73cobg8g` terminou com sucesso e logs mostram inicialização da aplicação e health checks HTTP 200; o rollout ainda não apresentou evento `deploy_ended` na última consulta. Há também uma entrada de deploy em fila para o mesmo SHA. **Estado correto: publicação em andamento, não marcar como live até confirmar o evento final e o deploy ativo.**
- Próxima verificação: consultar lista de deploys/eventos/logs; não disparar outro deploy enquanto existir rollout ativo ou fila para o mesmo SHA.

### Próxima sequência de execução

1. Confirmar o término do rollout sem criar deploy duplicado.
2. Confirmar smoke checks HTTP após a troca de instância e revisar logs de erro.
3. Retomar pendências independentes: secret `CENTRAL_CEO_TOKEN` para workflow agendado (o CEO deve configurá-lo no GitHub; nunca pedir ou registrar o valor no chat); análise de robustez do walk-forward; UX responsiva/acessibilidade; integrações de corretoras dentro dos limites read-only já definidos.
4. Manter os testes manuais/E2E reservados ao CEO como pendência explícita, sem declará-los aprovados.


## Finalização de análise de mercado, volume, liquidez e evidências técnicas — PR #189

- **Status:** implementação registrada em PR aberta; não integrada à main nem publicada. PR: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/189.
- **Branch:** `feat/market-evidence-volume-liquidity-hardening`; HEAD em validação: `0521a79572c4c3aff65cd8c97eddc2ca7b9b16ca` (verificar SHA atual antes de integrar).
- **Arquivos alterados:** `central/market_intelligence.py`, `central/analysis_workflow.py`, `tests/test_market_intelligence.py`, `tests/test_market_api.py`, `tests/test_analysis_workflow.py`, `tests/test_order_book.py`.
- **Análise técnica:** validação de OHLC, cronologia, timestamps, sobreposição e duração do candle; identificação e quantificação de lacunas entre candles sem fabricar barras ausentes; documentação de métodos e limitações.
- **Volume:** média de referência dos 20 candles anteriores (exclui o candle atual), média móvel dos últimos 5, volume relativo, volume cotado, quantidade de negócios e proporções taker-buy em base e moeda de cotação somente quando os campos da fonte permitem validação. Tick volume MT5 e volume CSV manual permanecem explicitamente identificados como dados reportados, não necessariamente volume negociado.
- **Liquidez:** spread em percentual e bps; profundidade nocional bid/ask em bandas de 0,1%, 0,5% e 1%; desequilíbrio e microprice. Livro permanece fotografia passiva e não prova fluxo executado.
- **Gate do radar:** aprovação exige candles frescos, evidência técnica completa (amostra mínima, OHLC, ordem temporal e timestamps), volume atual válido e média positiva dos 20 candles anteriores, além de livro válido, spread/profundidade e timestamp de recebimento local verificável.
- **Relatório integrado:** passa a separar dados disponíveis, parciais e insuficientes; não chama profundidade de volume negociado nem converte taker-buy em fluxo institucional ou probabilidade.
- **Novos casos de teste (5), a acrescentar ao catálogo único da seção 13:**
  - `test_radar_gate_rejects_missing_volume_or_technical_evidence`
  - `test_volume_baseline_excludes_current_candle_and_reports_taker_buy`
  - `test_does_not_infer_taker_flow_when_source_has_no_trade_count`
  - `test_rejects_candle_duration_that_does_not_match_interval`
  - `test_technical_evidence_reports_candle_gaps_without_fabricating_missing_bars`
- **Contagem projetada:** baseline anterior 36 módulos / 441 métodos; após os 5 novos casos, 36 módulos / 446 métodos. Contagem final depende da confirmação do catálogo e da execução CI.
- **CI:** run `52768217314`, workflow Python tests, em `in_progress` na última consulta. Ainda não há resultado de aprovação/falha; não declarar os testes aprovados nem integrar/deployar antes da conclusão.
- **Escopo de validação esperado pelo seletor:** `test_market_intelligence.py`, `test_market_api.py`, `test_analysis_workflow.py` e `test_order_book.py`. Confirmar a lista efetiva na etapa “Select impacted test modules” do run.
- **Próximo passo:** acompanhar o run `52768217314`; corrigir falhas reais e executar apenas os módulos impactados novamente. Depois de CI aprovado, atualizar catálogo/contagem, integrar PR #189 e publicar pelo Render com smoke checks. Testes manuais/E2E do CEO continuam separados.


## Fechamento técnico — análise de mercado, volume, liquidez e evidências — 30/12/2026

### Entrega integrada — PR #190

- **PR #190:** merged por squash em 72a090fcf450f66199c1d11cc1dbf9aaf41890f2.
- Branch validada: improve/market-volume-liquidity-evidence; SHA final antes do merge: 627432e1a4a5e01a499fb5197e4e5b12ace60e98.
- Arquivos alterados: central/market_intelligence.py, central/server.py, central/web/index.html, tests/test_market_intelligence.py, tests/test_market_api.py.
- **Volume relativo corrigido:** o volume do último candle fechado é comparado com a média dos 20 candles fechados anteriores; o candle avaliado não contamina a própria referência.
- **Volume Binance:** a análise agora expõe volume na moeda-base, volume financeiro na moeda de cotação, contagem de negócios e proporção de compras agressoras quando os campos OHLCV da Binance são coerentes e verificáveis.
- A proporção de compras agressoras é explicitamente um **agregado do candle Kline**; não é Trade Tape individual nem contém timestamp de cada execução. Não afirmar fluxo individual sem fonte própria de negócios executados.
- **Proveniência preservada:** MT5 continua identificado como tick_volume, que não equivale necessariamente a volume negociado; CSV manual continua sendo volume informado pela fonte, sem validação independente do significado.
- **Rompimentos:** seguem exigindo fechamento além da máxima/mínima dos 20 candles anteriores. A expansão de volume de 1,5x é exibida como heurística descritiva, nunca como regra universal ou sinal autônomo.
- **Liquidez:** o gate agora confere consistência entre melhor bid/ask, preço médio, spread em bps, profundidade bid/ask, imbalance e timestamp de recebimento local recente (janela de 30 segundos). Proteção para profundidade total zero evita divisão por zero e rejeita livro sem profundidade.
- **Referência temporal/preço:** o desvio entre candle fechado e livro permanece explícito; divergência relevante ou inconsistência bloqueia aprovação do radar.
- **Interface:** apresenta origem e horário do último candle fechado, frescor, volume financeiro, negócios, participação compradora agregada, método dos cálculos, spread, bid/ask, profundidade, imbalance, microprice e limitações. Consultas Binance Spot solicitam livro; fontes sem profundidade não são apresentadas como livro completo.
- Nenhuma ordem real foi habilitada ou enviada. Livro público é liquidez passiva observada, não garantia de execução ou slippage.

### Evidência de testes

- **GitHub Actions run 52768133727 (run #823):** concluído com sucesso; Ran 445 tests, OK.
- O seletor escolheu FULL porque a alteração alcançou o servidor central; suíte completa executada uma vez no SHA final da PR.
- Inventário de referência atualizado: **36 módulos / 445 métodos de teste**. PR #190 estendeu casos existentes em test_market_intelligence.py e test_market_api.py; não criou métodos de teste duplicados.
- Testes cobrem referência de volume anterior, volume financeiro/taker-buy inválido, confirmação de rompimento, consistência matemática do livro, timestamp vencido e profundidade total zero.
- Não repetir a suíte no mesmo SHA. Nova execução exige mudança de código relevante, falha/cancelamento ou justificativa transversal documentada.

### Publicação Render — pendente de confirmação final

- Serviço: srv-dco4dr4ipgvc73e945r0; AutoDeploy permanece desligado.
- Deploy manual solicitado após o merge: dep-dcqh5jivcj2c739l8tcg, commit 72a090fcf450f66199c1d11cc1dbf9aaf41890f2.
- **Deploy concluído e live:** dep-dcqh5jivcj2c739l8tcg, commit 72a090fcf450f66199c1d11cc1dbf9aaf41890f2.
- Build bld-dcqh5jivcj2c739l8td0 terminou com sucesso; evento deploy_ended registrou succeeded em 2026-12-30 14:19:30 UTC.
- Logs da nova instância confirmam Application startup complete, HEAD / 200, GET / 200 e verificações repetidas GET /health 200 após a troca.
- Não há deploy pendente conhecido para esse commit. AutoDeploy segue desligado; futuras mudanças de runtime exigem publicação manual.

### Limites explícitos que permanecem

- Não há Trade Tape individual integrado nesta entrega; compras agressoras são agregadas por candle Kline Binance.
- MT5 oferece tick volume e melhor bid/ask, não profundidade completa do livro nesta ponte.
- CSV manual não comprova independentemente se volume é negociado, tick ou outra unidade.
- Profundidade e spread são snapshots pontuais; não provam execução, fila, impacto de mercado ou slippage para um tamanho de ordem específico.


### Registro de validação e correção — PR #189

- O run inicial `52768217314` concluiu com falha em `test_analysis_workflow.test_marks_missing_macro_and_order_book_data`. A causa foi expectativa antiga: com volume disponível e livro ausente, a classificação correta passou a ser **parcial**, não “dados insuficientes”. O teste foi corrigido para validar também que, quando volume e livro estão ambos ausentes, o status é “dados insuficientes”.
- Foi acrescentado o teste `test_volume_gate_baseline_preserves_small_asset_precision` para impedir que arredondamento de volumes pequenos zere artificialmente a média de referência. Os campos usados pelo gate preservam precisão integral.
- **Contagem atual projetada:** 36 módulos / **447 métodos** (441 anteriores + 6 casos novos no módulo `test_market_intelligence.py`). A contagem só passa a oficial após CI aprovado e integração.
- **HEAD atual da branch:** `0063c771071dea296690e29caf918a91e2688502`.
- **Estado do CI:** o run `52768217314` está concluído com falha; a correção foi enviada em novo commit. Aguardando o novo run no HEAD atual. Não repetir os módulos já aprovados; o primeiro run interrompeu a sequência no primeiro módulo e, portanto, os demais módulos selecionados não foram executados naquela tentativa.


### Estado final da PR de validação — atualização 30/12

- PRs de tentativa encerradas: **#189** e **#191**. PR de validação atual: **#192**, branch `ci/market-evidence-validation-v2`.
- HEAD atual da PR #192: `3eec9d74b59ec21eba6656aff56dfd568e21c925`. A alteração final nesse SHA é apenas comentário documental sobre preservação da precisão de volume; o código funcional e testes estão no histórico anterior da mesma branch.
- O primeiro CI `52768217314` executou apenas `test_analysis_workflow.py` e falhou em uma expectativa de classificação: volume disponível + livro ausente deve resultar em status parcial. A expectativa foi corrigida e também foi incluído o teste de precisão de volumes pequenos.
- **Seis casos novos** no módulo `test_market_intelligence.py`:
  - `test_radar_gate_rejects_missing_volume_or_technical_evidence`
  - `test_volume_baseline_excludes_current_candle_and_reports_taker_buy`
  - `test_does_not_infer_taker_flow_when_source_has_no_trade_count`
  - `test_rejects_candle_duration_that_does_not_match_interval`
  - `test_technical_evidence_reports_candle_gaps_without_fabricating_missing_bars`
  - `test_volume_gate_baseline_preserves_small_asset_precision`
- **Contagem projetada corrigida:** 36 módulos / **447 métodos** (441 + 6). Não oficializar até validar o inventário e o CI.
- Na última consulta ao HEAD da PR #192, GitHub Actions ainda não apresentava workflow run nem check run; status de commit sem checks. Portanto, a bateria completa dos quatro módulos selecionados ainda não foi executada no HEAD corrigido. Não integrar nem publicar até haver validação positiva.
- Próxima ação operacional: obter execução CI no HEAD #192. Se o evento automático não iniciar, é necessário acionar manualmente “Run workflow” na aba Actions para `Python tests` com branch `ci/market-evidence-validation-v2`; o workflow_dispatch executa a suíte completa, conforme configuração do workflow. Após aprovação, integrar e publicar; se falhar, corrigir apenas os módulos afetados.


### Dashboard atualizado e estado da validação — PR #193

- A análise detalhada foi exposta também na interface principal do dashboard: volume relativo (último candle vs. média dos 20 anteriores), média dos últimos 5, volume cotado, contagem de negócios, taker-buy em base e cotação; spread, profundidade bid/ask nas bandas 0,1%, 0,5% e 1%, microprice, desequilíbrio; qualidade OHLC, timestamps, continuidade e lacunas; resultado e motivos dos gates.
- A consulta do painel principal passa a solicitar livro de ofertas apenas para Binance Spot. Fontes MT5/CSV exibem explicitamente quando a liquidez passiva não está disponível. O radar guiado também exibe métricas ampliadas por candidato.
- **Arquivos agora alterados (8):** `central/analysis_workflow.py`, `central/market_intelligence.py`, `central/web/index.html`, `tests/test_analysis_workflow.py`, `tests/test_central_web.py`, `tests/test_market_api.py`, `tests/test_market_intelligence.py`, `tests/test_order_book.py`.
- **Novo teste de contrato da interface:** `test_market_analysis_displays_volume_liquidity_and_technical_evidence`; o módulo `test_central_web.py` passa a conter 32 métodos.
- **Contagem projetada corrigida:** baseline de 441 + 6 novos testes de inteligência de mercado + 1 novo teste de interface = **448 métodos em 36 módulos**. A contagem permanece projetada até validação CI.
- PRs de tentativa #189, #191 e #192 foram encerradas. PR ativa atual: **#193** — https://github.com/gs176814-sudo/-central-de-inteligencias/pull/193; branch `ci/market-evidence-dashboard-validation`; HEAD `e99bfd6407500a6c5cd48ea5d5c0d19f43a6575e`.
- **CI atual:** não há run/check associado ao HEAD #193 na última consulta. O run antigo `52768217314` falhou apenas no teste de expectativa de status parcial, corrigido depois; não representa o código final. O workflow `Python tests` está ativo, mas a execução do HEAD atual ainda precisa ser acionada/confirmada.
- **Escopo esperado do seletor:** `test_analysis_workflow.py`, `test_market_api.py`, `test_market_intelligence.py`, `test_order_book.py`, `test_central_web.py`.
- Não integrar nem publicar até a execução desses módulos (ou suíte completa) passar. Se o evento automático continuar sem iniciar, acionar “Run workflow” manualmente na aba Actions com branch `ci/market-evidence-dashboard-validation`; workflow_dispatch força a suíte completa. Depois, corrigir falhas, atualizar a contagem oficial, integrar e publicar pelo Render com smoke checks.


## Continuidade após auditoria da PR #193 — 30/12/2026

- A etapa de base de análise técnica, volume e liquidez permanece concluída pela PR #190, integrada na main e publicada no Render como `live` no deploy `dep-dcqh5jivcj2c739l8tcg`, commit `72a090fcf450f66199c1d11cc1dbf9aaf41890f2`. Não repetir essa implementação nem a suíte já aprovada no mesmo SHA.
- PR #192 foi encerrada sem merge; a frente atual é a PR #193, “Finalizar painel de evidências de mercado, volume e liquidez”, branch `ci/market-evidence-dashboard-validation`.
- Revisão estática da PR #193 identificou uma lacuna real no relatório integrado: um snapshot com livro parcial e spread presente, mas sem os demais campos, podia causar KeyError e/ou ser apresentado como concluído.
- Correção aplicada na branch da PR #193: `central/analysis_workflow.py` calcula completude do livro pelos campos obrigatórios antes de classificar a função como concluída; campos parciais são exibidos como n/d, sem quebrar o relatório. Commit `14991cae9f43e4946310afa4d43d13908e517dcb`.
- Regressão adicionada em `tests/test_analysis_workflow.py`: `test_partial_order_book_fields_do_not_crash_or_claim_completion`. Commit `51002e93e544fcc342e0a24de622afa071e9b443`.
- **Estado de validação:** GitHub Actions não apresentou check run nem workflow run associado ao HEAD da PR #193 após os commits via API. O teste novo ainda não foi executado; não integrar nem publicar esta branch até CI aprovado. Não afirmar que a correção foi testada.
- **Próximo passo:** obter execução do workflow Python tests na PR #193/HEAD atualizado; corrigir somente falhas demonstradas e usar o seletor de testes para evitar repetição. Depois de aprovação, integrar e publicar manualmente no Render, pois AutoDeploy está desligado; verificar startup, health, página e endpoints de análise.
- A issue #34 (“Etapa 6 — preparação segura para execução real”) permanece aberta e é trabalho futuro independente. Nenhuma ordem real, credencial de negociação, limite financeiro ou permissão foi ativada. Preparação de segurança não autoriza execução real.
- **Disciplina:** trabalhar → registrar → trabalhar. Testes manuais/E2E de aceite visual do CEO continuam adiados; não confundir smoke HTTP com aceite visual.


## Continuidade — arquitetura segura de execução futura, 30/12/2026

- Issue #34 recebeu documento técnico `docs/EXECUTION_SAFETY.md` na PR #194: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/194.
- O documento especifica arquitetura fail-closed, aprovação por operação com payload/hash imutável, gates de pré-negociação, idempotência, estados para timeout/fill parcial, reconciliação, auditoria, proteção de segredos, testes negativos e fases.
- PR #194 é somente documental; não altera runtime, banco, credenciais, permissões ou execução. Não exige suíte Python nem deploy, sujeito à confirmação do diff e do estado de merge.
- Nenhuma ordem real pode ser enviada por esta entrega. Fase 4/piloto real permanece bloqueada até autorização específica e checklist independente do CEO.
- Próxima sequência: manter PR #193 bloqueada até CI real; revisar/encerrar documentalmente PR #194; depois, se a governança aprovar, construir simulador de gateway e máquina de estados sem conexão de corretora.


## Confirmação de integração — PR #194, 30/12/2026

- PR #194 integrada por squash em `ac5a92386db4cc3b03966be78f0f42a2006a6a15`.
- `docs/EXECUTION_SAFETY.md` está na main. Alteração exclusivamente documental; sem runtime, testes Python ou deploy.
- Issue #34 atualizada com a integração. Nenhuma execução real habilitada; simulador futuro permanece sem conexão de corretora até autorização específica.
- PR #193 continua aberta, HEAD `51002e93e544fcc342e0a24de622afa071e9b443`, sem check/status CI. A correção de relatório para livro parcial e seu teste ainda aguardam execução automatizada; não integrar/publicar antes da validação.


## Auditoria adicional da PR #193 — 30/12/2026

- A revisão estática do relatório integrado encontrou outra lacuna: o papel técnico aceitava apenas `status=validated`, sem exigir amostra mínima, OHLC, ordem cronológica e timestamps; a liquidez podia ser classificada como completa com valores não numéricos ou incoerentes.
- Correção aplicada na branch `ci/market-evidence-dashboard-validation`: `central/analysis_workflow.py` agora aplica critérios de evidência técnica alinhados ao gate do radar e valida valores numéricos finitos, spread, bid/ask, profundidade e imbalance antes de marcar o livro como completo.
- Regressão adicionada em `tests/test_analysis_workflow.py`: `test_invalid_technical_or_liquidity_evidence_is_not_marked_complete`. A regressão anterior para livro parcial também permanece.
- Commits: `ed0f83659ac68300a56f922bdc426b1aec7c5eff` (código) e `7bdeab43cacccc62f262f80d85db5731d8558bf9` (testes). HEAD atual da PR #193: `7bdeab43cacccc62f262f80d85db5731d8558bf9`.
- **Validação:** não há workflow/check CI associado aos commits enviados via API; os dois novos testes ainda não foram executados. PR #193 permanece aberta e não deve ser integrada nem publicada até validação automatizada. Não repetir a suíte aprovada da PR #190.


## Controle próprio do navegador Chrome — 30/12/2026

- **PR #195 aberta como draft:** https://github.com/gs176814-sudo/-central-de-inteligencias/pull/195 — branch `feat/chrome-browser-control-extension`, HEAD `9c3740b5eec82450358c3726e4024bcf468ab075`.
- Criado MVP Manifest V3 em `browser_extension/`: popup, service worker e content script para ações locais iniciadas pelo usuário na aba ativa: clique em botão/link e digitação em campos comuns de texto, busca e URL.
- Permissões declaradas limitadas a `activeTab`, `scripting`, `storage` e `tabs`; sem permissão `debugger`, sem host permissions globais e sem execução de código arbitrário.
- Guardas bloqueiam campos sensíveis, elementos reconhecidos como financeiros/de negociação/destrutivos e envio de formulários. Não usar em corretoras ou páginas com dados pessoais.
- Adicionado `docs/BROWSER_EXTENSION_ARCHITECTURE.md` com arquitetura-alvo, fases e controles de segurança; adicionado `tests/test_browser_extension_contract.py`.
- **Limite atual:** o MVP não está conectado à Central por canal remoto. O usuário inicia as ações manualmente no popup. Não declarar cliques remotos, digitação remota ou automação Central → Chrome como funcionais.
- **CI:** GitHub Actions run `52777828964` (Python tests, run #827) associado ao HEAD `9c3740b5eec82450358c3726e4024bcf468ab075`; job `unit-tests` está `in_progress` na última consulta, atualmente instalando dependências. Testes ainda não concluídos. PR permanece draft, não integrada nem publicada.
- **Próximas etapas:** obter CI; testar instalação e ações em página inofensiva no Chrome do CEO; corrigir falhas demonstradas; depois implementar pareamento de dispositivo com token dedicado/revogável, fila persistente autenticada, allowlist de domínios, comandos tipados, recibos e auditoria, integrar painel da Central e testar desconexão/replay/expiração.
- **Custo:** sem dependência de ChatGPT Work ou serviço pago; hosting e banco devem permanecer nos limites gratuitos, sem cobrança automática.


## Revisão de continuidade — extensão Chrome, 30/12/2026

- A PR #195 permanece como frente canônica da extensão própria: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/195. O MVP local Manifest V3 está implementado, com permissões mínimas e ações iniciadas manualmente no popup.
- **CI da PR #195 confirmado:** GitHub Actions run `52777828964` (Python tests, run #827), conclusão `success`, associado ao HEAD `9c3740b5eec82450358c3726e4024bcf468ab075`. Isso valida os testes automatizados de contrato, não comprova instalação/execução real no Chrome.
- **Estado funcional:** extensão local ainda precisa de teste manual de instalação, clique e digitação em página inofensiva no Chrome do CEO. Comunicação remota Central → extensão, pareamento, fila autenticada e auditoria continuam não implementados.
- PR #196 foi criada por engano durante a retomada sem leitura integral do mapa, duplicando a frente da PR #195. Foi encerrada sem merge; não integrar nem reutilizar sua implementação, pois ela amplia permissões e não substitui a arquitetura segura definida na PR #195.
- Próximo passo correto: continuar exclusivamente na PR #195/arquitetura `docs/BROWSER_EXTENSION_ARCHITECTURE.md`; priorizar teste manual do MVP existente e depois implementar pareamento revogável, canal autenticado, fila persistente com expiração/idempotência, allowlist por domínio e recibos auditáveis. Manter bloqueadas corretoras, pagamentos, saques e ordens reais.
- **Custo:** R$ 0,00 obrigatório; não depender de ChatGPT Work nem de serviços pagos.


## Regra operacional — continuidade autônoma por comando do CEO — 30/12/2026

- Quando o CEO disser **“continuar o projeto”**, **“continue”** ou expressão equivalente, interpretar como instrução para retomar o trabalho e avançar autonomamente por todas as etapas tecnicamente executáveis, não apenas produzir relatórios ou instruções para o usuário.
- A autonomia inclui implementar, testar, corrigir, publicar quando autorizado pelo escopo já aprovado, verificar resultados e usar a extensão própria do Chrome e integrações disponíveis para realizar tarefas de navegador que antes seriam deixadas manualmente ao CEO — assim que o canal Central → extensão estiver implementado e validado.
- Preferir execução direta pela Central/ChatGPT e ferramentas disponíveis; usar a extensão como agente local do navegador quando a tarefa exigir interação com uma aba ou sistema acessível apenas no Chrome do CEO.
- Não interromper o fluxo por etapas rotineiras, relatórios intermediários, esperas de publicação ou tarefas que possam ser verificadas novamente. Manter a disciplina **trabalhar → registrar evidência → continuar**, sem repetir testes aprovados no mesmo artefato/SHA sem justificativa.
- Só solicitar intervenção do CEO quando existir uma barreira real: autorização explícita exigida, autenticação/segredo que o assistente não deve acessar, CAPTCHA ou interação humana intransferível, decisão de negócio, risco material ou limitação técnica sem alternativa segura. Nesse caso, explicar exatamente o bloqueio e pedir somente a ação indispensável; depois, retomar automaticamente o restante quando possível.
- Esta regra **não** concede autorização genérica para ordens financeiras, operações reais, pagamentos, transferências, saques, exclusões irreversíveis, publicação externa sensível ou outras ações de alto impacto. Essas ações continuam sujeitas à aprovação específica, informada e vinculada à operação.
- Não alegar execução quando a ferramenta ou extensão não estiver conectada/implementada. Registrar separadamente o que foi executado automaticamente, o que foi validado por evidência e o que permanece bloqueado por intervenção humana.
- **Estado atual da extensão em 30/12/2026:** teste manual no Chrome confirmou instalação, abertura do popup e digitação do texto “teste” no campo de pesquisa do Google usando o seletor `textarea.gLFyf`; a interface confirmou “Texto inserido. O formulário não foi enviado.” O clique recebeu mensagem “Clique executado”, mas o efeito do clique na página ainda não foi validado visualmente. O canal remoto Central → extensão continua pendente; portanto, a autonomia via extensão é objetivo obrigatório de implementação, não capacidade já disponível.


## Continuidade PR #193 — auditoria de estado e catálogo de validação — 30/12/2026

- **PR #193:** aberta, não integrada. Branch `ci/market-evidence-dashboard-validation`; HEAD observado `7bdeab43cacccc62f262f80d85db5731d8558bf9`; base `main` observada em `b2ad7a3fb8b88bbcd73a0672b3c10e513eb77852`.
- **Bloqueio atual:** branch divergente da main (41 commits à frente e 17 atrás); GitHub reporta `mergeable=false`. O HEAD não apresenta workflow run de evento `pull_request` nem `push`, e o status combinado não lista checks. Portanto, CI não está validado nem aprovado; não integrar.
- **Arquivos alterados na PR:** `central/analysis_workflow.py`, `central/market_intelligence.py`, `central/web/index.html`, `tests/test_analysis_workflow.py`, `tests/test_central_web.py`, `tests/test_market_api.py`, `tests/test_market_intelligence.py`, `tests/test_order_book.py`.
- **Auditoria estática inicial:** identificada definição duplicada de `test_partial_order_book_fields_do_not_crash_or_claim_completion` em `tests/test_analysis_workflow.py`; em Python, a segunda definição sobrescreve a primeira no módulo, portanto não conta como dois testes. Corrigir a duplicação durante a reconciliação, sem executar testes antes de estabilizar a branch.
- **Inventário de testes PR #193 (não executar até branch reconciliada):** `tests/test_analysis_workflow.py` — regressões para evidência técnica/liquidez inválida, livro parcial e relatório integrado; `tests/test_central_web.py` — presença dos campos e componentes do dashboard; `tests/test_market_api.py` — fixture de API com proveniência de volume e validação técnica; `tests/test_market_intelligence.py` — gates de dados, baseline de volume excluindo candle atual, taker-buy sem inferência indevida, precisão de ativos pequenos, duração do candle e lacunas sem fabricar barras; `tests/test_order_book.py` — spread percentual e profundidade multi-faixa monotônica.
- **Regra antirrepetição:** registrar a execução real por SHA, módulo/caso, workflow/run e resultado. Não repetir teste já aprovado no mesmo SHA; após rebase/reconciliação, executar apenas módulos afetados e regressões necessárias; suíte completa apenas se mudança transversal ou seletor indicar FULL.
- **Próxima ação técnica:** reconciliar os 17 commits da main com a implementação da PR, remover duplicação do teste e reavaliar os diffs contra a main atual; então provocar/aguardar CI no novo HEAD. Só após CI aprovado e mergeability confirmada, integrar, publicar no Render e executar smoke checks HTTP/funcionais do relatório.
- **Publicação:** não iniciada para PR #193. Não acionar deploy antes do merge aprovado.
- **Aceite final:** CI aprovado no HEAD final; merge commit registrado; deploy Render live no SHA correspondente; health checks e endpoints do relatório respondendo; evidência visual/funcional do painel integrado registrada. Não declarar conclusão apenas por CI ou resposta HTTP.


### Atualização de continuidade — estado confirmado da PR #193

- Consulta mais recente ao GitHub em 30/12/2026: PR #193 permanece `open`, `merged=false`, `mergeable=false`, `draft=false`.
- HEAD confirmado: `7bdeab43cacccc62f262f80d85db5731d8558bf9`. Base SHA confirmado pelo PR: `fc8a9c0177cb06c2130904a7eec0dbe98b084849` (o registro anterior de base estava desatualizado; usar este SHA como referência atual).
- A PR reporta 41 commits e 8 arquivos alterados; nenhuma execução de CI válida para o HEAD foi localizada nas consultas anteriores. Não integrar nem publicar enquanto `mergeable=false` e CI não aprovado.
- **Situação desta sessão:** não foi possível reconciliar a branch nem disparar CI por falta de operação de merge/rebase/cherry-pick no conjunto de ferramentas conectado. Nenhuma alteração de código ou deploy foi realizada nesta etapa. Não marcar PR #193 como concluída.
- **Próximo passo bloqueante:** sincronizar a branch com a base atual preservando os oito arquivos de escopo; remover a definição duplicada de teste; obter um novo HEAD e aguardar CI verde nesse SHA; só então merge, deploy e smoke/E2E.


### Atualização de continuidade — correção da PR #193 (30/12/2026)

- Removida a segunda definição duplicada de `test_partial_order_book_fields_do_not_crash_or_claim_completion` em `tests/test_analysis_workflow.py`.
- Commit corretivo na branch `ci/market-evidence-dashboard-validation`: `99d3e924f4dafcabe1aec7f5b066baa213b21eea`. Verificação posterior do arquivo confirmou exatamente uma definição do teste.
- Nova comparação com `main`: branch divergente, 42 commits à frente e 19 atrás; merge-base `d6ca20368c7ceb0c6fb7c6578dba0776ce9ca8f2`. O escopo continua em oito arquivos: workflow, inteligência de mercado, dashboard e cinco módulos de teste.
- CI do novo HEAD: nenhuma execução encontrada para eventos `pull_request` ou `push`; status combinado sem verificações. CI ainda não aprovado.
- Não forçar merge nem deploy. Próximo passo: reconciliar os 19 commits da main com a branch preservando mudanças em arquivos compartilhados; obter novo HEAD, validar CI, revisar mergeability, então integrar e publicar. A extensão do navegador está instalada segundo o contexto do usuário, mas a sessão atual não expõe controle remoto da aba local; não declarar automação de navegador comprovada.


## Auditoria de continuidade PR #193 — 30/12/2026, atualização posterior

- **Escopo confirmado:** Central de Inteligências voltada a inteligência de mercado/trading. Esta frente não trata de sistemas eleitorais.
- **PR #193:** aberta, não integrada. Branch `ci/market-evidence-dashboard-validation`; HEAD `99d3e924f4dafcabe1aec7f5b066baa213b21eea`; base `main` em `2188f4727bf420e1436330192557c4f27f7af8d1`.
- **Divergência atual:** 42 commits exclusivos da branch e 20 commits da main desde o merge-base `d6ca20368c7ceb0c6fb7c6578dba0776ce9ca8f2`. A main avançou desde a última auditoria (19 → 20 commits atrás).
- **Arquivos da PR (8):** `central/analysis_workflow.py`, `central/market_intelligence.py`, `central/web/index.html`, `tests/test_analysis_workflow.py`, `tests/test_central_web.py`, `tests/test_market_api.py`, `tests/test_market_intelligence.py`, `tests/test_order_book.py`.
- **Reconciliação técnica:** comparação três vias (merge-base × main × branch) confirmou alterações da main em quatro arquivos da PR: `central/market_intelligence.py`, `central/web/index.html`, `tests/test_market_api.py`, `tests/test_market_intelligence.py`. O algoritmo de comparação encontrou sobreposição que exige resolução manual cuidadosa em `central/market_intelligence.py` (cálculo/contrato dos campos de volume) e `central/web/index.html` (renderização do painel principal); nos dois módulos de teste não houve conflito de hunk. Não criar merge commit nem substituir arquivos inteiros enquanto essas duas sobreposições não forem resolvidas preservando ambas as linhas de trabalho.
- **CI no HEAD atual:** consultas a workflow runs para eventos `pull_request` e `push` retornaram listas vazias; status combinado sem checks. CI permanece **não executado/não aprovado** para este SHA. Não confundir testes antigos ou CI da PR #190 com validação da PR #193.
- **Catálogo antirrepetição da PR #193 (escopo conhecido):**
  - `tests/test_analysis_workflow.py`: relatório integrado, completude do livro, snapshot parcial, evidência técnica/liquidez inválida; duplicação de `test_partial_order_book_fields_do_not_crash_or_claim_completion` removida no commit `99d3e924...`; uma definição confirmada.
  - `tests/test_central_web.py`: contrato da interface e presença de volume/liquidez/evidência técnica no dashboard.
  - `tests/test_market_api.py`: contrato da API, proveniência de volume e campos de evidência técnica.
  - `tests/test_market_intelligence.py`: gates de frescor/qualidade, baseline de volume excluindo o candle avaliado, métricas de volume/taker-buy, intervalos, duração/ordem/continuidade e lacunas sem fabricar candles.
  - `tests/test_order_book.py`: spread percentual, profundidade bid/ask em 0,1%, 0,5% e 1%, monotonicidade das bandas.
  - `central/analysis_workflow.py`, `central/market_intelligence.py` e `central/web/index.html` são arquivos de implementação; validar por meio dos módulos de teste acima e pelo smoke/E2E final.
- **Registro de execução por SHA:** para o HEAD `99d3e924...`, nenhum run CI foi localizado; portanto nenhum dos módulos acima pode ser marcado como aprovado neste SHA. Os 445 testes aprovados da PR #190 pertencem a outro SHA/escopo e não devem ser repetidos como se validassem esta PR.
- **Política de repetição:** após resolver conflitos, registrar novo SHA e disparar CI uma vez. Se o CI executar os módulos selecionados com sucesso, não repeti-los no mesmo SHA. Corrigir somente falhas demonstradas; após cada correção, executar apenas o módulo/caso afetado e regressões diretamente dependentes. Suíte completa somente se o seletor indicar FULL, mudança transversal ou falha que comprometa múltiplos módulos.
- **Sequência restante:** resolver as duas sobreposições preservando a implementação recente da main; atualizar branch com merge-base/main sem force push inseguro; verificar PR mergeable; disparar/confirmar CI verde no novo HEAD; revisar diff final; integrar; iniciar deploy manual no Render (AutoDeploy desligado); acompanhar até `live`; validar startup, health, página e endpoint do relatório; abrir o dashboard e confirmar visualmente o relatório integrado. Só então marcar a PR #193 como concluída.
- **Estado desta auditoria:** nenhuma alteração de código, merge ou deploy foi feita nesta etapa. O mapa foi atualizado para impedir repetição de testes e registrar precisamente o bloqueio atual.


## Continuidade — retomada após exclusão definitiva da extensão Chrome e PR #197 — 30/12/2026

- **Decisão vigente do CEO:** excluir integralmente a extensão Google/Chrome do escopo e do critério de conclusão. Não implementar, testar, publicar nem contabilizar extensão, pareamento ou automação de navegador como pendência da Central. As seções históricas sobre a extensão acima são registros históricos, não tarefas ativas.
- **PR #197 — simulador de execução fail-closed:** integrada por squash em `0db7f3a090f107d62d03ebef51020b5ca27b9d85`. Inclui `central/execution_simulator.py`, `tests/test_execution_simulator.py` e `docs/EXECUTION_SIMULATOR.md`. O simulador não possui adaptador, rede, credenciais ou envio de ordens; execução real é fixa em false. Valida hash SHA-256 do payload, aprovação explícita e temporal, oito gates, idempotência e auditoria sem payload.
- **CI PR #197:** run #52800361283, associado ao HEAD da PR `a9f4cceda2646d275090663f529cdec57cc7f11a`, conclusão `success`. PR integrada após CI verde e mergeability confirmada. Um novo run de push após merge (#52804844188) foi observado em andamento; não é necessário repetir a validação aprovada do HEAD da PR. Verificar apenas conclusão desse run para detectar eventual regressão pós-merge.
- **Catálogo antirrepetição — PR #197:** `tests/test_execution_simulator.py` contém 14 métodos de teste (inclui um teste parametrizado por subTest para os oito gates). Cobertura: digest determinístico; sucesso exclusivamente dry-run; bloqueio de ativação real; aprovação ausente; hash divergente; aprovação expirada/futura; obrigatoriedade de cada gate; pré-checagem ausente; idempotência; conflito de chave; JSON inválido/NaN; timezone obrigatório; auditoria sem payload/segredos. Resultado do CI da PR: aprovado. Não repetir no mesmo SHA; corrigir e testar apenas caso/módulo afetado se surgir falha demonstrada.
- **Limites da entrega:** aprovação e pré-checagens são dados fornecidos ao simulador, não consultas independentes à corretora; auditoria é em memória, sem persistência durável. Não representa execução, saldo reservado, ordem enviada nem prontidão para operar capital. Próximas etapas de máquina de estados persistente, gateway simulado, reconciliação de fills/timeouts/cancelamentos e adaptadores permanecem engenharia futura, sem conexão real nem autorização para ordens.
- **PR #193 — painel integrado de evidências:** permanece aberta e divergente; branch `ci/market-evidence-dashboard-validation`, HEAD `99d3e924f4dafcabe1aec7f5b066baa213b21eea`; base `main` `34a5a79cd8abd454fc0676ffd4842d779da0d65c`; 42 commits à frente e 21 atrás, merge-base `d6ca20368c7ceb0c6fb7c6578dba0776ce9ca8f2`. Nenhum CI associado ao HEAD foi encontrado. Não integrar nem publicar até reconciliar e obter CI verde.
- **Reconciliação PR #193:** preservar evidência do candle/trade mais recente e gates recentes de liquidez da main, bem como métricas agregadas de 20 candles e painel de relatório integrado da PR. Sobreposições de lógica permanecem em `central/market_intelligence.py` e `central/web/index.html`; testes também evoluíram na main em `tests/test_market_api.py` e `tests/test_market_intelligence.py`. Não substituir arquivos inteiros nem fazer merge forçado. Após reconciliação, executar CI no novo SHA e só então integrar.
- **Registro de testes PR #193:** catálogo já documentado nas seções anteriores. Nenhum módulo pode ser marcado como aprovado no HEAD `99d3e924...`; os 445 testes da PR #190 pertencem a outro SHA/escopo. Após reconciliação, registrar execução por SHA/run e executar apenas módulos afetados; FULL apenas quando o seletor indicar ou houver mudança transversal.
- **Escopo e critério de conclusão atualizados:** concluir PR #193, publicar e validar o painel; completar a máquina de estados simulada e controles de risco; revisar integrações de dados/mercados previstas no mapa; validar fluxos principais e deployment Render. A extensão Chrome não faz parte do escopo. Não habilitar ordens reais sem aprovação específica e checklist independente do CEO.
- **Render:** ainda não foi iniciado deploy para PR #197 (a mudança adiciona módulo/testes/documentação e não altera runtime web). PR #193, quando integrada, exigirá deploy manual pois AutoDeploy permanece desligado, seguido de health, página, endpoints e validação funcional/visual do painel.


## Encerramento da frente Chrome — 30/12/2026

- PR #195 fechada sem merge, conforme decisão explícita do CEO de excluir extensão Google/Chrome do escopo. URL: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/195. Estado `closed`, `merged=false`. Não reabrir nem executar testes dessa frente. PR #196 já havia sido encerrada como duplicata. Nenhuma atividade de navegador/extension é critério de conclusão da Central.
- A atualização do mapa é documental; não altera runtime nem exige deploy. Nenhum teste de aplicação foi repetido.


## Catálogo mestre de testes — gateway e máquina de estados simulados — 30/12/2026

**Regra de execução:** cada execução deve ser registrada por SHA do código, workflow/run, módulo/caso, resultado e data. Não repetir um teste aprovado no mesmo SHA. Após alteração, rodar primeiro o caso que falhou e os testes diretamente dependentes; executar suíte completa somente quando a mudança for transversal, o seletor de CI exigir ou houver regressão ampla. Testes documentais não contam como testes de aplicação.

### Estado comprovado — simulador atual (PR #197)

- Implementação: `central/execution_simulator.py`; testes: `tests/test_execution_simulator.py`; documentação: `docs/EXECUTION_SIMULATOR.md`.
- SHA da implementação consultada: `a248a3d8610be7646389676eef5764f24808de05`; SHA do módulo de teste: `e940908f55e9045c0bd56b4253bd5d8f136b5138`.
- O módulo contém **14 métodos de teste**. O CI da PR #197 foi aprovado no HEAD da PR `a9f4cceda2646d275090663f529cdec57cc7f11a`; essa aprovação não deve ser atribuída a SHA posterior sem novo run.
- Cobertura já existente: hash determinístico independente da ordem das chaves; sucesso somente em dry-run; impossibilidade de habilitar execução real; aprovação ausente; payload divergente do hash; aprovação expirada ou futura; oito gates obrigatórios; pré-checagem ausente; idempotência para mesma chave/payload; conflito de chave com payload diferente; rejeição de NaN/valores não JSON; timestamps sem fuso; auditoria sem payload/segredos.
- Limite conhecido: resultados e auditoria são mantidos em memória; não há persistência durável nem adaptador/gateway de corretora. Não afirmar que timeout, fill parcial, cancelamento ou reconciliação já estão implementados.

### Plano de testes — gateway simulado e máquina de estados (pendente de implementação)

**A. Transições e invariantes**
- [ ] Caminho permitido: draft → approved → preflight_passed → submitted → acknowledged.
- [ ] Caminhos terminais: rejected, expired, invalidated, canceled, filled.
- [ ] Caminhos alternativos: partially_filled, cancel_requested, unknown, reconciliation_required.
- [ ] Rejeitar toda transição não permitida, regressão de estado e evento fora de ordem.
- [ ] Estado terminal não pode ser reaberto por evento atrasado.
- [ ] Aprovação de uso único: impedir consumo duplicado ou concorrente.
- [ ] Kill switch ligado, configuração ausente ou estado indisponível: bloquear em fail-closed.

**B. Gateway simulado e idempotência**
- [ ] Confirmar que o gateway é exclusivamente simulado, sem rede, credenciais ou chamada de corretora.
- [ ] Mesmo ID idempotente + mesmo payload: retornar o mesmo resultado sem duplicar evento/solicitação.
- [ ] Mesmo ID idempotente + payload diferente: rejeitar e auditar conflito.
- [ ] Duas solicitações concorrentes para a mesma aprovação/ID: no máximo uma aceita.
- [ ] Reinício do processo e recuperação do estado persistido: preservar ID, hash e estado (quando persistência for implementada).
- [ ] Auditoria append-only: eventos ordenados, correlacionados e sem payload sensível, tokens ou segredos.

**C. Timeout e resposta ambígua**
- [ ] Timeout antes de qualquer submissão simulada: não avançar para submitted.
- [ ] Timeout após submissão simulada: transicionar para unknown; nunca assumir que nada foi enviado.
- [ ] Resposta ambígua ou conexão interrompida: bloquear retry cego e exigir consulta/reconciliação simulada pelo client_order_id.
- [ ] Repetição após timeout com a mesma chave: não criar segunda solicitação.
- [ ] Resultado de reconciliação encontrado: atualizar para o estado confirmado.
- [ ] Resultado não encontrado ou inconclusivo: manter unknown/reconciliation_required e impedir nova tentativa automática.

**D. Execução parcial e final**
- [ ] Fill parcial atualiza quantidade executada, saldo/exposição simulados e quantidade restante.
- [ ] Fill acumulado não pode superar a quantidade aprovada.
- [ ] Eventos de fill duplicados não podem duplicar quantidade/exposição.
- [ ] Fill fora de ordem ou incompatível deve ser rejeitado ou encaminhado para reconciliação.
- [ ] Fill total leva a filled somente quando a quantidade acumulada atingir o total aprovado.
- [ ] Nunca completar automaticamente a parcela restante sem nova autorização/política explicitamente aprovada.

**E. Cancelamento**
- [ ] Pedido de cancelamento leva apenas a cancel_requested, não a canceled.
- [ ] Confirmação simulada do cancelamento leva a canceled, preservando fills já ocorridos.
- [ ] Cancelamento rejeitado mantém estado compatível com a resposta e exige reconciliação.
- [ ] Fill concorrente com cancelamento: ordenar eventos e reconciliar quantidade final.
- [ ] Cancelamento repetido é idempotente; evento atrasado não desfaz estado terminal.

**F. Reconciliação**
- [ ] Correlacionar intenção, client_order_id, ID externo simulado, estado e fills.
- [ ] Estado local versus resposta simulada divergente: reconciliation_required.
- [ ] Quantidade, preço médio e status inconsistentes: sinalizar divergência sem corrigir silenciosamente.
- [ ] Reconciliar partial, filled, canceled e unknown.
- [ ] Reconciliação repetida é idempotente e mantém trilha de auditoria.
- [ ] Ausência de evidência suficiente nunca é interpretada como sucesso.

**G. Segurança e gates negativos**
- [ ] Execução global desabilitada por padrão e sem caminho de ativação acidental.
- [ ] Kill switch ligado ou indisponível bloqueia toda transição de submissão.
- [ ] Aprovação ausente, expirada, futura, alterada, duplicada ou já consumida bloqueia.
- [ ] Hash do payload divergente bloqueia.
- [ ] Mercado fechado, cotação vencida, spread/slippage excessivo ou profundidade insuficiente bloqueiam.
- [ ] Saldo insuficiente, filtros de lote/notional/preço inválidos ou dados de saldo ausentes bloqueiam.
- [ ] Limites por operação, ativo, exposição total e perda diária excedidos bloqueiam.
- [ ] Ordem conflitante ou ID idempotente já utilizado bloqueia.
- [ ] Nenhuma permissão de saque/transferência; segredos nunca aparecem em logs ou respostas.
- [ ] Falha interna, exceção, timeout e indisponibilidade de armazenamento mantêm comportamento fail-closed.

### Política de execução sem repetição

1. Antes de rodar testes, consultar o registro por SHA e workflow.
2. Executar uma vez a suíte direcionada no novo SHA após implementação/reconciliação.
3. Registrar resultado imediatamente após a execução, inclusive falhas.
4. Corrigir somente falhas demonstradas; executar novamente o caso corrigido e dependências diretas.
5. Rodar suíte completa apenas por mudança transversal, exigência do CI ou sinal de regressão ampla.
6. Separar status: **implementado**, **testado/aprovado**, **testado/reprovado**, **pendente** e **bloqueado**. Não marcar item como aprovado por estar apenas documentado.
7. Nenhum teste deste catálogo autoriza integração com corretora, credenciais de negociação ou capital real. Fases sandbox e piloto real permanecem separadas e dependem de autorização específica do CEO.

**Estado no momento do registro:** os 14 testes do simulador atual estão documentados com a evidência da PR #197; os testes A–G acima são critérios futuros e permanecem pendentes até a máquina de estados/gateway simulado ser implementada. Timeout, execução parcial, cancelamento e reconciliação ainda não foram validados como funcionalidades existentes.


## PR #199 — gateway simulado e máquina de estados — 30/12/2026

- PR: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/199
- Branch: `feat/simulated-execution-state-machine`; HEAD atual: `749cfe95e46503feca8e2d9816f5dadecdc6c64c`; base: `main` em `d88840e629199bb37a9a5628ffbe649a9755e1d0`.
- Arquivos: `central/execution_state_machine.py`, `tests/test_execution_state_machine.py`, `docs/EXECUTION_STATE_MACHINE.md`.
- Implementação: máquina de estados local/in-memory; gateway determinístico exclusivamente simulado; exige objeto de resultado dry-run com estado, hash e flags de não execução coerentes; bloqueia execução real; não usa rede, SDK, credenciais nem adaptador externo.
- Fluxos implementados: caminho nominal; timeout antes da submissão (rejeitado); timeout após submissão (unknown); fills parciais e preço médio ponderado; fill total; excesso de quantidade bloqueado; cancelamento solicitado/confirmado/rejeitado; reconciliação simulada, não encontrado e quantidade divergente; idempotência de ID e evento; bloqueio de transições inválidas e estados terminais.
- Testes adicionados: **24 métodos** em `tests/test_execution_state_machine.py`. Cobertura do gateway, transições, timeout, partial fills, cancelamento, reconciliação, duplicidade, idempotência e bloqueios fail-closed.
- **CI:** O SHA final `749cfe95e46503feca8e2d9816f5dadecdc6c64c` foi validado pelo run #52841547322 com conclusão **success**; 24 métodos de teste passaram, incluindo a correção de escopo de event IDs por ordem. PR #199 foi integrada à main no commit `4a33a295fdcc8ac25939c7d5ca11dbfa0cca5a02`.
- **Revisão técnica:** corrigida a idempotência de eventos para chave composta `(client_order_id, event_id)`, com teste de mesmo event_id em duas ordens diferentes. Aguardando CI do novo HEAD. A aprovação do CI não comprova persistência durável.
- Limites: estado e auditoria em memória; reconciliação recebe evidências simuladas; não há persistência após reinício, coordenação entre processos, sandbox/testnet ou operação real. O gateway não envia ordens e não está autorizado a fazê-lo.
- Não repetir os 22 testes no mesmo SHA após sucesso. Se houver correção, repetir apenas os casos afetados e regressões diretamente relacionadas; suíte completa apenas quando necessário pelo seletor ou mudança transversal.


## PR #200 — acessibilidade, responsividade, E2E e avaliação de previsões — 30/12/2026

- PR: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/200 — **merged**.
- Commit integrado na main: `3671a2e68a9ec9543d435a992c91ebab8831421d`.
- **Acessibilidade implementada:** link para pular diretamente ao conteúdo, foco visível por teclado, respeito a `prefers-reduced-motion`, nome acessível para importação JSON e campo de mensagem do Gerente-Geral.
- **Responsividade:** regras mobile adicionais e regressões para layout em telas pequenas; verificações estáticas também cobrem grid e navegação horizontal.
- **E2E/visual:** Playwright + Chromium; testes de navegação entre páginas, link de salto por teclado, viewport desktop 1440px e mobile 390px. Screenshots foram geradas e enviadas ao artefato `central-web-visual-checks` (814.139 bytes).
- **CI da PR:** run #52842701981 no SHA `f5696e4ce28998a9652c5e6569af36f65c81f510` — **success**; jobs `unit-tests` e `web-e2e` aprovados. O run inicial #52842617697 falhou porque Playwright 1.55 não suporta o runner Ubuntu 26.04; corrigido fixando `ubuntu-24.04`, e a execução posterior passou. Não repetir o E2E nesse SHA.
- **Workflow de avaliação de previsões:** workflow agendado já teve execuções anteriores concluídas com sucesso (#52840883718, #52833418996, #52824615047, #52815255558, #52807466889, #52800013684, #52790559171 e #52781153006). A PR #200 acrescentou validação do token, cursor persistido, contadores, erros, confirmação de `execution=disabled` e artefatos JSON/Markdown; testes de configuração passaram no job unitário.
- **Validação ainda pendente:** após as alterações da PR #200, as execuções disparadas por push do workflow de avaliação (#52842430221, #52842489783 e #52842496147) aparecem como falhas sem jobs reportados. Portanto, não registrar a nova versão do workflow como validada em execução operacional. Fazer uma execução manual (`workflow_dispatch`) após confirmar o secret e analisar o resultado.
- **Secret `CENTRAL_CEO_TOKEN`:** uso implementado e validado estruturalmente, mas a existência do secret no GitHub não pode ser inspecionada por esta integração. Configuração manual pendente em Settings → Secrets and variables → Actions → New repository secret. O valor deve ser o mesmo do Render em `CENTRAL_API_TOKEN`, mínimo 32 caracteres; não enviar o valor no chat.
- **Segurança:** workflow verifica que a avaliação não habilitou execução financeira; nenhum teste autoriza ordens reais.
- **Estado dos itens:** acessibilidade/responsividade — implementado; E2E/visual — testado e aprovado; testes unitários/configuração do workflow — aprovados; validação operacional do workflow atualizado — pendente; secret GitHub — configuração manual pendente.


## Continuidade — auditoria do secret Render/GitHub Actions — 30/12/2026

- **Render verificado por integração read-only:** workspace `Gabriel's workspace`; serviço `central-de-inteligencias-2vea` (web service, plano Free), URL `https://central-de-inteligencias-2vea.onrender.com`. O serviço está ativo (`not_suspended`).
- A listagem de nomes das variáveis de ambiente retornou `CENTRAL_API_TOKEN` entre as chaves configuradas, junto com as demais variáveis do serviço. A ferramenta do Render deliberadamente não revela valores; portanto, foi confirmado que a chave existe, **não** que o valor coincide com algum token usado para login/acesso visual à Central.
- **Correção de precisão:** o workflow da PR #200 exige o secret GitHub Actions `CENTRAL_CEO_TOKEN` com o mesmo valor exato de Render `CENTRAL_API_TOKEN` (mínimo 32 caracteres). Não usar senha de login nem presumir que o token de acesso ao site seja o mesmo. A referência antiga da PR #185 a `CEO_TOKEN` está superada pela configuração atual da PR #200.
- **Execução manual observada:** run #52856267940 (`workflow_dispatch`, branch `main`) terminou com conclusão `success`; job `evaluate` também terminou `success`. Porém, o log mostrou `CENTRAL_CEO_TOKEN` vazio, exibiu o aviso para cadastrar o secret e informou que nenhuma requisição à API foi enviada. As etapas “Evaluate up to three matured forecasts” e “Publish evaluation report” foram **skipped**.
- **Interpretação correta:** o workflow executou sem erro e sua proteção de ausência de credencial funcionou; a avaliação automática de previsões **não foi operacionalmente validada**. Não marcar a tarefa como concluída apenas pelo status verde do run.
- **Pendência externa única desta frente:** CEO cadastrar em GitHub → Settings → Secrets and variables → Actions → New repository secret: Name `CENTRAL_CEO_TOKEN`; Secret = valor exato de `CENTRAL_API_TOKEN` copiado diretamente do Render. Não compartilhar token no chat. Link direto: https://github.com/gs176814-sudo/-central-de-inteligencias/settings/secrets/actions
- **Após o cadastro:** executar manualmente o workflow “Scheduled forecast evaluation” na branch `main`; conferir que “Evaluate up to three matured forecasts” não foi ignorado, que a API retornou JSON válido, `cursor_persisted=true`, `execution=disabled`, lista de erros vazia/explicada e artefato de relatório publicado. Registrar os contadores reais sem inferir que previsões foram avaliadas se `checked=0`.
- **Limite de acesso:** a integração Render consegue listar nomes de variáveis, mas não lê valores; a integração GitHub não permite consultar o valor nem confirmar a presença do secret diretamente. O log do workflow é a evidência operacional disponível para confirmar que o secret foi injetado.
- Nenhuma variável foi alterada, nenhum deploy foi disparado e nenhum segredo foi lido ou exposto nesta auditoria. Execução financeira continua desabilitada; nenhuma ordem foi enviada.
- **Status:** variável Render `CENTRAL_API_TOKEN` presente — confirmado; secret GitHub `CENTRAL_CEO_TOKEN` — não configurado/injetado no run auditado; workflow protegido — executou com sucesso, avaliação ignorada; validação operacional após cadastrar secret — pendente.


## Reconciliação com a conversa paralela — PR #198 — 30/12/2026

- Recuperado do histórico: a PR #198 foi criada para substituir a branch divergente da PR #193, reconciliando o painel de evidências de mercado diretamente sobre a `main`.
- **Estado confirmado na consulta atual:** PR #198 aberta, não integrada; branch `reconcile/market-evidence-dashboard-main`; HEAD `17b1ac22d4c369f8db304e6ddd89c6c15b6a13ee`; 2 commits, 8 arquivos, +516/-71 linhas. URL: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/198
- Escopo declarado: preservar validações recentes de volume/liquidez e integrar evidências agregadas de 20 candles, qualidade OHLC, continuidade, profundidade multi-faixa e gates do radar. A PR declara substituir a #193 após validação CI.
- **CI:** o histórico da conversa registra um primeiro CI reprovado por formatação do spread (`2.5` versus `2.5000`) e uma correção aplicada; o segundo CI estava em execução naquele momento. A consulta atual confirmou estado da PR, mas não confirmou conclusão verde do CI. Portanto, aprovação, merge e deploy permanecem não comprovados nesta atualização.
- **Reconciliação da PR #193:** não marcar como concluída nem encerrada como substituída até confirmar CI verde e integração da PR #198; após isso, registrar encerramento da #193, deploy manual Render (AutoDeploy desligado) e validação funcional do painel.
- Esta seção complementa a auditoria do secret GitHub/Render registrada acima. A pendência `CENTRAL_CEO_TOKEN` continua independente da PR #198.


## PR #198 — encerramento, testes e publicação — 30/12/2026

- **Estado final:** PR #198 merged e publicada. URL: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/198
- HEAD aprovado: `68c102f53f92149481f5ab0d805465ae3725647c`. Merge commit na `main`: `dc46c6dab7888c19d5b5a353b1a16818d3c7e038`.
- PR #193 foi encerrada como substituída pela #198, com comentário explicando a reconciliação. PR #193 não foi merged; manter histórico, não reabrir nem reutilizar a branch.
- **Escopo integrado:** painel de análise exibe gráfico de candles fechados, estrutura de preço, volume e fluxo reportado, liquidez passiva, spread, profundidade em faixas 0,1%/0,5%/1%, qualidade OHLC, continuidade/lacunas, frescor e gates do radar. Botão de relatório integrado de sete papéis usa `/api/market/report`; a rota consolida os sete papéis e mantém somente leitura.
- **Render:** serviço `central-de-inteligencias-2vea`, plano Free, AutoDeploy desligado. Deploy manual `dep-dcqp2jflk1mc73bu3qq0`, commit `dc46c6dab7888c19d5b5a353b1a16818d3c7e038`, estado final `live`; build succeeded e evento `deploy_ended/succeeded` em 23:19:13Z. Health check `GET /health` respondeu HTTP 200 durante a ativação.
- URL publicada: https://central-de-inteligencias-2vea.onrender.com
- **CI final:** run #52860469170 — success, SHA `68c102f53f92149481f5ab0d805465ae3725647c`. Jobs `unit-tests` e `web-e2e` concluídos com success.
- **Testes finais:** 119 testes unitários aprovados em cinco grupos (9 + 34 + 46 + 24 + 6); 4 E2E aprovados. E2E cobriu renderização desktop, renderização mobile, navegação sem reload e skip link/foco por teclado. Artefato visual `central-web-visual-checks`, 814.139 bytes, ID `18284579578`, disponível até 07/01/2027.
- **Teste da rota de relatório:** `test_integrated_report_route_consolidates_seven_roles` passou dentro do grupo de 46 testes de API.
- **Limite da validação funcional:** código do painel e botão de relatório está presente na versão publicada; rota de relatório passou no teste automatizado; aplicação está live e health check respondeu 200. Não foi possível executar o clique do botão com uma sessão CEO autenticada no navegador nesta execução. Não afirmar que houve validação visual autenticada de ponta a ponta. Se o navegador conectado ficar disponível, validar o clique real sem repetir as suítes já aprovadas.
- **Registro de falhas e correções para não repetir:**
  - Run #52806307572, SHA `de4417d97c3fe00c1665bd5f7a44a8e786bbc102`: 1 falha de asserção; spread foi exibido como `2.5` em vez de `2.5000`. Corrigido na evolução da PR.
  - Run #52806569903, SHA `17b1ac22d4c369f8db304e6ddd89c6c15b6a13ee`: 2 falhas de contrato da UI — expectativa literal `include_liquidity='true'` e texto de estado “Buscando candles da fonte selecionada”. Corrigidas no commit `d4d057d3dbddddfc9bf036e0a2957315e3e01b1f`.
  - Run #52859692104, SHA `d4d057d3dbddddfc9bf036e0a2957315e3e01b1f`: E2E passou; unit tests falharam por sintaxe quebrada em `tests/test_market_intelligence.py`, caso `unverified_timestamp` deixado incompleto. Restaurado no commit `37d12618dd959385f41484f33e29dc50b9f7b0ea`.
  - Run #52859941054, SHA `37d12618dd959385f41484f33e29dc50b9f7b0ea`: E2E passou; 7 testes de inteligência falharam por `has_exchange_trade_evidence` e variáveis de evidência de volume não definidas. Restauradas no commit `948a178574adb3d52d65eaaaea380df35aa010c6`.
  - Run #52860284375, SHA `948a178574adb3d52d65eaaaea380df35aa010c6`: E2E passou; 7 testes falharam porque `price_action` não era calculado antes do retorno. Cálculo restaurado no commit `68c102f53f92149481f5ab0d805465ae3725647c`.
  - Run #52860469170, SHA `68c102f53f92149481f5ab0d805465ae3725647c`: **CI final aprovado**; 119 unitários + 4 E2E passaram.
- **Regra antirrepetição:** não repetir os testes finais da PR #198 no mesmo código/commit. Reexecutar somente testes diretamente afetados por mudança posterior; rodar suíte ampla apenas quando uma alteração transversal ou o CI exigir. Preservar todos os runs acima como histórico, inclusive falhas já corrigidas.
- Execução financeira real continua desabilitada; nenhuma ordem foi enviada.

## Checklist executivo consolidado — atualização de escopo em 30/12/2026

Este checklist substitui versões anteriores conflitantes do escopo. Preservar entregas já comprovadas; não reconstruir funcionalidades concluídas. Atualizar cada item somente com evidência verificável.

### 1. Inteligência de mercado
Base implementada; validação complementar pendente.
- [x] Análise técnica e estrutura de preço.
- [x] Volume relativo e volume financeiro.
- [x] Compras agressoras agregadas.
- [x] Spread e profundidade do livro.
- [x] Gates de consistência e proveniência.
- [x] Indicadores de qualidade dos dados.
- [x] PR #190 integrada e publicada — não reconstruir.
- [x] Concluir o painel integrado de evidências pela PR #198, sucessora/reconciliação da PR #193.
- [x] Validar CI verde da PR #198 — run #52860469170, 119 testes unitários e 4 E2E aprovados.
- [x] Integrar e publicar — merge commit `dc46c6dab7888c19d5b5a353b1a16818d3c7e038`; Render deploy `dep-dcqp2jflk1mc73bu3qq0` live.
- [x] Verificar integração do relatório na aplicação — botão/endpoint presentes na versão publicada; teste `test_integrated_report_route_consolidates_seven_roles` aprovado; health check HTTP 200.
- [ ] Validar o clique do relatório com sessão CEO autenticada no navegador; não foi possível executar essa interação autenticada nesta sessão.
Observação: PR #193 encerrada como substituída pela #198. Não repetir os 123 testes finais sem mudança de código relevante.

### 2. Extensão Chrome e autonomia no navegador
O usuário restabeleceu explicitamente esta frente como prioridade. Esta decisão substitui a orientação anterior de excluir a extensão do escopo.
MVP local testado:
- [x] Extensão instalada no Chrome.
- [x] Painel aberto.
- [x] Digitação testada em página real.
- [x] Clique executado; efeito ainda sem validação visual.
Integração remota pendente:
- [ ] Pareamento seguro entre Central e extensão.
- [ ] Comunicação autenticada.
- [ ] Fila persistente de comandos.
- [ ] Execução sequencial de tarefas.
- [ ] Navegação e leitura de páginas.
- [ ] Retorno de resultados e evidências.
- [ ] Registro e auditoria das ações.
- [ ] Reconexão, expiração e proteção contra repetição de comandos.
- [ ] Integração do controle no painel da Central.
Requisitos de segurança: não acessar ou transmitir senhas; não enviar formulários nem executar ações financeiras, destrutivas ou irreversíveis sem autorização específica; aplicar allowlist/denylist, confirmação humana, limites, timeout, idempotência e trilha de auditoria. Não declarar autonomia remota concluída antes de testes ponta a ponta comprovados.

### 3. Inteligência e confiabilidade das análises
- [ ] Reduzir riscos de sobreajuste no walk-forward.
- [ ] Melhorar a evidência de spread de saída.
- [ ] Evitar conclusões quando os dados forem insuficientes.
- [ ] Melhorar a avaliação histórica das previsões.
- [ ] Garantir proveniência verificável de métricas e resultados.
- [ ] Avaliar processamento contínuo da avaliação de previsões.
Nota: a base de backtest e avaliação já existe; trabalhar sobre ela e registrar limitações estatísticas/de dados, sem presumir validação robusta.

### 4. Integrações com plataformas — inicialmente leitura
- [ ] Binance Spot: ampliar validações operacionais e leitura.
- [ ] Binance Futures: consolidar dados públicos.
- [ ] Binance Options: consolidar disponibilidade e dados.
- [ ] Cross Margin: leitura condicionada às permissões disponíveis.
- [ ] MetaTrader 5: fortalecer ponte local read-only.
- [ ] IQ Option: integrar por fontes disponíveis, incluindo CSV.
- [ ] Quotex: integrar por fontes disponíveis, incluindo CSV.
- [ ] Avaliar viabilidade técnica de outras plataformas.
Não contornar restrições geográficas ou de permissões. Não habilitar ordens reais automaticamente.

### 5. Execução segura e operações
Arquitetura documentada:
- [x] Documento de segurança da execução.
- [x] Aprovação específica vinculada à operação.
- [x] Kill switch fail-closed previsto.
- [x] Idempotência e auditoria especificadas.
Simulador — concluído no escopo exclusivamente simulado:
- [x] Gateway dry-run e máquina de estados implementados (PRs #197/#199).
- [x] Timeout antes/depois da submissão, fills parciais/totais, overfill, cancelamento, reconciliação e idempotência testados.
- [x] Oito gates de pré-checagem, aprovação/hash, flags de dry-run e kill switch ativo/indisponível revisados e cobertos.
- [x] Persistência opcional, atomicidade, concorrência, rollback, corrupção e recuperação após reinício concluídos na PR #213; CI #921 aprovado.
- [x] Cenários adicionais de fill durante cancelamento pendente e reconciliação sem redução de fills confirmados testados.
Limite: os gates continuam sendo entradas fornecidas ao simulador; validação independente em corretora/testnet não está implementada. Execução financeira real permanece desabilitada.

### 6. Infraestrutura, interface e operação
- [ ] Configurar o secret `CENTRAL_CEO_TOKEN` no GitHub Actions, usando o valor correspondente ao `CENTRAL_API_TOKEN` do Render; nunca enviar o segredo pelo chat.
- [ ] Validar o workflow automático de avaliação de previsões.
- [x] Responsividade e acessibilidade implementadas na PR #200; CI unitário e E2E anterior aprovados para desktop 1440 e mobile 390.
- [ ] Fazer revisão visual adicional da interface em uso real.
- [ ] Revisar logs, falhas e recuperação.
- [ ] Confirmar que todos os serviços permanecem dentro do orçamento gratuito, sem cartão ou custos.
Observação do workflow: o run #52856267940 terminou success, mas as etapas de avaliação e publicação foram skipped porque `CENTRAL_CEO_TOKEN` estava ausente. Isso comprova o funcionamento do bloqueio, não a avaliação automática de previsões.

### Ordem de execução recomendada
1. Resolver PR #198: conferir CI, corrigir falhas, integrar somente após aprovação, publicar e validar painel; atualizar/encerrar a referência antiga #193 sem perder histórico.
2. Configurar `CENTRAL_CEO_TOKEN` pelo próprio GitHub e validar o workflow de avaliação.
3. Avançar a extensão Chrome em ambiente restrito, começando por pareamento e comunicação autenticada, depois fila, comandos permitidos, evidências e auditoria.
4. Fortalecer estatística/proveniência e cobertura de dados.
5. Consolidar integrações read-only das plataformas.
6. Completar simulador e testes de segurança, mantendo execução real bloqueada.
7. Revisar UI, observabilidade, recuperação e custo.

### Regras de status e evidência
- Marcar [x] somente após evidência concreta (commit/PR, CI, deploy, teste ou verificação funcional, conforme o item).
- Separar implementação, CI, merge, deploy e validação funcional; sucesso em uma etapa não comprova as demais.
- Não repetir entregas já concluídas; não tratar uma PR aberta como integrada.
- Registrar testes já executados e seus resultados para evitar repetições.
- Pausar apenas quando houver uma ação, autorização ou decisão que dependa do usuário.

## Atualização de execução — PR #201, extensão Chrome remota — 31/12/2026

### Entrega integrada
- PR #201: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/201
- Branch: `feat/secure-chrome-remote-control`.
- CI final: run #52867064526, conclusão `success`, HEAD `6b1b2421ed80ffadd9746998d8319e1ecad81ace`.
- Merge squash na `main`: `beabdb87ae73c5e4f5ff08a3f096fb6577f49fb2`.
- Deploy Render: `dep-dcqpo6v40ujc73bnnarg`, status `live`; build e deploy concluídos com sucesso em 31/12/2026.
- Serviço: `srv-dco4dr4ipgvc73e945r0`, plano Free, AutoDeploy desligado, não suspenso. URL: https://central-de-inteligencias-2vea.onrender.com
- Execução financeira real continua desabilitada.

### Checklist atualizado
- [x] Pareamento seguro Central-extensão: código de uso único, expiração de 5 minutos e token próprio por dispositivo.
- [x] Comunicação autenticada: token do dispositivo separado da sessão CEO; servidor guarda somente hash.
- [x] Fila persistente de comandos no armazenamento existente.
- [x] Execução sequencial FIFO: um comando em andamento por dispositivo.
- [x] Navegação e leitura: inspeção limitada de texto visível e navegação HTTPS restrita à origem autorizada.
- [x] Retorno de resultados e evidências: recibo tipado associado ao lease.
- [x] Registro e auditoria: pareamento, fila, lease, conclusão, expiração e revogação.
- [x] Reconexão e expiração: alarmes de inicialização, códigos e comandos com TTL, leases recuperáveis e token de lease.
- [x] Proteção contra repetição: chave idempotente, rejeição de reutilização com payload diferente, hash do lease e proteção local de IDs iniciados.
- [x] Integração do controle ao painel da Central: pareamento, dispositivos, comandos e histórico.
- [x] Código da extensão Manifest V3 em `extension/chrome-control/`, versão 0.2.0, permissões mínimas; sem `debugger`, `eval` ou execução de código arbitrário.
- [ ] Instalar/atualizar a versão 0.2.0 no Chrome do CEO, parear o dispositivo e autorizar uma aba HTTPS de teste não financeira.
- [ ] Validar visualmente o resultado do clique no Chrome real.
- [ ] Testar autonomia remota ponta a ponta no navegador real e confirmar evidências retornadas na Central.

### Histórico de testes — não repetir sem mudança relevante
1. CI run #52866855105, HEAD `9f0773ba433b93bdc60bd975a168c4276c110609`: job `web-e2e` passou; job `unit-tests` executou 513 testes, mas terminou com 3 erros no teste de origens privadas/financeiras. Causa: `start_pairing` deixava escapar `ValueError` em vez de converter para HTTP 422.
2. Correção no commit `6b1b2421ed80ffadd9746998d8319e1ecad81ace`: captura de `ValueError` no endpoint de início de pareamento e resposta HTTP 422.
3. CI final run #52867064526, HEAD `6b1b2421ed80ffadd9746998d8319e1ecad81ace`: jobs `unit-tests` e `web-e2e` aprovados; 513 testes unitários passaram; E2E responsivo passou; artefatos desktop/mobile gerados: artifact `18288704346` (`central-web-visual-checks`, 813.395 bytes, expira em 07/01/2027). Render confirmou `GET /health` HTTP 200 durante o deploy e inicialização completa da aplicação.
4. Merge e deploy executados somente após CI verde. Deploy confirmado `live`; não repetir CI nem build sem alteração posterior.
5. Testes de contrato da extensão validam Manifest V3, permissões, autorização de aba/origem, bloqueios de campos/formulários, ausência de execução arbitrária e presença dos controles no painel. Esses testes automatizados não substituem o teste com extensão instalada no Chrome real.

### Segurança e limites conhecidos
- Somente HTTPS e origens explicitamente incluídas na allowlist do dispositivo.
- Bloqueios para destinos financeiros conhecidos, campos sensíveis, formulários e ações destrutivas reconhecidas.
- Clique permitido somente em controles simples fora de formulários; links usam ação de navegação separada e restrita à mesma origem.
- Digitação limitada a campos comuns de texto, busca ou URL; não envia formulários.
- Inspeção limitada a 4.000 caracteres de texto visível.
- Polling por alarmes do Chrome (intervalo nominal de 30 segundos); o navegador pode atrasar a execução ao suspender o service worker.
- A extensão não consegue garantir que um clique produziu a alteração visual esperada; a confirmação visual exige abrir a aba no Chrome do CEO.
- Não declarar autonomia ponta a ponta concluída até o pareamento e o teste real acima.


## Atualização de execução — PR #202: robustez walk-forward, evidência de custos e proveniência — 31/12/2026

### Escopo implementado na branch
- [x] Seleção de parâmetros walk-forward com score robusto: mediana dos retornos líquidos internos menos 1,4826 × MAD, penalizando instabilidade entre blocos.
- [x] Gate de evidência OOS: menos de 5 folds ou menos de 30 trades OOS recebe `insufficient_oos_evidence`.
- [x] Resultados rotulados como descritivos; `statistical_validation=not_established`. Atingir os mínimos operacionais não é prova de significância nem de vantagem estatística.
- [x] Spread do backtest explicitamente identificado como premissa informada, aplicado simetricamente na entrada e saída; não é spread histórico observado.
- [x] Proveniência estruturada `market_data_source` priorizada em relação a rótulos humanos, preservando fallback para registros legados explicitamente identificados.
- [x] Avaliação histórica por horizonte maduro, sem tratar horizonte futuro como indisponível antes do vencimento.
- [x] Origem desconhecida/não suportada não é presumida como Binance; nenhum proxy cruzado é usado.
- [x] Resumos separam origem estruturada, rótulo, ativo, timeframe, provedor IA, regime, direção e horizonte.
- [x] Interface exibe status OOS, razões de insuficiência, score robusto/MAD, tipo estruturado de fonte e ressalva sobre spread.

### PR e commits
- PR #202: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/202
- Branch: `feat/statistical-evidence-forecast-provenance`.
- HEAD validado no CI: `b08113b1aac182bacebaef327bffd75748402a63`.
- PR #202 integrada por squash em 31/12/2026; merge commit `fe8dc8de1be7d5c7d8d40441118a19fd387a09c1`.
- 9 arquivos alterados; 18 commits na branch segundo metadados do PR. Não considerar deploy/publicação concluídos.

### Histórico de testes — registrar para evitar repetição desnecessária
CI run #52870019484 — workflow `Python tests`, run number 863, conclusão `success`; HEAD `b08113b1aac182bacebaef327bffd75748402a63`.
- Job `unit-tests`: aprovado.
  - 17 testes em 0,871 s.
  - 52 testes em 5,126 s.
  - 36 testes em 0,030 s.
  - 18 testes em 0,005 s.
  - 46 testes em 2,800 s.
  - Total: 169 testes unitários nos cinco módulos selecionados.
- Job `web-e2e`: aprovado; 4 testes Chromium em 1,427 s:
  - desktop viewport e captura visual;
  - mobile viewport e captura visual;
  - navegação primária sem reload;
  - skip link e navegação por teclado.
- Artefato visual: `central-web-visual-checks`, ID `18289852835`, 813.395 bytes, retenção de 7 dias a partir do run.
- Avisos não bloqueantes nos logs: depreciação Node.js 20 em actions e avisos de depreciação Python/Node; nenhum teste falhou.
- Regra: não repetir esses 173 testes no mesmo HEAD sem alteração de código, alteração de dependências/ambiente ou exigência de CI. Se houver mudança posterior, executar apenas a suíte afetada localmente/CI conforme o workflow e registrar o novo HEAD e resultado.

### Limitações e pendências que permanecem
- [ ] PR #202 ainda precisa de revisão final, integração e publicação; CI verde não significa deploy.
- [ ] Spread de saída histórico real permanece não observado: requer série bid/ask sincronizada no tempo com os candles/eventos. O simulador atual continua usando premissa explícita.
- [ ] A amostra atual de até 999 candles continua limitada. Os limites de 5 folds/30 trades são gates operacionais mínimos, não prova estatística.
- [ ] Para inferência estatística mais forte ainda faltam período OOS independente maior, análise de dependência temporal/previsões sobrepostas, múltiplos testes, sensibilidade a custos e validação fora da amostra em outros regimes.
- [ ] Avaliação histórica por plataforma depende de candles futuros persistidos da mesma origem; não substituir MT5/CSV por Binance.
- [ ] Avaliação automática agendada continua condicionada à configuração do secret `CENTRAL_CEO_TOKEN`; run anterior #52856267940 teve sucesso técnico, mas pulou avaliação/publicação por ausência do secret.
- [ ] Validar em produção, após merge/deploy, os endpoints e a interface com sessão CEO autenticada. Não solicitar nem registrar token no chat.

### Estado de segurança
- Execução financeira real permanece desabilitada.
- Nenhuma ordem foi enviada; mudanças são de análise, simulação, avaliação e apresentação de evidências.


## Atualização de execução — PR #203: status da avaliação agendada e seleção eficiente de CI — 31/12/2026

- PR #203: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/203
- [x] Integrada por squash na main; merge commit `cadd5d94be4068c67d5d76d5a62d607ceee9ea16`.
- [x] Workflow agendado agora rotula `checked=0` como `no_matured_forecasts` (ou `blocked_or_partial` se houver erros), sem declarar avaliação concluída.
- [x] Contadores `checked` e `updated` rejeitam booleanos.
- [x] CI E2E só instala Chromium e executa Playwright quando mudam `central/web/`, `tests/e2e/` ou testes web; workflow-only/backend-only não repetem E2E.
- [x] Seletor direciona mudanças nos dois workflows mantidos para os testes de configuração e do seletor; workflow desconhecido/dependências continuam exigindo suíte completa.
- CI run #52871450474, run number 872, HEAD `364d14aaaf659ec137e12758cd27998ba0e452b7`: sucesso.
  - 13 testes de seleção + 8 testes de configuração do workflow = 21 testes aprovados.
  - Job `web-e2e` concluiu success e pulou setup Python, Playwright, Chromium, testes E2E e upload por não haver mudança de UI. Esse skip é intencional.
- Histórico de falhas anteriores preservado no mapa canônico Obsidian: #52870973119, #52871071664, #52871104012, #52871198193 e #52871228907. Causas foram erros de teste de configuração (arquivo errado e entrada mista de paths), corrigidos antes do HEAD aprovado. Não repetir esses testes sem alteração relevante.
- [ ] Secret GitHub `CENTRAL_CEO_TOKEN` ainda depende de configuração manual pelo CEO; usar o mesmo valor de `CENTRAL_API_TOKEN` do Render, sem colar no chat.
- [ ] Após configurar o secret, rodar `Scheduled forecast evaluation` e verificar counters, cursor, erros e artefato. `checked=0` deve permanecer rotulado `no_matured_forecasts`.
- Execução financeira real permanece desabilitada.


## Atualização de execução — PRs #204 e #205: amostra histórica e diagnóstico HAC — 31/12/2026

### PR #204 — histórico ampliado
- [x] PR #204 integrada por squash; merge commit `81d84710f018831b9e04a16e909dda7102a97be2`.
- [x] Paginação Binance Spot via `endTime`, até 3.000 candles, deduplicação, corte de candle em formação e verificação de continuidade.
- [x] Falha fechada se histórico solicitado estiver incompleto ou houver lacunas/duplicatas.
- [x] API/UI expõem fonte, candles solicitados/recebidos, estado e modo de paginação.
- CI run #52872504761: 530 testes unitários + 4 E2E aprovados.
- [ ] Deploy `dep-dcqqa9jl550s73ckqmf0` permanece `update_in_progress`; build succeeded e app registrou inicialização completa/Uvicorn na porta 10000, mas ainda não há evento `deploy_ended` nem novo `GET /health 200`. Não marcar como publicado/live.

### PR #205 — diagnóstico HAC
- [x] PR #205 integrada por squash; merge commit `ea6f3599f03ca3c93ddb79467807d31ef4013825`.
- [x] Intervalo aproximado Newey–West/HAC de 95% para média de retornos por fold OOS, apenas com 20 folds e 30 trades.
- [x] Abaixo dos mínimos, intervalo omitido; mesmo acima, `statistical_validation=not_established`.
- CI run #52873283453: 104 testes unitários + 4 E2E aprovados.
- [ ] Deploy do merge #205 ainda não iniciado; aguardar diagnóstico do deploy #204 para evitar deploys concorrentes.

### Limitação estatística
- A janela máxima de 3.000 candles aumenta cobertura (cerca de 125 dias em 1h), mas não comprova vantagem estatística. O HAC é exploratório e não corrige seleção múltipla, não estacionariedade ou mudança de regime.
- Spread histórico real de saída continua indisponível; backtest usa premissa explicitamente identificada.

### Segurança
- Apenas candles públicos Spot e simulação. Nenhuma ordem enviada; execução financeira real continua desabilitada.

## Atualização de execução — PR #206 e integrações de plataformas — 31/12/2026

- [x] PR #206 integrada por squash: merge commit b3cd2afc072d8de7cdb9935018c0e237b1b20e86.
- [x] CI run 52876658609 (#883): 98 unitários aprovados em quatro módulos (9 Futures, 6 Options, 36 Central Web, 47 Market API) e 4 E2E Chromium aprovados; sem falhas.
- [x] Render deploy dep-dcqqok9ksfps73a07ojg live; startup completo e GET /health HTTP 200.
- [x] Futures: mark/index/funding, OI, livro público com spread/profundidade/imbalance e ticker móvel de 24h.
- [x] Options: cadeia, índice, IV/Greeks e livro amostral de CALL/PUT próximos do dinheiro na expiração mais próxima.
- [x] UI exibe liquidez Futures e amostra de livro Options.
- [x] Binance Spot: consulta read-only externa retornou exchangeInfo, ticker, aggregate trades, livro e klines; isso não comprova a rota do backend Render. Não contornar restrições regionais.
- [x] Cross Margin: código e testes read-only existentes; nome BINANCE_API_KEY aparece no Render, mas permissão MARKET_DATA e resposta live não verificadas.
- [x] MT5: ponte local read-only implementada e testada; MT5_BRIDGE_TOKEN não está configurado no Render e terminal real não pareado.
- [x] IQ Option/Quotex: importação manual CSV implementada e coberta por testes/fixtures; falta validar CSV real exportado de cada plataforma.
- [ ] Ações CEO: testar painéis Binance com sessão autenticada; validar Cross Margin; configurar token MT5 em Render e localmente; importar CSV real IQ Option e Quotex.
- Execução real desabilitada; nenhuma ordem real enviada.

### Testes PR #206 — não repetir sem alteração relevante
- tests/test_binance_futures.py: 9 aprovados.
- tests/test_binance_options.py: 6 aprovados.
- tests/test_central_web.py: 36 aprovados.
- tests/test_market_api.py: 47 aprovados.
- Chromium E2E: desktop, mobile, navegação principal e skip-link — 4 aprovados.

## Correção de teste — PR #207 — 31/12/2026

- [x] Corrigido ResourceWarning em tests/test_mt5_bridge.py: leitura do arquivo-fonte agora usa Path.read_text() e fecha corretamente.
- [x] PR #207 integrada por squash; merge commit feeb7fa58e52c168d64086fb0874ceb77c1db91f.
- [x] CI run 52877436862 (#885) aprovado; módulo tests/test_mt5_bridge.py: 4 testes aprovados em 0,002 s, sem ResourceWarning.
- [x] Job E2E passou com execução dos testes ignorada por não haver alteração web. Não contar como E2E executado.
- [x] Não repetir a suíte completa; mudança restrita a teste.
- [x] Validação externa adicional: Binance USD-M Futures 24h ticker BTCUSDT e Options 24h ticker BTC-261231-52250-C responderam com dados; isso não comprova a conectividade do processo Render.

## Entrega adicional — PRs #208–#210 — 31/12/2026

- [x] PR #208: painel Options agora exibe “—” para valores indisponíveis, sem NaN/zero. CI #889: 36 unitários + 4 E2E.
- [x] PR #209: ticker 24h para dois contratos amostrais Options (volume contratos, amount quote, variação e trade count). CI #891: 91 unitários + 4 E2E.
- [x] PR #210: ticker Spot 24h com validação de símbolo, volumes, preço, bid/ask e frescor de 120s; anexado à análise Spot e ao relatório integrado de sete papéis. CI #892: 542 unitários da suíte completa; E2E ignorado por não haver alteração web.
- [x] PR #210 merge commit 2f17f011443fd155fd1eafdddcbb49d9fd3a11dc.
- [x] Deploy combinado dep-dcqqv7n40ujc73br7k20 live; startup completo e /health HTTP 200.
- [x] Render Free, AutoDeploy off; nenhum serviço pago adicionado.
- [x] Cross Margin: variável BINANCE_API_KEY presente; permissão MARKET_DATA e chamada autenticada pendentes.
- [x] MT5: ponte read-only implementada/testada; MT5_BRIDGE_TOKEN ausente e terminal não pareado.
- [x] IQ Option/Quotex: CSV manual implementado/testado com fixtures; falta arquivo real de cada plataforma.
- [ ] CEO: validar painéis Binance com sessão autenticada no Render; configurar token MT5 e parear; importar CSV real IQ Option e Quotex.
- Segurança: nenhuma ordem real enviada; execução financeira real desabilitada.


---

## Continuidade técnica — PR #212, ponte local pareada (31/12/2026)

- PR #212: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/212 — branch `feat/local-binance-execution-bridge`, HEAD revisado `9dc7dd4a5f76bb684f92bf3798d83d9e89087673`. Aberta como draft; não integrada nem publicada no Render.
- Implementa pareamento one-time (código de 5 minutos, somente hash persistido), token aleatório de dispositivo (somente SHA-256 persistido, exibido uma vez), rotas CEO-only para gerar/listar/revogar, rotas device-only para polling/resultado, fila persistente com TTL/claim, auditoria sem segredos, cliente local Windows Python stdlib e painel em Minhas Corretoras.
- O agente só aceita o comando `ping`: não há Binance no agente, leitura de saldo, credenciais, posições, ordens ou execução. Execução live permanece desabilitada.
- CI run `52957105995`: **567 testes unitários aprovados** em 18,243s; job web-e2e aprovado com Chromium e evidência desktop/mobile. Artefato `central-web-visual-checks`, ID `18325644075`. Não repetir sem alteração/falha nova.
- Revisão técnica registrada no PR (review ID `6573648847`): antes de ampliar autoridade, exigir HTTPS para hosts não-loopback em `CENTRAL_URL`; rejeitar finalização após `expires_at`; verificar dispositivo ativo dentro da transação de polling/finalização para efeito imediato de revogação. Requisitos antes de credenciais/comandos financeiros.
- Avisos sem falha: actions com Node.js 20 e módulo `punycode` deprecados.
- Pendências operacionais: PR draft não integrada; Render AutoDeploy desligado; ponte local não instalada/pareada no PC. Nenhum código ou token foi gerado/compartilhado.
- Próxima etapa: corrigir hardening e cobrir com testes; depois protocolo read-only de saúde local e integração Binance separada, sem ordens. Gateway financeiro exige máquina de estados, limites independentes da IA, idempotência, timeout, partial fill, cancelamento, reconciliação e kill switch.


### Hardening aplicado na branch da PR #212 — CI pendente

- Após a revisão independente, foram enviados commits diretamente à branch `feat/local-binance-execution-bridge`:
  - `031b5e5d9962ee257ac6df4e9b08cb89fa3a26b6`: exige HTTPS para hosts remotos em `CENTRAL_URL`; HTTP só é aceito para loopback (localhost/127.0.0.1/::1); rejeita URL com credenciais, query, fragmento ou path base.
  - `d34d1937ff23873b6af2729ae545649bf8e6f14b`: polling verifica dispositivo ativo dentro da transação; finalização usa condição SQL para exigir dispositivo ativo e comando ainda não expirado.
  - `5462f190a1e665e530d50d7659688de7185237a7`: adiciona testes para transporte remoto HTTP inseguro, URL com credenciais, HTTPS válido, loopback HTTP e finalização de comando expirado; reforça teste de revogação.
  - `ce7a3437a1ca0e332c9d24fe9fb39bb5ed6aa0fd`: claim da fila passa a exigir dispositivo ativo na própria instrução SQL, reduzindo janela de corrida com revogação.
- **Estado de validação:** os commits foram aceitos pela API GitHub; HEAD atual da PR é `ce7a3437a1ca0e332c9d24fe9fb39bb5ed6aa0fd`. Na consulta imediatamente após o último commit, ainda não havia workflow run associado; portanto testes novos estão **pendentes de CI**, não aprovados. Não repetir execução anterior #914 como se cobrisse esses commits.
- **Pendência:** aguardar/consultar CI do novo HEAD e corrigir qualquer falha antes de marcar hardening como validado ou integrar a PR.


## Entrega — PR #211: conexão pessoal Binance Spot (31/12/2026)

- PR #211 integrada por squash/merge; merge commit confirmado: `20df3ba31f2bffdbd5bc1bfa339ecc71b6286ce9`. CI run `52956472528` (run #911) concluído com sucesso.
- Implementado cofre AES-256-GCM para API Key/Secret Binance Spot; apenas nonce/ciphertext persistidos no estado operacional. Chave mestra externa obrigatória `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` (32 bytes Base64 URL-safe); sem chave o cofre falha fechado.
- Rotas CEO-only para salvar, consultar status, testar leitura privada e remover credenciais; conector executa somente `GET /api/v3/account`; painel Minhas Corretoras com campos mascarados, sem persistência no navegador e auditoria sem valores secretos.
- Validação declarada na PR: 557 unitários e 5 testes E2E aprovados; screenshots desktop/mobile inspecionados. SHA de runtime validado: `27c806c60d7cd6acaa729e7dc4b4cf1e7d40b1fa`; commits posteriores na PR foram documentação.
- Segurança: recomendação de chave somente leitura; trade/saques/transferências não permitidos; execução live continua desabilitada. Nenhuma ordem enviada.
- Pendências operacionais: configurar `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` diretamente no Render; deploy manual (AutoDeploy off); testar leitura privada real. A API privada apresentou HTTP 451 anteriormente; não usar proxy/VPN/fallback para contornar restrição regional. IQ Option/Quotex permanecem sem integração retail oficial confirmada; não coletar senhas/cookies.
- Estado da conexão não deve ser confundido com validação live: até a configuração da chave mestra e o deploy, a leitura privada real continua pendente.


- **Hardening adicional:** commit `6ca29af21d9c55f7b89aa7b3259e0d5ae3001016` limita a fila a no máximo cinco comandos pendentes/claimed por dispositivo, com recusa explícita quando cheia. Commit `739d1490d7ead46d03ae333982fa5fceb253c5cd` adiciona teste do limite. Esse controle evita crescimento ilimitado da fila mesmo na fase de ping.
- **CI para os commits de hardening:** novo HEAD `739d1490d7ead46d03ae333982fa5fceb253c5cd`; aguardando workflow correspondente. O run #917 (`52957711998`) está associado ao HEAD anterior `ce7a3437a1ca0e332c9d24fe9fb39bb5ed6aa0fd`; E2E passou, mas a suíte unitária ainda estava em andamento na última consulta. Não atribuir os resultados do #917 ao novo HEAD.


### Atualização de CI — PR #212, run #917 e HEAD mais recente

- Run #917 (`52957711998`) do HEAD anterior `ce7a3437a1ca0e332c9d24fe9fb39bb5ed6aa0fd` concluiu **success**: 569 testes unitários aprovados em 10,411s e job web-e2e aprovado com Chromium/screenshots. Corrige a observação anterior de que unit-tests ainda estava em andamento.
- O HEAD `739d1490d7ead46d03ae333982fa5fceb253c5cd` inclui o limite de cinco comandos pendentes por dispositivo e seu teste. Workflow #919 (`52957876680`) concluiu `success`: 569 testes unitários aprovados e job web-e2e aprovado. Isso valida o HEAD atual da PR #212; a PR permanece draft e não integrada.
- A ocorrência HTTP 404 `BlobNotFound` durante consulta intermediária aos logs foi temporária; não representou falha de teste.


## Pesquisa ampliada IQ Option / Quotex — 31/12/2026

A pesquisa encontrou opções técnicas não oficiais, mas nenhuma rota de execução que cumpra simultaneamente segurança, autorização do fornecedor e custo R$0:
- OTCharts tem APIs terceiras read-only para candles/preços de IQ Option e Quotex, sem senha ou sessão da corretora. Não é API oficial nem afiliada. O free é limitado a 200 requisições no primeiro mês/5 ativos e sem stream; a página de planos detalhados avisa que o tier Free está pausado/retorna HTTP 402. API Lite a partir de US$15/mês; descartado por incompatibilidade com R$0. Fontes: https://otcharts.com/iq-option-api ; https://otcharts.com/quotex-api ; https://otcharts.com/plans ; https://otcharts.com/pricing
- IQ Option: wrappers `iqoptionapi` e `iqair` usam login/senha ou tráfego/backend não documentado; o projeto comunitário alerta para não usar em conta real. Sem autorização escrita, não integrar nem recolher credenciais. Fontes: https://github.com/iqoptionapi/iqoptionapi ; https://github.com/Omerhrr/iqair
- Quotex: `pyquotex` é wrapper WebSocket não oficial e descreve emulação de fingerprint TLS/JA3 para ultrapassar 403/Cloudflare. Não adotar bypass. Regras oficiais seção 2.5.2 restringem automação de operações sem participação direta do cliente; acordo também prevê medidas contra uso abusivo de sistemas automatizados. Fontes: https://github.com/cleitonleonel/pyquotex ; https://quotex.io/documents/pt/Rules_of_Trading_operations_QTX.pdf ; https://quotex.io/documents/pt/Service_Agreement_QTX.pdf
- Decisão: manter CSV/manual e análise local; solicitar confirmação escrita às corretoras sobre API para pessoa física, escopos, demo, autenticação e termos. Execução automática só após autorização/documentação verificável. Não usar scraping, SSID/cookies, endpoints privados, protocolos internos ou contorno de anti-bot.

## Fechamento do simulador e máquina de estados — PR #213 — 31/12/2026

- **PR #213:** https://github.com/gs176814-sudo/-central-de-inteligencias/pull/213 — integrada por squash na main; merge commit `9fcdf77f71795d979f5b4b54d13dba72a166d281`.
- **CI da PR:** run #921 (`52960469788`) no SHA de código `1d7d5646d1cba8c406230e14391435aa3c10d03f`, conclusão `success`; jobs `unit-tests` e `web-e2e` concluídos sem falhas. E2E foi corretamente ignorado porque a PR não alterou a interface. O HEAD final recebeu depois somente documentação de segurança; comparação confirmou que nenhum código mudou após o SHA testado.
- **Cobertura:** `tests/test_execution_state_machine.py` agora contém 34 métodos de teste. Além dos cenários existentes de transições, timeout antes/depois da submissão, fills parciais/totais, overfill, cancelamento confirmado/rejeitado, reconciliação e idempotência, foram acrescentados testes de recuperação após reinício, deduplicação persistente, concorrência entre instâncias, ledger corrompido, rollback, divergência prematura, preço médio ausente, fill durante cancelamento pendente e reconciliação que tentaria reduzir fill já confirmado.
- **Persistência/recuperação:** `ExecutionStateMachine` e `SimulatedExecutionGateway` aceitam `CentralStore` opcional. O ledger serializa ordens, auditoria e IDs de eventos em `runtime_state`; usa advisory lock transacional no PostgreSQL e `BEGIN IMMEDIATE` no SQLite. Submissão simulada é atômica. Após reinício, ordens e deduplicação são restauradas; corrupção falha fechado; transição inválida não altera o estado durável.
- **Correções de estados:** fill recebido enquanto cancelamento está pendente preserva `cancel_requested` até confirmação/rejeição; reconciliação não pode apagar quantidade já confirmada; divergência só pode ser registrada após início da submissão; fills reconciliados exigem quantidade e preço médio coerentes.
- **Revisão dos bloqueios:** os oito gates de pré-checagem continuam obrigatórios; gateway exige `execution_mode=dry_run`, hash correspondente e flags explícitas de execução desligada/não enviada; kill switch ativo ou indisponível bloqueia. `execution_enabled` continua fixo em `false`.
- **Limite importante:** os gates de saldo, filtros, mercado, cotação, spread, profundidade e risco ainda são evidências fornecidas ao simulador, não verificações independentes numa corretora. Integração read-only, testnet oficial e revisão independente continuam fora desta entrega.
- **Segurança/publicação:** nenhum adaptador, endpoint de ordem, credencial de trading ou envio real foi criado; nenhuma ordem foi enviada. Não houve deploy Render, pois a PR alterou somente o motor simulado e documentação, sem rota, UI ou conector em runtime. Execução financeira real permanece desabilitada.
- **Conclusão desta frente:** simulador, máquina de estados, cenários de falha, revisão dos bloqueios simulados, resistência transacional, recuperação e evidência de CI concluídos no escopo dry-run. Não confundir isso com autorização ou prontidão para operar capital real.


## Auditoria de continuidade — 31/12/2026, verificação autônoma adicional

### Render / publicação
- Serviço `srv-dco4dr4ipgvc73e945r0` ativo, plano **Free**, branch `main`, AutoDeploy desligado; URL https://central-de-inteligencias-2vea.onrender.com.
- Último deploy consultado: `dep-dcqqv7n40ujc73br7k20`, status `live`, commit `2f17f011443fd155fd1eafdddcbb49d9fd3a11dc` (PR #210). Portanto, a PR #211 está integrada na main, mas **ainda não está publicada no Render**.
- Logs de 31/12 mostram health checks HTTP 200 e chamada autenticada `POST /api/market/forecasts/evaluate?limit=3` HTTP 200 às 12:12:05 UTC. Consulta de logs de nível error/fatal desde 00:00 UTC não retornou entradas. Isso é uma janela de observação, não prova ausência histórica de falhas.
- Variáveis diretas listadas no serviço incluem `CENTRAL_DATABASE_URL`, `CENTRAL_API_TOKEN` e as chaves de provedores; `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` e `MT5_BRIDGE_TOKEN` não aparecem na lista direta. O endpoint de listagem não inclui variáveis herdadas de Environment Groups; conferir esses grupos antes de afirmar ausência definitiva. Valores de segredos não foram lidos.
- Nenhum deploy manual foi disparado: AutoDeploy está desligado e a PR #211 introduz uma conexão privada ainda sem chave mestra configurada/verificada. Publicação permanece ação controlada após conferência da variável e revisão final.

### Neon / persistência
- Dois projetos Neon encontrados na organização `org-muddy-voice-73688266`: `summer-feather-93843327` (nome exibido `central-de-inteligencias.`, branch production `br-falling-smoke-b6h6a632`) e `plain-mountain-62028481` (`central-inteligencias-v2`, branch production `br-silent-term-b6j4hpdc`). Não excluir, migrar ou sincronizar nenhum sem confirmar qual connection string o Render utiliza e sem backup.
- Leitura direta read-only bem-sucedida no projeto `summer-feather-93843327`, banco `neondb`, branch `br-falling-smoke-b6h6a632`: PostgreSQL respondeu com role `neondb_owner`, branch pronta, e tabelas de aplicação presentes (`runtime_state`, `market_forecasts`, `audit_log`, entre outras).
- Contagens consultadas: `runtime_state=1`, `market_forecasts=11`, `audit_log=39`. A chave de estado presente foi `market_forecast_evaluation_v1`, atualizada em 12:12:03 UTC; o conteúdo do estado não foi lido para evitar expor dados operacionais/segredos.
- Isso comprova acesso direto ao Neon e persistência de dados existentes. Não comprova, isoladamente, que o processo Render está ligado a esse mesmo projeto nem valida uma escrita nova feita pela aplicação. Estado correto do checklist: **Neon acessível e leitura comprovada; vínculo Render↔Neon e teste integrado de escrita ainda pendentes**.
- O segundo projeto tem branch de produção separada. Não presumir que seja descartável; identificar a origem antes de qualquer alteração.

### Binance / PR #211
- PR #211 está merged; merge commit `20df3ba31f2bffdbd5bc1bfa339ecc71b6286ce9`; CI run `52956472528` aprovado (557 unitários + 5 E2E conforme evidência da PR).
- O código de cofre AES-256-GCM e rota read-only `GET /api/v3/account` está na main, mas o deploy live observado ainda é o commit da PR #210. A chave mestra `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` precisa ser conferida/configurada no Render antes de inserir qualquer API Key Binance.
- A leitura privada Binance já retornou HTTP 451 em tentativas anteriores. Depois do deploy e da chave mestra, testar somente com chave criada pelo titular e permissão de leitura. Se HTTP 451 persistir, interromper e consultar a Binance; sem proxy, VPN ou bypass.

### Ponte local / PR #212
- PR #212 permanece Draft, aberta e não integrada. O HEAD `739d1490d7ead46d03ae333982fa5fceb253c5cd` tem workflow `52957876680` concluído com sucesso. O escopo atual continua limitado ao comando `ping`; não consulta Binance, saldo, posições nem envia ordens.
- Nenhum pairing code/token foi gerado. Pareamento real e teste ponta a ponta dependem do PC/Chrome do CEO.

### Ações específicas do CEO (não bloquear outras frentes)
1. Conferir em Render Environment e em Environment Groups se `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` existe; se não existir, gerar localmente e cadastrar pelo painel, sem enviar o valor no chat.
2. Após conferência da chave e revisão do commit, autorizar/publicar manualmente o deploy da PR #211; em seguida, testar somente leitura privada Binance. Manter a API key sem permissões de trading/saque/transferência.
3. Atualizar a extensão no Chrome real, parear o dispositivo e autorizar uma aba de teste para validar comando remoto e histórico.
4. No PC Windows, ativar a ponte MT5 somente após instruções/validação do token local; não compartilhar token no chat.
5. Exportar um CSV real da IQ Option e outro da Quotex e importar na Central para validar compatibilidade com arquivos reais.
6. Fazer aceite visual no Android/PC e validar fluxo autenticado completo.
7. Confirmar no painel Render qual Environment Group e qual projeto Neon estão associados à variável `CENTRAL_DATABASE_URL`; não copiar nem compartilhar o valor.

### Próxima engenharia autônoma
- Continuar a implementação read-only da Kraken Spot (prioridade já aprovada), com testes direcionados, proveniência por venue, limites/backoff e sem chaves privadas. Não misturar volume entre corretoras.
- Continuar auditoria do relatório CEO autenticado e avaliação estatística; manter avaliação somente leitura.
- Preservar execução financeira real desabilitada. Nenhuma ordem real foi enviada.


## Continuidade após abertura da PR #214 — 31/12/2026

- Foi criada a PR #214: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/214 — adaptador Kraken Spot público somente leitura.
- Branch: `feat/kraken-spot-readonly-adapter`; HEAD mais recente registrado: `035f53d679c5b1ba62b637f59de61b1999bc8831`.
- Escopo: módulo `central/kraken_spot.py` para Ticker e Depth públicos; normalização de bid/ask, spread, volume móvel 24h, VWAP, high/low, negócios, profundidade 1% do mid e imbalance; proveniência Kraken; resposta parcial quando uma fonte falha; sem credenciais/endpoints privados/ordens.
- Rota autenticada CEO adicionada em `GET /api/market/kraken?pair=XBTUSD`; execução explicitamente desabilitada.
- Testes adicionados: `tests/test_kraken_spot.py` e `tests/test_kraken_spot_api.py`; fixtures simuladas cobrem sucesso, falha parcial, falha total, par inválido, livro cruzado, resposta ambígua e autenticação.
- Documentação criada em `docs/KRAKEN_SPOT_READONLY.md`; matriz atualizada na branch da PR.
- **Estado:** PR aberta, não integrada nem publicada. No momento da auditoria não havia status/run de CI visível para o HEAD; não marcar testes como aprovados. O conector ainda não foi ligado ao radar/interface e não tem validação de conectividade live no Render. Volume Kraken deve permanecer isolado de Binance e demais venues.
- Próximos passos autônomos: aguardar/inspecionar CI; corrigir falhas; revisão técnica; depois integrar rota/feed no radar com seleção explícita de venue, sem fallback cruzado. Não fazer deploy até CI e revisão passarem.
- Nenhuma ordem real enviada; execução financeira real continua desabilitada.

### Checklist operacional CEO — atualizado
- [ ] Render: conferir Environment Groups além das variáveis diretas para `CENTRAL_CREDENTIAL_ENCRYPTION_KEY`; se ausente, gerar localmente e cadastrar sem compartilhar o valor.
- [ ] Autorizar deploy manual da PR #211 após chave mestra configurada e revisão do commit; depois testar apenas leitura privada Binance com chave read-only. Se HTTP 451, parar e consultar suporte oficial; sem bypass regional.
- [ ] Atualizar extensão no Chrome real, parear PC e validar comando ping/histórico.
- [ ] MT5: parear ponte local read-only no PC Windows e validar dados de mercado, sem conta/ordens.
- [ ] IQ Option e Quotex: exportar CSV real de cada plataforma e validar importação.
- [ ] Render: confirmar Environment Group e projeto Neon associados à variável `CENTRAL_DATABASE_URL`, sem copiar o valor.
- [ ] Validar escrita integrada Render→Neon em teste não destrutivo, com backup/registro e sem alterar dados de produção existentes.
- [ ] Aceite visual no Android/PC e teste autenticado do relatório CEO.


## Verificação adicional de persistência Neon — 31/12/2026

- Consulta read-only confirmou conexão ao projeto `summer-feather-93843327`, branch `br-falling-smoke-b6h6a632`, banco `neondb`, role `neondb_owner`.
- Teste de escrita isolado executado em transação: criação de tabela TEMP, INSERT de uma linha, SELECT confirmando a linha e ROLLBACK. Resultado: 1 linha inserida e lida; transação revertida, sem tabela ou registro permanente.
- Isso comprova leitura e escrita transacional do endpoint Neon. **Não comprova que o Render esteja ligado a esse mesmo projeto**, porque o valor de `CENTRAL_DATABASE_URL` não foi lido nem compartilhado. Falta confirmar no painel o Environment Group e o projeto associado, e fazer teste integrado pela aplicação.
- O Render não apresentou registros de chamada `/api/market/report` na janela consultada de 31/12; portanto, a validação do clique/geração com sessão CEO continua pendente.


## Continuidade da avaliação automática — evidência adicional 31/12/2026

- Foram encontrados 13 runs agendados recentes do workflow `Scheduled forecast evaluation`, todos concluídos com `success` entre 00:50 e 12:10 UTC em 31/12.
- Último run inspecionado: `52962170494`, event `schedule`, concluído `success`; chamada autenticada à rota de avaliação retornou HTTP 200.
- Resultado desse run: `updated=1`, `pending=6`, `errors=0`, `processing_status=evaluated`; artifact `18328658084` publicado.
- Isso comprova execução agendada recorrente e processamento sem erro nessa janela. Não comprova esgotamento do histórico nem validade estatística/desempenho preditivo; a validação estatística permanece pendente.


## Kraken Spot — PR #214 integrada — 31/12/2026

- PR #214 foi integrada por squash à `main`: merge commit `c6da88d98ba760dec515155e2345235fca4d252e`.
- CI final do HEAD pré-merge `385fb0b9a4c6b196948b6e165a2fe94493e05222`: run `52964036024` success; 577 testes unitários aprovados, incluindo 7 testes do adaptador e 3 da rota. E2E web success (Chromium corretamente ignorado nesta PR sem alterações de UI).
- Adaptador público Kraken Spot disponível no backend: Ticker + Depth, spread, volume base móvel 24h, VWAP, high/low, negócios, profundidade quote 1% e imbalance; rate limiter process-wide de 1 req/s; validação de payload e respostas parciais.
- Rota CEO autenticada `GET /api/market/kraken?pair=XBTUSD`; execução desabilitada, sem chaves privadas, saldo, margem ou ordens.
- **Publicação:** não houve deploy Render. AutoDeploy está desligado; o último deploy continua no commit da PR #210. A rota Kraken só estará disponível na aplicação publicada após deploy manual aprovado.
- **Limite funcional:** ainda não há integração do feed Kraken ao seletor de fonte/candles/radar; o endpoint consulta ticker e livro. OHLC/trades históricos e validação live no Render permanecem pendentes.

## Kraken Spot — interface de corretoras em andamento — PR #215

- PR #215 aberta: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/215.
- Adiciona cartão Kraken Spot à página Minhas Corretoras, campo de par XBTUSD e botão de consulta, exibindo ticker, spread, volume 24h, livro, profundidade, imbalance, fonte, horário e limitações.
- Inclui teste estático da UI; CI/Chromium E2E ainda em andamento no momento desta atualização.
- Não publicar até CI verde e revisão. Sem deploy automático/manual.


## Kraken Spot — painel de corretora integrado — PR #215 — 31/12/2026

- PR #215 integrada por squash à `main`: merge commit `ae4176f02a9ba1e2b52cec97045edfed296e5477`.
- Cartão Kraken Spot adicionado a Minhas Corretoras e fontes, com campo par default `XBTUSD`, botão de consulta e apresentação de ticker 24h, bid/ask, spread, volume base, VWAP, high/low, negócios, profundidade 1%, imbalance, proveniência, horário e limitações.
- CI run `52964586081` concluído success: 578 testes unitários e 6 testes Chromium E2E aprovados. E2E verifica cartão, input, botão, tratamento de sessão ausente e captura desktop/mobile.
- Artifact visual `18329882242` inspecionado; cartão visível e layout desktop/mobile responsivo.
- **Publicação:** PR #215 não foi publicada no Render. AutoDeploy desligado; deploy manual ainda depende de revisão/autorização do CEO.
- **Limite:** painel consulta Ticker e Depth pela rota autenticada; Kraken ainda não está integrado ao seletor de candles/radar/estratégia. OHLC e trades históricos permanecem pendentes. Conectividade live Render não foi comprovada.


## Kraken Spot — fonte OHLC em revisão — PR #216 — 31/12/2026

- PR #216 aberta: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/216.
- Adiciona OHLC público Kraken Spot para 1m, 5m, 15m, 30m, 1h, 4h, 1d e 1w; usa o marcador `last` para excluir a vela atual; exige 60 candles fechados e limita a 500.
- Integra `source=kraken_spot` na análise técnica e multiagente; falha Kraken não faz fallback para Binance. O contexto de livro/ticker, quando solicitado, é da própria Kraken.
- Volume base é mantido como reportado; VWAP e contagem do último candle ficam como metadados. Taker-buy não é fornecido e não é inferido. Multiagente mantém análise-only e bloqueia paper trade/propostas nesta venue.
- UI recebe seletor Kraken no formulário de análise e fluxo guiado; formulário de análise é ligado à rota e mostra evidências OHLC específicas.
- Foram adicionados testes para parser OHLC, exclusão de candle atual, análise técnica sem taker-buy fabricado, rota, ausência de fallback, multiagente e UI/E2E.
- **Estado:** PR aberta; CI do HEAD atual `92bbcd09ba0b37c1748a42317f29d8ed977baee5` em andamento. Não marcar concluído nem fazer deploy até CI verde e revisão.
- Referência oficial: https://docs.kraken.com/exchange/guides/general/historical-data.


## Kraken Spot — fonte OHLC integrada — PR #216 — 31/12/2026

- PR #216 integrada por squash à `main`: merge commit `b4df8452dd48e0692140d8e462bbe76ffee2345d`.
- CI final HEAD `d5735a7d1fdeb4179339227bcfcce3657fd93b71`, run `52965904196`: success, 588 testes unitários aprovados e 7 Chromium E2E aprovados.
- Kraken Spot agora é fonte explícita de candles OHLC fechados para a análise técnica e multiagente. Suporta 1m, 5m, 15m, 30m, 1h, 4h, 1d e 1w; usa marcador `last` para excluir vela em formação; exige 60 candles e limita a 500.
- Rota `GET /api/market/analysis?source=kraken_spot&symbol=XBTUSD&interval=1h&limit=100` integrada; `include_liquidity=true` anexa ticker e livro da própria Kraken, com consistência temporal/preço.
- UI inclui Kraken no seletor de fonte e fluxo guiado; formulário manual de análise foi conectado à API e apresenta evidências OHLC específicas.
- Multiagente usa contexto Kraken, não chama livro/candles Binance para esse venue e bloqueia proposta/paper trade; execução permanece desabilitada.
- Taker-buy volume não é fornecido pelo OHLC público e não é inferido. Volume-base é source-reported; VWAP/contagem do último candle ficam como metadados.
- **Publicação:** não houve deploy Render. AutoDeploy desligado; o commit de produção permanece anterior às PRs #211, #214, #215 e #216. Deploy manual e validação live ainda dependem de revisão/autorização do CEO.
- **Limites:** Kraken OHLC fornece até 720 candles fechados mais o atual; backtest histórico com Kraken e inclusão no radar multiactivo ainda não implementados; conectividade live no Render não comprovada.


## Pós-merge PR #216 — verificação main — 31/12/2026

- Main E2E run `52966187523` concluído `success`; 7 testes Chromium aprovados, incluindo cartão Kraken Spot e formulário de análise com sessão ausente.
- GitHub Pages deploy workflow run `52966187512` concluiu `success` para o commit `b4df8452dd48e0692140d8e462bbe76ffee2345d`. Isso é publicação do frontend estático no GitHub Pages, não deploy do serviço backend Render.
- O job unit-tests do push pós-merge foi skipped pela configuração do workflow; a validação completa foi executada no CI da PR #216 (588 testes unitários + 7 E2E, success).
- Render continua no deploy live commit `2f17f011443fd155fd1eafdddcbb49d9fd3a11dc` (PR #210). Nenhum deploy Render foi disparado; PRs #211, #214, #215 e #216 ainda não estão publicadas no backend.

### Reclassificação Kraken no checklist
- [x] Implementar adaptador Kraken Spot read-only — PR #214.
- [x] Expor feed no painel de corretoras — PR #215.
- [x] Integrar candles OHLC fechados à análise técnica e multiagente — PR #216.
- [ ] Publicar backend no Render após autorização/revisão do CEO.
- [ ] Validar ticker, livro e OHLC live pelo Render em região elegível.
- [ ] Integrar Kraken ao backtest/walk-forward histórico e radar multiactivo (limite público OHLC: até 720 candles fechados por resposta; não equivale ao histórico de 3.000 candles da Binance).


## Auditoria operacional — 31/12/2026, após deploy LIVE do backend

### Render / publicação
- Serviço `srv-dco4dr4ipgvc73e945r0` consultado novamente: ativo (`not_suspended`), plano Free, branch `main`, AutoDeploy desligado, health check configurado em `/health`.
- Deploy atual: `dep-dcr4v7dckfvc73b9a87g`, status `live`, commit `7afd462069a544f0aa575903579855ed848bb178`, finalizado em `2026-12-31T12:51:14Z`. O commit é documental e sucede a main que já contém PRs #211 e #214–#216; o deploy anterior #210 foi desativado após o novo deploy.
- Eventos Render confirmaram build succeeded e deploy succeeded. Logs após a publicação mostram `/health` HTTP 200 e respostas HTTP 200 em rotas da aplicação (`/api/browser/devices`, `/api/paper/trades`, `/api/snapshot`, `/api/market/proposals`, `/api/chat/history`, `/api/market/forecasts`). Isso comprova disponibilidade e resposta das rotas consultadas, não a validação funcional autenticada de cada fluxo.
- Lista de variáveis diretas do serviço contém `CENTRAL_API_TOKEN` e `CENTRAL_DATABASE_URL`; não contém `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` nem `MT5_BRIDGE_TOKEN`. O conector Render não lista variáveis herdadas de Environment Groups; portanto, a ausência definitiva ainda depende de inspeção desses grupos. Valores secretos não foram lidos.
- Não alterar ou gerar chave mestra sem plano de guarda/backup pelo CEO: perda da chave pode tornar credenciais cifradas irrecuperáveis. Não cadastrar API key Binance antes de confirmar a chave mestra.
- AutoDeploy continua desligado; commits futuros não publicam automaticamente. O deploy atual contém as alterações até PR #216.

### Kraken Spot — estado após deploy
- PRs #214, #215 e #216 estão incorporadas na main e o backend que as contém está LIVE no Render.
- O deploy e os health checks foram confirmados; ainda não foi possível comprovar uma chamada autenticada de análise Kraken no Render. A consulta de logs desde o deploy não encontrou chamadas a `/api/market/analysis` ou `/api/market/kraken`; logo, não marcar conectividade live funcional como concluída.
- OHLC público Kraken continua limitado a até 720 candles fechados mais o candle atual retornado; backtest/walk-forward Kraken e inclusão no radar multiactivo continuam pendentes. Não inferir taker-buy volume ausente.
- Não misturar dados, volume ou liquidez entre venues.

### Neon / persistência
- Projeto Neon `summer-feather-93843327`, nome `central-de-inteligencias.`, região `aws-sa-east-1`; branch production/default `br-falling-smoke-b6h6a632` está `ready`.
- Schema contém as tabelas da aplicação: `runtime_state`, `market_forecasts`, `audit_log`, `trade_proposals`, `paper_trades`, `manual_market_snapshots`, entre outras.
- Leitura e escrita temporária com rollback no Neon foram previamente comprovadas. A variável `CENTRAL_DATABASE_URL` existe no Render, mas seu valor não foi lido; não é possível provar que aponta para este projeto/branch. Falta validação integrada Render → Neon por fluxo não destrutivo e autorizado.

### PR #212 — ponte local Binance
- Último estado conhecido permanece Draft, não integrada; implementação atual aceita somente `ping`. Não consulta saldo/posições, não lê Binance e não envia ordens.
- CI do HEAD registrado anteriormente: 569 testes unitários + web-e2e aprovados. Isso valida o código testado, não pareamento real.
- Não promover/mesclar a PR enquanto o escopo de leitura Binance não estiver implementado e revisado. Nenhum pairing code ou token foi gerado.

### Bloqueios que dependem do CEO / dispositivo
1. Inspecionar Environment Groups do Render para confirmar se `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` está herdada; se não estiver, gerar e guardar a chave mestra com backup seguro fora do chat antes de cadastrar no Render.
2. Confirmar no painel Render qual Environment Group e qual projeto/branch Neon correspondem a `CENTRAL_DATABASE_URL`; não copiar nem compartilhar a connection string.
3. Testar relatório com sessão CEO autenticada; não compartilhar token/cookie no chat.
4. Extensão Chrome: atualizar, parear e autorizar uma aba no Chrome real, se a frente permanecer no escopo vigente.
5. MT5: validar ponte local no PC Windows; não compartilhar tokens.
6. IQ Option e Quotex: fornecer CSVs reais exportados das contas, sem credenciais.
7. Aceite visual final em Android/PC.

### Próxima engenharia autônoma
- Prosseguir com auditoria funcional do backend publicado e da análise Kraken sem credenciais; implementar backtest/radar Kraken apenas após revisar limites e proveniência.
- Revisar a PR #212 e manter Draft até que a leitura local Binance esteja implementada e coberta por testes.
- Continuar validação estatística das previsões com separação OOS, origem e custos; não confundir processamento agendado com performance preditiva.
- Preservar execução financeira real desabilitada. Nenhuma ordem real foi enviada.


## Continuação autônoma — 31/12/2026

### Kraken Spot — backtest, walk-forward e radar
- PR #217 aberta: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/217.
- Implementação proposta: fonte explícita kraken_spot para backtest e walk-forward, mantendo Binance como padrão; Kraken usa somente seus próprios OHLC e fica limitada a 500 candles fechados por execução.
- Interface de backtest inclui seletor Binance/Kraken e limite correspondente. Radar guiado contempla oito pares Kraken (XBTUSD, ETHUSD, SOLUSD, XRPUSD, ADAUSD, DOGEUSD, LINKUSD e LTCUSD), consultando candles e livro da mesma venue; sem fallback ou agregação cruzada.
- Testes de API e E2E foram acrescentados. Limitações explícitas: Kraken OHLC não informa taker-buy; spread histórico não existe e permanece premissa; dados insuficientes bloqueiam o backtest.
- CI inicial da PR #217, run #947 (52969393306), falhou: job web-e2e por teste tentando interagir com etapa guiada que ainda estava oculta; job unit-tests por quatro expectativas antigas de texto na interface após a mudança de nomenclatura. Não foi identificado erro de cálculo do backtest nesse log; isso não equivale a provar ausência de bugs.
- Correções feitas na branch: testes unitários atualizados para os textos atuais e E2E agora avança as etapas guiadas antes de selecionar o radar. Commits: 95d21692d731f884d3386e3ef9390d33f6fa647a e f0dd1b4f213c7095470cd797c09e1d5db3a8950a.
- Estado atual: PR #217 aberta, mergeable; CI do HEAD corrigido ainda aguardando início/resultado. Não integrar nem publicar antes de CI verde e revisão.

### Revisão de bloqueios de infraestrutura
- Deploy Render continua LIVE, commit publicado 7afd462069a544f0aa575903579855ed848bb178; AutoDeploy desligado.
- Variáveis diretas observadas no Render: CENTRAL_API_TOKEN e CENTRAL_DATABASE_URL. CENTRAL_CREDENTIAL_ENCRYPTION_KEY e MT5_BRIDGE_TOKEN não aparecem entre as variáveis diretas; Environment Groups não foram inspecionados por ferramenta disponível. Não ler valores de segredos.
- A existência de CENTRAL_DATABASE_URL não prova que aponta para o Neon production/default branch inspecionado. Vínculo integrado permanece não confirmado.
- Não configurar credenciais Binance antes de confirmar e fazer backup seguro da chave mestra de criptografia. Não substituir chave existente sem procedimento de migração/backup.

### Próximas ações autônomas
- Aguardar/inspecionar CI da PR #217, corrigir falhas e repetir somente os jobs necessários.
- Revisar a implementação e testes de venue isolation, cobertura de candles, gates do radar e compatibilidade dos timeframes Kraken.
- Após CI verde, revisar PR e integrar; então publicar manualmente no Render (AutoDeploy desligado) e validar Kraken live com sessão CEO disponível.
- Continuar as outras tarefas sem credenciais: análise estática, documentação e revisão de confiabilidade.

### Limites de intervenção CEO
- Configuração/backup de chave mestra, confirmação de Environment Group e projeto Neon no Render, validação de relatório com sessão CEO, atualização/pareamento real de extensão Chrome, ponte MT5 em PC Windows, importação dos CSVs reais e confirmação visual em dispositivos.
- Execução financeira real permanece desabilitada; nenhuma ordem real foi enviada.


## PR #217 integrada — 31/12/2026

- [x] PR #217 — Kraken Spot em backtest histórico e walk-forward, mais radar multiactivo — merge squash concluído.
- [x] Merge commit: 30b8d07fd086f7041bd390857525bb214e37ffda.
- [x] CI da PR #217 no HEAD f0dd1b4f213c7095470cd797c09e1d5db3a8950a: run #948 (52969683572) concluído com sucesso.
- [x] Testes unitários: 591 aprovados.
- [x] E2E Chromium: 9 aprovados, incluindo seletor Binance/Kraken, limites de candles e radar Kraken de oito pares.
- [x] Falhas iniciais de CI #947 corrigidas: quatro expectativas antigas de texto nos testes unitários e E2E que tentava selecionar campo da etapa guiada oculta.
- [x] Venue isolation: Kraken usa somente candles/livro Kraken; Binance continua fonte padrão; limite backtest Kraken 500 candles fechados; sem taker-buy fabricado nem spread histórico presumido.
- [ ] CI pós-merge na main ainda não observado.
- [ ] Publicar merge #217 no Render (AutoDeploy desligado).
- [ ] Validar chamadas Kraken de análise, backtest e radar no backend Render com sessão CEO disponível.
- [ ] Validar dados e gates em execução live; CI não substitui teste com a API real.

Segurança: alteração somente de leitura e simulação; nenhuma ordem real foi enviada. Execução financeira real continua desabilitada.


## Fechamento parcial de engenharia — 31/12/2026

### Concluído nesta continuação
- [x] PR #217 integrada: backtest, walk-forward e radar multiactivo Kraken Spot com separação por venue.
- [x] CI PR #217 run #948: 591 unitários + 9 E2E Chromium aprovados.
- [x] Falhas da primeira CI corrigidas; E2E confirmado verde após navegar até a etapa correta do assistente.
- [x] Backend Render atualizado para o merge #217; deploy dep-dcr56ojtqb8s738f1k1g LIVE, commit 90a95366239b84221ecda7564de4e6ab2a4b52af.
- [x] Build succeeded, health check /health HTTP 200; nenhum log error/fatal na janela consultada após o deploy.
- [x] Mapa e lista de pendências atualizados para refletir merge/publicação.

### Ainda não comprovado / depende de acesso CEO ou teste live
- [ ] Kraken: testar chamada autenticada de análise, backtest e radar no Render com sessão CEO; deploy e health 200 não bastam.
- [ ] Binance: verificar se CENTRAL_CREDENTIAL_ENCRYPTION_KEY existe em Environment Group; não consta nas variáveis diretas listadas. Fazer backup seguro antes de configurar/substituir.
- [ ] Neon: provar que CENTRAL_DATABASE_URL do Render aponta para o projeto/branch Neon inspecionado e validar gravação integrada não destrutiva.
- [ ] Relatório: executar clique/geração com sessão CEO autenticada.
- [ ] Extensão Chrome: atualizar, parear e validar comando no navegador real, se mantida no escopo vigente.
- [ ] MT5: validar ponte local no PC Windows.
- [ ] IQ Option/Quotex: importar CSVs reais exportados pelo usuário.
- [ ] Estatística: validar previsões fora da amostra, calibração, cobertura e desempenho após custos; workflow executado não prova rentabilidade.
- [ ] Revisão visual final em dispositivos do CEO.

### Limites e segurança
- Kraken OHLC público não fornece taker-buy; não inferir. Backtest Kraken limitado a 500 candles por execução; não equivale ao histórico Binance de até 3.000.
- Não somar volume ou liquidez entre venues.
- Execução financeira real permanece desabilitada; nenhuma ordem real foi enviada.


## OKX Spot integrado e publicado — 31/12/2026

### Entrega #218
- [x] PR #218 integrada por squash na main: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/218.
- [x] Merge commit: 8722fb2f2ac27b593f694269fe46d18b704d16d3.
- [x] Adaptador oficial público OKX Spot: ticker 24h, bid/ask, spread, volumes base/quote, livro com até 20 níveis por lado, profundidade quote em 1% do mid e imbalance.
- [x] OHLC histórico com paginação limitada, apenas candles confirm=1, metadados de volume base/quote e proveniência da venue.
- [x] Fonte OKX integrada à análise técnica e multiagente, sem fallback/contaminação de Binance ou Kraken; paper trading e execução permanecem bloqueados para OKX.
- [x] UI: seletor manual e guiado, painel Minhas Corretoras, instrumento default BTC-USDT e exibição de evidências/proveniência.
- [x] CI PR #218 HEAD abdff2146e9ede04a3d30fa07e6bc7edc98f1da4 — run #964 (52971345917) verde: 603 testes unitários e 11 E2E Chromium; run #963 também verde.
- [x] GitHub Pages deploy workflow #104 (52971601952) concluído com sucesso.
- [x] Render deploy dep-dcr5btavcj2c73abnugg publicado LIVE; build succeeded às 13:17:50Z, deploy concluído às 13:18:07Z; commit 8722fb2f2ac27b593f694269fe46d18b704d16d3.
- [x] Render logs após publicação: /health HTTP 200, GET / HTTP 200, startup complete e serviço LIVE.
- [x] API pública oficial OKX consultada externamente: ticker BTC-USDT, livro e history-candles responderam; OHLC inclui confirm=0 para candle corrente e confirm=1 para candles fechados. A Central filtra confirm=1.
- [x] CI pós-merge na main (run #965 / 52971601965) concluído: E2E Chromium 11/11 aprovados; job unit-tests foi marcado skipped (não contar como nova execução de unitários; PR CI já aprovou 603).
- [ ] Teste funcional autenticado pelo app Render — painel OKX e análise BTC-USDT — não executado porque exige sessão CEO; E2E confirmou que sem sessão o acesso é bloqueado.

### Limitações e integridade dos dados
- [x] Não usa API Key, credenciais, saldo, posições, ordens ou transferências OKX.
- [x] OHLC público não informa taker-buy; não inferir agressão compradora.
- [x] Spread histórico não está disponível; qualquer backtest precisa declarar hipótese de spread/custos.
- [x] Volume e liquidez ficam segregados por venue.
- [x] Execução real continua desabilitada; nenhuma ordem real foi enviada.

### Pendências que exigem acesso CEO/dispositivo
- [ ] Abrir app Render com sessão CEO e consultar OKX Spot BTC-USDT; confirmar painel e análise técnica no dispositivo real.
- [ ] Confirmar Environment Groups e chave mestra CENTRAL_CREDENTIAL_ENCRYPTION_KEY; variável não aparece na lista de variáveis diretas do serviço Render. Não cadastrar API Binance privada antes de confirmar/backup seguro.
- [ ] Confirmar destino efetivo de CENTRAL_DATABASE_URL e validar escrita integrada não destrutiva no Render → Neon.
- [ ] Relatório: executar geração com sessão CEO.
- [ ] Extensão Chrome: atualizar/parear e testar navegador real, conforme escopo vigente.
- [ ] MT5: validar ponte local no PC Windows.
- [ ] IQ Option/Quotex: importar CSVs reais.
- [ ] Previsões: validação estatística OOS, calibração e desempenho líquido de custos.
- [ ] PR #212 continua Draft/ping-only; leitura local Binance ainda não implementada, não integrar.

- [ ] PR #212: branch feat/local-binance-execution-bridge está 22 commits à frente e 55 atrás da main (diverged); não é mergeable. Precisa rebase/port controlado antes de nova revisão. Continua Draft e ping-only.


## Identidade visual e dashboard operacional — 31/12/2026

### Identidade visual aprovada e publicada
- [x] PR #225 integrada por squash na main; merge commit `de30014edce4a66b43377016c73226174cf793bd`.
- [x] Aplicado tema azul-marinho/azul-violeta, realces roxos e ciano, cartões e botões com contraste e sombras; responsividade mantida.
- [x] Alteração de apresentação sem reescrever rotas, IDs, handlers ou regras de negócio.
- [x] PR #225: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/225.

### Dashboard operacional — PR #226
- [x] PR #226 integrada por squash; merge commit `699be5b80fbff1a623f8c602362f3a15d8844f0e`.
- [x] Painel adicionado à Visão Geral com posições simuladas abertas, resultado realizado por moeda de cotação, resultado não realizado estimado, taxa de operações positivas e lista das posições.
- [x] Gráfico de fechamentos OHLC/candles reais da fonte escolhida na área de mercado, exibindo fonte e horário do último candle fechado.
- [x] Marcação de posições solicita candles explicitamente da mesma venue registrada (Binance Spot, Kraken Spot ou OKX Spot); não usa fallback entre corretoras.
- [x] Atualização manual e polling de 60 segundos enquanto a página está visível; usa sessão CEO por cookie HTTP-only ou Bearer token.
- [x] Estados de sessão/consulta/fonte indisponível; sem valores de lucro ou saldo fictícios.
- [x] Teste unitário CI run #990 / `53001059282`: 41 testes impactados aprovados.
- [x] E2E Chromium run #990: screenshots e renderização desktop/mobile aprovados.
- [x] Render deploy `dep-dcr8aajl550s73eeqco0`, commit `699be5b80fbff1a623f8c602362f3a15d8844f0e`, build/deploy success e status LIVE.
- [x] Logs pós-deploy: startup complete, HEAD/GET / HTTP 200 e GET /health HTTP 200.
- [ ] Validação visual autenticada pelo CEO no PC/Android e confirmação dos dados da carteira simulada ainda pendentes.

### Limites importantes do dashboard
- [x] Posições e PnL são exclusivamente paper trading; nenhuma ordem real é enviada.
- [x] Resultado não realizado é estimativa com base no último candle fechado e custos da posição, não preço de fill nem mark price contínuo da corretora.
- [x] Atualização é polling a cada 60 segundos, não WebSocket/stream tick-a-tick.
- [x] Saldo real e posições de conta de corretora não aparecem: leitura privada da conta não foi integrada a este dashboard.
- [x] Agentes são listados como papéis e não são apresentados como “online” sem consulta ao estado runtime.
- [x] Resultados de moedas de cotação diferentes não são somados entre si.
- [ ] Evoluir para feed de posições/fills de corretoras e eventos do motor de execução, após autorização e validação de segurança; manter simulação e live em painéis/estados distintos.
- Segurança: execução financeira real permanece desabilitada; nenhuma ordem real foi enviada.



## Correção do chat do Gerente-Geral — PR #227 (31/12/2026)

### Diagnóstico baseado no teste do CEO
- [x] Falha do provedor: resposta sem texto final/campo content válido.
- [x] Resposta inadequada com snapshot persistido de 28/12 para solicitação de mercado atual.
- [x] Parser não reconhecia consistentemente “entrada”, “stop”, “alvo” e “alguma oportunidade?”.
- [x] Consulta Futures não estava separada do fluxo Spot.

### Implementação, integração e publicação
- [x] PR #227 integrada à main por squash; merge commit `ad6c8ab8693db1260c00499946015e05d40f98a4`, 31/12/2026 17:00:26 UTC.
- [x] Parser reconhece pedidos de entrada, stops, alvo, compra/venda e oportunidades, distinguindo perguntas educativas sobre stop.
- [x] Solicitação sem ativo não usa snapshot antigo: pede par/timeframe ou direciona explicitamente ao Radar.
- [x] Binance USD-M Futures separado de Spot; contrato explícito retorna mark/index, funding, open interest, livro e ticker 24h com timestamp e limitações.
- [x] Saída vazia/malformada do provedor fica elegível ao fallback gratuito configurado.
- [x] CI de regressão equivalente no código integrado: run #996 / 53004249131, 630 testes unitários aprovados; E2E web skipped porque não houve alterações na interface.
- [x] Render deploy `dep-dcr8kc0n74is739919jg`, commit `ad6c8ab8693db1260c00499946015e05d40f98a4`, status LIVE.
- [x] PRs #228 e #229 fechadas sem merge por duplicarem a correção #227.

### Validação CEO ainda pendente
- [ ] Repetir no chat autenticado: BTC/USDT, pedido de entrada simulada com stop-loss e stop gain; verificar análise atual, fonte, timeframe e timestamp.
- [ ] Consultar Futures sem contrato (deve informar que varredura multiactivo Futures ainda não está habilitada) e depois com BTC/USDT (deve mostrar contexto Futures sem fallback Spot).
- [ ] Confirmar no painel que nenhuma posição simulada foi aberta sem os parâmetros e a confirmação exigidos.

### Limites mantidos
- A correção Futures entrega contexto público de derivativos, não varredura multiactivo nem análise técnica completa de candles Futures.
- A análise não deve inventar entrada, stop ou alvo sem evidência técnica suficiente.
- Execução financeira real permanece desabilitada; nenhuma ordem real foi enviada.


## Plano aprovado para revisão da arquitetura multiagente — 31/12/2026

### Motivo e diagnóstico
- [x] Teste funcional do CEO identificou falha de análise BNB/BRL: coleta de mercado e validações quantitativas foram concluídas, mas todos os agentes e o Gerente-Geral falharam com `Conteúdo da análise excedeu o limite interno seguro após compactação`.
- [x] Inspeção de `central/agent_runtime.py` identificou limites atuais `MAX_USER_CONTENT_BYTES = 8_000` e `MAX_REQUEST_BYTES = 16_000`, compactação de snapshot/prior findings e verificação do tamanho total incluindo system prompt.
- [x] O erro observado é compatível com o limite interno de payload após compactação; não deve ser atribuído automaticamente a limite de tokens/quota do provedor.
- [x] Branch de trabalho criada: `fix/agent-runtime-payload-budget`. Na data deste registro, a branch existe, mas ainda não contém a implementação desta revisão.
- [x] Foi discutida e recomendada uma arquitetura padrão com três chamadas de IA por análise completa. **Este registro formaliza o plano; não significa que a arquitetura já foi implementada ou publicada.**

### Arquitetura-alvo proposta
1. **Analista de Mercado:** primeira análise integrada com tendência, estrutura de preço, indicadores, suportes/resistências, volume, liquidez, dados da venue, timestamp e contexto macro/notícias quando disponível.
2. **Revisor Cético e de Risco:** revisão independente usando as evidências originais e a análise primária; deve apontar inconsistências, dados ausentes, invalidação, risco e entradas prematuras.
3. **Gerente-Geral:** síntese final, aplicação dos gates de qualidade/segurança e conclusão clara: oportunidade válida, sem entrada, ou inconclusivo por insuficiência/indisponibilidade de dados.
- As sete funções especializadas existentes não devem ser simplesmente apagadas. Indicadores, estrutura técnica, volume, liquidez, macro/notícias, risco e validações devem continuar como módulos determinísticos/de dados, acionados conforme a necessidade. Não exigir uma chamada individual de LLM para cada especialidade em toda análise.
- Especialistas adicionais poderão ser chamados sob demanda quando o ativo, mercado ou evidência justificar; o fluxo padrão deve permanecer em três chamadas.
- O Revisor deve receber evidências quantitativas originais suficientes para auditar o Analista; o Gerente deve receber síntese concisa, gates e referências às evidências, sem perder rastreabilidade.

### Plano técnico de execução
- [ ] Inspecionar `central/agent_runtime.py`, orquestrador, configuração de agentes/provedores e testes existentes na branch de trabalho e na main atual.
- [ ] Redesenhar orçamento de contexto por provedor/modelo e por papel, considerando system prompt + user payload; não confundir bytes com tokens nem usar janela de contexto teórica como quota gratuita disponível.
- [ ] Substituir o teto rígido que causa falha por orçamento adaptativo com limite superior seguro por modelo/provedor; compactar por prioridade e manter campos essenciais: ativo, venue/mercado, timeframe, preços, timestamps, candles/indicadores, níveis, volume, liquidez, validações, limitações e gates.
- [ ] Criar projeções de contexto específicas para Analista, Revisor e Gerente; remover redundâncias e dados de baixa prioridade sem apagar evidência necessária à auditoria.
- [ ] Implementar fluxo padrão de três agentes, com especialistas adicionais apenas sob demanda; manter cálculos determinísticos independentes do LLM.
- [ ] Implementar política explícita de provedores/modelos gratuitos permitidos, sem fallback acidental para rota paga; respeitar cotas por conta/projeto, cooldown, Retry-After/backoff e evitar loops de tentativas.
- [ ] Definir orçamento operacional inicial de referência de até quatro análises completas por dia, sem obrigação de consumir a cota. Se não houver quota gratuita ou dados suficientes, informar/bloquear em vez de produzir resposta artificial. Ajustar limites por configuração e evidência real das contas.
- [ ] Tratar resposta vazia/malformada, indisponibilidade e rate limit com estado explícito; não marcar análise como concluída quando qualquer etapa obrigatória falhar.
- [ ] Preservar segurança: nenhuma ordem real; nenhuma posição simulada aberta sem parâmetros e confirmação explícita; execução real continua desabilitada.

### Testes e critérios de aceite
- [ ] Testar payloads pequenos, típicos e grandes, incluindo system prompts longos; comprovar que o orçamento não falha em casos normais e bloqueia payloads realmente excessivos com mensagem diagnóstica útil.
- [ ] Testar que o fluxo padrão faz três chamadas LLM e que módulos determinísticos continuam disponíveis sem chamadas extras.
- [ ] Testar que o Revisor recebe evidências originais e consegue apontar divergências; o Gerente recebe revisão, gates e dados suficientes para justificar a conclusão.
- [ ] Testar falha de cada provedor, resposta vazia, rate limit, timeout e fallback exclusivamente gratuito permitido.
- [ ] Testar que nenhuma falha vira falso “sem oportunidade” nem falso “oportunidade válida”; distinguir conclusão negativa de análise inconclusiva.
- [ ] Testar que nenhuma posição paper é criada sem confirmação e que nenhuma ordem real pode ser enviada.
- [ ] Executar CI, revisar diff e abrir PR. Integrar/publicar somente com CI verde e revisão satisfatória; Render tem AutoDeploy desligado, portanto eventual publicação exige deploy manual e verificação.
- [ ] Atualizar este mapa, o espelho em `docs/MAPA_MENTAL_DA_CENTRAL.md` e `docs/CEO_ACTIONS_PENDING.md` com SHAs, CI, PR, deploy e limites reais após cada etapa comprovada.

### Meta e limites
- Meta inicial de planejamento: até quatro análises completas por dia, priorizando qualidade e completude sobre quantidade; não é garantia de disponibilidade nem de quota.
- A política de R$0 permanece obrigatória: não usar rota paga, não cadastrar cartão e não exceder cotas gratuitas. Limites efetivos precisam ser confirmados nas contas/provedores configurados.
- O tamanho de contexto anunciado por um modelo não equivale a tokens/minuto ou requisições/dia disponíveis no plano gratuito.
- Nenhuma alteração foi ainda implementada, testada, integrada ou publicada como parte deste plano.
- Execução financeira real permanece desabilitada; nenhuma ordem real foi enviada.


## Implementação e publicação da arquitetura de três etapas — PR #230 — 31/12/2026

### Estado de entrega
- [x] PR #230 integrada por squash à main: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/230.
- [x] Merge commit: `1b313ee6ae5757cec2371908f36bf3166c436780`.
- [x] Branch de implementação: `feat/three-agent-market-review`; a branch preliminar `fix/agent-runtime-payload-budget` não é a branch final integrada.
- [x] Fluxo padrão alterado para até três chamadas sequenciais: Analista de Mercado → Revisor Cético e de Risco → Gerente-Geral.
- [x] Funções de macro/notícias, técnica, volume, liquidez e risco continuam como módulos determinísticos/de dados do snapshot; não geram uma chamada LLM individual obrigatória em cada análise.
- [x] O Revisor recebe snapshot de mercado e análise primária; o Gerente recebe análise, revisão independente e gates.
- [x] Falha do Analista ou do Revisor interrompe as etapas seguintes e gera estado inconclusivo/bloqueado; não mascara falha como “sem oportunidade”.
- [x] Gate determinístico exige validação independente aprovada e revisão `clear` antes de qualquer proposta paper.
- [x] Diário de previsões ajustado para exigir os dois especialistas obrigatórios e o Gerente, não os seis papéis antigos.
- [x] Interface e histórico atualizados para as três etapas. Relatório determinístico separado passou a ser descrito como sete módulos analíticos, não sete chamadas LLM.

### Correção do orçamento de contexto
- [x] Removido o limite rígido anterior de 16 KB que causava `Conteúdo da análise excedeu o limite interno seguro após compactação`.
- [x] Novo orçamento progressivo: até 13.000 bytes para conteúdo do usuário e 22.000 bytes para a requisição total, incluindo system prompt.
- [x] Reserva de 900 tokens de saída no estimador de quota; orçamento de bytes é aproximação conservadora, não contagem exata de tokens.
- [x] Compactação por etapas e por papel; primeiro reduz redundância, narrativa, candles excedentes, notícias e eventos.
- [x] Contexto do Revisor preserva vetores essenciais para auditoria: SMA20/SMA50, RSI14 (51 fechamentos), níveis de 20 candles, volume de 20 candles, até 12 candles recentes e checks críticos de validação.
- [x] Contexto do Gerente prioriza síntese, revisão, limitações e gates; evita reenviar vetores extensos já auditados.
- [x] Chamadas serializadas para evitar rajadas de consumo de quota.

### Testes, integração e publicação
- [x] CI PR #230 run #1008 / 53011518123: 211 testes unitários aprovados; E2E responsivo desktop/mobile aprovado.
- [x] CI PR #230 run #1009 / 53011652986: 211 testes unitários aprovados; E2E responsivo desktop/mobile aprovado.
- [x] CI pós-merge main run #1010 / 53011861952: unit-tests e web-e2e concluídos com sucesso.
- [x] GitHub Pages workflow #110 / 53011861950: publicação concluída com sucesso.
- [x] Render AutoDeploy estava desligado; deploy manual executado: `dep-dcr9ch0u01pc73866h10`.
- [x] Render deploy LIVE no commit `1b313ee6ae5757cec2371908f36bf3166c436780`.
- [x] Logs pós-deploy: inicialização completa, GET / HTTP 200 e /health HTTP 200.
- [x] Consulta de logs error/fatal entre 17:52:04Z e 17:53:00Z: nenhum erro novo.
- [ ] Teste funcional autenticado pelo CEO com provedor real e dados de mercado atuais ainda não executado; CI e health check não substituem a chamada real autenticada.

### Validações pendentes do CEO
- [ ] Abrir https://central-de-inteligencias-2vea.onrender.com com sessão autenticada.
- [ ] Executar análise de BTC/USDT e confirmar três etapas, fonte, venue, timeframe, preço e timestamps atuais.
- [ ] Executar análise de BNB/BRL ou outro ativo e confirmar que não retorna o erro de limite de payload/compactação.
- [ ] Conferir que o Revisor apresenta gate e evidências, e que o Gerente-Geral entrega a síntese final.
- [ ] Confirmar que uma etapa indisponível resulta em análise inconclusiva/bloqueada, sem falsa conclusão.
- [ ] Confirmar que nenhuma posição simulada é aberta automaticamente e que execução financeira real permanece desabilitada.

### Limites ainda explícitos
- A meta de até quatro análises completas por dia é uma referência operacional, não um limite persistente implementado pela aplicação. Não foi criado contador diário compartilhado de análises; os limites e rate limits dos provedores continuam aplicáveis.
- O tamanho de contexto anunciado pelo modelo não equivale a TPM/RPD gratuito disponível. Quotas dependem da conta e do provedor.
- Não foi feita chamada autenticada a provedores de IA em produção nesta publicação; o CEO precisa executar o teste funcional no app.
- Execução financeira real continua desabilitada; nenhuma ordem real foi enviada.


## Atualização 31/12/2026 — prioridade de análise gráfica e oportunidades graduadas (em implementação)

### Diretriz aprovada pelo CEO
- [x] Prioridade máxima para análise gráfica/price action: tendência, topos/fundos, suportes e resistências como zonas, consolidação, rompimentos/retestes e padrões OHLC.
- [x] Padrões a avaliar: engolfo de alta/baixa, martelo, estrela cadente, pin bar, doji e rejeições, distinguindo padrão confirmado de formação.
- [x] Segunda prioridade: volume, fluxo e liquidez; diferenciar volume negociado, agressão executada e liquidez passiva do livro.
- [x] Indicadores clássicos passam a confirmação, não veto automático.
- [x] Macro/notícias passam a prioridade média; ausência de notícia não invalida sinal técnico.
- [x] Classificar oportunidades como forte, moderada ou antecipada/em observação; reservar sem entrada para ausência de estrutura negociável, invalidação material, dados essenciais inválidos/desatualizados ou risco-retorno inviável.
- [x] Ausência de dado opcional deve ser divulgada como lacuna, não tratada automaticamente como falha crítica.
- [ ] Validar estatisticamente se price action, níveis, consolidação e candles têm vantagem em diferentes ativos/timeframes. A experiência relatada pelo CEO motiva prioridade de teste, mas ainda não comprova desempenho geral.
- [ ] Comparar indicadores individualmente e em combinação; não promover vencedor sem amostra fora da amostra (OOS).

### Implementação técnica em andamento
- [x] Branch criada: `feat/price-action-priority-opportunity-engine`.
- [x] Prompts do Analista/Revisor/Gerente atualizados para priorizar price action e reduzir bloqueios por ausência de contexto opcional.
- [x] Validação determinística distingue `passed_with_gaps` de falha material; lacunas informativas não devem, isoladamente, bloquear proposta.
- [ ] Testes unitários, integração, CI e revisão do diff.
- [ ] PR, integração e publicação manual Render (AutoDeploy off) somente após CI verde.
- [ ] Teste funcional autenticado e avaliação prospectiva.
- Execução real permanece desabilitada; nenhuma ordem ou posição simulada deve ser aberta automaticamente.


## Correção de roteamento Forex e perfil de opções binárias — PR #232 — 31/12/2026

### Implementação proposta
- [x] Parser reconhece pares Forex compactos como `EURUSD` e encaminha para a ponte local MetaTrader 5 (somente leitura), em vez de tentar Binance/OKX/Kraken Spot.
- [x] Pedido sem timeframe varre os períodos já configurados no bridge MT5: 15m, 1h, 4h e 1d. Os snapshots são comparados e enviados em um único contexto consolidado ao pipeline Analista → Revisor → Gerente, evitando multiplicar chamadas LLM por timeframe.
- [x] Timeframe explicitamente solicitado mantém consulta focada nesse período.
- [x] Perfil `binary_options` separado para IQ Option/Quotex, selecionado explicitamente na mensagem; exige CSV recente da plataforma indicada e nunca substitui o feed por Binance ou MT5.
- [x] Prompts de opções binárias priorizam corpo/pavios, rejeições, consolidação, engolfo, doji, rompimento e alinhamento de timeframes curtos. Notícias/macro não são gates de entrada; tick volume não é descrito como volume centralizado.
- [x] Oportunidade neutra/em observação é preservada como classificação analítica, sem converter automaticamente em entrada. Não inventar CALL/PUT, expiração, payout ou probabilidade sem dados específicos.
- [x] Execução financeira permanece desabilitada; nenhuma ordem é enviada.
- [x] Testes adicionados para parser EURUSD, roteamento IQ Option, exigência de plataforma e fluxo de varredura multi-timeframe; teste para preservar grau neutro.

### Dependências e limites operacionais
- Forex depende de snapshots EURUSD recentes enviados pela ponte MT5 local; o arquivo de configuração de exemplo já contempla EURUSD e 15m/1h/4h/1d.
- A ponte deve permanecer aberta no PC, conectada ao terminal MT5, e o símbolo precisa estar disponível no Market Watch.
- IQ Option/Quotex não possuem feed oficial de varejo integrado aqui; análise exige importação de candles CSV recentes da própria plataforma, em cada timeframe desejado.
- Em Forex/CFDs, tick volume é proxy de atividade, não volume negociado consolidado; a ponte MT5 não fornece profundidade completa de livro.
- Sem CSV da plataforma, a análise binária deve retornar indisponível, sem usar dados de outro mercado como substituto.

### Estado de validação
- [x] Job web-e2e sem falha, mas checks reais de browser/responsividade foram pulados porque não houve alteração de interface; não contabilizar como E2E executado.
- [x] PR criada: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/232.
- [x] Branch: `feat/forex-multitimeframe-binary-options-profiles`.
- [x] CI no SHA final `3718bee8c323290dd8438505a3ee0f5460d38f27`, run #53028100930: 640 testes unitários aprovados.
- [x] PR #232 integrada por squash; merge commit `f80b19d78e1fa26e886f3a328f582cc01ddbd477`.
- [x] Deploy manual Render `dep-dcrb3s0n74is739hhtk0` LIVE no merge commit `f80b19d78e1fa26e886f3a328f582cc01ddbd477`.
- [x] Logs pós-deploy: startup completo, GET `/` HTTP 200, `/health` HTTP 200; consulta de níveis error/fatal no intervalo pós-deploy retornou zero eventos.
- [ ] CEO: teste autenticado hoje enviando exatamente `EURUSD procura oportunidades` sem timeframe; confirmar períodos retornados, fonte MT5, timestamps e coordenação das três etapas.
- [ ] CEO: teste separado de IQ Option ou Quotex após importar CSV próprio; confirmar que notícias/macro não bloqueiam a leitura gráfica.


## Registro operacional — 31/12/2026 — MT5 IPC timeout e diagnóstico Binance

### Ponte MT5 local
- [x] Usuário executou `run.bat` em `C:\\mt5_bridge`; a ponte retornou `Não foi possível conectar ao terminal MT5: (-10005, 'IPC timeout')`.
- [x] Confirmado Python 3.11.9 x64 no ambiente virtual e pacote MetaTrader5 5.0.6231 instalado.
- [x] Confirmado terminal `C:\\Program Files\\MetaTrader 5\\terminal64.exe` em execução (processo observado anteriormente).
- [x] Tentativas de inicialização automática e com caminho explícito, timeout de 15s e 30s, retornaram `(-10005, 'IPC timeout')`; não repetir essas mesmas tentativas sem alterar a condição do teste.
- [ ] Diagnosticar incompatibilidade IPC/privilégios/instância do terminal e validar ping/snapshot ponta a ponta. Usuário pausou temporariamente o MT5 para priorizar consulta cripto; nenhuma conexão MT5 funcional foi comprovada.

### Binance — restrição de acesso regional
- [x] Histórico de testes registra respostas HTTP 451 em endpoints Binance a partir do ambiente/região de hospedagem, indicando restrição de elegibilidade/acesso regional para a rota testada.
- [x] Testes anteriores de Cloudflare Worker registraram resposta 200 em uma rota pública alternativa e 403 em outras rotas Binance; isso não comprova disponibilidade geral nem autoriza contornar restrições.
- [ ] Reproduzir diagnóstico controlado diretamente do backend Render, identificando endpoint, status HTTP, timestamp e corpo sanitizado, sem registrar chaves ou dados sensíveis.
- [ ] Separar claramente: (a) API pública de dados de mercado; (b) API privada autenticada; (c) endpoints Spot; (d) USD-M Futures. Não presumir que falha de uma rota implica indisponibilidade de todas.
- [ ] Verificar documentação e elegibilidade oficial da Binance para a região/conta. Não usar VPN, proxy, Worker ou roteamento para mascarar localização ou contornar bloqueio/regra regional.
- [ ] Se o acesso Binance não for permitido ou continuar indisponível, manter fallback transparente e isolado para OKX/Kraken, exibindo a venue realmente consultada; não rotular dados de outra corretora como Binance.
- [ ] Se acesso público permitido estiver disponível, corrigir a integração oficial no backend com timeout, retry/backoff, tratamento de 403/451, proveniência e testes por endpoint; nunca expor API keys.
- Segurança: execução financeira real permanece desabilitada; nenhuma ordem real enviada.


## Atualização regulatória Binance Brasil — fonte oficial verificada em 31/12/2026

- [x] FAQ oficial Binance Brasil consultada: https://www.binance.com/pt-BR/support/faq/detail/d79576b30c8240118a043129e0c21398 (publicada em 08/10/2026; atualizada em 23/12/2026).
- [x] A Binance declara que não oferece serviços de derivativos, incluindo Futuros, a residentes no Brasil pela conta brasileira.
- [x] A FAQ descreve acesso a Futuros apenas por conta internacional separada da entidade ADGM, sujeita a termos e enquadramento regulatório próprios; isso não deve ser presumido para a conta do CEO.
- [x] A conta brasileira migrou para a estrutura Binance Brasil; a FAQ descreve restrições para produtos como Margem e outros serviços.
- [ ] CEO confirmar se possui somente a conta brasileira ou também uma conta internacional separada ADGM. Não pedir API Key/Secret nem dados sensíveis.
- [ ] Separar na Central o estado de elegibilidade: Spot público/privado, Futuros, Margem e Opções, sem inferir disponibilidade de um produto a partir de outro.
- [ ] Para Futuros/Margem/Opções, não habilitar chamadas nem sugerir uso por conta brasileira quando o produto não estiver disponível; não tentar contornar HTTP 451/403 com VPN, proxy ou troca de domínio para mascarar localização.
- [ ] Diagnosticar Binance Spot separadamente, pois a restrição oficial de Futuros não prova que o acesso público Spot esteja indisponível. Validar no Render, por endpoint, com status HTTP e timestamp sanitizados.
- [ ] Se Spot falhar por bloqueio regional ou de rede, preservar alternativa oficial OKX/Kraken com identificação explícita da corretora; nunca atribuir dados dessas fontes à Binance.


## Evidência histórica específica — Binance API privada — 28/12/2026

- [x] Teste da API privada Binance Spot `GET /api/v3/account` em modo somente leitura retornou HTTP 451, código Binance 0, mensagem: `Service unavailable from a restricted location according to 'b. Eligibility'`.
- [x] O host oficial alternativo `api-gcp.binance.com` foi testado e também retornou HTTP 451; trocar o host não resolveu.
- [x] Dados públicos Binance Spot estavam funcionando no teste histórico. Portanto, não generalizar a falha da API privada para todos os feeds públicos Spot.
- [x] Não há evidência de que a API Key/Secret ou suas permissões tenham causado o HTTP 451; não regenerar nem substituir credenciais como tentativa de correção.
- [x] Restrição explícita do CEO: não contornar bloqueio geográfico; confirmar elegibilidade com o suporte oficial Binance.
- [ ] Aguardar confirmação da Binance sobre elegibilidade para API privada Spot da conta e região. Somente após eventual liberação oficial, repetir o teste autenticado.
- [ ] Até lá: manter Binance Spot pública para dados de mercado quando disponível; conta privada marcada como bloqueada por elegibilidade; execução real desabilitada.


## Atualização de execução — PR #233 integrada e deploy iniciado — 01/01/2027

- [x] PR #233 integrada via squash após CI verde no SHA `a2073c98e3ed3bb74d22e6a4e0c6229aec9d647d`; merge commit `3f25e0d70fe2f16068ac882ce8dad2119a8a016e`.
- [x] CI run `53078808498`: `unit-tests` e `web-e2e` concluídos com sucesso; o E2E executou verificações responsivas e enviou capturas desktop/mobile.
- [x] O gráfico de candles agora recebe os níveis observados de suporte/resistência e destaca consolidação heurística, sem alterar gates, sinais ou execução.
- [ ] Deploy Render `dep-dcrp2bqvcj2c7381r370` iniciado para o merge commit; aguardar estado `live` e validar `/health` antes de marcar publicação concluída.
- [ ] Melhorar a análise estrutural além dos extremos da janela: pivôs, agrupamento de zonas, toques/rejeições e validação histórica; overlays atuais não representam zonas institucionais confirmadas.
- [ ] Validação autenticada do gráfico no dispositivo do CEO ainda pendente.


## Confirmação de publicação — PR #233 — 01/01/2027

- [x] Deploy Render `dep-dcrp2bqvcj2c7381r370` finalizado com estado `live` no commit `3f25e0d70fe2f16068ac882ce8dad2119a8a016e` às `2027-01-01T11:43:03Z`.
- [x] Serviço Render ativo, branch `main`, AutoDeploy `off`, health check configurado em `/health`.
- [ ] Resposta HTTP do endpoint `/health` ainda não foi confirmada por uma chamada externa nesta sessão; não confundir estado `live` com health 200.
- [ ] CEO pode validar pelo Android: abrir o app, autenticar, executar análise BTC/USDT e confirmar gráfico com candles, suporte, resistência e faixa de consolidação quando aplicável.
- [ ] Próxima engenharia autônoma: evoluir extremos simples para zonas baseadas em pivôs, agrupamento, toques/rejeições e evidência estatística.


## PR #234 — zonas de suporte/resistência por pivôs — integrada — 01/01/2027

- [x] PR #234 integrada via squash; merge commit `16a2aff8b3bb2653a39292b5287a44c519e8e133`.
- [x] CI run `53133758320` (run #1039): `unit-tests` e `web-e2e` concluídos com sucesso.
- [x] Implementada detecção de pivôs confirmados com dois candles à direita, agrupamento por proximidade e métricas de toques, rejeições e distância.
- [x] Mantidos campos antigos para compatibilidade; sem mudança nos gates, sinais ou execução.
- [x] Adicionada visualização de faixas agrupadas no gráfico com fallback aos níveis anteriores.
- [x] Deploy ainda não realizado isoladamente; será publicado junto com a próxima integração validada.
- [ ] Validação estatística dos parâmetros (tolerância de 0,35%, pivô 2+2 candles e força por número de toques); manter como heurística experimental até backtest fora da amostra.

## PR #236 — roteamento BTC/BRL e análise técnica USD-M Futures — em validação — 01/01/2027

- [x] Causa raiz identificada: a Central encaminhava BTCBRL diretamente à API Binance USD-M, mas não existe contrato linear BTCBRL listado. A API exige um símbolo real de contrato; a falha conjunta de mark/funding e open interest era compatível com símbolo inválido, não prova de indisponibilidade geral da API pública.
- [x] Criada PR #236: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/236 — branch `feat/futures-contract-routing-and-technical-analysis`, head `9d7b4ea3f57ea11bdd1153d62172de94e6ca7ed3`.
- [x] Pedido BTC/BRL passa a ser roteado explicitamente para BTCUSDT; a resposta identifica o contrato real e mantém preço, volume e profundidade em USDT. Não há conversão cambial implícita nem uso de Spot como substituto.
- [x] Implementada coleta de candles fechados Futures em 15m, 1h, 4h e 1d, com SMA20/SMA50, RSI14, ATR14, volume relativo, taker-buy ratio, extremos dos últimos 20 candles e viés técnico descritivo.
- [x] Chat do Gerente-Geral e endpoint `/api/market/futures` preparados para expor o contexto de derivativos e os timeframes técnicos; execução real continua desabilitada.
- [x] Testes adicionados para mapeamento BTCBRL → BTCUSDT, indicadores e candles fechados; testes do chat atualizados.
- [ ] CI run `53135746481`: `web-e2e` passou; `unit-tests` ainda em execução na última consulta.
- [ ] Revisar e corrigir qualquer falha de teste antes do merge; não publicar enquanto CI unitário não estiver verde.
- [ ] Após merge, publicar manualmente no Render (AutoDeploy OFF) e verificar `/health`, `/api/market/futures?symbol=BTCUSDT` e análise do chat com BTC/BRL.
- [ ] Adicionar fonte independente e verificável de USDT/BRL antes de apresentar qualquer preço convertido para reais.
- [ ] Separar disponibilidade de dados públicos Futures de elegibilidade da conta e autorização de execução; nenhuma operação real deve ser enviada sem validação regulatória/operacional e aprovação explícita do CEO.
- Limitação: BTC/BRL → BTCUSDT é mapeamento para o contrato negociável, não contrato BTCBRL nem conversão cambial. Indicadores técnicos são heurísticos e ainda precisam de validação estatística fora da amostra.


## Atualização — PRs #237 e #238 integradas; fallback técnico CoinBoss publicado — 01/01/2027

### Diagnóstico confirmado da Binance USD-M
- [x] PR #237 integrada por squash: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/237; merge commit `cf649534a90362f01862655354391ec852f3dca5`.
- [x] Correção mantém análise técnica independente quando mark/funding e open interest falham; erros são expostos sem interromper outras famílias de dados.
- [x] Deploy Render `dep-dcrpmj2vcj2c7383nh00` LIVE; logs mostraram `/health` HTTP 200.
- [x] Teste real do CEO para BTCUSDT confirmou contrato correto, mas HTTP 451 nos endpoints USD-M e candles 15m/1h/4h/1d. O mapeamento BTCBRL → BTCUSDT resolveu o símbolo, não a restrição de elegibilidade/região. Sem dados válidos, não foi calculada tendência, volume, liquidez ou entrada.
- [x] Nenhuma ordem enviada; execução financeira desabilitada.
- [ ] Não repetir o teste como se o símbolo fosse o único problema; manter HTTP 451 como restrição e não contornar.

### PR #238 — contingência técnica CoinBoss
- [x] PR #238 integrada por squash: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/238; merge commit `87a236c5ec617398fa01246135f35b92128d1549`.
- [x] Adaptador `central/coinboss_futures.py`: API pública CoinBoss sem chave, somente GET, valida símbolo, resposta, OHLC, candles fechados e idade do último candle.
- [x] Timeframes: 1h, 4h e 1d. 15m não é suportado pelo endpoint gratuito.
- [x] Indicadores: SMA20/SMA50, RSI14, ATR14, volume relativo à média20 e extremos dos últimos 20 candles.
- [x] Taker-buy fica null porque o endpoint não fornece agressão compradora. Volume é em unidades do ativo-base, não volume cotado em USD.
- [x] Proveniência: rotulado CoinBoss. A documentação diz Binance USDT-M preferencial e OKX swap como fallback, mas o payload não expõe a venue por candle; não atribuir os dados a Binance ou OKX individualmente.
- [x] Fallback só é consultado quando candles diretos Binance USD-M estão indisponíveis; os dois blocos permanecem separados.
- [x] Nenhum fallback de livro de ofertas foi adicionado: cobertura de profundidade é parcial/freshness-sensitive. Livro, spread e profundidade permanecem indisponíveis quando Binance retorna 451.
- [x] CI PR #238: `unit-tests` success; `web-e2e` job success, mas etapas reais de browser foram skipped por ausência de alterações web. Não contar E2E visual como executado.
- [x] Render deploy `dep-dcrps6ss728c73djpqu0`, commit `87a236c5ec617398fa01246135f35b92128d1549`, LIVE em `2027-01-01T12:38:24Z`.
- [x] Logs: `Application startup complete`, `GET /health` 200, `GET /` 200 e `Your service is live`.
- [ ] Teste funcional autenticado do CEO: executar no chat `Análise de BTCUSDT em Futuros` e confirmar CoinBoss 1h/4h/1d, status, idade e limitações reais.
- [ ] Se CoinBoss retornar stale, indisponível ou payload inválido, não gerar sinal.
- [ ] Não generalizar cobertura de BTC para outros ativos sem teste.
- [ ] Continuar procurando fonte gratuita de livro Futures com snapshots atuais, timestamp por venue e qualidade auditável.

### Segurança e qualidade
- [x] Nenhuma API key nova ou dado privado de conta exigido.
- [x] Nenhum proxy, VPN, Worker ou troca de host para mascarar localização/contornar restrição Binance.
- [x] Execução real permanece desabilitada; Futures são operados manualmente pelo usuário.
- [ ] Não declarar análise CoinBoss operacionalmente validada até o teste autenticado retornar dados atuais no Render.


## Validação funcional CoinBoss pelo CEO e melhoria de auditoria — 01/01/2027

- [x] CEO repetiu a consulta `Análise de BTCUSDT em Futuros` após deploy #238.
- [x] Binance USD-M continuou HTTP 451, sem fallback Spot e sem tentativa de contornar elegibilidade.
- [x] CoinBoss retornou status `available` para 1h, 4h e 1d; os três timeframes trouxeram candles e indicadores. Isso comprova funcionamento funcional inicial do fallback no ambiente publicado para BTC.
- [x] Evidência de frescor da consulta: 1h e 4h tinham idade de 2.641–2.642 segundos (~44 minutos); 1d tinha idade de 45.842 segundos (~12h44). São candles fechados, não preço em tempo real. A saída anterior não mostrava o timestamp exato do último candle.
- [x] Leitura observada: RSI 47,71 / 52,02 / 48,47; volume relativo 0,62x / 0,39x / 1,17x; vieses classificados como misto/lateral nos três períodos. Preço intraday entre SMA20 e SMA50; diária acima SMA20 e abaixo SMA50.
- [x] Resultado não oferece confirmação direcional. Não há taker-buy, livro, spread, funding ou OI utilizáveis da Binance; nenhum desses dados deve ser inferido a partir dos candles CoinBoss.
- [x] PR #239 integrada: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/239; merge commit `462143cbd2240ceaafd09b6819c99eeed6dc6b51`.
- [x] CI #239: `unit-tests` success; job `web-e2e` success, mas etapas reais de browser foram skipped porque não houve mudança de interface.
- [x] Render deploy `dep-dcrq1jgm7kps73a8kc60`, commit `462143cbd2240ceaafd09b6819c99eeed6dc6b51`, status LIVE em `2027-01-01T12:49:45Z`.
- [x] Saída do Gerente-Geral aprimorada para mostrar timestamp exato do último candle fechado, idade em minutos, status individual por timeframe, venue não identificada por candle, confiança limitada pela proveniência e unidade do volume (ativo-base).
- [ ] CEO deve fazer uma última consulta após deploy #239 para confirmar que a nova saída exibe timestamp e idade em minutos. A consulta anterior confirma #238, não a nova formatação #239.
- [ ] Ainda falta validar estatisticamente os indicadores e testar outros ativos. BTC é o único ativo confirmado por teste funcional do CEO.
- [ ] Fonte CoinBoss não substitui o livro Futures: spread, profundidade, imbalance, fluxo agressor, funding e OI seguem indisponíveis quando Binance 451.
- [ ] Não classificar a etapa completa de inteligência Futures enquanto não houver fontes auditáveis e atuais para microestrutura/derivativos e validação de precisão fora da amostra.

## PR #240 — registro automático de todas as análises gráficas — em validação — 01/01/2027

- [x] Identificado que `GET /api/market/agents` executava a análise sem gravar previsão; `POST` já gravava.
- [x] PR #240 criada: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/240.
- [x] Ambos os métodos GET e POST passam a gravar um snapshot de cada análise gráfica no diário operacional Neon.
- [x] Criada tabela `market_forecast_exports` como outbox durável, com estado, tentativas, erro sanitizado, commit GitHub e timestamps.
- [x] Criado módulo `central/analysis_export.py` para anexar cada registro ao mapa externo em Markdown, com marcador idempotente por ID; conflito concorrente é tentado novamente.
- [x] O espelho inclui data/hora São Paulo, ativo, timeframe, fonte, decisão, preço, último candle, indicadores presentes, níveis, liquidez e evidências dos agentes; campos ausentes não são inventados.
- [x] Falha/indisponibilidade GitHub não interrompe a análise: registro fica pendente no outbox. Neon permanece fonte operacional da verdade.
- [x] Endpoints autenticados de status e reenvio: `GET /api/market/forecasts/exports` e `POST /api/market/forecasts/exports/sync`.
- [x] Cada atualização de avaliação gera evento append-only separado, ligado ao ID da previsão original; o snapshot inicial não é sobrescrito no mapa externo.
- [x] O outbox aceita eventos de análise e de avaliação; reenvio idempotente usa marcador exclusivo por evento.
- [x] Acesso ao histórico de previsões também tenta reenviar até cinco eventos pendentes, além de cada nova análise e do endpoint explícito de sync.
- [x] Testes adicionados para renderização, ausência de token, idempotência, escrita GitHub simulada, outbox e persistência via GET.
- [ ] Aguardar CI completo da PR #240; corrigir todas as falhas antes de integrar.
- [ ] Configurar no Render `CENTRAL_ANALYSIS_LOG_GITHUB_TOKEN` com fine-grained token restrito ao repositório `gs176814-sudo/central-obsidian` e permissão Contents: Read and write. Não guardar token no código, no mapa ou no chat.
- [ ] Integrar PR #240 e publicar no Render (AutoDeploy está desativado); confirmar health e rotas autenticadas.
- [ ] Executar uma análise gráfica real após deploy e confirmar: (1) previsão no Neon; (2) outbox exportado; (3) marcador/entrada no mapa externo.
- [ ] Confirmar reenvio automático em uma nova análise depois de uma falha temporária. Sem token configurado, os registros ficam em fila, mas não chegam ao GitHub.
- Limite operacional: a tentativa automática ocorre em cada análise e em chamadas explícitas de reenvio; não há worker agendado independente nesta PR. Se o serviço ficar sem novas requisições, itens pendentes aguardam a próxima tentativa ou o endpoint de sync.

## Publicação da PR #240 — 01/01/2027

- [x] PR #240 integrada por squash; merge commit `5a48299bc8f8f43c46a5cd2b2ba6ae48df71df71`.
- [x] CI no head final da PR: 656 testes unitários aprovados em 26,146s; job `web-e2e` concluído com sucesso, etapas de browser puladas por não haver alteração web.
- [x] Gravação do snapshot e criação do evento de exportação agora são atômicas na mesma transação Neon.
- [x] Atualizações de avaliação também geram eventos append-only atômicos ligados ao ID original.
- [x] Mapa externo atualizado com o estado de implementação e evidências de merge/CI.
- [ ] Deploy Render `dep-dcrqnc6i0phs73c94ha0` build concluído; aguardar estado `live` e health check.
- [ ] Após deploy, verificar migração aditiva da tabela outbox no Neon e rotas autenticadas de status/sync.
- [ ] Configurar no Render a variável secreta `CENTRAL_ANALYSIS_LOG_GITHUB_TOKEN` (fine-grained, somente repositório `gs176814-sudo/central-obsidian`, Contents read/write).
- [ ] Executar uma análise gráfica autenticada e confirmar registro Neon → outbox → GitHub; depois confirmar também evento de avaliação.

## Correção de dependência da imagem de produção — PR #241 — 01/01/2027

- [x] Revisão do `Dockerfile.central` confirmou que o runtime instala `requirements-central.txt`, separado das dependências completas de teste.
- [x] Identificado que `requests` era importado pelo novo módulo `central.analysis_export`, mas não constava em `requirements-central.txt`; por isso o CI unitário isolado não garantia a inicialização da imagem Docker.
- [x] PR #241 criada: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/241; adiciona `requests>=2.31.0` ao conjunto de dependências de produção.
- [ ] CI da PR #241 ainda em execução; não integrar até o resultado final.
- [ ] O deploy #240 permanece em `update_in_progress`; não marcar LIVE. Após merge da PR #241, publicar novamente a main e verificar startup/health 200.

## PR #241 integrada — dependência de runtime — 01/01/2027

- [x] PR #241 integrada por squash; merge commit `34bce79cde6ccc5f9f779f6b7e7f29a3af7d34f7`.
- [x] `requests>=2.31.0` incluído em `requirements-central.txt`, que é o arquivo realmente instalado por `Dockerfile.central`.
- [x] CI PR #241: 656 testes unitários aprovados em 27,077s; `web-e2e` success, verificações de browser puladas por não haver mudança de interface.
- [x] Mapa externo atualizado com merge e evidências.
- [ ] Deploy Render `dep-dcrqp19k9phs73c2a5cg` em fila; deploy anterior `dep-dcrqnc6i0phs73c94ha0` ainda aparece `update_in_progress`.
- [ ] Confirmar nova instância, startup, health 200 e estado LIVE. Não declarar publicado antes dessa evidência.

## Bloqueios que exigem ação do CEO — 01/01/2027

- [x] PR #240 integrada; 656 testes unitários aprovados e web-e2e success.
- [x] PR #241 integrada; 656 testes unitários aprovados e web-e2e success.
- [x] Runtime `requests>=2.31.0` incluído em `requirements-central.txt`.
- [ ] Deploy `dep-dcrqnc6i0phs73c94ha0` permanece preso em `update_in_progress`; o deploy corretivo `dep-dcrqp19k9phs73c2a5cg` está em fila.
- [ ] Ação manual necessária no Render: abrir https://dashboard.render.com/web/srv-dco4dr4ipgvc73e945r0, entrar em Deploys e cancelar o deploy preso `dep-dcrqnc6i0phs73c94ha0`. Conforme a política documentada do Render, o deploy em fila inicia após o cancelamento.
- [ ] Após o deploy corretivo LIVE, configurar `CENTRAL_ANALYSIS_LOG_GITHUB_TOKEN` no Environment do Render. Usar fine-grained token restrito a `gs176814-sudo/central-obsidian`, permissão Contents: Read and write. Criar e inserir a credencial diretamente no Render; não enviar token pelo chat.
- [ ] Depois da variável configurada e novo deploy LIVE, realizar uma análise gráfica na Central e confirmar Neon → outbox → arquivo GitHub, incluindo atualização de avaliação.
- Evidência Render: documentação de cancelamento e fila de deploys em https://render.com/docs/deploys.
