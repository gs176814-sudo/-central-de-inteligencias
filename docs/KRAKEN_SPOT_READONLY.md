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
- Volume 24h é janela móvel, não volume de candle; livro é snapshot, não garantia de execução.

## Limites
Este primeiro adaptador não implementa candles OHLC, trades históricos, autenticação, saldo, posições, margem ou execução. A conexão de rede live deve ser validada no ambiente permitido; testes automatizados usam respostas simuladas e não provam conectividade de produção.

## Testes
`python -m unittest tests.test_kraken_spot -v`
