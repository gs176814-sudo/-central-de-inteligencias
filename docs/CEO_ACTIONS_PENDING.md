# Pendências e estado operacional — Central de Inteligências

**Revisão:** 31/12/2026, após PRs #206–#213; a PR #212 continua Draft; PR #213 integrada. A atualização vigente abaixo prevalece sobre os registros históricos de 30/12.  
**Fonte de referência:** mapa mental privado do Obsidian e espelho público `docs/MAPA_MENTAL_DA_CENTRAL.md`.  
**Regra:** não compartilhar tokens, senhas, chaves de API ou connection strings no chat, issues ou repositório.


## Estado vigente — 31/12/2026

- Main contém a PR #213 integrada; merge commit `9fcdf77f71795d979f5b4b54d13dba72a166d281`.
- CI da PR #213: run #921 `52960469788` success; CI pós-merge main: run #924 `52960680412` success.
- PR #212: hardening e limite de fila validados no run #919; permanece Draft, sem merge ou deploy.
- **Simulador:** gateway dry-run, máquina de estados, cenários de falha, revisão dos gates simulados, atomicidade, ledger persistente opcional e recuperação após reinício concluídos. Evidências detalhadas no mapa mental e em `docs/EXECUTION_STATE_MACHINE.md`.
- **Limite de escopo:** validação de saldo, filtros, mercado, cotação, spread, profundidade e risco ainda usa evidências de entrada do simulador; não é validação independente numa corretora. Testnet e revisão independente continuam pendentes antes de qualquer discussão sobre execução real.
- PR #213 não exigiu deploy Render: não alterou rotas, interface, adaptadores ou conectores de runtime. Execução financeira real permanece desabilitada.

## Estado atual — evidência técnica

- Main contém PRs #145 e #149–#184 integradas; PRs #181 e #183 encerradas como duplicatas. PRs #146–#148 foram encerradas/substituídas; PR #149 é a fonte explícita padrão.
- **Render:** deploy `dep-dcqgs07b9u1s73cobg80` para commit `820ee3033aeb6f249413bb194de64aa543773722` está `update_in_progress`; build/startup e HTTP 200 observados. Deploy duplicado `dep-dcqgs8ol691s73aa28n0` está queued. PR #188 ainda não está publicado. AutoDeploy desligado.
- **CI completo mais recente:** PR #188, run `52765470290`, 445 testes, resultado `OK` em 5,106s. PR #186 aprovou 142 testes e PR #187 aprovou 74 testes direcionados. Catálogo completo: 36 módulos/445 testes. Não repetir a suíte inteira sem mudança de código, falha/cancelamento ou razão técnica documentada.
- Neon não foi alterado manualmente nesta continuidade. Nenhuma credencial foi publicada, nenhuma permissão de trading foi habilitada e nenhuma ordem real foi enviada.

## Entregas recentes confirmadas

- **PR #173:** cursor de avaliação de previsões persistido em banco, retomada após reload/restart, atualização condicional para evitar sobrescrita e escopo de `pending` explícito.
- **PR #174:** chat persistente do Gerente-Geral integrado à Visão Geral; Radar e análise guiada permanecem em tela separada; teste impede duplicação de formulário/IDs.
- **PR #175:** cartões dos sete papéis agrupados pelos grupos reais do runtime, com estados vazios e contagens sem inventar atividade.
- **PR #176:** Inteligência de Mercado agrupada por função, preservando dez painéis e IDs.
- **PR #177:** CI acionado por caminhos relevantes; alterações exclusivamente documentais não executam automaticamente a suíte Python; execução manual disponível.
- **PR #178:** navegação mobile/tablet mantém os sete rótulos de grupo, scroll-snap e alvos de toque de 40–42 px.
- **PR #179:** CI por impacto; mudanças localizadas executam testes afetados e regressões relevantes, com suíte completa em alterações transversais ou por execução manual.
- **PR #180:** walk-forward seleciona por mediana e estabilidade de blocos internos; CI completo aprovou 433 testes e deploy Render `dep-dcqgdd3l550s73bnr41g` está `live`.
- **PR #182:** ajuste de eficiência do seletor CI integrado; run `52759765320` aprovou 12 testes direcionados em 0,001s. Nenhuma mudança de runtime ou deploy.
- **PR #185:** workflow GitHub Actions integrado em `cb359ed4ae5a6256d85702fb82456388e42c4902`; agendamento a cada 15 minutos + `workflow_dispatch`, limitado a três previsões maduras por chamada. CI `52761854283` aprovou 440 testes em 3,893s. Depende do secret Actions `CENTRAL_CEO_TOKEN` com o mesmo valor do Render `CEO_TOKEN`; sem ele, nenhuma chamada é feita.
- **PR #184:** provenance do spread automático integrada; run `52761015620` aprovou 440 testes; deploy `dep-dcqgimnb9u1s73cnd250` está `live`.
- **PR #186:** performance de previsões separada por provedor de IA; run `52763220741` aprovou 142 testes direcionados. Altera API/UI; deploy Render manual pendente.
- **PR #187:** regras de evidência para Volume e Liquidez e Analista Técnico; run `52764202262` aprovou 74 testes direcionados. Está incluída no deploy em andamento.
- **PR #188:** gates de frescor e liquidez no Radar; run `52765470290` aprovou 445 testes completos. Próximo deploy manual pendente.
- **Mapa mental:** catálogo único consolidado, sem inventário duplicado; 36 módulos/445 testes e protocolo trabalha → registra → trabalha → registra; espelho público sincronizado.

