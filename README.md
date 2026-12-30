# Central de Inteligências

Plataforma web em evolução, especializada em inteligência de mercado e trading. O CEO mantém o controle das decisões. A aplicação deve apresentar evidências, hipóteses, incertezas, riscos e condições de invalidação — sem prometer resultados.

**Painel:** https://central-de-inteligencias-2vea.onrender.com  
**Repositório:** https://github.com/gs176814-sudo/-central-de-inteligencias

## Estado real do MVP

A aplicação está publicada no Render (plano gratuito) e o backend FastAPI suporta PostgreSQL/Neon e SQLite para desenvolvimento local.

Funcionalidades já implementadas no código:

- Painel responsivo em português para projetos, agentes, tarefas, memória e aprovações.
- API protegida por token Bearer, com limite de tamanho de requisição, trilha de auditoria e controle de concorrência por revisão de snapshot.
- Backup/exportação e importação JSON no navegador.
- Dados públicos da Binance Spot: candles, indicadores técnicos descritivos, níveis recentes e livro de ofertas quando disponível.
- Relatório determinístico com sete papéis de análise, incluindo revisão cética.
- Contexto macroeconômico oficial via BCB SGS (Meta Selic, USD/BRL e IBC-Br), publicações institucionais do BCB/Fed/BCE e calendário Copom/FOMC/BLS; timestamps, idade/frescor dos indicadores, fontes e limites preservados. Escopo: `docs/MACRO_NEWS_SCOPE.md`.
- Calendário econômico oficial: reuniões e decisões do Copom e FOMC, além das divulgações do BLS via ICS; horários com fuso de origem e conversão para Brasília, com impacto heurístico explicitamente identificado.
- Contexto público Binance USD-M Futures e Binance Options; Cross Margin somente leitura e condicional; ponte local MetaTrader 5 read-only e importação CSV manual para IQ Option, Quotex e outras fontes. A análise técnica e guiada agora permite selecionar explicitamente Binance Spot, MT5 ou CSV e propaga a fonte escolhida sem fallback silencioso. MT5/CSV continuam informativos; propostas e paper trading permanecem restritos ao fluxo Binance Spot. Para IQ Option/Quotex, o uso é contexto direcional e propostas CALL/PUT permanecem bloqueadas sem payout, expiração, regra de liquidação e feed compatível. Consulte [instruções](docs/MANUAL_MARKET_DATA_IMPORT.md).
- Equipe hierárquica de sete papéis LLM em dois grupos de três, seguida obrigatoriamente pelo Gerente-Geral; roteamento por função para Gemini, Groq, SambaNova e OpenRouter Free, conforme chaves e disponibilidade configuradas.
- Chat persistente com o Gerente-Geral no painel inicial: histórico por conversa armazenado em tabela própria, autenticação pela sessão segura existente, roteamento para o provedor configurado e identificação do provedor/modelo na resposta. O gerente recebe contexto somente leitura do snapshot persistido (projetos, tarefas, agentes, aprovações, memória e três previsões recentes), identificado como dado histórico e não tempo real. O chat não possui ferramentas para alterar sistemas externos nem executar operações; não utiliza automaticamente a assinatura ChatGPT do CEO.
- Validador determinístico independente recalcula SMA20, SMA50, RSI14, suporte/resistência, volume relativo, spread, profundidade e atualidade das fontes. Revisor Cético e Síntese usam gates estruturados; qualquer falha, inconclusão ou divergência bloqueia proposta e força `sem_entrada`.
- Gemini usa `gemini-3.5-flash-lite` por padrão; o Google restringiu o acesso aos modelos 2.5 para projetos que já os utilizavam e recomenda 3.5 Flash-Lite ou 3.8 Flash para novos projetos. Falhas HTTP 401/402/403/404 e erros transitórios elegíveis acionam o fallback OpenRouter Free, sem ativar cobrança.
- Backtest histórico SMA20/SMA50 long-only, com taxas, slippage, curva de patrimônio, drawdown e comparação buy-and-hold.
- Paper trading Spot long-only persistente, sem envio de ordens à corretora.
- Consulta privada de conta Binance não está operacionalmente disponível: tentativa anterior retornou HTTP 451. Não contornar restrições nem configurar chave privada enquanto a elegibilidade não for esclarecida oficialmente.

## O que ainda não está validado ou implementado

