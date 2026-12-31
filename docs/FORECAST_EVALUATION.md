# Avaliação de resultados das previsões

**Escopo atual:** a avaliação histórica automática por candles está implementada somente para Binance Spot público. Previsões MT5/CSV permanecem no diário, mas não são avaliadas automaticamente porque o histórico futuro completo dessas fontes ainda não é persistido. A Central nunca usa candles Binance como substituto de MT5/CSV ou de origem desconhecida. Não há execução de ordens. PR #142 adicionou agregação descritiva por amostra.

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

## Agendamento e ativação

- Workflow: `.github/workflows/forecast-evaluation.yml`.
- Frequência: a cada 15 minutos, além de `workflow_dispatch` manual.
- Limite: até três previsões maduras por execução; o cursor persistente evita reprocessar continuamente o início do histórico.
- Requer o secret de repositório `CENTRAL_CEO_TOKEN`, com o mesmo valor do `CEO_TOKEN` no Render. Não colocar o token no código, no mapa ou no chat.
- Sem o secret, o job apenas emite um aviso e nenhuma chamada autenticada é enviada.
- A execução avalia resultados; não envia ordens e mantém `execution=disabled`.

## Operação e limites

- O painel atualiza a avaliação ao atualizar o histórico, desde que o CEO esteja autenticado. PR #185 adiciona uma execução agendada pelo GitHub Actions a cada 15 minutos e uma opção `workflow_dispatch`, usando o mesmo endpoint autenticado.
- Cada chamada processa no máximo três previsões maduras e examina uma janela limitada a 500 registros em ordem cronológica.
- O cursor de varredura é persistido no banco, na tabela `runtime_state`, e continua válido após recarga do navegador ou reinicialização do serviço.
- Quando há mais previsões maduras do que o limite por chamada, o cursor retoma após o último registro processado; quando a janela é consumida, avança para a próxima página. Ao chegar ao fim do histórico, retorna ao início para reexaminar registros que amadureceram posteriormente.
- A atualização usa comparação com o snapshot lido para evitar sobrescrita duplicada de uma previsão que já tenha sido alterada por outra chamada concorrente.
- O campo `pending` retornado pelo endpoint representa apenas registros pendentes na janela consultada; `pending_scope=current_scan_window` deixa esse escopo explícito. Não deve ser apresentado como contagem global.
- O agendamento é executado por GitHub Actions gratuito, sem contratar Render Cron ou worker. Cada execução processa até três previsões maduras; o cursor persistente retoma a varredura em chamadas futuras. A execução agendada só é ativada quando o secret Actions `CENTRAL_CEO_TOKEN` existe e corresponde ao `CEO_TOKEN` do Render. Sem o secret, o workflow emite aviso e não chama a API.
- Binance Spot é avaliada com candles públicos da própria Binance Spot.
- MetaTrader 5 e CSV manual ainda não têm avaliador histórico automático: a ponte/importação atual registra snapshots, mas não persiste a série futura necessária para os horizontes de 1h/4h/12h/24h.
- Para fontes não suportadas, cada horizonte permanece `pending` até amadurecer e então passa a `unavailable`, com a origem estruturada registrada. Isso evita encerrar previsões recém-criadas como indisponíveis.
- Origem desconhecida também não é presumida como Binance. Registros legados sem `market_data_source` podem usar o rótulo `source` somente quando ele identifica explicitamente Binance Spot.
- Não são consultadas contas, chaves privadas ou ordens.
- O registro original da decisão é preservado; somente os metadados de avaliação são atualizados e auditados.

## Interpretação estatística

Uma taxa de acerto isolada não comprova vantagem. Antes de usar os resultados para alterar estratégias, acumular amostra suficiente, separar por ativo, timeframe, regime e provedor, medir intervalos de confiança e comparar o retorno direcional líquido de custos com benchmarks adequados. Não ajustar parâmetros em cima da mesma amostra usada para declarar desempenho.


## Resumo agregado com gate de amostra (PR #142)

O endpoint do histórico agrega os últimos 500 registros disponíveis e separa cada grupo por:

- símbolo/ativo;
- timeframe;
- fonte original dos dados;
- provedor de IA que gerou a previsão;
- regime registrado no contexto de mercado;
- direção (LONG/SHORT);
- horizonte (1h/4h/12h/24h).

Não mistura grupos de fontes, provedores de IA, ativos, timeframes, regimes, direções ou horizontes diferentes. Registros sem provedor identificado permanecem no grupo explícito `unknown`.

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


## Linhagem da fonte (PRs #162 e #164)

Cada nova previsão persiste três dimensões distintas:

- `market`: rótulo do mercado/plataforma (por exemplo, Binance Spot, MetaTrader 5 ou feed manual).
- `market_data_source`: tipo/origem estruturada usado para selecionar o avaliador (por exemplo, `Binance Spot`, `MetaTrader5` ou `Manual CSV: Quotex`).
- `source`: rótulo humano mais descritivo da fonte de candles.
- `provider`: provedor/modelo de IA associado à revisão que gerou a previsão; é uma dimensão distinta da fonte de dados de mercado.

A avaliação histórica usa `market_data_source` para selecionar o caminho de MT5 ou CSV; para registros anteriores à introdução desse campo, mantém fallback pelo rótulo legado `source`. O resumo estatístico agrupa por fonte de mercado e provedor de IA, além de ativo, timeframe, regime, direção e horizonte. Provedores ausentes ficam em `unknown`, sem mistura com grupos identificados. Testes regressivos verificam persistência da fonte, separação por provedor e bloqueio de avaliação cruzada de MT5/CSV com candles Binance.

**Limite:** registros históricos antigos não são retroativamente preenchidos com `market_data_source`; permanecem legíveis e avaliáveis conforme os rótulos que já armazenavam.