## Pendências de engenharia que permanecem

- [x] **Dimensão de provedor na avaliação:** PR #186 agrupa separadamente por provedor de IA, sem misturar grupos `unknown` com provedores identificados.
- [x] **Volume e Liquidez/Analista Técnico:** PR #187 diferencia volume OHLCV, tick volume e Trade Tape; exige evidência para alegações de agressão; reforça pivôs confirmados e rompimentos no fechamento.
- [ ] **Avaliação automática:** workflow gratuito da PR #185 já integrado e validado (440 testes). Falta cadastrar o secret `CENTRAL_CEO_TOKEN` em GitHub → Settings → Secrets and variables → Actions, com o mesmo valor do `CEO_TOKEN` do Render. Não enviar o token pelo chat; sem ele, o workflow emite aviso e não chama a API.
- [ ] **Walk-forward e seleção:** PR #180 usa validação interna por mediana e proporção positiva antes do OOS externo. Permanece pendente ampliar amostras OOS além de 999 candles e avaliar estabilidade por regime; a nova seleção não elimina múltiplos testes nem sobreajuste.
- [x] **Spread de saída automática:** PR #184 usa snapshot do livro Spot apenas na janela -5s/+30s do candle gatilho, grava origem/defasagem e usa fallback explícito fora dela. Histórico bid-ask exato não é fornecido pela API depth.

- [ ] **Plataformas adicionais:** Futures/Options/Margin seguem contexto público read-only; MT5 depende da ponte local; IQ Option/Quotex usam CSV manual. Não usar scraping ou automação de sessão.
- [ ] **UX completa:** código recebeu as melhorias #174–#178, mas redesign completo, acessibilidade e responsividade real em Android/desktop ainda não foram validados visualmente.

## Validação manual do CEO — adiada a pedido do CEO

Não iniciar nem solicitar estes testes até o CEO liberar:
- [ ] Login/sessão e navegação autenticada em celular e PC.
- [ ] Tema/acento, Visão Geral/Gerente-Geral, Radar e fluxo guiado.
- [ ] Chat e recuperação real da memória persistida.
- [ ] Fonte explícita, histórico de previsões e estado dos conectores.
- [ ] Central de Corretoras, painéis dos sete papéis e navegação mobile/desktop.
- [ ] Gráficos, formulários, tabelas, overflow, contraste, foco e acessibilidade.
- [ ] Sincronização snapshot local/Neon, sempre após exportar backup.
- [ ] Proposta legítima → aprovação → paper trade; não fabricar oportunidade.
- [ ] E2E sessão + Neon + provedor + sete papéis + forecast + auditoria.

## Infraestrutura, limites e dados preservados

