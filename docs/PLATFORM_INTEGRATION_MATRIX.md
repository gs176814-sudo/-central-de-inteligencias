> **Atualização de integrações publicada em 31/12/2026:** PR #206 adicionou livro e ticker 24h a Futures e livro amostral a Options; PR #208 corrigiu formatação de valores indisponíveis; PR #209 adicionou volume/amount/trades 24h aos contratos Options amostrados; PR #210 adicionou ticker Spot 24h com validação de frescor ao relatório integrado. CI: #206 = 98 unitários + 4 E2E; #207 = 4 unitários; #208 = 36 unitários + 4 E2E; #209 = 91 unitários + 4 E2E; #210 = 542 unitários (suíte completa). Merge #210: 2f17f011443fd155fd1eafdddcbb49d9fd3a11dc. Deploy #206 anterior dep-dcqqok9ksfps73a07ojg live; novo deploy combinado com #208–#210 está em publicação/verificação. Livro Options é amostral, não representa toda a cadeia.
>
> ## Estado confirmado — 30/12/2026 (após PR #149)
> 
> - PR #145 integrada e publicada: fechamento manual de paper trade consulta spread atual do livro Spot; registra fonte/horário e identifica fallback para spread de entrada.
> - PR #149 integrada por squash em 0dbb4116e7e2e256d772214047c5462cb42b1ad2; CI run 52726189588 aprovado. Endpoints de análise e agentes adotam Binance Spot quando a fonte é omitida. source=auto permanece somente como opt-in legado explícito; MT5/CSV selecionados não fazem fallback para Binance.
> - Render deploy dep-dcqdfa08v5cc738scdqg, commit 0dbb4116e7e2e256d772214047c5462cb42b1ad2, live. Logs confirmam inicialização, GET / 200 e GET /health 200.
> - PR #150 adicionou docs/INFORMATION_ARCHITECTURE.md, especificação de navegação e mapa de telas. Não altera capacidades de conectores.
> - Nenhuma credencial, permissão, dado Neon ou execução financeira real foi alterada.


## Evidência adicional de validação — 31/12/2026

- Binance Spot: conector read-only respondeu exchangeInfo (BTCUSDT em TRADING, Spot permitido), ticker de preço, ticker 24h, aggregate trades, livro com 20 níveis por lado e candles 1h. PR #210 adiciona ao backend ticker 24h validado, frescor de 120 s, rejeição de closeTime futuro e evidência no relatório integrado. Isso não prova que o processo Render tem a mesma rota de rede. Restrições regionais previamente observadas continuam respeitadas; não usar proxy/rota alternativa para contorná-las.
- Binance USD-M Futures: conector read-only respondeu mark/index/funding, open interest, livro, histórico recente de funding e ticker 24h para BTCUSDT. PR #206 acrescentou livro e ticker 24h ao backend; publicação confirmada.
- Binance Options: conector read-only respondeu índice BTCUSDT, mark/Greeks, livro e ticker 24h do contrato BTC-261231-52250-C. PR #206 acrescentou amostra limitada de livros; PR #209 adicionou volume de contratos, amount em ativo de cotação, variação e contagem de negócios 24h aos dois contratos amostrais.
- Cross Margin: BINANCE_API_KEY existe entre os nomes de variáveis do Render; nenhum valor foi lido. A permissão MARKET_DATA e a resposta live do endpoint ainda precisam ser validadas com sessão CEO autenticada.
- MT5: código da ponte local usa apenas symbol_select, symbol_info_tick e copy_rates_from_pos, pula o candle em formação e não chama account/positions/orders/order_send/login. MT5_BRIDGE_TOKEN não está configurado no Render; terminal local ainda não pareado.
- IQ Option/Quotex: importação CSV manual e validação de candles estão implementadas; testes usam fixtures controladas. Falta validar arquivo real exportado de cada plataforma. Não há integração contínua/API oficial presumida.
# Matriz de integração de plataformas

**Revisão:** 31/12/2026 — PRs #206–#210 integradas; CI #210 aprovado (542 testes unitários); Render aguardando verificação do deploy combinado  
**Política:** integração oficial, gratuita, autorizada e sem contornar restrições geográficas ou contratuais.

Este documento separa o que já funciona, o que é tecnicamente possível e o que depende de autorização/documentação do fornecedor. Uma biblioteca comunitária ou um endpoint observado no navegador não equivale a uma API autorizada.

