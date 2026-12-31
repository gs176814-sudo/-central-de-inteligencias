> **Atualização 31/12/2026 — PRs #219, #221 e #222**
> - OKX Spot: PR #219 adicionou backtest histórico e walk-forward, até 3.000 candles fechados, paginação e isolamento de fonte; CI 606 unitários + E2E; deploy Render LIVE.
> - Ponte local: PR #221 integrada na main; 619 unitários + E2E aprovados. Pareamento, fila e ping apenas; sem integração de saldo/ordens Binance ainda.
> - Avaliação de previsões: PR #222 adicionou avaliação por candles 5m da própria fonte para Binance Spot, Kraken Spot e OKX Spot. MT5/CSV continuam sem avaliador multi-horizonte; sem fallback cruzado. CI run #974 success nos unit-tests; E2E skipped por não haver mudança web; deploy Render LIVE.
> - Chave mestra `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` está configurada no Render (presença confirmada, valor não exposto).
>
> **Atualização de integrações publicada em 31/12/2026:** PR #206 adicionou livro e ticker 24h a Futures e livro amostral a Options; PR #208 corrigiu formatação de valores indisponíveis; PR #209 adicionou volume/amount/trades 24h aos contratos Options amostrados; PR #210 adicionou ticker Spot 24h com validação de frescor ao relatório integrado. CI: #206 = 98 unitários + 4 E2E; #207 = 4 unitários; #208 = 36 unitários + 4 E2E; #209 = 91 unitários + 4 E2E; #210 = 542 unitários (suíte completa). Merge #210: 2f17f011443fd155fd1eafdddcbb49d9fd3a11dc. Deploy combinado dep-dcqqv7n40ujc73br7k20 está live; Application startup complete e /health HTTP 200 após a troca de instância. Livro Options é amostral, não representa toda a cadeia.
>
> ## Estado confirmado — 30/12/2026 (após PR #149)
> 
> - PR #145 integrada e publicada: fechamento manual de paper trade consulta spread atual do livro Spot; registra fonte/horário e identifica fallback para spread de entrada.
> - PR #149 integrada por squash em 0dbb4116e7e2e256d772214047c5462cb42b1ad2; CI run 52726189588 aprovado. Endpoints de análise e agentes adotam Binance Spot quando a fonte é omitida. source=auto permanece somente como opt-in legado explícito; MT5/CSV selecionados não fazem fallback para Binance.
> - Render deploy dep-dcqdfa08v5cc738scdqg, commit 0dbb4116e7e2e256d772214047c5462cb42b1ad2, live. Logs confirmam inicialização, GET / 200 e GET /health 200.
> - PR #150 adicionou docs/INFORMATION_ARCHITECTURE.md, especificação de navegação e mapa de telas. Não altera capacidades de conectores.
> - Nenhuma credencial, permissão, dado Neon ou execução financeira real foi alterada.


## Evidência adicional de validação — 31/12/2026

- Binance Spot: conector read-only respondeu exchangeInfo (BTCUSDT em TRADING, Spot permitido), ticker de preço, ticker 24h, aggregate trades, livro com 20 níveis por lado e candles 1h. PR #210 adiciona ao backend ticker 24h validado, frescor de 120 s, rejeição de closeTime futuro e evidência no relatório integrado. Isso não prova que o processo Render tem a mesma rota de rede. Restrições regionais previamente observadas continuam respeitadas; não usar proxy/rota alternativa para contorná-las.
- Binance USD-M Futures: conector read-only respondeu mark/index/funding, open interest, livro, histórico recente de funding e ticker 24h para BTCUSDT. PR #206 acrescentou livro e ticker 24h ao backend; publicação confirmada.
- Binance Options: conector read-only respondeu índice BTCUSDT, mark/Greeks, livro e ticker 24h do contrato BTC-261231-52250-C. PR #206 acrescentou amostra limitada de livros; PR #209 adicionou volume de contratos, amount em ativo de cotação, variação e contagem de negócios 24h aos dois contratos amostrais.
- Cross Margin: BINANCE_API_KEY existe entre os nomes de variáveis do Render; nenhum valor foi lido. A permissão MARKET_DATA e a resposta live do endpoint ainda precisam ser validadas com sessão CEO autenticada.
- MT5: código da ponte local usa apenas symbol_select, symbol_info_tick e copy_rates_from_pos, pula o candle em formação e não chama account/positions/orders/order_send/login. MT5_BRIDGE_TOKEN não está configurado no Render; terminal local ainda não pareado.
- IQ Option/Quotex: importação CSV manual e validação de candles estão implementadas; testes usam fixtures controladas. Falta validar arquivo real exportado de cada plataforma. Não há integração contínua/API oficial presumida.
# Matriz de integração de plataformas

**Revisão:** 31/12/2026 — PRs #206–#210 integradas; CI #210 aprovado (542 testes unitários); Render deploy combinado live  
**Política:** integração oficial, gratuita, autorizada e sem contornar restrições geográficas ou contratuais.

Este documento separa o que já funciona, o que é tecnicamente possível e o que depende de autorização/documentação do fornecedor. Uma biblioteca comunitária ou um endpoint observado no navegador não equivale a uma API autorizada.

## Estado resumido

