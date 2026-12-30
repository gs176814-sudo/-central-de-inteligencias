# ROADMAP — Central de Inteligências

**Revisão:** 29/12/2026 após PR #127  
**Produto:** plataforma web de inteligência de mercado e trading multi-plataforma.  
**Governança:** CEO decide e aprova; ChatGPT coordena arquitetura e engenharia.  
**Restrição permanente:** orçamento R$ 0; nenhuma ordem financeira real; somente análise e paper trading.

> O roadmap antigo do bot/estratégia ML foi preservado em docs/LEGACY_ROADMAP_2026-07.md. Seus resultados, fases e critérios não descrevem o estado atual da Central.

## Estado de referência

- Código mais recente no main: `8536d7b1b7d850e90aa9423ce6927afa4d92264b` (PR #127). O Render ainda executa `323991f20ca6928b5694ceb88b86e3b434a96e1a`; publicação manual do novo commit pendente, pois AutoDeploy está desligado.
- PRs #115, #116, #118, #120, #122 e #127 integradas. PRs #117, #121 e #124–#126 encerradas como branches/tentativas obsoletas. PR #111 fechada como redundante.
- CI PR #127: run `52644313794` e pós-merge `52644538387`, ambos sucesso, 369 testes.
- Render: versão anterior continua live; novo commit do main ainda aguarda deploy manual e health-check.
- Isso comprova integração, CI e saúde básica do serviço. Não comprova validação visual/E2E pelo CEO.
- Neon: dados consultados em 29/12 sem alterações; 6 forecasts, 8 mensagens de chat, 9 documentos/eventos de memória, 15 registros de auditoria, zero paper trades e zero propostas.
- Execução real desabilitada. Paper trading atual permanece restrito ao fluxo Binance Spot long-only.

## Entregas integradas recentes

- **Macro e Notícias — baseline operacional concluído:** séries oficiais BCB SGS (Meta Selic, USD/BRL e IBC-Br), publicações institucionais BCB/Fed/BCE, calendário Copom/FOMC/BLS, timestamps e limites explícitos; calendário e contexto publicados são encaminhados à análise multiagente. Escopo documentado em `docs/MACRO_NEWS_SCOPE.md`. Não é cobertura mundial de imprensa nem painel quantitativo macro global.
- **PR #115:** tema claro/escuro e quatro cores de destaque, preferências persistidas no navegador.
- **PR #116:** página Central de Corretoras, com status/capacidades descritos por plataforma; não cria integração nova.
- **PR #118:** painel dos sete papéis com dados da última execução persistida; não é monitoramento em tempo real e não expõe chain-of-thought.
- **PR #120:** atalhos IQ Option e Quotex abrem a importação CSV com a plataforma correspondente pré-selecionada.
- PRs #115/#116/#118/#120/#122 estão integradas e publicadas no deploy anterior. PR #127 está integrada no main e passou CI; aguarda publicação manual no Render. A validação manual pelo CEO está deliberadamente adiada.

## Trabalho em andamento

- **PR #127 — Macro e Notícias:** integrada no main `8536d7b1b7d850e90aa9423ce6927afa4d92264b`; CI PR `52644313794` e pós-merge `52644538387` passaram com 369 testes. Publicação no Render aguarda confirmação do workspace e deploy manual.
- **PR #122 — seleção explícita da fonte:** integrada no commit `323991f20ca6928b5694ceb88b86e3b434a96e1a`. Binance Spot, MT5 e CSV selecionáveis sem fallback silencioso; propostas/paper trading seguem restritos à Binance Spot. MT5/CSV em modo informativo e avaliação histórica sem feed proxy. CI PR `52637263281` e pós-merge `52637496215` passaram. Essa versão permanece no Render até a próxima publicação.
- **PR #111 — teste de ordenação da auditoria:** fechada sem merge como redundante; main já contém a expectativa newest-first.
- Reconciliação da documentação e das mensagens da interface com as capacidades efetivamente disponíveis.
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
