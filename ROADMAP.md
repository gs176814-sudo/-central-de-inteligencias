# ROADMAP — Central de Inteligências

**Revisão:** 29/12/2026  
**Produto:** plataforma web de inteligência de mercado e trading multi-plataforma.  
**Governança:** CEO decide e aprova; ChatGPT coordena arquitetura e engenharia.  
**Restrição permanente:** orçamento R$ 0; nenhuma ordem financeira real; somente análise e paper trading.

> O roadmap antigo do bot/estratégia ML foi preservado em docs/LEGACY_ROADMAP_2026-07.md. Seus resultados, fases e critérios não descrevem o estado atual da Central.

## Estado de referência

- Código funcional integrado no main e publicado no Render: `323991f20ca6928b5694ceb88b86e3b434a96e1a` (PR #122). Deploy `dep-dcq4683rjlhs73f2kmhg` está `live`; AutoDeploy permanece desligado. Os commits `579eb924` (UI) e `6eee2d04` (backend) da correção Binance HTTP 451 também estão incluídos no merge.
- PRs #115, #116, #118, #120 e #122 integradas. PRs #117 e #121 encerradas como branches obsoletas após a reconstrução da seleção explícita de fontes. PR #111 fechada como redundante.
- CI do PR #122: run `52637263281` aprovado; CI pós-merge: run `52637496215` aprovado. O run `52631472764` (PR #120) permanece como evidência histórica de uma entrega anterior, não como CI do HEAD atual.
- Render: deploy `dep-dcq4683rjlhs73f2kmhg`, status `live`; logs após o deploy confirmaram GET `/` e GET `/health` com HTTP 200.
- Isso comprova integração, CI e saúde básica do serviço. Não comprova validação visual/E2E pelo CEO.
- Neon: dados consultados em 29/12 sem alterações; 6 forecasts, 8 mensagens de chat, 9 documentos/eventos de memória, 15 registros de auditoria, zero paper trades e zero propostas.
- Execução real desabilitada. Paper trading atual permanece restrito ao fluxo Binance Spot long-only.

## Entregas integradas recentes

- **PR #115:** tema claro/escuro e quatro cores de destaque, preferências persistidas no navegador.
- **PR #116:** página Central de Corretoras, com status/capacidades descritos por plataforma; não cria integração nova.
- **PR #118:** painel dos sete papéis com dados da última execução persistida; não é monitoramento em tempo real e não expõe chain-of-thought.
- **PR #120:** atalhos IQ Option e Quotex abrem a importação CSV com a plataforma correspondente pré-selecionada.
- As entregas acima foram integradas e publicadas no deploy de referência. A PR #122 também integrou seleção explícita de fonte e a correção Binance HTTP 451. A validação manual pelo CEO está deliberadamente adiada para uma etapa posterior.

## Trabalho em andamento

- **PR #122 — seleção explícita da fonte e correção Binance HTTP 451:** integrada no commit `323991f20ca6928b5694ceb88b86e3b434a96e1a`. Binance Spot, MT5 e CSV selecionáveis sem fallback silencioso; propostas/paper trading seguem restritos à Binance Spot. MT5/CSV em modo informativo e avaliação histórica sem feed proxy. A interface e o backend orientam confirmar elegibilidade com o suporte oficial antes de qualquer credencial privada Binance. CI PR `52637263281` e pós-merge `52637496215` passaram. Deploy Render `dep-dcq4683rjlhs73f2kmhg` live; logs `/`, `/health` HTTP 200.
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
1. Inventariar fontes macro/notícias, cobertura, timestamps, atraso e falhas.
2. Diferenciar volume de candle, tick volume, negócios executados, spread, profundidade e agressão; não afirmar absorção sem dados adequados.
3. Confrontar estrutura OHLCV (HH/HL, LH/LL, pivôs, rompimentos por fechamento, range, compressão e pavios) com indicadores, explicitando conflitos.
4. Revisar sizing, taxas, spread, slippage e PnL líquido no ciclo proposta → paper trade → fechamento.
5. Avaliar previsões somente com amostras maduras por ativo, timeframe, regime e fonte; não chamar seis forecasts de acurácia.
6. Evoluir backtests com custos realistas, walk-forward e separação entre desenvolvimento e avaliação.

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
