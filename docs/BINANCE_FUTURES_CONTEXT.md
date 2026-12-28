# Binance USD-M Futures — contexto público

**Status:** implementado em modo somente leitura.  
**Integração:** API pública USDⓈ-M Futures.  
**Nenhuma chave de conta é necessária.**

## Endpoints utilizados

- [Mark Price and Funding Rate](https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Mark-Price) — `GET /fapi/v1/premiumIndex`.
- [Open Interest](https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Open-Interest) — `GET /fapi/v1/openInterest`.

## Campos calculados

- Mark price e index price.
- Basis percentual: `(mark_price / index_price - 1) × 100`.
- Última funding rate informada pela Binance, apresentada também em percentual.
- Próximo horário de funding.
- Open interest em contratos.
- Notional aproximado de open interest: quantidade × mark price.

A funding rate é apresentada conforme a fonte. Não é anualizada e não é previsão de preço. O notional de open interest é apenas uma aproximação de valor agregado, não exposição líquida da conta.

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
