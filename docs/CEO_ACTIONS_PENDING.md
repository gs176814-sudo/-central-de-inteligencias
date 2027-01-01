# Pendências e estado operacional — Central de Inteligências

**Atualização vigente:** 31/12/2026, após PR #224. Esta seção prevalece sobre notas históricas abaixo.

## Entregas recentes confirmadas

- PR #224 integrada: análise de mercado diretamente pelo chat do Gerente-Geral; parsing de pares BASE/QUOTE e símbolos compactos; seleção automática e explícita de fonte; candles, estrutura gráfica, volume, liquidez e revisão dos sete papéis apresentados no chat.
- CI PR #224: run #984 `52980007576`, 624 testes unitários e E2E Chromium aprovados.
- Render deploy `dep-dcr683mc6qcc738ka2jg` para merge commit `9e5a9e80feba01f3973c43a372877838acc066f4` concluído LIVE; logs confirmam startup complete, GET /health HTTP 200 e nenhum error/fatal na janela consultada.
- O chat mantém o Radar e a análise guiada manuais; nenhuma ordem real é enviada nem execução financeira é ativada.
- PRs #219, #221 e #222 permanecem integradas conforme histórico vigente abaixo.
- `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` e `CENTRAL_DATABASE_URL` constam na lista de variáveis diretas do serviço Render; valores secretos não foram lidos. O conector não expõe os Environment Groups nem o destino da connection string.
- Render permanece Free, branch main, autoDeploy off; deploy manual após merge.
- Neon production: 11 previsões na amostra anteriormente consultada; 3 avaliadas (todas SEM ENTRADA) e 8 pendentes. Sem amostra para validar acurácia direcional.

## Pendências que exigem ação do CEO

1. Testar visualmente o chat do Gerente-Geral e enviar solicitação real como `BNB/BRL, procure oportunidades`; conferir resposta, fonte, histórico e reportar falhas.
2. Validar relatório e `/api/system/diagnostics` com sessão CEO autenticada; confirmar conexão Render→Neon no ambiente efetivo.
3. Atualizar/parear a extensão/cliente local no PC Windows e testar comando remoto ponta a ponta.
4. Validar MT5 local read-only com terminal instalado e autorizado.
5. Importar CSVs reais IQ Option/Quotex para validar parser e proveniência; avaliação futura multi-horizonte requer caminho próprio.
6. Testar leitura privada Binance apenas se acesso regional oficial permitir; HTTP 451 não deve ser contornado.
7. Obter amostra futura suficiente de previsões com direção LONG/SHORT para avaliação estatística OOS; não inferir desempenho a partir de decisões SEM ENTRADA.
8. Revisar interface visual completa, testar botões e confirmar sincronização entre dispositivos.
9. Confirmar ausência de cartão/método de pagamento cadastrado manualmente; essa informação não é acessível pelo conector.

## Limites de segurança e escopo

- Nenhuma ordem real foi enviada. Execução financeira real permanece desabilitada.
- O chat automático consulta dados públicos e executa análise somente leitura; fallback entre venues é explícito na resposta e nunca mistura dados.
- A ponte local integrada suporta somente ping. Não lê saldo, posições ou envia ordens.
- Não usar candles de uma corretora como proxy de outra.
- Não compartilhar token CEO, API keys, secrets ou connection strings no chat.
- Manter serviços gratuitos; não criar recurso pago ou adicionar cartão.

---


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


## Reclassificação de checklist após evidências — 31/12/2026