**PR #143:** status on-demand de conectores integrado e publicado; verifica Binance Spot/Futures/Options por chamadas públicas pontuais, deixa Margin não verificado sem credencial e mostra MT5/IQ Option/Quotex apenas como última previsão no diário, nunca como conexão ativa. CI `52662706521` aprovado (397 testes). Publicada no Render no deploy `dep-dcq6o4p42hec73amvqm0`, commit `612a8abd79c4dcf457229f73c34d2d01214e4dd1`, `live`; logs confirmam inicialização, `GET /` HTTP 200 e `GET /health` HTTP 200.

**PR #144:** integrada e publicada; CI `52663297732` aprovado (398 testes). Status Spot inclui timestamp da última vela e stale acima de duas horas; Futures exibe timestamps de mark/open interest; Options exibe timestamp do índice subjacente. Publicada no Render no deploy `dep-dcq6qbd9el5s7381sd80`, commit `e608555675f2216ccb9aaae082c8d9ede40cf430`, `live`; logs confirmam inicialização, `GET /` HTTP 200 e `GET /health` HTTP 200.

**Estado atual após PRs #184–#188:** PR #184 aprimora o spread de saída automática em paper trading: snapshot do livro Spot é usado somente se o horário local de recebimento estiver entre -5s e +30s do fechamento do candle gatilho; fora dessa janela/falha, usa spread de entrada e registra timestamp, origem e defasagem. PR #185 agenda avaliação de previsões via GitHub Actions a cada 15 minutos + execução manual, limite 3 por chamada, cursor persistente e sem ordens. PR #186 separa a performance histórica por provedor de IA e expõe a dimensão na UI. CI direcionado `52763220741` aprovado (142 testes selecionados); catálogo atual 36 módulos/441 testes. Render deploy `dep-dcqgimnb9u1s73cnd250` está `live` com PR #184; PR #186 aguarda deploy manual. A ativação do cron depende do secret Actions `CENTRAL_CEO_TOKEN` (mesmo valor do `CEO_TOKEN` do Render). PR #188 adiciona gates de frescor e liquidez ao Radar: somente candidatos com candle fresco, livro Spot consistente, spread/mid/depth válidos e timestamp local verificável podem ser selecionados; cada exclusão tem motivo por símbolo. CI completo `52765470290` aprovou 445 testes. Deploy ainda pendente.

**Última publicação:** Render deploy `dep-dcq6qbd9el5s7381sd80`, status `live`, commit `e608555675f2216ccb9aaae082c8d9ede40cf430`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200. AutoDeploy desligado; deploy manual.

**Atualizações integradas desde a última revisão:**
- PR #137: síntese estruturada dos sete papéis e propagação explícita da fonte selecionada ao painel multiagente.
- PR #138: spread total bid-ask aplicado como meia-spread por lado no sizing e paper trading; proposta aprovada usa spread atual do livro Spot; a premissa de entrada é mantida no fechamento simulado.
- PR #139: backtest histórico incorpora spread explícito; OHLC é proxy mid/indicativo, não histórico de bid-ask.
- PR #141: walk-forward expanding-window; seleção de parâmetros apenas em dados de treino anteriores e avaliação em blocos OOS posteriores sem sobreposição. Grade SMA pequena e até 500 candles; resultados podem sobreajustar.
- PR #142: base das métricas agrupadas por ativo/timeframe/fonte/regime/direção/horizonte; PR #186 acrescenta provedor de IA como dimensão independente. Acurácia e retornos médios/medianos ocultos abaixo de n=30; IC95% Wilson; grupos n≥100 permanecem descritivos, não calibrados.

Nenhuma dessas mudanças habilita execução financeira real. Nenhuma credencial, permissão, configuração Neon ou ordem real foi alterada.

| Plataforma | Estado atual | Caminho permitido nesta fase |
|---|---|---|
| Binance Spot — dados públicos | Implementado e ampliado em modo somente leitura | Candles, ticker 24h, volume base/quote, contagem, bid/ask e frescor; ticker é janela móvel e não substitui volume por candle; backend Render ainda requer validação autenticada no ambiente do CEO |
| Binance USD-M Futures — mark price, funding, open interest, livro e ticker 24h | Implementado e publicado em modo somente leitura | Snapshot público de mark/index basis, funding, open interest, spread/profundidade em 1% do mid e estatísticas móveis de 24h; livro Futures é separado da liquidez Spot e não garante execução |
| Binance Options — cadeia, mark price, IV, Greeks, livro e ticker 24h amostrais | Implementado em modo somente leitura; publicação combinada em verificação | Amostra dos contratos próximos do dinheiro nas três expirações mais próximas; livro e ticker 24h somente para CALL/PUT próximos do dinheiro na expiração mais próxima; volume de contratos e amount quote são janela móvel; não calcula payoff nem envia ordens |
| Binance Cross Margin — elegibilidade do par e price index | Código/testes read-only implementados; variável BINANCE_API_KEY presente no Render; validação live pendente | Consulta MARKET_DATA com API key no header; permissão efetiva e resposta do ambiente ainda não verificadas; não lê dívida, saldo, juros personalizados nem executa empréstimos ou ordens |
| Binance Spot — conta privada | Não operacional; tentativa anterior retornou HTTP 451 | UI não orienta mais criar chave; confirmar elegibilidade com suporte oficial antes de qualquer credencial |
| MetaTrader 5 | Ponte local somente leitura implementada e testada; token de produção ausente | MT5_BRIDGE_TOKEN não consta no ambiente Render; exige token local, terminal MT5 aberto e pareamento pelo CEO. Envia candles fechados e bid/ask; não acessa conta nem envia ordens. A seleção explícita MT5 não faz fallback para Binance |
| IQ Option | Importação manual CSV implementada e coberta por testes; exportação real pendente | Candles exportados pelo usuário; formato canônico validado; sem senha, sessão, scraping ou automação de conta |
| Quotex | Importação manual CSV implementada e coberta por testes; exportação real pendente | Sem API pública oficial localizada; contrato aponta servidor da plataforma como referência de cotações. Somente CSV obtido pelo CEO na própria plataforma; sem login, scraping, bot ou execução automática |
| Outras corretoras/mercados | Avaliação documental concluída: Kraken, OKX, Bybit, Coinbase, Deribit e Bitget | Nenhuma integrada ou validada no Render; Kraken priorizada para primeiro adaptador read-only; critérios e fontes oficiais registrados abaixo |

