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
- Contexto macroeconômico brasileiro via séries públicas do Banco Central do Brasil e notícias de bancos centrais (Federal Reserve e BCE).
- Calendário econômico oficial: reuniões e decisões do Copom e FOMC, além das divulgações do BLS via ICS; horários com fuso de origem e conversão para Brasília, com impacto heurístico explicitamente identificado.
- Importação manual de candles por CSV para IQ Option, Quotex e outras fontes, com validação de OHLCV, timestamps, timeframe e frescor; sem login, scraping ou execução. Para IQ Option/Quotex, a Central fornece contexto direcional e bloqueia propostas CALL/PUT até modelar payout, expiração e liquidação. Consulte [instruções](docs/MANUAL_MARKET_DATA_IMPORT.md).
- Equipe hierárquica de sete papéis LLM em dois grupos de três, seguida obrigatoriamente pelo Gerente-Geral; roteamento por função para Gemini, Groq, SambaNova e OpenRouter Free, conforme chaves e disponibilidade configuradas.
- Validador determinístico independente recalcula SMA20, SMA50, RSI14, suporte/resistência, volume relativo, spread, profundidade e atualidade das fontes. Revisor Cético e Síntese usam gates estruturados; qualquer falha, inconclusão ou divergência bloqueia proposta e força `sem_entrada`.
- Gemini usa `gemini-3.5-flash-lite` por padrão; o Google restringiu o acesso aos modelos 2.5 para projetos que já os utilizavam e recomenda 3.5 Flash-Lite ou 3.8 Flash para novos projetos. Falhas HTTP 401/402/403/404 e erros transitórios elegíveis acionam o fallback OpenRouter Free, sem ativar cobrança.
- Backtest histórico SMA20/SMA50 long-only, com taxas, slippage, curva de patrimônio, drawdown e comparação buy-and-hold.
- Paper trading Spot long-only persistente, sem envio de ordens à corretora.
- Conector opcional de conta Binance Spot para leitura de saldos, por chave privada configurada somente no servidor e com permissão de leitura.

## O que ainda não está validado ou implementado

- **Persistência em uso real (verificação de 27/12/2026):** o Neon production está acessível e contém 9 registros em `public.records` (7 agentes e 2 projetos), revisão do snapshot = 1, além de 1 evento de auditoria. O deploy ativo consulta o banco no endpoint `/health`. A sincronização da instalação atual do navegador ainda precisa de confirmação autenticada, comparando os nove registros locais com o snapshot remoto. A contagem no banco, isoladamente, não prova que os dados locais deste aparelho são idênticos.
- A conexão de conta Binance depende de chaves configuradas pelo usuário e de permissões efetivamente somente leitura. O conector não envia ordens.
- A disponibilidade e a qualidade das fontes externas podem variar; falhas de notícias, macro ou livro de ofertas devem ser tratadas como dados ausentes, não como sinal de mercado.
- O calendário cobre Copom, FOMC e BLS, não todos os eventos globais; datas futuras do FOMC são provisórias, e as categorias de impacto são heurísticas editoriais da Central, não previsões de volatilidade.
- O backtest implementado é uma estratégia didática simples, não uma estratégia comprovadamente lucrativa nem uma previsão.
- O ciclo de aprendizado registra e mede hipóteses históricas; não treina automaticamente um modelo preditivo nem altera regras de operação.
- As sete funções LLM são análises consultivas. Não possuem acesso a corretoras, contas privadas ou ferramentas de execução.
- **Execução LLM em produção:** o fluxo hierárquico, os gates independentes e o fallback OpenRouter Free estão publicados, mas a execução autenticada completa dos sete papéis e a persistência do forecast no Neon ainda exigem validação pelo CEO no painel.
- Integrações operacionais com MetaTrader, IQ Option, Quotex, margem, futuros e opções ainda não estão validadas.
- Não existe execução de ordens financeiras.

## Arquitetura de segurança e decisão

1. **Inteligência e sinais:** análises e cenários para decisão e execução manual pelo CEO.
2. **Operações sob aprovação:** qualquer futura integração de execução deverá exigir autorização específica antes de cada ordem, com controles e auditoria próprios.
3. A aprovação administrativa registrada no painel não é, por si só, autorização técnica para enviar uma ordem.
4. O código atualmente implantado não oferece endpoints de envio de ordens e mantém a execução externa desativada.
5. Nunca inserir tokens, chaves privadas ou connection strings no frontend, em commits ou em mensagens. Segredos ficam somente nas variáveis de ambiente do servidor.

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
- BINANCE_API_KEY e BINANCE_API_SECRET: opcionais, somente para consulta de conta Spot.

Para Binance, criar uma chave restrita a leitura. Manter negociação, saques, margem e futuros desabilitados. Nunca enviar segredos pelo chat.

## Desenvolvimento e testes

O serviço web usa Dockerfile.central e requirements-central.txt. Os testes automatizados são executados pelo GitHub Actions com Python 3.12:

```bash
python -m pip install -r requirements-central.txt "httpx>=0.27.0"
python -m unittest discover -s tests -p "test_central_*.py" -v
python -m unittest discover -s tests -p "test_market_intelligence.py" -v
python -m unittest discover -s tests -p "test_analysis_workflow.py" -v
python -m unittest discover -s tests -p "test_order_book.py" -v
python -m unittest discover -s tests -p "test_learning_engine.py" -v
python -m unittest discover -s tests -p "test_macro_intelligence.py" -v
python -m unittest discover -s tests -p "test_backtesting.py" -v
python -m unittest discover -s tests -p "test_global_news.py" -v
python -m unittest discover -s tests -p "test_paper_trading.py" -v
python -m unittest discover -s tests -p "test_agent_runtime.py" -v
python -m unittest discover -s tests -p "test_binance_account.py" -v
```

## Restrições do projeto

- Orçamento inicial: R$ 0. Não contratar serviços, ativar planos pagos ou aceitar cobranças sem autorização.
- Não apagar dados existentes nem sobrescrever snapshots sem backup e autorização.
- Não solicitar que o CEO compartilhe tokens ou chaves privadas em mensagens.
- Não habilitar execução financeira sem projeto específico de segurança, testes, auditoria e aprovação explícita.
- Entregar em etapas utilizáveis, testar, registrar bloqueios e corrigir sem repetir verificações desnecessárias.
