# Binance USD-M Futures — contexto público

**Status:** implementado em modo somente leitura, com análise técnica multi-timeframe e roteamento explícito de BTC/BRL para contrato BTCUSDT quando solicitado.  
**Integração:** API pública USDⓈ-M Futures.  
**Nenhuma chave de conta é necessária.**

## Endpoints utilizados

- [Mark Price and Funding Rate](https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Mark-Price) — `GET /fapi/v1/premiumIndex`.
- [Open Interest](https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Open-Interest) — `GET /fapi/v1/openInterest`.
- [Kline/Candlestick Data](https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Kline-Candlestick-Data) — `GET /fapi/v1/klines` para candles de contratos Futures.

## Campos calculados

- Mark price e index price.
- Basis percentual: `(mark_price / index_price - 1) × 100`.
- Última funding rate informada pela Binance, apresentada também em percentual.
- Próximo horário de funding.
- Open interest em contratos.
- Notional aproximado de open interest: quantidade × mark price.

A funding rate é apresentada conforme a fonte. Não é anualizada e não é previsão de preço. O notional de open interest é apenas uma aproximação de valor agregado, não exposição líquida da conta.

## Análise técnica Futures

O motor consulta candles fechados em 15m, 1h, 4h e 1d e calcula SMA20/SMA50, RSI14, ATR14, volume relativo à média de 20 períodos, proporção de taker buy, extremos de suporte/resistência dos últimos 20 candles e viés técnico descritivo. O candle ainda em formação é excluído dos indicadores. A ausência de um timeframe não invalida automaticamente os demais; o resultado informa status parcial e a falha específica.

### BTC/BRL e o contrato disponível

A Binance USD-M não oferece contrato linear BTCBRL. Quando o CEO solicita BTC/BRL em contexto Futures, a Central consulta o contrato BTCUSDT e identifica explicitamente o mapeamento. Mark price, index price, volume e profundidade continuam denominados em USDT. A Central não deve rotular esses valores como BRL nem sugerir que exista um contrato BTCBRL. Conversão para BRL exigiria uma fonte cambial separada, identificada como referência de conversão — nunca como substituta dos dados de derivativos.

## Limitações

- O open interest atual é um snapshot; a integração ainda não calcula série histórica nem variação temporal.
- Não há leitura de posições, saldo, margem, liquidação da conta ou permissões privadas.
- Open interest não revela sozinho se o mercado está predominantemente comprado ou vendido.
- Funding positivo/negativo descreve o lado que paga a taxa conforme o mecanismo da Binance, não uma ordem de compra/venda.
- Dados de futuros não substituem volume, spread e profundidade do livro Spot.
- Uma falha em uma fonte pública retorna contexto parcial; falha nas duas fontes retorna indisponibilidade sem bloquear a análise Spot.
- Nenhuma ordem é enviada e nenhuma configuração de margem é alterada.

## Próximas melhorias possíveis

1. Histórico de open interest e sua variação percentual em janelas 5m/15m/1h.
2. Histórico de funding e comparação com preço/volume.
3. Dados de liquidações agregadas, caso exista endpoint público oficial adequado.
4. Backtests específicos de Futures somente depois de validação de dados, taxas, funding, slippage e regras de contrato.