## Binance

### Dados públicos
- O conector de dados públicos usa a API pública Spot e o host alternativo data-api.binance.vision.
- A consulta de candles é somente leitura.
- O snapshot inclui fonte, horário de observação e horário de fechamento do último candle.

### Conta privada
- O conector privado Spot respondeu HTTP 451.
- Não usar proxy, VPN, troca artificial de IP, hospedagem em outra região ou qualquer método para contornar elegibilidade/restrições.
- Próximo passo permitido: obter confirmação do suporte oficial sobre disponibilidade da API para a conta e jurisdição.
- A chave permanece somente leitura; não habilitar saques, transferências, empréstimos ou ordens.

## Estado da seleção de fonte no produto

- Implementada e publicada na PR #122: seleção explícita Binance Spot, MT5 ou CSV (com origem IQ Option, Quotex ou Other), propagada para análise técnica, revisão multiagente e histórico.
- Quando MT5 ou CSV são selecionados, a API não consulta Binance como fallback; exige snapshot fresco e quantidade mínima de candles fechados.
- Propostas e paper trading continuam restritos ao fluxo Binance Spot. MT5/CSV são análise informativa; sinais podem aparecer como manual_only e nunca se tornam proposta nem paper trade.
- A avaliação histórica usa candles da própria fonte: Binance Spot pública, snapshots históricos MT5 ou CSV manual da origem selecionada. Fonte sem histórico suficiente permanece indisponível; nunca usa candles de outra corretora como proxy.
- IQ Option/Quotex seguem sem proposta CALL/PUT sem payout, expiração, liquidação e feed/timestamp específicos. Testes manuais do CEO continuam adiados.

## Custos, backtest e avaliação de previsões

- Paper sizing e paper trading usam spread total bid-ask; aplicam meia-spread na entrada e na saída. Propostas aprovadas derivam a largura atual do livro Binance Spot; trades manuais exigem premissa explícita.
- No fechamento manual, paper trade consulta o livro Spot atual. No monitor automático, PR #184 usa snapshot do livro somente se o horário local de recebimento estiver entre -5s e +30s do fechamento do candle gatilho; fora da janela/falha, aplica spread de entrada e registra fallback, timestamp, origem e defasagem. Binance depth não fornece histórico bid/ask sincronizado com o candle; o snapshot é aproximação temporal, não fill garantido.
- Backtest SMA20/SMA50 exige spread total explícito e aplica meia-spread por lado. O OHLC é tratado como proxy mid/indicativo; spread histórico não está disponível no feed de candles.
- Walk-forward expanding-window mantém blocos OOS externos posteriores e não sobrepostos; PR #180 seleciona parâmetros pela mediana dos retornos em blocos internos sequenciais do treino, proporção de blocos positivos e drawdown mediano. Cada fold reinicia o capital; drawdown é reportado por fold. O teto atual é 999 candles e a grade SMA ainda pode sobreajustar.
- Avaliação de previsões varre janelas cronológicas de até 500 registros por chamada, com cursor persistente; o resumo estatístico agrupa por símbolo, timeframe, fonte de mercado, provedor de IA, regime, direção e horizonte. Acurácia e retornos médios/medianos ficam ocultos abaixo de n=30; para n≥30, acurácia vem com IC95% Wilson. n≥100 continua descritivo, não calibrado. Retornos são brutos e não representam PnL líquido.

## MetaTrader 5

A documentação oficial da MetaQuotes descreve o pacote Python MetaTrader5, que se comunica por IPC com um terminal MT5 instalado e em execução. A integração foi desenvolvida como uma **ponte local somente leitura**.

### Implementado no repositório

1. Agente Windows local usa `symbol_select`, `symbol_info_tick` e `copy_rates_from_pos`.
2. Coleta o último tick e entre 60 e 300 candles fechados por símbolo/timeframe. O índice inicial 1 pula o candle ainda em formação.
3. Envia snapshots por HTTPS ao endpoint `POST /api/connectors/mt5/snapshot`, usando um token separado `MT5_BRIDGE_TOKEN`.
4. O servidor valida token, esquema fechado, símbolo, timeframe, frescor, integridade OHLC e ordem cronológica; rejeita campos extras e snapshots fora de ordem.
5. O PostgreSQL guarda o último snapshot por símbolo/timeframe, sem criar uma linha nova a cada minuto.
6. A seleção explícita de MT5 na API/fluxo guiado não usa Binance como fallback; o modo legado automático ainda pode ser usado por clientes antigos, mas a interface seleciona a origem explicitamente.
7. A liquidez é marcada como parcial: usa bid/ask do tick, sem profundidade completa.
8. O volume é explicitamente identificado como `tick_volume`; não é tratado como volume negociado real.
9. Avaliação histórica automática de previsões MT5 usa snapshots locais fechados quando disponíveis; sem histórico suficiente, marca indisponível e nunca usa candles Binance como proxy.

