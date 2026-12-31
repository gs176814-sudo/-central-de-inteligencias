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
