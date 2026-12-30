# Backtesting e walk-forward — metodologia e limites

**Escopo atual:** Binance Spot público, long-only, simulação sem ordens. O histórico OHLCV não contém bid/ask histórico; spread é uma premissa explícita informada pelo usuário.

## Backtest SMA20/SMA50

- Sinal é calculado no fechamento do candle.
- Execução simulada ocorre na abertura do candle seguinte, evitando look-ahead na entrada.
- A estratégia é long-only; não simula posições short.
- O benchmark buy-and-hold começa no mesmo candle executável da estratégia.
- A posição remanescente é liquidada no fim da amostra; custos de liquidação entram na equity curve e no drawdown.
- Custos configuráveis: taxa por lado, slippage por lado e spread total bid-ask assumido.
- OHLC é usado como proxy de preço mid/indicativo. O spread não é observado no histórico.

## Limite de dados

A documentação oficial da Binance Spot informa máximo de 1.000 linhas para `GET /api/v3/klines`: https://github.com/binance/binance-spot-api-docs/blob/master/rest-api.md#klines.

- Backtest SMA e walk-forward aceitam de 60 a 999 candles fechados.
- A API pública Binance permite até 1.000 linhas por solicitação; a Central pede `limit + 1`, descarta a vela ainda em formação e conserva até 999 candles fechados.
- O endpoint de análise técnica e as fontes MT5/CSV mantêm limites próprios; esta ampliação aplica-se ao backtest Binance Spot.
- O teto de 999 candles é maior que o anterior, mas ainda representa amostra limitada. Não comprova robustez, vantagem estatística nem desempenho futuro.

## Walk-forward expanding-window

- Parâmetros candidatos: SMA rápida 10/20/30 e lenta 40/50/60.
- Em cada fold, seleção é feita apenas com dados anteriores ao bloco de teste.
- Seleção in-sample prioriza retorno líquido; desempate por menor drawdown e maior número de trades.
- Cada fold informa quantidade de candidatos e dispersão de retorno no treino (mínimo, mediana, máximo, amplitude e prêmio do selecionado sobre a mediana). São diagnósticos de sensibilidade, não correção do viés de seleção nem prova de robustez.
- Bloco OOS vem depois do treino, sem usar candles futuros na seleção.
- Cada fold começa com capital inicial próprio; o retorno agregado é composto entre folds. Não representa uma única carteira contínua com posições carregadas.
- Com limite 999 e janelas padrão 200/100, podem existir até sete folds completos, dependendo do tamanho efetivo da amostra.

## Limitações não modeladas

- Profundidade, impacto de mercado, execução parcial, fila, latência e spread histórico.
- Funding, juros, margem e regras de liquidação de derivativos.
- Variação de taxas por nível VIP ou descontos específicos da conta.
- Falhas de conectividade e indisponibilidade intrabar.
- Otimização robusta em múltiplos regimes e validação em período futuro independente.

## Interpretação

Retorno, taxa de acerto, fator de lucro e drawdown são resultados de simulação sob premissas explícitas. Não são PnL real nem recomendação operacional. Comparar estratégias somente com custos equivalentes, períodos comuns e benchmarks adequados; evitar escolher parâmetros e declarar desempenho usando a mesma amostra.