### Dependência do CEO — ainda não configurada

- `MT5_BRIDGE_TOKEN` ainda precisa ser criado no arquivo local `.env` e copiado para Render → Environment.
- O terminal MT5 precisa estar instalado, aberto e conectado manualmente ao broker.
- O CEO precisa executar `setup.bat` uma vez e depois manter `run.bat` ativo.
- O PC e o terminal precisam permanecer ligados para atualizações contínuas.

**Segurança:** a ponte não consulta conta, saldo, posições, ordens ou credenciais de login. Não chama `order_send`, não faz login e não altera margem. A Central não tenta iniciar o terminal Windows dentro do contêiner Linux do Render.

Fontes oficiais:
- https://www.mql5.com/pt/docs/python_metatrader5
- https://www.mql5.com/en/docs/python_metatrader5/mt5copyratesfrompos_py
- https://www.mql5.com/en/docs/python_metatrader5/mt5symbolinfotick_py

## IQ Option

Não foi localizada documentação pública oficial de uma API de desenvolvedor para contas varejistas. A Central não usa wrappers comunitários, WebSockets privados, automação de login ou scraping.

**Alternativa implementada:** importação manual de CSV exportado pelo usuário, com 60–300 candles, timestamps validados e origem identificada. A Central não acessa a conta nem envia ordens. Consulte `docs/MANUAL_MARKET_DATA_IMPORT.md`.

Antes de qualquer conector direto, solicitar ao suporte documentação oficial, escopo permitido, disponibilidade regional, limites, ambiente demo e regras de uso dos dados.

Fontes oficiais:
- https://iqoption.com/pt/faq

## Quotex

As regras oficiais consultadas restringem mecanismos automatizados que realizem operações sem participação direta do cliente. O contrato também declara que o servidor da própria Quotex é a fonte de referência para suas cotações.

**Alternativa implementada:** importação manual de CSV exportado pelo CEO a partir da própria plataforma, para análise externa e decisão manual. Não implementamos bot de execução, automação de cliques, scraping do terminal, login programático ou integração de ordens.

Fontes oficiais:
- https://quotex.com/documents/pt/Rules_of_Trading_operations_QTX.pdf
- https://quotex.com/documents/pt/Service_Agreement_QTX.pdf

## Particularidades de opções e OTC

Não transferir automaticamente a lógica de Spot para opções binárias, contratos com expiração ou ativos OTC. Antes de qualquer avaliação, são necessários:
- feed de preço compatível com o preço de liquidação da plataforma;
- regras de expiração e payout documentadas;
- timestamps e histórico de ticks/cotações;
- tratamento de indisponibilidade, gaps e preço de fechamento;
- backtest específico, sem usar candles de outra fonte como se fossem a cotação contratual da plataforma.

Sem esses dados, o resultado deve ser **SEM ENTRADA / SEM AVALIAÇÃO**, nunca uma probabilidade inventada.

## Critérios obrigatórios para aprovar um novo conector

1. API ou integração oficial documentada e permitida nos termos.
2. Disponibilidade legal e regional confirmada, sem contornar bloqueios.
3. Custo total de R$ 0 no estágio atual.
4. Fonte, timestamp, precisão, símbolo e timezone verificáveis.
5. Limites de taxa, erros, reconexão e política de dados documentados.
6. Modo somente leitura e credenciais de privilégio mínimo.
7. Testes com dados históricos e ambiente demo/paper.
8. Auditoria de cada dado e decisão.
9. Execução financeira continua desabilitada; qualquer fase futura exigirá autorização específica do CEO e revisão de risco.

**Regra de governança:** se qualquer critério essencial não puder ser demonstrado, a integração permanece pendente e a Central informa a limitação em vez de improvisar um acesso.

## Avaliação de outras plataformas — 31/12/2026

**Escopo:** avaliar venues adicionais de criptoativos com APIs oficiais, dados públicos sem chave, custo de API R$0 e utilidade para análise técnica/volume/liquidez. A avaliação documental não confirma disponibilidade regional no Brasil nem conectividade a partir do Render. Nenhuma conta foi conectada e nenhuma ordem foi enviada.

