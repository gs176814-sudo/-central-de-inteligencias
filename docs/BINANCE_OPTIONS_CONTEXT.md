# Binance Options — contexto público da cadeia

**Status:** integração somente leitura.  
**Escopo:** contratos próximos do dinheiro nas três expirações mais próximas para o ativo subjacente consultado.

## Endpoints oficiais

- [Exchange Information](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-options/api/rest-api/market-data#exchange-information) — `GET /eapi/v1/exchangeInfo`.
- [Index Price](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-options/api/rest-api/market-data#index-price) — `GET /eapi/v1/index`.
- [Option Mark Price](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-options/api/rest-api/market-data#option-mark-price) — `GET /eapi/v1/mark`.

## Método

1. Filtra contratos `TRADING` do subjacente informado e com expiração futura.
2. Seleciona as três expirações mais próximas.
3. Para cada expiração, seleciona até três CALLs e três PUTs com strikes mais próximos do preço de índice.
4. Cruza os contratos com mark price, implied volatility e Greeks fornecidos pela Binance.
5. Limita a amostra a 18 contratos para manter payload e chamadas controlados.

Se o preço de índice estiver indisponível, a seleção usa a mediana dos strikes listados como aproximação e o estado fica parcial. Essa seleção não deve ser interpretada como ATM confirmado.

## Métricas

- Preço de índice do subjacente.
- Strike, CALL/PUT e expiração.
- Mark price.
- Bid IV, Ask IV e Mark IV.
- Delta, Gamma, Theta e Vega, conforme retornados pela fonte.
- Moneyness percentual em relação ao preço de índice, quando disponível.

## Limitações e segurança

- A amostra não representa toda a cadeia e não calcula payoff, break-even, margem, risco máximo ou preço teórico.
- IV e Greeks são estimativas da fonte; unidades e interpretação dependem do modelo de opções e do contrato.
- Não há ainda histórico de IV/Greeks, superfície de volatilidade, skew, term structure ou open interest agregado por vencimento.
- Não consulta posições, saldo, margem, ordens ou credenciais privadas.
- Não recomenda compra/venda de contratos e não envia ordens.
- A análise multiagente recebe este contexto como evidência auxiliar; não transforma automaticamente o sinal Spot do subjacente em uma recomendação de opção.
