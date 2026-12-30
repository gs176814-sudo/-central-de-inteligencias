# ROADMAP — Central de Inteligências

**Revisão:** 30/12/2026 — PRs #132 e #133 integradas; CI pré-merge aprovado; deploy Render pendente  
**Produto:** plataforma web de inteligência de mercado e trading multi-plataforma.  
**Governança:** CEO decide e aprova; ChatGPT coordena arquitetura e engenharia.  
**Restrição permanente:** orçamento R$ 0; nenhuma ordem financeira real; somente análise e paper trading.

> O roadmap antigo do bot/estratégia ML foi preservado em docs/LEGACY_ROADMAP_2026-07.md. Seus resultados, fases e critérios não descrevem o estado atual da Central.

## Estado de referência

- PR #128 integrada e publicada no deploy `dep-dcq5iq3l550s73ak38d0`; CI run `52646807121` aprovado. A correção remove o rótulo fixo Groq do painel dos agentes e usa o provedor efetivo informado pela verificação do backend.
- PR #130 foi integrada por squash em `25a1d1f06d1d181ad4b9402f3bde4c33c8e5698e`; CI pós-merge `52650411321` concluído com sucesso (`unit-tests`). PR #129 encerrada sem merge como substituída, com branch/histórico preservados. Deploy Render `dep-dcq5iq3l550s73ak38d0` está `live`, commit implantado `9fd58a6b289f4b89d44a6965e35b2e11f1b6fd27`; logs confirmam inicialização, `HEAD /` HTTP 200, `/health` HTTP 200 e `/` HTTP 200. PR #128 e PR #130 estão publicadas. AutoDeploy continua desligado; validação funcional visual/E2E do CEO permanece adiada.