| Plataforma | Dados públicos/documentação | Limitações relevantes | Prioridade |
|---|---|---|---|
| Kraken Spot | OHLCV, trades e livro L2 sem autenticação. OHLC fornece até 720 candles fechados mais o candle atual; trades até 1.000 por chamada; livro até 500 níveis por lado. | REST público tem rate limit por IP/par; Kraken recomenda chamadas em torno de 1/s para OHLC e Depth, 1–2/s para Trades. Parser precisa mapear símbolos internos/altname e descartar candle em formação. | **1 — protótipo recomendado** |
| OKX Spot/Swap/Futures/Options | Market Data não exige autenticação; tickers 24h, candles, livro. API identifica tipos SPOT, SWAP, FUTURES e OPTION. Ticker tem volume 24h, bid/ask e timestamp; book inclui timestamp/seqId. | Limites variam por endpoint e IP; docs alertam que serviços/cache independentes podem devolver snapshots em ordem temporal não monotônica. Exigir comparação de timestamps e não presumir sequência entre endpoints. | **2 — protótipo recomendado** |
| Bybit Spot/Linear/Inverse/Options | Klines para Spot/Linear/Inverse, livro para Spot/USDT/USDC/Inverse/Options; timestamps de servidor e sequence IDs no book. | Klines vêm em ordem reversa; candle mais recente pode estar aberto. Limite IP documentado de 600 requests/5s, além dos limites por endpoint/UID. | **3 — avaliar após OKX** |
| Coinbase Exchange / Advanced Trade | Coinbase Exchange declara Market Data API pública; candles até 300 por chamada e sem candles em intervalos sem trades. Advanced Trade combina REST e WebSocket; Global Derivatives é gateway separado. | Separar cuidadosamente Exchange API pública da Advanced Trade; não presumir que todos os endpoints Advanced Trade são anônimos. Cobertura de produtos e elegibilidade de conta/região precisam de validação específica. | **4 — avaliar depois** |
| Deribit | API pública de dados sem autenticação: instrumentos, trades, candles, mark/funding e order book; especialmente útil para opções cripto. | API anônima está sujeita a limites por IP mais estritos e risco de bloqueio; para dados em tempo real recomenda-se WebSocket. Histórico de book não é disponibilizado pelo endpoint snapshot. | **Especializada — opções** |
| Bitget Spot/Futures | API pública documenta order book e candles; até 1.000 candles por chamada e rate limit documentado de 20 req/s/IP nos endpoints consultados. | Validar cobertura de instrumentos, estabilidade dos endpoints e disponibilidade regional antes de priorizar. | **6 — secundária** |

### Decisão técnica recomendada
1. Implementar Kraken Spot primeiro como adaptador independente read-only: instrumentos/pares, OHLC, ticker, trades e L2 book. Normalizar timestamps UTC, volume base/quote e unidade de quantidade; validar candle fechado, continuidade, spread, profundidade e frescor.
2. Em seguida, OKX com Spot e Swap/Futures; manter Options como fase separada após validar unidade de contratos e convenções do instrumento.
3. Bybit depois, preservando categoria e sem misturar Spot com Linear/Inverse/Options.
4. Coinbase permanece em avaliação até separar endpoints públicos da Exchange API dos endpoints que exigem autenticação em Advanced Trade.
5. Deribit pode enriquecer a cobertura de opções, mas não substituirá a Binance Options sem validar cobertura e política de limites anônimos.
6. Bitget é alternativa secundária, não prioridade inicial.

### Gates antes de qualquer integração
- Confirmar por chamada pública de baixa frequência que o endpoint responde a partir do ambiente Render, sem proxy, VPN ou troca artificial de região.
- Confirmar disponibilidade do serviço no Brasil e termos de uso aplicáveis.
- Fixar limites conservadores, cache local, backoff para 429/5xx e circuit breaker.
- Registrar venue, endpoint, símbolo nativo, timestamp da exchange, timestamp local de recebimento, unidade de volume e profundidade.
- Não comparar volumes entre venues como se fossem volume consolidado; mostrar fonte/venue e moeda de cotação.
- Não usar candle aberto em análise de fechamento; não sincronizar snapshots de book de caches independentes sem tolerância temporal.
- Nenhuma chave privada, dado de conta, saldo ou permissão de trading; execução real continua desabilitada.

### Fontes oficiais consultadas
- Kraken histórico, OHLC/trades/depth e limites: https://docs.kraken.com/exchange/guides/general/historical-data ; https://support.kraken.com/br/articles/206548367-what-are-the-api-rate-limits-
- OKX market data, autenticação pública, tickers, books e candles: https://www.okx.com/docs-v5/en/
- Bybit Kline, Orderbook e limites: https://bybit-exchange.github.io/docs/v5/market/kline ; https://bybit-exchange.github.io/docs/v5/market/orderbook ; https://bybit-exchange.github.io/docs/v5/rate-limit
- Coinbase Exchange Market Data e limites de candles: https://docs.cdp.coinbase.com/exchange/introduction/welcome ; https://docs.cdp.coinbase.com/api-reference/exchange-api/rest-api/products/get-product-candles
- Deribit autenticação, limites e coleta de dados: https://docs.deribit.com/articles/authentication ; https://docs.deribit.com/articles/rate-limits ; https://docs.deribit.com/articles/market-data-collection-best-practices
- Bitget dados de mercado: https://www.bitget.com/docs/catalog/market/market-data

**Estado:** avaliação documental concluída; nenhuma dessas seis plataformas foi integrada ou validada por chamada live no Render. Próxima etapa de engenharia é o adaptador Kraken, sujeito aos gates acima.


## Conexão pessoal Binance Spot — implementação em desenvolvimento

**Branch:** `feat/personal-broker-connections` (ainda não integrada à `main` nem publicada no Render).

- [x] Criado cofre de credenciais com AES-256-GCM; o banco guarda somente nonce e ciphertext. A chave mestra vem de `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` (32 bytes Base64 URL-safe) e não é persistida no banco.
- [x] Criadas rotas CEO-only para salvar, consultar status, testar leitura e remover a conexão pessoal Binance Spot.
- [x] O painel envia API Key/Secret diretamente ao backend, limpa os campos após salvar e não persiste credenciais no navegador.
- [x] O conector privado passou a aceitar credenciais fornecidas pelo cofre; o endpoint permanece `GET /api/v3/account`, somente leitura.
- [x] Auditoria registra salvar/testar/remover sem incluir valores secretos.
- [x] Testes novos cobrem ausência da chave mestra, round-trip criptográfico, ausência de plaintext no estado persistido, tampering, remoção e status sem segredos.
- [ ] CI da branch ainda precisa executar; alterações em `central/server.py`/dependências acionam suíte completa por regra fail-safe.
- [ ] Configurar `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` diretamente no Render antes de qualquer inserção de credencial.
- [ ] Confirmar elegibilidade e resposta do endpoint privado Binance para a conta/região. HTTP 451 já foi observado; não usar proxy/VPN/bypass.
- [ ] Validar visualmente a UI após deploy manual.

