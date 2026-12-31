# Backtesting e walk-forward — metodologia e limites

**Escopo atual:** Binance Spot, Kraken Spot e OKX Spot públicos, long-only, simulação sem ordens. Binance suporta até 3.000 candles fechados; Kraken Spot suporta até 500 candles fechados; OKX Spot suporta até 3.000 candles fechados com paginação backward em páginas de até 300 candles. O histórico OHLCV não contém bid/ask histórico; spread é uma premissa explícita informada pelo usuário.

## Backtest SMA20/SMA50

- Sinal é calculado no fechamento do candle.
- Execução simulada ocorre na abertura do candle seguinte, evitando look-ahead na entrada.
- A estratégia é long-only; não simula posições short.
- O benchmark buy-and-hold começa no mesmo candle executável da estratégia.
- A posição remanescente é liquidada no fim da amostra; custos de liquidação entram na equity curve e no drawdown.
- Custos configuráveis: taxa por lado, slippage por lado e spread total bid-ask assumido.
- OHLC é usado como proxy de preço mid/indicativo. O spread não é observado no histórico. O parâmetro informado é aplicado simetricamente na entrada e na saída e permanece rotulado como premissa, nunca como cotação observada.

## Limite de dados

A documentação oficial da Binance Spot informa máximo de 1.000 linhas para `GET /api/v3/klines`: https://github.com/binance/binance-spot-api-docs/blob/master/rest-api.md#klines.

- Backtest SMA aceita de 60 a 3000 candles fechados; walk-forward aceita de 300 a 3000 candles.
- A API pública Binance permite até 1.000 linhas por solicitação; a Central pagina para trás usando `endTime`, deduplica pelo horário de abertura, descarta candles ainda em formação, valida sequência contínua sem lacunas/duplicatas e conserva até 3000 candles fechados. Cada chamada respeita o limite de 1000 linhas. Se a cobertura for incompleta ou houver lacunas em timeframes fixos, a simulação é recusada.
- O endpoint de análise técnica e as fontes MT5/CSV mantêm limites próprios; esta ampliação aplica-se ao backtest Binance Spot.
- O teto de 3000 candles amplia a janela histórica (por exemplo, cerca de 125 dias em 1h), mas ainda representa amostra limitada e não comprova robustez, vantagem estatística nem desempenho futuro. Em 1h, são aproximadamente quatro meses; em timeframes menores, a janela cronológica é proporcionalmente menor.

## Walk-forward expanding-window

- Parâmetros candidatos: SMA rápida 10/20/30 e lenta 40/50/60.
- Em cada fold externo, o bloco OOS vem depois do treino e não participa da seleção.
- Dentro do treino, cada candidato SMA é avaliado em blocos internos sequenciais de 50 candles, com 100 candles iniciais de histórico antes da primeira validação.
- A seleção prioriza um score conservador: mediana do retorno líquido menos 1,4826 × MAD (desvio absoluto mediano) dos blocos internos. Assim, um candidato com retorno mediano alto, mas muito instável, pode perder para outro mais consistente. Desempata por proporção de blocos positivos, mediana do drawdown e número de trades. O score é uma heurística de seleção, não um intervalo de confiança.
- O retorno do período completo de treino continua exibido apenas como métrica descritiva; não é mais o objetivo principal de seleção.
- As janelas internas usam somente dados anteriores ao teste OOS externo. Isso reduz a dependência de um único retorno agregado in-sample, mas não elimina sobreajuste, múltiplos testes nem a necessidade de amostras maiores.
- Cada fold começa com capital inicial próprio; o retorno agregado é composto entre folds. Não representa uma única carteira contínua com posições carregadas.
- Com limite 3000 e janelas padrão 200/100, podem existir até 28 folds completos, dependendo do tamanho efetivo da amostra.
- O resultado recebe `evidence_status=insufficient_oos_evidence` quando há menos de cinco folds OOS ou menos de 30 trades OOS. Acima desses limites, continua `provisional_oos_evidence`, não uma validação estatística definitiva.
- `conclusion_status` permanece `descriptive_only` e `statistical_validation=not_established`: a amostra máxima atual não substitui validação em período independente maior, análise de dependência temporal, múltiplos testes e custos observados.
- Com pelo menos 20 folds OOS e 30 trades, a API calcula um intervalo aproximado de 95% HAC/Newey–West para a média dos retornos por fold, com defasagem `floor(n^(1/3))`. Abaixo desses mínimos, não publica o intervalo.
- O intervalo HAC é um diagnóstico exploratório para dependência serial de curto prazo; não corrige seleção múltipla de parâmetros, não estacionariedade, mudanças de regime ou dependência induzida pela seleção. Mesmo quando aparece, `statistical_validation` continua `not_established`; não interpretar o intervalo como prova de vantagem.

## Evidência de spread de saída

O backtest OHLC não contém bid/ask histórico. Portanto, o spread usado no walk-forward é uma premissa fornecida, aplicada tanto na entrada quanto na saída. A resposta da API explicita `spread_evidence.status=assumption_only` e `observed=false`. Não interpretar essa simulação como evidência de spread real de saída. Para isso será necessário armazenar snapshots bid/ask históricos sincronizados com os eventos de execução.

## Limitações não modeladas

- Profundidade, impacto de mercado, execução parcial, fila, latência e spread histórico.
- Funding, juros, margem e regras de liquidação de derivativos.
- Variação de taxas por nível VIP ou descontos específicos da conta.
- Falhas de conectividade e indisponibilidade intrabar.
- Otimização robusta em múltiplos regimes e validação em período futuro independente.

## Interpretação

Retorno, taxa de acerto, fator de lucro e drawdown são resultados de simulação sob premissas explícitas. Não são PnL real nem recomendação operacional. Comparar estratégias somente com custos equivalentes, períodos comuns e benchmarks adequados; evitar escolher parâmetros e declarar desempenho usando a mesma amostra.


## Seleção de venue no backtest

- O endpoint recebe `source=binance_spot` (padrão), `source=kraken_spot` ou `source=okx_spot`; a origem é explícita e não há fallback cruzado entre corretoras.
- Binance Spot usa o histórico paginado já validado, até 3.000 candles fechados.
- Kraken Spot usa OHLC público da própria Kraken e está limitado a 500 candles fechados por execução na integração atual. Se a API retornar menos candles que o solicitado, a simulação é bloqueada por histórico incompleto.
- OKX Spot usa o endpoint público `history-candles`, pagina para trás com `after`, coleta somente candles com `confirm=1` e limita cada execução a 3.000 candles (até 12 páginas de 300). Se a API retornar menos candles que o solicitado, a simulação é bloqueada por histórico incompleto.
- A Kraken fornece volume base e metadados de VWAP/contagem de negócios; não fornece taker-buy volume no OHLC público. Essa variável não é estimada nem substituída por dados Binance.
- A OKX fornece volume base e quote no OHLC público, mas não taker-buy volume. A Central não infere agressão compradora. Spread histórico bid-ask não está disponível; custos permanecem premissas explícitas.
- O spread bid-ask histórico não está disponível no OHLC público; spread, taxas e slippage permanecem premissas explícitas do usuário, não observações históricas.
- Resultados de venues diferentes devem ser avaliados separadamente. Não combinar amostras ou volumes de Binance e Kraken como um único mercado.