## Estado resumido

**PR #143:** status on-demand de conectores integrado e publicado; verifica Binance Spot/Futures/Options por chamadas públicas pontuais, deixa Margin não verificado sem credencial e mostra MT5/IQ Option/Quotex apenas como última previsão no diário, nunca como conexão ativa. CI `52662706521` aprovado (397 testes). Publicada no Render no deploy `dep-dcq6o4p42hec73amvqm0`, commit `612a8abd79c4dcf457229f73c34d2d01214e4dd1`, `live`; logs confirmam inicialização, `GET /` HTTP 200 e `GET /health` HTTP 200.

**PR #144:** integrada e publicada; CI `52663297732` aprovado (398 testes). Status Spot inclui timestamp da última vela e stale acima de duas horas; Futures exibe timestamps de mark/open interest; Options exibe timestamp do índice subjacente. Publicada no Render no deploy `dep-dcq6qbd9el5s7381sd80`, commit `e608555675f2216ccb9aaae082c8d9ede40cf430`, `live`; logs confirmam inicialização, `GET /` HTTP 200 e `GET /health` HTTP 200.

**Estado atual após PRs #184–#188:** PR #184 aprimora o spread de saída automática em paper trading: snapshot do livro Spot é usado somente se o horário local de recebimento estiver entre -5s e +30s do fechamento do candle gatilho; fora dessa janela/falha, usa spread de entrada e registra timestamp, origem e defasagem. PR #185 agenda avaliação de previsões via GitHub Actions a cada 15 minutos + execução manual, limite 3 por chamada, cursor persistente e sem ordens. PR #186 separa a performance histórica por provedor de IA e expõe a dimensão na UI. CI direcionado `52763220741` aprovado (142 testes selecionados); catálogo atual 36 módulos/441 testes. Render deploy `dep-dcqgimnb9u1s73cnd250` está `live` com PR #184; PR #186 aguarda deploy manual. A ativação do cron depende do secret Actions `CENTRAL_CEO_TOKEN` (mesmo valor do `CEO_TOKEN` do Render). PR #188 adiciona gates de frescor e liquidez ao Radar: somente candidatos com candle fresco, livro Spot consistente, spread/mid/depth válidos e timestamp local verificável podem ser selecionados; cada exclusão tem motivo por símbolo. CI completo `52765470290` aprovou 445 testes. Deploy ainda pendente.

**Última publicação:** Render deploy `dep-dcq6qbd9el5s7381sd80`, status `live`, commit `e608555675f2216ccb9aaae082c8d9ede40cf430`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200. AutoDeploy desligado; deploy manual.

**Atualizações integradas desde a última revisão:**
- PR #137: síntese estruturada dos sete papéis e propagação explícita da fonte selecionada ao painel multiagente.
- PR #138: spread total bid-ask aplicado como meia-spread por lado no sizing e paper trading; proposta aprovada usa spread atual do livro Spot; a premissa de entrada é mantida no fechamento simulado.
- PR #139: backtest histórico incorpora spread explícito; OHLC é proxy mid/indicativo, não histórico de bid-ask.
- PR #141: walk-forward expanding-window; seleção de parâmetros apenas em dados de treino anteriores e avaliação em blocos OOS posteriores sem sobreposição. Grade SMA pequena e até 500 candles; resultados podem sobreajustar.
- PR #142: base das métricas agrupadas por ativo/timeframe/fonte/regime/direção/horizonte; PR #186 acrescenta provedor de IA como dimensão independente. Acurácia e retornos médios/medianos ocultos abaixo de n=30; IC95% Wilson; grupos n≥100 permanecem descritivos, não calibrados.

Nenhuma dessas mudanças habilita execução financeira real. Nenhuma credencial, permissão, configuração Neon ou ordem real foi alterada.