- Render Free; deploy manual; AutoDeploy desligado.
- Neon: não realizar sincronização/sobrescrita de snapshots sem backup e autorização. `/health` 200 não comprova integridade do banco, autenticação nem fluxos E2E.
- Binance Spot: dados públicos e paper trading Spot long-only; consulta de conta privada não operacional após HTTP 451 anterior. Não contornar.
- Futures/Options: contexto público read-only; sem paper trading próprio.
- Cross Margin: leitura condicional; não presumir saldo, dívida ou juros personalizados.
- MT5: bridge local read-only, depende de Windows/terminal e ativação manual.
- IQ Option/Quotex: importação CSV; sem scraping, senha, sessão automatizada ou API varejista oficial confirmada.
- Nenhum conector tem autorização para enviar ordens reais.

## Regras permanentes

- Orçamento R$ 0; não contratar planos/serviços nem aceitar cobranças.
- Não alterar credenciais, permissões, região, planos ou dados do Neon sem necessidade, backup e autorização.
- Não habilitar ordens reais, saques ou transferências.
- Paper trading/backtest são simulações, não prova de lucro.
- Distinguir implementado, integrado, implantado e validado funcionalmente.
- Seguir o catálogo de testes do mapa mental: executar testes direcionados primeiro, ampliar somente conforme impacto e evitar repetir suites já aprovadas no mesmo SHA.

## Atualização de integrações — 31/12/2026 (PR #206)

- PR #206 integrada por squash em b3cd2afc072d8de7cdb9935018c0e237b1b20e86. CI run 52876658609 (#883): 98 testes unitários direcionados (9 futures + 6 options + 36 central web + 47 market API) e 4 E2E Chromium aprovados. Render deploy dep-dcqqok9ksfps73a07ojg está live; startup completo e /health HTTP 200.
- Binance Futures: backend agora consulta mark/index/funding, open interest, livro com spread/profundidade/imbalance e ticker móvel de 24h.
- Binance Options: backend agora consulta cadeia/IV/Greeks e livro amostral de CALL/PUT próximos do dinheiro na expiração mais próxima.
- Binance Spot: consultas read-only do conector nesta conversa retornaram exchangeInfo, ticker, aggregate trades, livro e candles; isso não comprova a mesma rota de rede no Render. Restrições regionais continuam sem bypass.
- Cross Margin: nome de variável BINANCE_API_KEY presente no Render (valores não lidos); falta validar permissão MARKET_DATA e resposta live do endpoint com sessão CEO autenticada.
- MT5: ponte local read-only implementada e coberta por testes. MT5_BRIDGE_TOKEN não consta nas variáveis do Render; falta token igual no Render e no .env local, terminal aberto e pareamento real.
- IQ Option e Quotex: importação manual CSV implementada e testada com fixtures. Falta validar um CSV real exportado de cada plataforma; não há API oficial presumida nem automação de conta.

### Ações que dependem do CEO

1. **Cross Margin:** conferir no painel da Binance se a API key configurada no Render possui apenas permissão de leitura de dados de mercado compatível com os endpoints usados. Não compartilhar a chave. Depois, abrir a Central autenticada e executar a consulta Cross Margin.
2. **MetaTrader 5:** gerar localmente um token exclusivo da ponte; cadastrar o mesmo valor em Render como MT5_BRIDGE_TOKEN e em local/mt5_bridge/.env. Não enviar o token no chat. Abrir o MT5 e executar local/mt5_bridge/run.bat.
3. **IQ Option e Quotex:** exportar candles pela própria plataforma e importar cada arquivo no painel CSV da Central para validar o formato real. Não fornecer login, senha, cookies ou tokens.
4. **Binance Spot/Futures/Options no backend publicado:** executar os painéis com sessão CEO autenticada para confirmar que o ambiente Render consegue consultar as fontes sem contornar restrições regionais.

Execução financeira real permanece desabilitada. Nenhuma ordem real foi enviada.

## Atualização adicional — PRs #208–#210 — 31/12/2026