- **Persistência em produção:** conexão PostgreSQL/Neon confirmada em 28/12/2026. O banco contém os registros-base do painel e o diário `public.market_forecasts`. Uma execução real de BTCUSDT/1h foi persistida com os sete papéis concluídos, validação independente aprovada (17 verificações, zero falhas), revisor e síntese liberados. A sincronização do snapshot local do navegador continua sendo uma verificação separada e não deve ser presumida apenas pela existência dos forecasts.
- A leitura privada de conta Binance depende de elegibilidade confirmada para conta/região. A interface não orienta criar ou inserir chaves antes dessa confirmação; não contornar HTTP 451. Se futuramente elegível, usar somente leitura e manter trade/saques desativados. O conector não envia ordens.
- A disponibilidade e a qualidade das fontes externas podem variar; falhas de notícias, macro ou livro de ofertas devem ser tratadas como dados ausentes, não como sinal de mercado.
- O calendário cobre Copom, FOMC e BLS, não todos os eventos globais; datas futuras do FOMC são provisórias, e as categorias de impacto são heurísticas editoriais da Central, não previsões de volatilidade.
- O backtest implementado é uma estratégia didática simples, não uma estratégia comprovadamente lucrativa nem uma previsão.
- O ciclo de aprendizado registra e mede hipóteses históricas; não treina automaticamente um modelo preditivo nem altera regras de operação.
- As sete funções LLM são análises consultivas. Não possuem acesso a corretoras, contas privadas ou ferramentas de execução.
- **Execução LLM em produção:** validada em 28/12/2026 após correção de compactação do payload do Gerente-Geral. O ciclo concluiu 7/7 papéis e gravou o forecast no Neon. A validação comprova funcionamento do fluxo, não acurácia preditiva nem rentabilidade.
- Feeds e painéis de contexto de MT5, CSV, Futures, Options e Margin não equivalem a integrações operacionais completas. MT5 depende de ativação local; IQ Option/Quotex dependem de CSV. Margem, futuros e opções não possuem paper trading específico validado. A seleção explícita de fonte foi integrada na PR #122.
- Não existe execução de ordens financeiras.

Entregas recentes integradas: PR #115 (tema e acento), #116 (Central de Corretoras), #118 (painel dos sete papéis), #120 (atalhos CSV), #122 (seleção explícita de fonte), #127 (Macro & Notícias), #128 (provedor efetivo no painel), #130 (integridade do livro de ofertas), #131 (gate de recompensa líquida no sizing), #132 (custos de liquidação final refletidos na curva de patrimônio e no drawdown) e #133 (textos da interface alinhados ao contexto macro/notícias e aos limites do paper trading). PR #132 foi integrada por squash em `28ef55060dc957a92e12753744a2880dc350ab67` após CI pré-merge `52654783317` e pós-merge `52655156863` aprovados. PR #133 foi integrada por squash em `d26e32619dfdc9a4f2e3eaf784ea3c23ffc9e00f` após CI `52654710909` aprovado. Ambas estão publicadas no Render no deploy `dep-dcq5ub59el5s73futs10`, commit `f5582737a03ff56347267481920fdd85c3025706`, status `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200. PR #135 foi integrada por squash em `6e26ebcb760cfd6775b651bc3d10f76923b68ea0`; CI `52655433681` aprovado. A curva completa (até 500 candles) agora permite reconstruir e auditar o drawdown, sem truncamento em 200 pontos. Publicada no Render no deploy `dep-dcq5vcd9el5s73fv1hd0`, commit `6bd4174af69d4ba5b02c1934d891b7fb895ba769`, status `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200. PR #138 integrada por squash em `6e0fdc7e19f174f950b377a0101bdaca535171a0`; CI `52658161674` aprovado. O sizing e paper trading agora incorporam spread total bid-ask: meia-spread aplicada na entrada e saída, spread atual do livro em propostas aprovadas e premissa de entrada mantida no fechamento simulado. PR #138 está publicada no Render no deploy `dep-dcq68mvlot8c73f8un6g`, commit `0fe9976ad38ac649c5cd2e04b2494ae8c5646c53`, `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200. PR #139 aberta para incluir spread explícito nos backtests históricos. PR #139 integrada por squash em `110e1220268edcf3182a3131c23ca6e0a2aa6207`; CI `52658631146` aprovado. Backtest SMA20/SMA50 e benchmark agora usam spread total explícito, aplicando meia-spread por lado; OHLC é tratado como proxy mid/indicativo, sem alegar histórico de bid-ask. Publicada no Render no deploy `dep-dcq6ae59el5s73803c2g`, commit `e814fdcf80cc3db4dc6c2bd3b1af6cf176335c64`, `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200. PR #141 integrada por squash em `daab202ccdb74d56974d5fc81a1c11cb8e09c6d8`; CI `52660103294` aprovado (390 testes). A Central agora oferece validação walk-forward expanding-window: seleção SMA somente com dados anteriores, testes OOS posteriores e não sobrepostos, benchmark buy-and-hold por fold e limitações metodológicas explícitas. Publicada no Render no deploy `dep-dcq6feg473hc73a19qdg`, commit `6636b448c8c972cd001c40e557178056f82fd448`, `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200. PR #142 integrada por squash em `8bdc81d3cc668d423a30bbbc4b07a37031c13f97`; CI `52661151240` aprovado (394 testes). O diário de previsões agora agrega resultados por ativo/timeframe/fonte/regime/direção/horizonte, oculta métricas em grupos com menos de 30 observações e apresenta IC95% Wilson; amostras maiores continuam descritivas, não calibradas. Publicação Render pendente. Validação funcional visual/E2E pelo CEO continua adiada. PR #137 integrada por squash em `35a7eb9d3feb12a7ec4fede0ee8171dafc71a449`; CI `52656849078` aprovado. A interface agora apresenta convergências, divergências, limitações, fatos verificados e disponibilidade dos especialistas, preservando a confidencialidade do raciocínio interno e respeitando a fonte selecionada. Publicada no Render no deploy `dep-dcq643rrjlhs73f93a40`, commit `cb4f882e1f3e1ce9dc7167d94167bf6b8df76c10`, `live`; logs confirmam inicialização, `/` HTTP 200 e `/health` HTTP 200. Consulte [roadmap atual](ROADMAP.md), [matriz de integrações](docs/PLATFORM_INTEGRATION_MATRIX.md) e [pendências](docs/CEO_ACTIONS_PENDING.md).

