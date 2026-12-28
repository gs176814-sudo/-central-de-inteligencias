# Binance Cross Margin — contexto somente leitura

**Status:** consulta de elegibilidade do par e price index, condicionada a uma API key com acesso MARKET_DATA.

## Endpoints utilizados

- [Get All Cross Margin Pairs](https://developers.binance.com/en/docs/catalog/core-trading-margin-trading/api/rest-api/market-data) — `GET /sapi/v1/margin/allPairs`.
- [Query Margin PriceIndex](https://developers.binance.com/en/docs/catalog/core-trading-margin-trading/api/rest-api/market-data) — `GET /sapi/v1/margin/priceIndex`.

A API key é enviada somente no cabeçalho `X-MBX-APIKEY`. O módulo não usa API secret nem assina chamadas.

## Dados apresentados

- Elegibilidade do par para Cross Margin.
- Permissão de compra e venda informada pelo catálogo.
- Ativo base e ativo de cotação.
- Price index e horário de cálculo.

Um par ausente de uma resposta válida de `allPairs` é marcado como não elegível; falha do endpoint é marcada como dado parcial/indisponível.

## Limitações

- Não consulta saldo, dívida, nível de margem, preço de liquidação, capacidade de empréstimo ou posições.
- Não consulta juros personalizados. O endpoint de taxa horária futura é USER_DATA assinado e tem peso de requisição elevado; permanece fora desta integração.
- Elegibilidade de catálogo não garante disponibilidade de crédito ou permissão na conta/região.
- HTTP 401/403/451 ou restrição regional resulta em indisponibilidade; não há tentativa de contornar bloqueios.
- Nenhum empréstimo, repay, transferência, ajuste de margem ou ordem é executado.