- [x] Validar processamento contínuo do workflow: 13 runs agendados recentes com conclusão success; último run `52962170494` retornou HTTP 200, atualizou 1 previsão, manteve 6 pendentes na janela e reportou zero erros. Artifact `18328658084`.
- [ ] Validar resultados estatisticamente: ainda pendente; execução recorrente não equivale a validação de desempenho/calibração.
- [x] Neon: conexão direta, leitura de tabelas e teste transacional de escrita em tabela TEMP confirmados; INSERT/SELECT funcionaram e ROLLBACK removeu a alteração temporária.
- [ ] Confirmar que o Render usa o mesmo projeto/branch Neon e validar escrita por meio da aplicação; exige conferir no painel qual projeto/Environment Group está associado à variável `CENTRAL_DATABASE_URL`.
- [ ] Relatório CEO: ainda sem evidência de clique/GET autenticado em `/api/market/report`; logs Render não mostraram chamada à rota na janela consultada.

- Render service itself is confirmed on the Free plan; this does not prove the workspace has no payment method/card attached. Billing/payment-method status must be checked by the CEO in the Render dashboard; no paid add-on or plan change was made.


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


## Atualização operacional — 31/12/2026 após deploy LIVE

- [x] Backend Render publicado no deploy `dep-dcr4v7dckfvc73b9a87g`, commit `7afd462069a544f0aa575903579855ed848bb178`, status LIVE.
- [x] Build e deploy concluídos com sucesso; `/health` HTTP 200 e rotas da aplicação consultadas com HTTP 200.
- [x] PRs #211 e #214–#216 estão no código publicado.
- [ ] Kraken: chamada autenticada de análise no Render ainda não comprovada; logs pós-deploy não mostram chamada às rotas Kraken.
- [ ] Render → Neon: `CENTRAL_DATABASE_URL` existe, mas o projeto/branch de destino ainda não foi confirmado.
- [ ] Render Environment Groups: verificar se `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` e `MT5_BRIDGE_TOKEN` são herdadas; não aparecem na lista de variáveis diretas.
- [ ] Binance privado: chave mestra ainda não confirmada; não cadastrar credenciais até confirmar e guardar backup da chave.
- [ ] PR #212 permanece Draft e ping-only; não mesclar antes de implementar leitura Binance e validar.
- [ ] Ações com dispositivo/CEO: sessão autenticada para relatório, Chrome real/pareamento se mantido no escopo, ponte MT5 local e CSVs reais IQ Option/Quotex.
- [ ] Kraken backtest/radar e validação estatística OOS permanecem pendentes.
- Segurança: execução financeira real permanece desabilitada; nenhuma ordem real foi enviada.


## Atualização 31/12/2026 — PR #217 e correções CI

- [ ] PR #217 — integrar backtest/walk-forward Kraken Spot e radar multiactivo: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/217.
- [x] Implementação proposta na branch: fonte Kraken explícita, isolamento de venue, teto 500 candles, metadados/limitações e oito pares no radar.
- [x] Diagnóstico CI #947: E2E tentou selecionar controle na etapa guiada oculta; testes unitários continham quatro expectativas textuais antigas.
- [x] Correção dos testes: expectativas de UI atualizadas e E2E navega até a etapa correta.
- [ ] CI do HEAD corrigido (commit f0dd1b4f213c7095470cd797c09e1d5db3a8950a) ainda sem resultado observado.
- [ ] Revisão final da PR, merge e deploy manual Render após CI verde.
- [ ] Validar backtest/radar Kraken live com sessão CEO.
- [ ] Confirmar chave mestra Binance no Render e backup seguro; variável não aparece entre as variáveis diretas observadas.
- [ ] Confirmar Environment Groups e destino efetivo de CENTRAL_DATABASE_URL.
- Segurança: não inserir credenciais Binance até confirmar a chave mestra; não habilitar execução real.


## Atualização após merge PR #217 — 31/12/2026

- [x] PR #217 integrada por squash: 30b8d07fd086f7041bd390857525bb214e37ffda.
- [x] CI PR #217 run #948: 591 testes unitários + 9 E2E Chromium aprovados.
- [x] Radar multiactivo Kraken e backtest/walk-forward com limite de 500 candles adicionados à main.
- [ ] CI pós-merge da main.
- [ ] Deploy manual Render (AutoDeploy desligado).
- [ ] Validar análise, backtest e radar Kraken no Render com sessão CEO.
- [ ] Confirmar chave mestra Binance, Environment Groups e vínculo Render → Neon.
- Execução financeira real continua desabilitada.


