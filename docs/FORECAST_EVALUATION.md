# Avaliação de resultados das previsões

**Escopo atual:** Binance Spot, dados públicos, sem execução de ordens. PR #142 adicionou agregação descritiva por amostra, publicada no Render em `dep-dcq6iv88v5cc7385lvdg`.

## Como a avaliação funciona

Cada registro de previsão é comparado com o primeiro candle de 5 minutos cujo fechamento ocorre no mesmo instante ou depois de cada horizonte:

- 1 hora;
- 4 horas;
- 12 horas;
- 24 horas.

O relógio da avaliação começa em `last_candle_close_time`, que é o horário correspondente ao preço de referência gravado na previsão. Se esse campo estiver ausente, usa-se `observed_at`.

A avaliação aguarda até 6 minutos e 30 segundos depois do horizonte para permitir o fechamento do candle de 5 minutos e uma pequena margem de disponibilidade da fonte. A janela consultada é limitada a 300 candles por previsão.

## Métricas registradas

- **Variação bruta:** diferença percentual entre o preço de referência e o fechamento do candle selecionado.
- **Retorno direcional:** variação bruta para LONG e variação invertida para SHORT.
- **Direção correta:** positiva = acerto; negativa = erro; retorno praticamente zero = neutro.
- **SEM ENTRADA:** registra a variação de mercado, mas não atribui acerto ou erro direcional.

**Importante:** os retornos são brutos. Não descontam taxas, spread, funding, slippage, latência ou diferenças de execução. Não representam PnL de uma operação.

## Estados

- `pending`: ainda existem horizontes futuros para avaliar.
- `completed`: todos os horizontes foram avaliados com candles disponíveis.
- `partial`: todos os horizontes amadureceram, mas pelo menos um ficou indisponível e pelo menos um foi avaliado.
- `unavailable`: nenhum horizonte pôde ser avaliado com evidência suficiente.

Um candle ausente nunca é transformado em acerto ou erro. O resultado permanece identificado como indisponível.

## Operação e limites

- O painel atualiza a avaliação ao atualizar o histórico, desde que o CEO esteja autenticado.
- Cada chamada processa até três previsões maduras, priorizando as mais antigas dentro de uma janela de até 500 registros.
- Não há cron job nem serviço adicional; previsões restantes serão processadas em atualizações futuras do histórico.
- A fonte de preço é a API pública da Binance Spot; não são consultadas contas, chaves privadas ou ordens.
- O registro original da decisão é preservado; somente os metadados de avaliação são atualizados e auditados.

## Interpretação estatística

Uma taxa de acerto isolada não comprova vantagem. Antes de usar os resultados para alterar estratégias, acumular amostra suficiente, separar por ativo, timeframe, regime e provedor, medir intervalos de confiança e comparar o retorno direcional líquido de custos com benchmarks adequados. Não ajustar parâmetros em cima da mesma amostra usada para declarar desempenho.


## Resumo agregado com gate de amostra (PR #142)

O endpoint do histórico agrega os últimos 500 registros disponíveis e separa cada grupo por:

- símbolo/ativo;
- timeframe;
- fonte original dos dados;
- regime registrado no contexto de mercado;
- direção (LONG/SHORT);
- horizonte (1h/4h/12h/24h).

Não mistura grupos de fontes, ativos, timeframes, regimes, direções ou horizontes diferentes.

### Regras de exibição

- **n < 30:** acurácia, média e mediana dos retornos ficam ocultas; o grupo é marcado como amostra insuficiente.
- **30 ≤ n < 100:** métricas são exibidas como amostra provisória, com intervalo de confiança de 95% de Wilson para a acurácia.
- **n ≥ 100:** métricas continuam classificadas como descritivas e não calibradas. O tamanho da amostra, isoladamente, não prova independência, estabilidade de regime ou capacidade preditiva.

O intervalo Wilson comunica incerteza amostral; não corrige dependência temporal, viés de seleção, múltiplos testes ou mudanças de regime.

### Contagens separadas

- Horizontes avaliados com direção LONG/SHORT e retorno válido entram nos grupos.
- Retornos praticamente nulos são contabilizados como neutros, não como acerto ou erro.
- Registros SEM ENTRADA são contabilizados separadamente e não entram na acurácia direcional.
- Horizontes pendentes, indisponíveis e resultados inválidos permanecem separados.

### Limite de interpretação

Acurácia é calculada a partir do sinal de retorno direcional bruto. Média e mediana também são retornos brutos. Nenhuma dessas métricas representa PnL líquido: taxas, spread, slippage, funding, latência, liquidez e diferenças de execução não são descontados. Não chamar os resultados de rentabilidade, calibração ou vantagem estatística.