| Plataforma | Estado atual | Caminho permitido nesta fase |
|---|---|---|
| Binance Spot — dados públicos | Implementado e ampliado em modo somente leitura | Candles, ticker 24h, volume base/quote, contagem, bid/ask e frescor; ticker é janela móvel e não substitui volume por candle; backend Render ainda requer validação autenticada no ambiente do CEO |
| Binance USD-M Futures — mark price, funding, open interest, livro e ticker 24h | Implementado e publicado em modo somente leitura | Snapshot público de mark/index basis, funding, open interest, spread/profundidade em 1% do mid e estatísticas móveis de 24h; livro Futures é separado da liquidez Spot e não garante execução |
| Binance Options — cadeia, mark price, IV, Greeks, livro e ticker 24h amostrais | Implementado em modo somente leitura; publicação combinada em verificação | Amostra dos contratos próximos do dinheiro nas três expirações mais próximas; livro e ticker 24h somente para CALL/PUT próximos do dinheiro na expiração mais próxima; volume de contratos e amount quote são janela móvel; não calcula payoff nem envia ordens |
| Binance Cross Margin — elegibilidade do par e price index | Código/testes read-only implementados; variável BINANCE_API_KEY presente no Render; validação live pendente | Consulta MARKET_DATA com API key no header; permissão efetiva e resposta do ambiente ainda não verificadas; não lê dívida, saldo, juros personalizados nem executa empréstimos ou ordens |
| Binance Spot — conta privada | Não operacional; tentativa anterior retornou HTTP 451 | UI não orienta mais criar chave; confirmar elegibilidade com suporte oficial antes de qualquer credencial |
| MetaTrader 5 | Ponte local somente leitura implementada e testada; token de produção ausente | MT5_BRIDGE_TOKEN não consta no ambiente Render; exige token local, terminal MT5 aberto e pareamento pelo CEO. Envia candles fechados e bid/ask; não acessa conta nem envia ordens. A seleção explícita MT5 não faz fallback para Binance |
| IQ Option | Importação manual CSV implementada e coberta por testes; exportação real pendente | Candles exportados pelo usuário; formato canônico validado; sem senha, sessão, scraping ou automação de conta |
| Quotex | Importação manual CSV implementada e coberta por testes; exportação real pendente | Sem API pública oficial localizada; contrato aponta servidor da plataforma como referência de cotações. Somente CSV obtido pelo CEO na própria plataforma; sem login, scraping, bot ou execução automática |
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
- A avaliação histórica usa candles da própria fonte: Binance Spot pública, snapshots históricos MT5 ou CSV manual da origem selecionada. Fonte sem histórico suficiente permanece indisponível; nunca usa candles de outra corretora como proxy.
- IQ Option/Quotex seguem sem proposta CALL/PUT sem payout, expiração, liquidação e feed/timestamp específicos. Testes manuais do CEO continuam adiados.

## Custos, backtest e avaliação de previsões

- Paper sizing e paper trading usam spread total bid-ask; aplicam meia-spread na entrada e na saída. Propostas aprovadas derivam a largura atual do livro Binance Spot; trades manuais exigem premissa explícita.
- No fechamento manual, paper trade consulta o livro Spot atual. No monitor automático, PR #184 usa snapshot do livro somente se o horário local de recebimento estiver entre -5s e +30s do fechamento do candle gatilho; fora da janela/falha, aplica spread de entrada e registra fallback, timestamp, origem e defasagem. Binance depth não fornece histórico bid/ask sincronizado com o candle; o snapshot é aproximação temporal, não fill garantido.
- Backtest SMA20/SMA50 exige spread total explícito e aplica meia-spread por lado. O OHLC é tratado como proxy mid/indicativo; spread histórico não está disponível no feed de candles.
- Walk-forward expanding-window mantém blocos OOS externos posteriores e não sobrepostos; PR #180 seleciona parâmetros pela mediana dos retornos em blocos internos sequenciais do treino, proporção de blocos positivos e drawdown mediano. Cada fold reinicia o capital; drawdown é reportado por fold. O teto atual é 999 candles e a grade SMA ainda pode sobreajustar.
- Avaliação de previsões varre janelas cronológicas de até 500 registros por chamada, com cursor persistente; o resumo estatístico agrupa por símbolo, timeframe, fonte de mercado, provedor de IA, regime, direção e horizonte. Acurácia e retornos médios/medianos ficam ocultos abaixo de n=30; para n≥30, acurácia vem com IC95% Wilson. n≥100 continua descritivo, não calibrado. Retornos são brutos e não representam PnL líquido.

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
9. Avaliação histórica automática de previsões MT5 usa snapshots locais fechados quando disponíveis; sem histórico suficiente, marca indisponível e nunca usa candles Binance como proxy.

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
