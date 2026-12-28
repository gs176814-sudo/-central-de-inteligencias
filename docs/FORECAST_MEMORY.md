# Memória histórica de previsões

A Central mantém três fontes distintas de feedback:

1. **Diário de previsões:** forecasts multiagentes com fonte de mercado, símbolo, timeframe, preço de referência, decisão e avaliações nos horizontes de 1h, 4h, 12h e 24h.
2. **Operações simuladas:** resultados de paper trading, usados como contexto retrospectivo separado.
3. **Hipóteses manuais:** observações criadas pelo CEO, com tese, invalidação e resolução explícita.

## Feedback enviado aos agentes

Antes de uma nova revisão multiagente, o sistema consulta até 500 previsões anteriores e produz uma síntese por horizonte. O filtro exige a mesma fonte, símbolo e timeframe da análise atual. Isso evita misturar, por exemplo, candles Binance Spot com candles de um broker MT5.

Para cada horizonte são apresentados:
- número de resultados avaliados;
- acertos e erros direcionais;
- acurácia histórica descritiva;
- retorno direcional médio;
- amostra e aviso de qualidade;
- exemplos recentes.

**Critério de amostra:** menos de 30 resultados direcionais é classificado como insuficiente. A partir de 30, a métrica continua sendo apenas descritiva. Ela não é probabilidade calibrada, não prova vantagem estatística e não altera automaticamente estratégias ou parâmetros.

As hipóteses manuais permanecem separadas do diário automático de previsões para não misturar julgamentos subjetivos com resultados gerados pelo sistema.
