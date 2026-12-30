# Matriz de integração de plataformas

**Revisão:** 30/12/2026 — PRs #132 e #133 integradas; publicação Render pendente  
**Política:** integração oficial, gratuita, autorizada e sem contornar restrições geográficas ou contratuais.

Este documento separa o que já funciona, o que é tecnicamente possível e o que depende de autorização/documentação do fornecedor. Uma biblioteca comunitária ou um endpoint observado no navegador não equivale a uma API autorizada.

## Estado resumido

**Atualização de engenharia:** PR #131 adicionou gate para bloquear sizing quando a recompensa líquida estimada no alvo não é positiva após taxas/slippage. Integrada por squash (`11340c9bf4a41ba1c665a1ba76f74b1d680072c2`); CI `52653540965` aprovado. PR #132 integrou por squash (`28ef55060dc957a92e12753744a2880dc350ab67`) correção para refletir custos da liquidação final na curva de patrimônio e no drawdown; CI pré-merge `52654783317` aprovado, CI pós-merge `52655156863` estava em andamento na última consulta. PR #133 integrou por squash (`d26e32619dfdc9a4f2e3eaf784ea3c23ffc9e00f`) atualização dos avisos da interface sobre macro/notícias e limites do paper trading; CI `52654710909` aprovado. Ambas aguardam deploy manual no Render (AutoDeploy desligado). Todas essas alterações permanecem simulation-only/UI; não alteram permissões nem permitem execução real.

| Plataforma | Estado atual | Caminho permitido nesta fase |
|---|---|---|
| Binance Spot — dados públicos | Implementado | Cotações e candles públicos; validar frescor e consistência |
| Binance USD-M Futures — mark price, funding e open interest | Implementado em modo somente leitura | Snapshot público de mark/index basis, funding e open interest; não equivale a liquidez Spot nem revela exposição de conta |
| Binance Options — cadeia, mark price, IV e Greeks | Implementado em modo somente leitura | Amostra dos contratos próximos do dinheiro nas três expirações mais próximas; não calcula payoff nem envia ordens |
| Binance Cross Margin — elegibilidade do par e price index | Implementado em modo somente leitura, dependente de API key | Consulta MARKET_DATA com API key no header; não lê dívida, saldo, juros personalizados nem executa empréstimos ou ordens |
| Binance Spot — conta privada | Não operacional; tentativa anterior retornou HTTP 451 | UI não orienta mais criar chave; confirmar elegibilidade com suporte oficial antes de qualquer credencial |
| MetaTrader 5 | Ponte local somente leitura implementada no código; depende de token e terminal do CEO | Envia candles fechados e bid/ask via terminal local. A seleção explícita MT5 no fluxo de análise está implementada; quando selecionada, não consulta Binance como fallback. A análise é informativa e a avaliação histórica automática não está habilitada para MT5 |
| IQ Option | Importação manual CSV implementada; API pública oficial não localizada | Candles exportados pelo usuário; sem senha, sessão, scraping ou automação de conta |
| Quotex | Importação manual CSV implementada; sem API pública oficial localizada; contrato aponta servidor da plataforma como referência de cotações | Somente CSV obtido pelo CEO na própria plataforma; sem login, scraping, bot ou execução automática |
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

## Estado da seleção de fonte no produto

- Implementada e publicada na PR #122: seleção explícita Binance Spot, MT5 ou CSV (com origem IQ Option, Quotex ou Other), propagada para análise técnica, revisão multiagente e histórico.
- Quando MT5 ou CSV são selecionados, a API não consulta Binance como fallback; exige snapshot fresco e quantidade mínima de candles fechados.
- Propostas e paper trading continuam restritos ao fluxo Binance Spot. MT5/CSV são análise informativa; sinais podem aparecer como manual_only e nunca se tornam proposta nem paper trade.
- A avaliação histórica automática permanece limitada à Binance Spot; previsões de outras fontes são marcadas indisponíveis, sem usar candles de outra corretora como proxy.
- IQ Option/Quotex seguem sem proposta CALL/PUT sem payout, expiração, liquidação e feed/timestamp específicos. Testes manuais do CEO continuam adiados.