## Status consolidado após PR #217 — 31/12/2026

- [x] PR #217 integrada: 30b8d07fd086f7041bd390857525bb214e37ffda.
- [x] CI #948: 591 unitários e 9 E2E Chromium aprovados.
- [x] Deploy Render dep-dcr56ojtqb8s738f1k1g LIVE; build succeeded; /health HTTP 200; zero logs error/fatal na janela consultada.
- [ ] Testar endpoints Kraken autenticados e radar/backtest live pelo Render.
- [ ] Confirmar chave mestra de criptografia Binance em Environment Group; não aparece entre variáveis diretas listadas. Não cadastrar credenciais antes do backup seguro.
- [ ] Confirmar que CENTRAL_DATABASE_URL no Render aponta para o Neon production/default branch correto e validar escrita integrada.
- [ ] Validar relatório com sessão CEO.
- [ ] Extensão Chrome: atualizar/parear/testar em navegador real.
- [ ] MT5: testar ponte local em Windows.
- [ ] IQ Option e Quotex: importar CSVs reais.
- [ ] Validar estatisticamente previsões fora da amostra.
- [ ] Revisão visual final em Android/PC.
- Segurança: execução financeira real permanece desabilitada; nenhuma ordem real enviada.


## Atualização 31/12/2026 — OKX Spot #218
- [x] PR #218 integrada por squash: 8722fb2f2ac27b593f694269fe46d18b704d16d3.
- [x] CI PR #218: 603 unitários + 11 E2E Chromium aprovados (run #964 / 52971345917).
- [x] Render LIVE: deploy dep-dcr5btavcj2c73abnugg, build succeeded; /health e / retornaram HTTP 200 nos logs.
- [x] GitHub Pages workflow #104 sucesso.
- [x] OKX Spot read-only adicionado: ticker 24h, livro 20 níveis, profundidade/imbalance, OHLC fechado paginado, proveniência e UI.
- [x] CI pós-merge main #965 / 52971601965 concluído: E2E Chromium 11/11 aprovados; job unit-tests skipped (603 unitários já aprovados na CI da PR).
- [ ] Teste autenticado OKX BTC-USDT no app Render depende de sessão CEO; E2E cobre bloqueio sem sessão.
- [ ] Confirmar Environment Groups/chave mestra Binance, destino Render→Neon, geração de relatório com sessão, extensão Chrome em navegador real, ponte MT5 local, CSVs IQ Option/Quotex e validação estatística OOS.
- [ ] PR #212 segue Draft/ping-only, sem leitura Binance; não integrar.
- Segurança: OKX não acessa contas/ordens; execução financeira real desabilitada; nenhuma ordem real enviada.

- [ ] PR #212: branch feat/local-binance-execution-bridge está 22 commits à frente e 55 atrás da main (diverged); não é mergeable. Precisa rebase/port controlado antes de nova revisão. Continua Draft e ping-only.


## Dashboard operacional — validação CEO pendente (31/12/2026)

- [x] Identidade visual azul-marinho/azul-violeta PR #225 integrada.
- [x] Dashboard operacional paper trading PR #226 integrado e publicado no Render LIVE.
- [x] CI PR #226 run #990: 41 testes unitários impactados e E2E Chromium desktop/mobile aprovados.
- [ ] Abrir https://central-de-inteligencias-2vea.onrender.com com sessão CEO e confirmar visualmente o painel em PC e Android.
- [ ] Confirmar atualização de posições paper abertas/encerradas e se as fontes/ativos exibidos correspondem aos registros.
- [ ] Validar gráfico com Binance Spot, Kraken Spot e OKX Spot, respeitando a fonte escolhida e eventuais bloqueios regionais/indisponibilidade.
- [ ] Confirmar que valores realizados e não realizados são entendidos como paper trading; não confundir com saldo ou PnL de conta real.
- [ ] Solicitar redesign/ajuste apenas após evidência visual do dispositivo, sem repetir testes automatizados já aprovados.