**Limites:** não é OAuth; Binance varejista usa API Key/Secret. Permissão somente de leitura; negociação, saque e transferência devem permanecer desativados. A conexão não habilita execução. O cofre é atualmente single-operator/CEO, não multiusuário; expansão multiusuário fica para fase posterior.


## Atualização de conexão pessoal e viabilidade de execução — 31/12/2026

### Binance Spot — PR #211
- Conexão pessoal single-operator em desenvolvimento: API Key + Secret criadas pelo próprio CEO, cofre AES-256-GCM e leitura privada assinada de conta. A Binance também documenta Fast API OAuth para autorizar escopos e gerar API keys dentro do app; porém exige conta empresarial verificada, Entity KYB e OAuth Security KYB aprovados pela Binance. Sem essa aprovação, o fluxo OAuth não pode ser ativado.
- O painel é exibido em Inteligência de Mercado > Conta e permissões. Campos são password/autocomplete off, payload aceita somente `api_key` e `api_secret`, campos são limpos após salvar e não há persistência de credenciais no localStorage.
- O cofre exige `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` externa de 32 bytes; sem ela a API responde 503 e não aceita credenciais. Não inserir credenciais até chave configurada e implantação revisada.
- Somente `GET /api/v3/account` está ligado. Nenhuma rota de ordem real foi adicionada; execução real permanece desabilitada. HTTP 451 previamente observado na API privada continua como bloqueio regional/eligibilidade a validar com suporte, sem proxy/VPN/bypass.

### IQ Option
- Fontes públicas oficiais consultadas incluem termos atualizados em 21/10/2026 e materiais educacionais da própria IQ Option sobre bots. A existência de artigos sobre bots de terceiros não comprova uma API pública de conta, um protocolo de autenticação para aplicações externas ou autorização para integração direta.
- Não foi localizada documentação pública oficial de API de trading retail/OAuth/credenciais para integrar saldo, histórico e envio de ordens. Bibliotecas que reproduzem WebSocket interno são não oficiais e ficam fora do escopo até autorização expressa e documentação do fornecedor.
- Próxima ação segura: solicitar ao suporte/comercial da IQ Option confirmação por escrito de API/partner integration autorizada para conta individual, escopos de leitura/execução, ambiente demo e limites. Até lá, manter CSV/manual e nenhuma senha/sessão.

### Quotex
- Regras oficiais de operações, seção 2.5.2, proíbem mecanismos automatizados, algoritmos e software especializado que permitam realizar operações sem participação direta do cliente: https://quotex.io/documents/pt/Rules_of_Trading_operations_QTX.pdf
- Por esse texto contratual, não implementar bot/execução automática via integração não autorizada. Manter importação CSV/manual apenas se compatível com os termos e uso do usuário. Reavaliar somente se a Quotex publicar API oficial e autorização que substitua/permita esse fluxo.
- O Acordo de Serviço também descreve medidas que a empresa pode tomar diante de uso considerado abusivo de sistemas automatizados: https://quotex.com/documents/pt/Service_Agreement_QTX.pdf

### MetaTrader 5
- A ponte existente permanece local e read-only; precisa de terminal Windows, token e pareamento. Próxima fase deve estudar a API oficial MetaTrader5 Python para leitura de conta e, separadamente, execução, sem abrir ordem até projeto de segurança e autorização.

### Política de decisão
- Não simular botões de login nem coletar e-mail/senha quando o fornecedor não disponibiliza OAuth/API oficial documentada.
- Não usar wrappers comunitários que imitam protocolos internos, scraping, sessão de navegador, cookies ou endpoints privados sem autorização expressa.
- Priorizar integração oficial por API key/OAuth com escopos mínimos, ambiente demo e capacidade de revogar a conexão.

- Fast API OAuth: documentação oficial confirma POST /v1/api-key/create com API Key/Secret retornadas criptografadas pela chave pública do parceiro, que deve descriptografar com chave privada protegida. Para qualquer permissão de trading, a Fast API exige IP restriction (Trusted IPs ou Trusted Third Party IPs), além de Client ID/Secret emitidos após KYB. Render Free usa faixas outbound compartilhadas; Dedicated IPs do Render são add-on pago, portanto não presumir compatibilidade segura/zero custo. Fontes: https://developers.binance.info/en/docs/products/oms/Fast-API/overview ; https://developers.binance.info/en/docs/catalog/vip-and-institutional-oms/api/rest-api/fast-api ; https://render.com/docs/outbound-ip-addresses ; https://render.com/docs/dedicated-ips

- Chaves Binance HMAC criadas manualmente com IP irrestrito ficam limitadas à leitura; para habilitar outras permissões, a Binance orienta configurar IP restriction, usar chaves autogeradas RSA/Ed25519 ou alterar os controles padrão. A Central não adotará a opção de desativar controles. Fontes: https://www.binance.com/pt-BR/support/faq/detail/360002502072 e https://www.binance.com/pt-BR/academy/articles/what-are-api-keys-and-security-types


## Pesquisa ampliada de integrações não oficiais — IQ Option e Quotex (31/12/2026)

