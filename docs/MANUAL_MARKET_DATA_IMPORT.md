# Importação manual de candles — IQ Option, Quotex e outras plataformas

## Por que é manual

Não foi identificada uma API pública oficial de desenvolvedor para integração varejista da IQ Option ou da Quotex. A Central não usa bibliotecas que reproduzem sessões WebSocket privadas, não solicita senha, SSID, cookies ou token de sessão e não automatiza o navegador dessas plataformas.

Para manter a integração segura e gratuita, a Central oferece importação de CSV exportado pelo próprio usuário. A origem do arquivo é declarada e aparece nos relatórios como **Manual CSV: IQ Option**, **Manual CSV: Quotex** ou **Manual CSV: Other**.

A Quotex declara em seu contrato que o servidor da própria empresa é a fonte de referência para suas cotações. Portanto, para análises de instrumentos OTC, use somente dados exportados/obtidos da própria plataforma e confira se o último candle coincide com o gráfico exibido no terminal.

## Formato aceito

O CSV precisa conter de 60 a 300 candles, em ordem cronológica crescente, com os campos obrigatórios:

```csv
time,open,high,low,close,volume
1798488000,1.1000,1.1010,1.0990,1.1005,120
```

Campos opcionais: `spread` e `real_volume`.

- `time`: timestamp de abertura do candle, Unix em segundos, Unix em milissegundos ou ISO-8601 com fuso horário. Envie somente candles já fechados.
- `open/high/low/close`: valores numéricos positivos.
- `volume`: volume reportado pelo CSV; a Central não presume que seja volume negociado real.
- Separador aceito: vírgula ou ponto e vírgula. Com ponto e vírgula, números decimais com vírgula são aceitos.
- Não use datas locais sem fuso horário, nem timestamps ambíguos.

## Como importar

1. No painel da Central, escolha IQ Option, Quotex ou Other.
2. Informe o símbolo exatamente como aparece na plataforma (por exemplo, `EURUSD-OTC` ou `EURUSD_otc`).
3. Selecione o timeframe correspondente.
4. Envie o CSV ou cole o conteúdo.
5. A Central valida o arquivo, rejeita candles inválidos e só aceita dados recentes o bastante para análise.
6. Após a importação, o símbolo e timeframe são preenchidos no painel de mercado. Execute a análise técnica ou multiagente.

O arquivo de exemplo `local/market_data_template.csv` contém o cabeçalho.

## Limitações e controles

- A importação não é uma conexão contínua; o CEO precisa enviar um novo CSV para atualizar o feed.
- A Central rejeita CSV desatualizado, fora de ordem, com OHLC inválido ou com menos de 60 candles. A última barra precisa estar fechada; o relógio pode ter no máximo 30 segundos de diferença para o futuro.
- Apenas o snapshot mais recente por origem/símbolo/timeframe é mantido; não há crescimento ilimitado de histórico bruto.
- A análise marca liquidez como indisponível porque o CSV não fornece tick bid/ask nem profundidade de livro.
- O volume é marcado como reportado e não verificado.
- Previsões geradas com CSV são avaliadas somente com candles posteriores importados da mesma origem.
- Os resultados históricos são descritivos e não garantem desempenho futuro.
- Nenhuma senha, sessão, saldo, posição ou ordem é lida. Execução financeira permanece desabilitada.

## Referências

- Contrato de Serviço da Quotex: https://quotex.com/documents/en/Service_Agreement_QTX.pdf
- IQ Option: não foi localizada documentação pública oficial de API para contas varejistas; a Central não depende de bibliotecas não oficiais de sessão.