Limites: polling a cada 60 segundos, não feed tick-a-tick; PnL aberto usa último candle fechado e custos estimados, não fill; saldo real de corretora e posições privadas não estão conectados ao dashboard. Execução real segue desabilitada.



## Correção do chat do Gerente-Geral — integrada e publicada (31/12/2026)

- [x] PR #227 integrada: merge commit `ad6c8ab8693db1260c00499946015e05d40f98a4`.
- [x] Corrigidos roteamento de entrada/stop/alvo/oportunidades, uso indevido de snapshot antigo, separação Binance USD-M Futures/Spot e fallback para saída vazia/malformada.
- [x] CI de regressão equivalente: run #996 / 53004249131, 630 testes unitários aprovados; E2E skipped por não haver alteração web.
- [x] Render deploy manual `dep-dcr8kc0n74is739919jg`, commit `ad6c8ab8693db1260c00499946015e05d40f98a4`, LIVE.
- [x] PRs duplicadas #228 e #229 encerradas sem merge.
- [ ] CEO: repetir teste autenticado do Gerente-Geral com BTC/USDT, entrada simulada, stop-loss e stop gain.
- [ ] CEO: testar busca Futures sem contrato e depois com BTC/USDT, confirmando que dados Spot não são usados como substitutos.
- [ ] CEO: confirmar no painel Operações o estado da simulação; nenhuma posição deve ser considerada aberta sem confirmação.

Limite: consulta Futures nesta correção apresenta contexto público de derivativos (mark/index, funding, open interest, livro e ticker 24h); não implementa varredura multiactivo ou análise técnica completa de candles Futures. Execução financeira real permanece desabilitada.


## Plano de revisão da arquitetura multiagente — 31/12/2026
- [ ] Implementar fluxo padrão de três chamadas: Analista de Mercado → Revisor Cético/Gestão de Risco → Gerente-Geral.
- [ ] Preservar as especialidades como módulos determinísticos/de dados e acionar LLMs especialistas apenas sob demanda.
- [ ] Corrigir orçamento de contexto/payload em `central/agent_runtime.py`; investigar limites 8 KB user / 16 KB request e incluir system prompt no orçamento por modelo/provedor.
- [ ] Garantir que o Revisor audite dados originais e que o Gerente aplique gates; distinguir “sem entrada” de “inconclusivo”.
- [ ] Controlar provedores e cotas exclusivamente gratuitas; impedir fallback pago; backoff/cooldown sem repetição inútil.
- [ ] Usar até quatro análises completas/dia como referência inicial configurável, sem obrigação de consumo e sem garantia de quota.
- [ ] Testar payloads grandes, três chamadas, evidências, falhas de provedor/rate limit, fallback gratuito e bloqueios de execução.
- [ ] Abrir PR e integrar somente após CI verde e revisão; depois publicar manualmente no Render (AutoDeploy desligado) e verificar.
- [ ] Atualizar mapas com evidências reais de implementação, CI, merge e deploy.
- Branch criada: `fix/agent-runtime-payload-budget`; ainda sem implementação desta revisão.
- **Status:** plano registrado; execução técnica pendente. Não marcar como concluído.
- Segurança: execução real permanece desabilitada; nenhuma ordem real foi enviada.