### Resultado objetivo

- **IQ Option — dados de mercado:** foi encontrado o OTCharts, serviço de terceiros que oferece candles e preços via API própria, sem login/senha da conta IQ Option. Não é API oficial nem parceiro da corretora. O repositório de exemplo `otcharts/iq-option-api` documenta leitura de candles/preços, sem ordens. A página de preços informa Free com 200 requests no primeiro mês, 5 instrumentos e sem streaming; porém a página de planos detalhados informa que o tier Free está pausado e responde HTTP 402. Portanto não assumir que a faixa gratuita esteja utilizável. API Lite começa em US$15/mês, incompatível com a restrição permanente de R$0. Fontes: https://otcharts.com/iq-option-api ; https://github.com/otcharts/iq-option-api ; https://otcharts.com/plans ; https://otcharts.com/pricing
- **Quotex — dados de mercado:** mesmo serviço OTCharts oferece feed de candles/preços Quotex via chave OTCharts, sem tocar na conta ou enviar ordens; não é API da Quotex nem afiliada. Mesmo bloqueio econômico: free tier pausado/limitado, sem streaming; planos pagos começam em US$15/mês. Não adotar como dependência da Central sob política R$0. Fontes: https://otcharts.com/quotex-api ; https://github.com/otcharts/quotex-api ; https://otcharts.com/plans
- **IQ Option — execução não oficial:** localizados wrappers comunitários `iqoptionapi` e `iqair`. O README da comunidade declara que não é oficial, alerta contra inserir credenciais em executáveis/robôs desconhecidos e recomenda não usar em conta real; `iqair` descreve autenticação por e-mail/senha e validação por tráfego observado/HAR contra backend não documentado. Isso não constitui autorização da corretora, não fornece SLA/estabilidade, e cria risco de exposição de senha/sessão e quebra após mudanças do site. Não integrar nem solicitar credenciais até obter autorização escrita da IQ Option e uma rota de autenticação segura. Fontes: https://github.com/iqoptionapi/iqoptionapi ; https://github.com/Omerhrr/iqair
- **Quotex — execução não oficial:** localizado `pyquotex`, cliente WebSocket não oficial que anuncia execução automatizada e descreve emulação de fingerprint TLS/JA3 para contornar respostas 403/Cloudflare. Não será incorporado: contornar mecanismo anti-bot ou automatizar a corretora sem permissão cria risco contratual e operacional. As regras oficiais Quotex (seção 2.5.2) vedam mecanismos automatizados que permitam operações sem participação direta do cliente; o acordo de serviço também prevê medidas contra uso abusivo de sistemas automatizados. Fontes: https://github.com/cleitonleonel/pyquotex ; https://quotex.io/documents/pt/Rules_of_Trading_operations_QTX.pdf ; https://quotex.io/documents/pt/Service_Agreement_QTX.pdf
- **Decisão técnica:** não adicionar wrappers que imitam protocolo interno, copiam SSID/cookies, capturam sessão do navegador, contornam Cloudflare/Turnstile ou fazem scraping. A alternativa segura e dentro do orçamento segue: importação CSV/validação de candles, conexão manual assistida e análise pela Central; para execução automática, exigir autorização escrita e interface suportada pela corretora. Se a corretora responder que não existe integração permitida, registrar como bloqueio do fornecedor, sem fingir que há API funcional.
- **Próxima ação possível sem custo:** preparar pedido formal ao suporte/comercial das duas corretoras, solicitando confirmação de API para pessoa física, escopos de leitura e execução, ambiente demo, autenticação suportada, termos para automação e documentação técnica. A Central mantém o conector desativado até receber resposta verificável.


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

## Kraken Spot — adaptador read-only integrado (PR #214)

- Módulo isolado `central.kraken_spot` consulta endpoints públicos Ticker e Depth sem credenciais.
- Normaliza último preço, bid/ask, spread, volume base móvel de 24h, VWAP, high/low, contagem de negócios, profundidade quote em 1% do mid e imbalance.
- Preserva `venue=kraken`, `market=Kraken Spot`, fonte e horário; nunca agrega volume Kraken com Binance ou outros venues.
- Rota autenticada CEO `GET /api/market/kraken?pair=XBTUSD` adicionada; retorna `execution=disabled`.
- Testes automatizados cobrem dados válidos, falha parcial, indisponibilidade, par inválido, livro cruzado, resposta ambígua e autenticação da rota.
- **Estado:** PR #214 integrada na main por squash em `c6da88d98ba760dec515155e2345235fca4d252e`; CI final #52964036024 aprovado com 577 testes unitários. Não publicada no Render; AutoDeploy desligado. Fixtures não comprovam conectividade live.
- **Próximos gates:** deploy manual após revisão e autorização; validar conectividade live no Render se elegível; integrar candles/feed ao radar sem misturar venues.
- Nenhuma chave privada, conta, saldo, ordem ou permissão de trading é utilizada.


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


## Kraken Spot — candles e análise técnica integrados (PR #216)

