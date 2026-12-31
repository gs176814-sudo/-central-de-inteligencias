# Kraken Spot — adaptador público somente leitura

## Escopo
O módulo `central.kraken_spot` consulta exclusivamente endpoints públicos da Kraken Spot:
- `Ticker`: último preço, bid/ask, spread, volume base de 24h, VWAP, high/low e contagem de negócios.
- `Depth`: livro amostral com até 20 níveis, spread, profundidade quote dentro de 1% do mid e imbalance.

## Contrato de segurança
- Sem API key, assinatura, login ou endpoints privados.
- Sem envio, alteração ou cancelamento de ordens.
- `execution=disabled` em todas as respostas.
- Proveniência preservada por `venue=kraken`, `market=Kraken Spot`, fonte e horário de observação.
- Os dados Kraken não podem ser agregados aos volumes Binance ou de qualquer outro venue.
- Pares usam a nomenclatura pública Kraken (ex.: `XBTUSD` para BTC/USD).
- Chamadas REST públicas são sequenciais, com intervalo mínimo de 1 segundo para respeitar a orientação pública da Kraken; não fazer polling agressivo.
- Volume 24h é janela móvel, não volume de candle; livro é snapshot, não garantia de execução.

## Integração na API
A rota CEO autenticada `GET /api/market/kraken?pair=XBTUSD` expõe o contexto público read-only. A rota não consulta conta privada e sempre devolve `execution=disabled`.

## Limites
Este primeiro adaptador não implementa candles OHLC, trades históricos, autenticação, saldo, posições, margem ou execução. A conexão de rede live deve ser validada no ambiente permitido; testes automatizados usam respostas simuladas e não provam conectividade de produção. O conector ainda precisa ser ligado ao seletor de fonte/radar/interface antes de ser tratado como fonte de análise integrada.

## Referências oficiais
- [Kraken Public Endpoint Examples](https://support.kraken.com/pt/articles/360000919986-public-endpoint-examples-you-can-try-them-directly-in-a-web-browser-)
- [Kraken API Rate Limits](https://support.kraken.com/br/articles/206548367-what-are-the-api-rate-limits-)

## Testes
- `tests/test_kraken_spot.py`: 6 cenários do adaptador.
- `tests/test_kraken_spot_api.py`: 3 cenários da rota autenticada.
- CI inicial do HEAD de implementação `035f53d679c5b1ba62b637f59de61b1999bc8831`: run `52963226096` concluído com sucesso; 576 testes unitários, incluindo os 9 testes Kraken. E2E web corretamente ignorado porque não houve alteração visual.
- A branch foi sincronizada com a main por merge commit `5c2e84ae94fa13abc53bd0dc6007a9c1886c8bd0`; validar novamente o HEAD final antes do merge.


## OHLC fechado e análise técnica

- `fetch_spot_ohlc` consulta o endpoint público `/0/public/OHLC` para pares Spot crypto.
- Suporta 1m, 5m, 15m, 30m, 1h, 4h, 1d e 1w; respeita intervalo mínimo de 1 segundo entre requests.
- Exclui a vela ainda em formação usando o marcador `last` da resposta Kraken, mantendo apenas candles fechados.
- Normaliza OHLC e volume-base para o formato comum do motor técnico. A análise conserva volume como reportado pela fonte; não infere taker-buy, quote volume ou fluxo agressor ausente.
- Exige pelo menos 60 candles fechados, limita a consulta a 500 candles e rejeita OHLC inconsistente.
- A rota `GET /api/market/analysis?source=kraken_spot&symbol=XBTUSD&interval=1h&limit=100` permite análise técnica explícita sem fallback para Binance.
- Com `include_liquidity=true`, anexa ticker e livro Kraken da mesma venue, com timestamp local de recebimento e verificação de consistência candle↔livro.
- Multiagente mantém Kraken como fonte distinta, não consulta livros Binance e bloqueia proposta/paper trade nesta fonte nesta fase.

Referência oficial: [Kraken Historical Data — OHLCV, last completed candle e rate limits](https://docs.kraken.com/exchange/guides/general/historical-data).