## Validação CEO — arquitetura multiagente PR #230 publicada — 31/12/2026
- [ ] Abrir o app Render com sessão autenticada: https://central-de-inteligencias-2vea.onrender.com.
- [ ] Rodar BTC/USDT e confirmar fluxo Analista de Mercado → Revisor Cético e de Risco → Gerente-Geral.
- [ ] Confirmar preço, venue/fonte, timeframe, candle fechado e timestamps atuais.
- [ ] Rodar BNB/BRL (ou outro par) para verificar que o erro de payload/compactação não retorna.
- [ ] Confirmar que os gates do Revisor e da validação independente são exibidos e respeitados.
- [ ] Confirmar que indisponibilidade de etapa gera estado inconclusivo/bloqueado, não um falso sinal.
- [ ] Confirmar que nenhuma posição simulada é aberta sem parâmetros e confirmação explícita.
- [ ] Confirmar que execução financeira real permanece desabilitada.
- [ ] Após o teste, registrar a resposta real de cada etapa, provedor/modelo, status, latência e qualquer falha; corrigir regressões se encontradas.
- [ ] Decidir posteriormente se será necessário implementar um teto persistente de quatro análises completas/dia. Esse contador ainda não existe.
- [x] PR #230 integrada; CI PR #1008/#1009 e CI pós-merge #1010 aprovados; GitHub Pages #110 sucesso.
- [x] Render deploy `dep-dcr9ch0u01pc73866h10` LIVE; /health e GET / HTTP 200; nenhum erro novo no intervalo pós-deploy consultado.
- Segurança: nenhuma ordem real enviada; execução real desabilitada.


## Nova prioridade aprovada — 31/12/2026 (implementação em andamento)
- [ ] Revisar PR e CI da análise gráfica prioritária.
- [ ] Validar price action com candles OHLCV reais: tendência, suportes/resistências, consolidação, rompimentos/retestes, engolfo de alta/baixa, martelo, estrela cadente, pin bar e doji.
- [ ] Confirmar que ausência de notícias ou indicadores opcionais não gera automaticamente SEM ENTRADA.
- [ ] Confirmar classificação de oportunidades forte/moderada/antecipada e exposição explícita das limitações.
- [ ] Testar proposta paper hipotética com stop, alvo e RR; nenhuma posição deve ser aberta automaticamente.
- [ ] Após CI verde e merge, executar deploy manual Render e verificar /health/logs.
- [ ] CEO: teste autenticado em diferentes ativos/timeframes; registrar todos os resultados prospectivos, inclusive sinais perdedores.


## CEO — teste Forex multi-timeframe e opções binárias — PR #232
- [ ] Após publicação LIVE, abrir o app com sessão autenticada.
- [ ] Enviar ao Gerente-Geral: `EURUSD procura oportunidades` (sem timeframe). A Central deve consultar os snapshots MT5 recentes de 15m, 1h, 4h e 1d e entregar uma síntese consolidada.
- [ ] Confirmar fonte MetaTrader5, horário de coleta, fechamento dos candles, preço e períodos realmente disponíveis; períodos ausentes devem ser informados, não inventados.
- [ ] Para IQ Option, importar candles CSV recentes da IQ Option e pedir `EURUSD procura oportunidades na IQ Option`; repetir separadamente para Quotex com CSV próprio.
- [ ] Confirmar perfil binário: price action/candles, corpos, pavios, rejeições, consolidação e rompimentos; notícias/macro não podem ser gates automáticos.
- [ ] Confirmar que tick volume é identificado como atividade/proxy, não volume negociado centralizado; não emitir CALL/PUT ou expiração sem payout e regras da plataforma.
- [ ] Registrar resultados reais e limitações; nenhuma ordem real ou posição simulada deve ser aberta automaticamente.

Estado da PR #232: integrada (merge `f80b19d78e1fa26e886f3a328f582cc01ddbd477`); CI aprovado (640 testes); Render deploy `dep-dcrb3s0n74is739hhtk0` LIVE; GET `/` e `/health` HTTP 200; sem logs error/fatal no intervalo pós-deploy.


## Pendências atuais e separação por dispositivo — 01/01/2027