- OHLC público Kraken integrado ao carregador explícito de candles e à rota CEO autenticada `/api/market/analysis?source=kraken_spot`.
- Fontes Ticker, Depth e OHLC permanecem no venue Kraken; não há fallback automático para Binance quando Kraken falha.
- Candles em formação excluídos pelo marcador `last`; volume-base e contagem de negócios são preservados como reportados, mas taker-buy/quote volume não são inventados.
- Multiagente recebe contexto Kraken e mantém a política analysis-only; propostas e paper trading continuam bloqueados fora da Binance Spot.
- Interface passa a permitir selecionar Kraken Spot no formulário de análise e no fluxo guiado; formulário manual é conectado à rota de análise e exibe proveniência OHLC.
- **Estado:** PR #216 integrada por squash em `b4df8452dd48e0692140d8e462bbe76ffee2345d`; CI #52965904196 success (588 unitários + 7 E2E). Sem deploy Render; AutoDeploy desligado.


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


## Kraken Spot — backtest, walk-forward e radar multiactivo em desenvolvimento (PR #217)

- PR #217: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/217.
- Acrescenta `source=kraken_spot` explícito aos endpoints de backtest e walk-forward; Binance permanece o padrão e continua com seu histórico paginado até 3.000 candles.
- Kraken usa somente OHLC público da própria venue, limitado a 500 candles fechados por execução nesta integração; histórico incompleto bloqueia o cálculo.
- UI de backtest permite selecionar Binance ou Kraken e mostra limites distintos; o símbolo padrão é ajustado entre BTCUSDT e XBTUSD quando o usuário troca a fonte.
- Radar multiactivo passa a oferecer oito pares Kraken (XBTUSD, ETHUSD, SOLUSD, XRPUSD, ADAUSD, DOGEUSD, LINKUSD e LTCUSD), sempre consultando OHLC e livro da própria Kraken. Sem fallback ou agregação com Binance.
- Kraken não fornece taker-buy no endpoint OHLC; o campo permanece indisponível, não estimado. Spread histórico bid-ask não existe nessa fonte e continua premissa informada.
- E2E adicionados para seleção de fonte/limites do backtest e para confirmar que as oito consultas do radar usam `source=kraken_spot`.
- **Estado:** PR aberta, aguardando CI e revisão. Não marcar como integrado/publicado até CI verde e merge. Nenhuma ordem é enviada; execução permanece desabilitada.


## Correção de status após PR #217 e deploy Render — 31/12/2026

Este bloco substitui as declarações anteriores de que o backend Render ainda não continha PRs #211/#214–#216 e de que PR #217 estava pendente.

- [x] PR #217 integrada por squash; merge commit 30b8d07fd086f7041bd390857525bb214e37ffda.
- [x] CI PR #217 run #948 (52969683572): 591 testes unitários aprovados e 9 E2E Chromium aprovados.
- [x] PR #217 publicada no backend Render pelo deploy dep-dcr56ojtqb8s738f1k1g, commit 90a95366239b84221ecda7564de4e6ab2a4b52af, status LIVE em 2026-12-31 13:07:11 UTC.
- [x] Build Render succeeded; health checks /health HTTP 200 após a publicação.
- [x] Consulta de logs de nível error/fatal desde o deploy retornou zero registros na janela consultada.
- [x] Kraken Spot agora está disponível no backtest e walk-forward por fonte explícita, limitado a 500 candles fechados por execução, e no radar multiactivo de oito pares.
- [ ] Validar chamadas autenticadas de análise, backtest e radar Kraken com dados live pelo Render; health check não comprova conectividade da Kraken.
- [ ] Integrar Kraken ao processamento estatístico de previsões, caso seja aprovado como objetivo distinto do backtest/walk-forward.

Execução financeira real permanece desabilitada; nenhuma ordem real foi enviada.


## OKX Spot — adaptador público read-only em desenvolvimento

- Integração proposta usa endpoints oficiais públicos Market Data: ticker, livro de ofertas e history-candles; não requer API Key ou autenticação privada. Documentação: https://www.okx.com/docs-v5/en/ (Market Data: ticker, books, history-candles).
- Ticker expõe preço, bid/ask e volume móvel 24h em ativo-base e moeda de cotação; livro público expõe até 20 níveis por lado e profundidade quote dentro de 1% do mid.
- OHLC usa apenas candles com `confirm=1`, paginação backward, máximo de 3.000 candles na Central e intervalos explicitamente permitidos.
- Fonte OKX é identificada separadamente; não mistura Binance/Kraken; contexto de derivativos Binance não é anexado a OKX.
- OHLC não fornece taker-buy nesta integração; não inferir. Spread histórico bid-ask não está disponível; backtest exigirá premissa explícita.
- Sem conta, saldo, ordens, transferências ou execução. Paper trading/propostas permanecem bloqueados para fontes diferentes da Binance Spot.
- Estado: branch feat/okx-spot-readonly em desenvolvimento; sem deploy nem validação live. Aguardar CI e revisão antes de merge.


## OKX Spot — backtest e walk-forward

- [x] Fonte explícita `okx_spot` habilitada nos endpoints de backtest SMA e walk-forward.
- [x] Histórico público `history-candles` isolado por venue; somente candles fechados (`confirm=1`).
- [x] Até 3.000 candles por execução, paginação backward por `after` em páginas de até 300.
- [x] Falha ou histórico incompleto bloqueia a simulação; não há fallback para Binance ou Kraken.
- [x] UI de backtest oferece OKX e converte o símbolo BTC para `BTC-USDT`.
- [x] Volume base/quote e limitações da fonte preservados na resposta.
- [ ] Aguardar CI, revisão, merge e publicação Render.
- [ ] Executar validação autenticada no painel CEO.

Spread histórico bid-ask e taker-buy volume não são fornecidos por esta integração OHLC pública. Custos permanecem premissas explícitas; nenhuma ordem é enviada.
