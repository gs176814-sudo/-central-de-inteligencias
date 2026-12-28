# Matriz de integração de plataformas

**Revisão:** 28/12/2026  
**Política:** integração oficial, gratuita, autorizada e sem contornar restrições geográficas ou contratuais.

Este documento separa o que já funciona, o que é tecnicamente possível e o que depende de autorização/documentação do fornecedor. Uma biblioteca comunitária ou um endpoint observado no navegador não equivale a uma API autorizada.

## Estado resumido

| Plataforma | Estado atual | Caminho permitido nesta fase |
|---|---|---|
| Binance Spot — dados públicos | Implementado | Cotações e candles públicos; validar frescor e consistência |
| Binance USD-M Futures — mark price, funding e open interest | Implementado em modo somente leitura | Snapshot público de mark/index basis, funding e open interest; não equivale a liquidez Spot nem revela exposição de conta |
| Binance Options — cadeia, mark price, IV e Greeks | Implementado em modo somente leitura | Amostra dos contratos próximos do dinheiro nas três expirações mais próximas; não calcula payoff nem envia ordens |
| Binance Cross Margin — elegibilidade do par e price index | Implementado em modo somente leitura, dependente de API key | Consulta MARKET_DATA com API key no header; não lê dívida, saldo, juros personalizados nem executa empréstimos ou ordens |
| Binance Spot — conta privada | Bloqueado por HTTP 451 | Não contornar; confirmar elegibilidade com suporte oficial |
| MetaTrader 5 | API oficial documentada; integração ainda não implementada | Ponte local Windows, somente leitura, conectada ao terminal MT5 |
| IQ Option | API pública oficial para desenvolvedores não localizada nesta revisão | Sinais externos para execução manual; solicitar confirmação escrita ao suporte |
| Quotex | Regras oficiais restringem software automatizado que realiza operações sem participação direta | Não implementar bot, execução automática, scraping ou conexão não autorizada; apenas análise externa e decisão manual |
| Outras corretoras/mercados | Não avaliados individualmente | Adicionar somente após passar pelos critérios de aceitação abaixo |

## Binance

### Dados públicos
- O conector de dados públicos usa a API pública Spot e o host alternativo data-api.binance.vision.
- A consulta de candles é somente leitura.
- O snapshot inclui fonte, horário de observação e horário de fechamento do último candle.

### Conta privada
- O conector privado Spot respondeu HTTP 451.
- Não usar proxy, VPN, troca artificial de IP, hospedagem em outra região ou qualquer método para contornar elegibilidade/restrições.
- Próximo passo permitido: obter confirmação do suporte oficial sobre disponibilidade da API para a conta e jurisdição.
- A chave permanece somente leitura; não habilitar saques, transferências, empréstimos ou ordens.

## MetaTrader 5

A documentação oficial da MetaQuotes descreve o pacote Python MetaTrader5, que se comunica por IPC diretamente com um terminal MetaTrader 5 instalado e em execução. A API documenta funções de leitura como symbol_info_tick, copy_rates_from, copy_ticks_range e market_book_get, além de funções de conta e execução.

**Limitação de infraestrutura:** essa integração depende do terminal MT5 local. O serviço atual da Central roda em contêiner Linux no Render; não deve tentar iniciar o terminal Windows dentro desse contêiner.

**Arquitetura candidata, ainda não implementada:**
1. Um pequeno agente local no Windows do CEO conecta-se ao terminal MT5 já instalado.
2. O agente coleta somente candles, ticks, símbolos e book, conforme disponíveis.
3. Envia snapshots assinados por HTTPS de saída para a Central.
4. O servidor valida assinatura, timestamp, símbolo, tamanho e replay.
5. O agente local não expõe porta pública e não envia senha da corretora ao Render.
6. As funções de ordem, incluindo order_send, ficam fora do agente e fora do escopo atual.

Essa ponte só será útil enquanto o PC e o terminal estiverem ligados. Não prometer monitoramento contínuo se o computador estiver desligado.

Fonte oficial: https://www.mql5.com/pt/docs/python_metatrader5

## IQ Option

Nesta revisão não foi localizada documentação pública oficial de uma API de desenvolvedor que autorize a Central a consultar cotações, histórico ou conta por integração externa. Conteúdo educacional da própria plataforma sobre algoritmos e bots não constitui especificação de API nem autorização de acesso programático.

**Decisão atual:**
- Não usar wrappers comunitários, endpoints WebSocket descobertos no navegador, automação de login ou scraping.
- A Central pode gerar análises com fontes de mercado independentes e apresentá-las como referências externas para decisão manual.
- Antes de qualquer conector, solicitar ao suporte documentação oficial, escopo permitido, disponibilidade regional, limites, ambiente demo e regras de uso dos dados.

Fontes oficiais consultadas:
- https://iqoption.com/pt/faq
- https://blog.iqoption.com/en/how-to-set-up-a-trading-bot/

## Quotex

A documentação oficial consultada contém restrições explícitas:
- As Regras de Operações de Negociação, seção 2.5.2, proíbem mecanismos automatizados, algoritmos e softwares especializados que permitam realizar operações sem participação direta do cliente.
- O guia oficial da plataforma também declara que software automatizado de negociação/bots é proibido.

**Decisão atual:**
- Não desenvolver bot de execução, automação de cliques, integração de ordens, scraping do terminal ou mecanismo que opere sem participação direta.
- Não presumir que uma biblioteca não oficial é autorizada.
- A Central pode, separadamente, oferecer análise de mercado externo para o CEO decidir manualmente, sem acessar ou controlar a conta Quotex.
- Qualquer mudança depende de autorização formal e documentação oficial compatível com os termos.

Fontes oficiais:
- https://quotex.com/documents/pt/Rules_of_Trading_operations_QTX.pdf
- https://quotex.com/documents/pt/Service_Agreement_QTX.pdf
- https://blog.quotex.com/qx-academy/quotex-platform-guide/

## Particularidades de opções e OTC

Não transferir automaticamente a lógica de Spot para opções binárias, contratos com expiração ou ativos OTC. Antes de qualquer avaliação, são necessários:
- feed de preço compatível com o preço de liquidação da plataforma;
- regras de expiração e payout documentadas;
- timestamps e histórico de ticks/cotações;
- tratamento de indisponibilidade, gaps e preço de fechamento;
- backtest específico, sem usar candles de outra fonte como se fossem a cotação contratual da plataforma.

Sem esses dados, o resultado deve ser **SEM ENTRADA / SEM AVALIAÇÃO**, nunca uma probabilidade inventada.

## Critérios obrigatórios para aprovar um novo conector

1. API ou integração oficial documentada e permitida nos termos.
2. Disponibilidade legal e regional confirmada, sem contornar bloqueios.
3. Custo total de R$ 0 no estágio atual.
4. Fonte, timestamp, precisão, símbolo e timezone verificáveis.
5. Limites de taxa, erros, reconexão e política de dados documentados.
6. Modo somente leitura e credenciais de privilégio mínimo.
7. Testes com dados históricos e ambiente demo/paper.
8. Auditoria de cada dado e decisão.
9. Execução financeira continua desabilitada; qualquer fase futura exigirá autorização específica do CEO e revisão de risco.

**Regra de governança:** se qualquer critério essencial não puder ser demonstrado, a integração permanece pendente e a Central informa a limitação em vez de improvisar um acesso.
