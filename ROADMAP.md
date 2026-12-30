# ROADMAP — Central de Inteligências

**Revisão:** 30/12/2026 — PRs #132–#137 integradas; PR #137 CI aprovado; publicação Render em andamento  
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

## Estado atual de engenharia — 30/12/2026

- PR #127 Macro & Notícias: integrada e publicada; baseline institucional delimitado, sem cobertura mundial de imprensa.
- PR #128 provedor efetivo: integrada e publicada; painel usa o provedor retornado pelo backend.
- PR #130 integridade do livro: integrada e publicada; valida snapshot e ordenação dos níveis do livro Binance Spot.
- PR #131 recompensa líquida: integrada e publicada; sizing bloqueia recompensa estimada não positiva após custos.
- PR #132 liquidação final: integrada e publicada; equity curve e max drawdown refletem custos da liquidação forçada.
- PR #133 textos da interface: integrada e publicada; avisos macro/notícias e limite do paper trading atualizados.
- PR #134 matriz de plataformas: integrada; reconciliação documental.
- PR #135 curva completa: integrada e publicada; equity curve retorna todos os pontos da simulação (até 500 candles), permitindo auditar drawdown.
- PR #136 integridade OHLCV: integrada e publicada; rejeita OHLC não finito/não positivo, high/low incompatível com open/close e volume inválido/negativo.
- PR #137 síntese multiagente: integrada por squash em `35a7eb9d3feb12a7ec4fede0ee8171dafc71a449`; CI `52656849078` aprovado. Preserva convergências, divergências, limitações, fatos verificados e especialistas indisponíveis; mantém gates fail-closed; painel mostra resumo estruturado sem expor raciocínio interno completo; a chamada do painel respeita fonte/plataforma selecionada.
- Render: deploy `dep-dcq643rrjlhs73f93a40` para PR #137 em andamento na última consulta. Deploy anterior `dep-dcq60pkipgvc73d6249g` está `live`, commit `a70d9d3497f44d349768fe0e94809e875f68b8fd`; logs confirmam inicialização e `/` + `/health` HTTP 200. AutoDeploy desligado.
- Nenhuma alteração em Neon, credenciais ou permissões de trading; nenhuma ordem real foi enviada.
- Testes visuais/E2E do CEO continuam adiados. CI verde e health check não substituem validação funcional.

## Trabalho em andamento

- [ ] Confirmar o deploy Render `dep-dcq643rrjlhs73f93a40` como `live` e verificar inicialização, `/` e `/health` HTTP 200.
- [ ] Continuar auditoria P0 das mensagens antigas de capacidade e consistência entre README, matriz, roadmap, pendências e issues.
- [ ] Continuar revisão P1 da seleção de fonte entre radar, análise, agentes, histórico e relatórios. PR #137 corrige a chamada do painel multiagente; radar multiactivo continua deliberadamente Binance Spot-only e fluxos MT5/CSV são informativos.
- [ ] Melhorar experiência de navegação e estados reais de conectores, frescor e cobertura por plataforma; validação visual/mobile/desktop fica reservada ao CEO.
- [ ] P2: revisar custos realistas no ciclo proposta → paper trade → fechamento, incluindo spread, taxas, slippage e PnL líquido.
- [ ] P2: evoluir backtests com validação walk-forward e separação entre desenvolvimento e avaliação.
- [ ] P2: avaliar previsões somente com amostras maduras por ativo, timeframe, regime e fonte; não alegar acurácia com amostras pequenas.
- [ ] P3: Futures, Options, Margin, MT5, IQ Option e Quotex permanecem com limites atuais; só ampliar após feed, risco, custos, payoff e paper trading específicos.

## Prioridades

### P0 — integridade e documentação
1. Manter CI, PRs, estado de produção e limitações documentados com evidência.
2. Reconciliar mensagens antigas de capacidade com conectores efetivamente disponíveis; nunca induzir credenciais nem contornar HTTP 451.
3. Manter README, matriz, pendências do CEO, mapa mental e issues alinhados ao main e ao Render.
4. Preservar legado de execução isolado; não executar nem incorporar módulos antigos de envio de ordens.

### P1 — experiência e fluxo operacional
1. Consolidar seleção explícita de fonte/plataforma em radar, análise, agentes, histórico e relatórios. PR #137 corrige o painel multiagente; demais fluxos ainda precisam de auditoria.
2. Evoluir dashboard e navegação sem perder funcionalidades existentes; validar mobile e desktop somente na etapa reservada.
3. Mostrar estados reais de conectores, frescor, cobertura e limitações por plataforma.
4. Exibir convergências, divergências, fatos verificados, limitações e invalidação dos sete papéis sem expor raciocínio privado. PR #137 implementa o resumo estruturado inicial; a validação visual continua adiada.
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