## MetaTrader 5

A documentação oficial da MetaQuotes descreve o pacote Python MetaTrader5, que se comunica por IPC com um terminal MT5 instalado e em execução. A integração foi desenvolvida como uma **ponte local somente leitura**.

### Implementado no repositório

1. Agente Windows local usa `symbol_select`, `symbol_info_tick` e `copy_rates_from_pos`.
2. Coleta o último tick e entre 60 e 300 candles fechados por símbolo/timeframe. O índice inicial 1 pula o candle ainda em formação.
3. Envia snapshots por HTTPS ao endpoint `POST /api/connectors/mt5/snapshot`, usando um token separado `MT5_BRIDGE_TOKEN`.
4. O servidor valida token, esquema fechado, símbolo, timeframe, frescor, integridade OHLC e ordem cronológica; rejeita campos extras e snapshots fora de ordem.
5. O PostgreSQL guarda o último snapshot por símbolo/timeframe, sem criar uma linha nova a cada minuto.
6. A seleção explícita de MT5 na API/fluxo guiado não usa Binance como fallback; o modo legado automático ainda pode ser usado por clientes antigos, mas a interface seleciona a origem explicitamente.
7. A liquidez é marcada como parcial: usa bid/ask do tick, sem profundidade completa.
8. O volume é explicitamente identificado como `tick_volume`; não é tratado como volume negociado real.
9. Avaliação histórica automática de previsões MT5 ainda não está habilitada; o avaliador marca fontes não-Binance como indisponíveis para evitar proxy com candles Binance.

### Dependência do CEO — ainda não configurada

- `MT5_BRIDGE_TOKEN` ainda precisa ser criado no arquivo local `.env` e copiado para Render → Environment.
- O terminal MT5 precisa estar instalado, aberto e conectado manualmente ao broker.
- O CEO precisa executar `setup.bat` uma vez e depois manter `run.bat` ativo.
- O PC e o terminal precisam permanecer ligados para atualizações contínuas.

**Segurança:** a ponte não consulta conta, saldo, posições, ordens ou credenciais de login. Não chama `order_send`, não faz login e não altera margem. A Central não tenta iniciar o terminal Windows dentro do contêiner Linux do Render.

Fontes oficiais:
- https://www.mql5.com/pt/docs/python_metatrader5
- https://www.mql5.com/en/docs/python_metatrader5/mt5copyratesfrompos_py
- https://www.mql5.com/en/docs/python_metatrader5/mt5symbolinfotick_py

## IQ Option

Não foi localizada documentação pública oficial de uma API de desenvolvedor para contas varejistas. A Central não usa wrappers comunitários, WebSockets privados, automação de login ou scraping.

**Alternativa implementada:** importação manual de CSV exportado pelo usuário, com 60–300 candles, timestamps validados e origem identificada. A Central não acessa a conta nem envia ordens. Consulte `docs/MANUAL_MARKET_DATA_IMPORT.md`.

Antes de qualquer conector direto, solicitar ao suporte documentação oficial, escopo permitido, disponibilidade regional, limites, ambiente demo e regras de uso dos dados.

Fontes oficiais:
- https://iqoption.com/pt/faq

## Quotex

As regras oficiais consultadas restringem mecanismos automatizados que realizem operações sem participação direta do cliente. O contrato também declara que o servidor da própria Quotex é a fonte de referência para suas cotações.

**Alternativa implementada:** importação manual de CSV exportado pelo CEO a partir da própria plataforma, para análise externa e decisão manual. Não implementamos bot de execução, automação de cliques, scraping do terminal, login programático ou integração de ordens.

Fontes oficiais:
- https://quotex.com/documents/pt/Rules_of_Trading_operations_QTX.pdf
- https://quotex.com/documents/pt/Service_Agreement_QTX.pdf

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