- [x] PR #208 integrada: valores ausentes no painel Options aparecem como “—”, não NaN/zero. CI run 52877845442: 36 unitários + 4 E2E aprovados.
- [x] PR #209 integrada: ticker 24h por contrato Options para os dois contratos amostrais CALL/PUT; inclui volume em contratos, amount em ativo de cotação, variação, bid/ask e trade count. CI run 52878196001: 91 unitários + 4 E2E aprovados.
- [x] PR #210 integrada: ticker Spot 24h com validação de símbolo, volumes, preço, bid/ask, timestamps e frescor de 120 s; incluído no endpoint de análise e no relatório integrado de sete papéis, sem bloquear o relatório se indisponível. CI run 52878551699: 542 testes unitários da suíte completa aprovados; E2E corretamente ignorados por não haver alteração web.
- Merge #210: 2f17f011443fd155fd1eafdddcbb49d9fd3a11dc.
- [x] Deploy combinado das PRs #208–#210: dep-dcqqv7n40ujc73br7k20 live no commit 2f17f011443fd155fd1eafdddcbb49d9fd3a11dc; Application startup complete e /health HTTP 200.
- [x] Serviço Render continua no plano Free; AutoDeploy desligado; nenhum serviço pago foi criado.

### Pendências CEO que continuam reais
1. Cross Margin: BINANCE_API_KEY existe no Render, mas permissão MARKET_DATA e chamada autenticada ainda não foram validadas. Não compartilhar chave.
2. MetaTrader 5: MT5_BRIDGE_TOKEN ausente no Render; CEO precisa executar setup.bat no PC, cadastrar o mesmo token em Render e .env local, abrir MT5 e parear.
3. IQ Option e Quotex: importar um CSV real exportado de cada plataforma. Fixtures automatizadas não substituem arquivos reais.
4. Binance Spot/Futures/Options: executar painéis com sessão CEO autenticada no Render para validar conectividade do processo Render; conectores externos desta conversa não comprovam a rota de rede do serviço.
5. Restrições regionais Binance: não contornar HTTP 451/403, não usar proxy/worker/rota alternativa para burlar elegibilidade.

Não compartilhar tokens, API keys, cookies ou credenciais no chat. Execução financeira real permanece desabilitada.

## Avaliação de outras plataformas — 31/12/2026

- [x] Avaliação documental concluída para Kraken, OKX, Bybit, Coinbase Exchange/Advanced Trade, Deribit e Bitget.
- [x] Matriz de endpoints públicos, autenticação, limites e limitações registrada em `docs/PLATFORM_INTEGRATION_MATRIX.md`.
- [x] Kraken priorizada para primeiro adaptador Spot read-only; OKX segunda; Bybit terceira; Coinbase e Bitget secundárias; Deribit para opções.
- [x] Mapa mental oficial atualizado no repositório central-obsidian.
- [x] Nenhum código alterado nesta etapa; nenhum teste executado ou repetido. Não rodar suítes existentes por causa desta avaliação documental.
- [ ] Implementar e testar adaptador Kraken Spot read-only, com testes unitários novos e direcionados; validar conectividade pública no Render em baixa frequência.
- [ ] Avaliar implementação OKX depois da validação Kraken.
- [ ] Não presumir elegibilidade no Brasil: verificar termos e acesso regional sem contornar restrições. Nenhuma chave, conta ou permissão foi criada.


## Atualização de pendências — 31/12/2026

- [x] Simulador de gateway dry-run e máquina de estados (PRs #197/#199).
- [x] Cenários de timeout pré/pós-submissão, fill parcial/total, overfill, cancelamento confirmado/rejeitado, reconciliação e idempotência.
- [x] Revisão dos bloqueios simulados: oito gates obrigatórios, aprovação/hash, modo dry-run e kill switch fail-closed.
- [x] Resiliência: submissão simulada atômica, serialização entre instâncias PostgreSQL/SQLite e rollback de transição inválida.
- [x] Recuperação após reinício e deduplicação persistente de eventos, com falha fechada diante de ledger corrompido.
- [x] Cenários adicionais de fill durante cancelamento pendente, reconciliação sem redução de fills confirmados e evidência CI na PR #213.
- **Evidência:** PR #213 integrada na main em `9fcdf77f71795d979f5b4b54d13dba72a166d281`; CI PR run #921 `52960469788` concluído `success`. E2E foi ignorado corretamente por ausência de alterações web.
- **Limite:** os gates de mercado/saldo/filtros ainda são dados de entrada do simulador, não verificações independentes na corretora. Testnet oficial, integração read-only e revisão independente permanecem etapas separadas.
- Execução financeira real continua desabilitada. Nenhuma ordem real foi enviada. Não foi necessário deploy Render porque não houve mudança de rota, UI ou conector de runtime.