### Executado sem depender do PC
- [x] PR #233 integrada (merge `3f25e0d70fe2f16068ac882ce8dad2119a8a016e`).
- [x] CI #53078808498 aprovado: unit-tests e web-e2e; verificações responsivas desktop/mobile concluídas.
- [x] Render deploy `dep-dcrp2bqvcj2c7381r370` LIVE no commit acima; serviço ativo, AutoDeploy OFF e health check `/health` configurado.
- [x] Mapa canônico e espelho do repositório atualizados com os estados e limites comprovados.

### CEO pode fazer pelo Android, sem computador
- [ ] Abrir https://central-de-inteligencias-2vea.onrender.com e autenticar.
- [ ] Executar análise de BTC/USDT e verificar se o gráfico mostra candles e linhas de suporte/resistência; se a janela for classificada como consolidação, verificar o destaque amarelo.
- [ ] Executar uma análise em outro ativo/timeframe e confirmar fonte, corretora, timeframe, preço e horário dos candles.
- [ ] Testar o chat do Gerente-Geral: pedir análise e depois uma proposta simulada com stop e alvo; confirmar que nenhuma operação é aberta sem confirmação.
- [ ] Conferir o painel de paper trading e registrar qualquer erro visual ou dado divergente.
- [ ] Se já possuir CSV exportado da IQ Option ou Quotex no celular, poderá enviá-lo pelo fluxo de importação da Central; caso não tenha, essa exportação/importação pode ficar para depois.

### Depende do computador Windows ou de acesso específico
- [ ] MT5: abrir terminal e ponte local no Windows e resolver o IPC timeout; o celular não consegue substituir essa ponte local.
- [ ] Teste de integração da ponte MT5 com snapshots recentes.
- [ ] Testes completos de corretora/plataforma que dependam de exportação CSV ainda não disponível no celular.

### Engenharia ainda executável remotamente pela equipe
- [ ] Evoluir suportes/resistências de extremos da janela para zonas por pivôs, agrupamento, toques e rejeições; acrescentar testes e novo CI.
- [ ] Validar endpoint `/health` por chamada HTTP externa após deploy; estado `live` não é, isoladamente, evidência de HTTP 200.
- [ ] Executar testes funcionais autenticados no Render e verificar persistência integrada Render → Neon.
- [ ] Consolidar backlog histórico duplicado sem apagar evidências de testes, merges ou bloqueios anteriores.

Limites: execução real continua desabilitada. Não enviar API keys, secrets ou credenciais no chat. A validação visual pelo Android é a única ação do CEO necessária agora; as demais tarefas remotas continuam sob execução técnica.


## CEO — validação da análise BTC/BRL Futures — 01/01/2027
- [ ] Aguardar PR #236 (https://github.com/gs176814-sudo/-central-de-inteligencias/pull/236) passar CI unitário, revisão e merge.
- [ ] Após publicação, no Android abrir Inteligência de Mercado → Futuros, digitar BTCBRL e consultar; confirmar que a Central informa contrato BTCUSDT, cotação USDT e não apresenta USDT como BRL.
- [ ] No chat do Gerente-Geral pedir: `Analise BTC/BRL no mercado Futures da Binance`; conferir evidências 15m, 1h, 4h e 1d, funding, open interest, volume e liquidez.
- [ ] Confirmar que os candles analisados estão fechados e que cada timeframe exibe timestamp, preço, SMA20/50, RSI14, ATR14, volume relativo, taker-buy ratio e níveis observados.
- [ ] Informar eventual divergência de timeframe, timestamp, preço ou erro visual. Nenhuma ordem deve ser enviada.
- [ ] Não tentar operar Binance Futures com conta brasileira sem elegibilidade/regra oficial confirmada; análise pública e permissão de execução são estados distintos.
- [ ] Conversão para BRL continua pendente até integração de fonte pública independente USDT/BRL.
- Status atual: PR #236 aberta; CI `web-e2e` passou e `unit-tests` está em andamento; ainda não publicada.