- Main e Render publicados no commit `58e835aa47becc76099d7fcb51dafad67ff938f1` (PR #127 + reconciliação documental). Deploy `dep-dcq4v8o473hc739s2b80` live; AutoDeploy continua desligado.
- PRs #115, #116, #118, #120, #122, #127 e #128 integradas. PRs #117, #121, #123 e #124–#126 encerradas como branches/tentativas obsoletas. PR #111 fechada como redundante.
- CI PR #127: run `52644313794` e pós-merge `52644538387`, ambos sucesso, 369 testes.
- Render: deploy `dep-dcq4v8o473hc739s2b80` live; logs pós-deploy confirmaram inicialização, `GET /health` HTTP 200 e `GET /` HTTP 200.
- Isso comprova integração, CI e saúde básica do serviço. Não comprova validação visual/E2E pelo CEO.
- Neon: dados consultados em 29/12 sem alterações; 6 forecasts, 8 mensagens de chat, 9 documentos/eventos de memória, 15 registros de auditoria, zero paper trades e zero propostas.
- Execução real desabilitada. Paper trading atual permanece restrito ao fluxo Binance Spot long-only.

## Entregas integradas recentes

- **Macro e Notícias — baseline operacional concluído:** séries oficiais BCB SGS (Meta Selic, USD/BRL e IBC-Br), publicações institucionais BCB/Fed/BCE, calendário Copom/FOMC/BLS, timestamps e limites explícitos; calendário e contexto publicados são encaminhados à análise multiagente. Escopo documentado em `docs/MACRO_NEWS_SCOPE.md`. Não é cobertura mundial de imprensa nem painel quantitativo macro global.
- **PR #115:** tema claro/escuro e quatro cores de destaque, preferências persistidas no navegador.
- **PR #116:** página Central de Corretoras, com status/capacidades descritos por plataforma; não cria integração nova.
- **PR #118:** painel dos sete papéis com dados da última execução persistida; não é monitoramento em tempo real e não expõe chain-of-thought.
- **PR #120:** atalhos IQ Option e Quotex abrem a importação CSV com a plataforma correspondente pré-selecionada.
- **PR #128:** rótulos do painel dos sete agentes agora refletem o provedor efetivo (ou múltiplos provedores) informado pelo backend; regressão coberta por teste automatizado. Integrada em `3aff5bb8e0ca30579c2211b09c7887b8aa89c996`, CI run `52646807121` aprovado; deploy Render pendente.
- **PR #129/#130:** PR #130 integrada por squash em `25a1d1f06d1d181ad4b9402f3bde4c33c8e5698e`; PR #129 encerrada como substituída, branch original preservada. CI pós-merge `52650411321` aprovado; deploy Render `dep-dcq5iq3l550s73ak38d0` live.
- PRs #115/#116/#118/#120/#122 estão integradas e publicadas no deploy anterior. PR #127 integrada e publicada no Render. PR #128 integrada e publicada no Render. A validação manual pelo CEO está deliberadamente adiada.

## Trabalho em andamento

- **PR #127 — Macro e Notícias:** integrada no main e publicada no Render; deploy `dep-dcq4v8o473hc739s2b80` live, endpoints básicos HTTP 200.
- **PR #128 — provedor efetivo no painel de agentes:** integrada no commit `3aff5bb8e0ca30579c2211b09c7887b8aa89c996`; CI run `52646807121` aprovado e publicada no Render no deploy `dep-dcq5iq3l550s73ak38d0`.
- **PR #131 — gate de recompensa líquida:** integrada por squash no commit `11340c9bf4a41ba1c665a1ba76f74b1d680072c2`; CI run `52653540965` concluído com sucesso (`unit-tests`). Bloqueia sizing quando a recompensa estimada por unidade não permanece positiva após taxas e slippage; inclui métricas auditáveis e teste de regressão. Publicada no Render no deploy `dep-dcq5r53rjlhs73f83e0g`, commit `70419dd1bfdc3c1c75d376d0502ad19f3a5c0626`; status `live`. Logs confirmam `Application startup complete`, `HEAD /` HTTP 200 e `GET /` + `/health` HTTP 200.
- **PR #132 — drawdown da liquidação final:** integrada por squash em `28ef55060dc957a92e12753744a2880dc350ab67`; CI PR `52654783317` aprovado (`unit-tests`). Corrige a curva de patrimônio e o drawdown após custos da liquidação forçada. CI pós-merge `52655156863` concluído com sucesso; deploy Render `dep-dcq5ub59el5s73futs10` em andamento.
- **PR #133 — texto da inteligência de mercado:** integrada por squash em `d26e32619dfdc9a4f2e3eaf784ea3c23ffc9e00f`; CI PR `52654710909` aprovado (`unit-tests`). Corrige avisos desatualizados sobre macro/notícias e delimita paper trading à Binance Spot. Deploy Render ainda pendente.
- **PR #122 — seleção explícita da fonte:** integrada no commit `323991f20ca6928b5694ceb88b86e3b434a96e1a`. Binance Spot, MT5 e CSV selecionáveis sem fallback silencioso; propostas/paper trading seguem restritos à Binance Spot. MT5/CSV em modo informativo e avaliação histórica sem feed proxy. CI PR `52637263281` e pós-merge `52637496215` passaram. Essa versão permanece no Render até a próxima publicação.
- **PR #111 — teste de ordenação da auditoria:** fechada sem merge como redundante; main já contém a expectativa newest-first.
- Reconciliação da documentação e das mensagens da interface com as capacidades efetivamente disponíveis; PR #128 já publicada.
- PR #131 integrada e CI verde; publicação manual concluída no deploy `dep-dcq5r53rjlhs73f83e0g`, status `live`; AutoDeploy desligado.
- PR #132 e PR #133 integradas; CI pós-merge da #132 aprovado; deploy manual `dep-dcq5ub59el5s73futs10` iniciado. Confirmar `live` e health checks.
- **PR #135 — curva completa do backtest:** integrada por squash em `6e26ebcb760cfd6775b651bc3d10f76923b68ea0`; CI PR `52655433681` concluído com sucesso (`unit-tests`). Remove truncamento de 200 observações da equity curve; limite de entrada permanece em 500 candles. Teste regressivo com 500 candles reconstrói max drawdown a partir da curva retornada. Publicada no Render no deploy `dep-dcq5vcd9el5s73fv1hd0`, commit `6bd4174af69d4ba5b02c1934d891b7fb895ba769`, status `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200.
- **PR #136 — integridade OHLCV no backtest:** integrada por squash em `a017dac8b403317ad0a8b5582a620e7cf41c8bd0`; CI PR `52655841606` concluído com sucesso (`unit-tests`). Valida OHLC finito/positivo, coerência high/low com open/close e volume finito/não negativo; testes regressivos adicionados. Publicada no Render no deploy `dep-dcq60pkipgvc73d6249g`, commit `a70d9d3497f44d349768fe0e94809e875f68b8fd`, status `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200.
- **PR #137 — síntese estruturada dos sete papéis:** aberta em https://github.com/gs176814-sudo/-central-de-inteligencias/pull/137. Preserva convergências, divergências, limitações, fatos verificados e especialistas indisponíveis; mantém gates fail-closed para JSON malformado; exibe resumo estruturado na interface sem expor raciocínio interno completo. Também propaga a fonte/plataforma selecionada à chamada do painel multiagente. CI run `52656491480` em andamento na última consulta.
- Auditoria histórica contínua de requisitos de produto, UX, tema, navegação, agentes e corretoras. Não declarar o escopo histórico completo.

## Prioridades

### P0 — integridade e documentação
1. Manter estado de produção, CI, PRs e limitações documentados com evidência.
2. Atualizar textos antigos da interface que afirmam genericamente não haver APIs de IA ou corretoras conectadas; corrigir mensagens antigas de capacidade e manter o aviso de elegibilidade Binance, cuja orientação de criar chave foi removida no commit 579eb92 (UI) e 6eee2d0 (backend). Informar status individual por capacidade e não induzir configuração de segredo enquanto a elegibilidade não for confirmada.
3. Reconciliar README, matriz de integrações, pendências do CEO e issues com o código atual.
4. Manter validação funcional e revisão de segurança da seleção explícita de fontes. PR #117/#121 encerradas como obsoletas; PR #122 integrada. PR #111 encerrada como redundante.
5. Preservar legado de execução isolado; não executar nem incorporar módulos antigos de envio de ordens.

### P1 — experiência e fluxo operacional
1. Concluir seleção explícita de fonte/plataforma e consistência entre radar, análise, agentes, histórico e relatórios.
2. Evoluir dashboard e navegação sem perder funcionalidades existentes; validar mobile e desktop somente na etapa reservada.
3. Mostrar estados reais de conectores, frescor, cobertura e limitações por plataforma.
4. Melhorar comparação de pareceres, divergências, fontes, confiança e invalidação dos sete papéis, sem expor raciocínio privado.
5. Melhorar memória compartilhada, projetos, tarefas, aprovações e relatórios como sistema de colaboração — não reduzir o produto a chatbot.

### P2 — qualidade de inteligência e risco
1. Diferenciar volume de candle, tick volume, negócios executados, spread, profundidade e agressão; não afirmar absorção sem dados adequados.
2. Confrontar estrutura OHLCV (HH/HL, LH/LL, pivôs, rompimentos por fechamento, range, compressão e pavios) com indicadores, explicitando conflitos.
3. Revisar sizing, taxas, spread, slippage e PnL líquido no ciclo proposta → paper trade → fechamento.
4. Avaliar previsões somente com amostras maduras por ativo, timeframe, regime e fonte; não chamar seis forecasts de acurácia.
5. Evoluir backtests com custos realistas, walk-forward e separação entre desenvolvimento e avaliação.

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