## Arquitetura de segurança e decisão

1. **Inteligência e sinais:** análises e cenários para decisão e execução manual pelo CEO.
2. **Operações sob aprovação:** qualquer futura integração de execução deverá exigir autorização específica antes de cada ordem, com controles e auditoria próprios.
3. A aprovação administrativa registrada no painel não é, por si só, autorização técnica para enviar uma ordem.
4. A imagem de produção usa `Dockerfile.central`, copia somente `central/` e inicia `central.server:app`; ela não inclui o executor legado da raiz.
5. **Atenção ao código legado:** o repositório também mantém arquivos antigos na raiz, como `main.py` e `executor.py`, de outro bot que possui lógica própria de ordens. Eles não fazem parte da Central implantada e não devem ser executados como se fossem o backend atual. Permanecem isolados até auditoria e decisão específica.
6. O backend da Central não oferece endpoints de envio de ordens e mantém a execução externa desativada.
7. Nunca inserir tokens, chaves privadas ou connection strings no frontend, em commits ou em mensagens. Segredos ficam somente nas variáveis de ambiente do servidor.

## Sincronização segura dos dados

1. Antes de sincronizar, usar **Exportar dados** no navegador para guardar um backup JSON.
2. Abrir **Conectar banco** e inserir o token somente no prompt do próprio painel.
3. Se o banco estiver vazio e o aparelho tiver registros, confirmar o backup antes de escolher o envio.
4. Se optar por não sincronizar, os dados locais são preservados e a sincronização automática fica pausada.
5. Após o envio, confirmar a contagem no painel, recarregar e verificar novamente. Não repetir uma tentativa que falhou sem antes consultar os logs.
6. Não apagar nem substituir snapshots sem autorização e backup verificável.

## Configuração de ambiente

Variáveis usadas pelo backend:

- CENTRAL_API_TOKEN: token Bearer com pelo menos 32 caracteres.
- CENTRAL_DATABASE_URL: conexão PostgreSQL; se ausente, usa CENTRAL_DATABASE_PATH.
- GEMINI_API_KEY, GROQ_API_KEY, SAMBANOVA_API_KEY e OPENROUTER_API_KEY: opcionais; cada papel usa o provedor definido em `central/ai_providers.py`, com fallback controlado quando aplicável.
- `CENTRAL_AGENT_PROVIDER_<PAPEL>`: opcional, para sobrescrever o provedor de um papel específico; valores permitidos dependem dos provedores configurados.
- Variáveis de modelo por provedor: `CENTRAL_GEMINI_MODEL`, `CENTRAL_AI_MODEL` (Groq), `CENTRAL_SAMBANOVA_MODEL` e `CENTRAL_OPENROUTER_MODEL`.
- BINANCE_API_KEY e BINANCE_API_SECRET: variáveis opcionais, não configurar até o suporte oficial confirmar elegibilidade da conta/região. Se habilitado no futuro, somente leitura; manter negociação e saques desativados. Nunca enviar segredos pelo chat.

## Desenvolvimento e testes

O serviço web usa Dockerfile.central e requirements-central.txt. Os testes automatizados são executados pelo GitHub Actions com Python 3.12:

```bash
python -m pip install -r requirements.txt -r requirements-central.txt "httpx>=0.27.0"
python -m unittest discover -s tests -p "test_*.py" -v
```

## Restrições do projeto

- Orçamento inicial: R$ 0. Não contratar serviços, ativar planos pagos ou aceitar cobranças sem autorização.
- Não apagar dados existentes nem sobrescrever snapshots sem backup e autorização.
- Não solicitar que o CEO compartilhe tokens ou chaves privadas em mensagens.
- Não habilitar execução financeira sem projeto específico de segurança, testes, auditoria e aprovação explícita.
- Entregar em etapas utilizáveis, testar, registrar bloqueios e corrigir sem repetir verificações desnecessárias.
