# Ponte local MetaTrader 5 — somente leitura

A ponte conecta o Python ao terminal MT5 instalado no Windows e envia para a Central somente:
- candles fechados (OHLC, tick volume, spread e real volume);
- último tick (bid/ask/last e timestamp);
- símbolo, timeframe e horário de coleta.

Ela não consulta conta, saldo, posições ou ordens e não contém chamadas de envio de ordens. O código usa `symbol_select`, `symbol_info_tick` e `copy_rates_from_pos`; o índice inicial 1 pula o candle ainda em formação. Consulte a [documentação oficial da MetaQuotes](https://www.mql5.com/pt/docs/python_metatrader5).

## Pré-requisitos

1. Windows 10/11 x64.
2. Terminal MetaTrader 5 instalado pelo broker e aberto com login feito manualmente.
3. Python 3.11 x64 instalado.
4. Serviço Central publicado em Render.

## Configuração

1. Execute `setup.bat`. Ele cria o ambiente Python, instala o pacote MetaTrader5, cria `config.json` e gera um token local separado.
2. Abra `.env` no Bloco de Notas. Copie o valor de `MT5_BRIDGE_TOKEN` para a variável `MT5_BRIDGE_TOKEN` em Render → Environment.
3. Salve a variável no Render e aguarde o serviço reiniciar.
4. Edite `config.json` para escolher símbolos e timeframes existentes no seu broker. Os nomes variam entre brokers (por exemplo, `XAUUSD`, `GOLD`, `BTCUSD`).
5. Abra o terminal MT5 e confirme que está conectado ao broker.
6. Execute `run.bat`. A janela precisa permanecer aberta para continuar enviando dados.

## Configuração inicial

O arquivo `config.json` começa com EURUSD, GBPUSD, XAUUSD e BTCUSD nos períodos 15m, 1h, 4h e 1d. Remova símbolos que não existam no Market Watch do seu broker.

## Segurança

- O token da ponte é diferente do token de CEO.
- Não envie o token pelo chat, não o compartilhe e não o versione no Git.
- O servidor aceita apenas um conjunto fechado de campos de mercado e rejeita campos adicionais.
- O endpoint não possui rotas para ordens, posições, saldos, empréstimos ou alterações de conta.
- Se a variável `MT5_BRIDGE_TOKEN` não estiver configurada no Render, o servidor rejeita a ponte.
- Execução financeira permanece desabilitada.

## Limitações

- A ponte envia o último tick e até 300 candles fechados por símbolo/timeframe; não envia profundidade completa do livro.
- Em Forex/CFDs, `tick_volume` não é necessariamente volume negociado real.
- O terminal precisa estar aberto, logado e com o símbolo disponível.
- A análise multiagente usa snapshots com até cinco minutos de idade; snapshots mais antigos são ignorados para novas análises.
- O histórico de resultados MT5 é avaliado somente quando o snapshot posterior contém candles fechados correspondentes aos horizontes.
