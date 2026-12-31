# Central de Inteligências — backend e painel

Aplicação FastAPI com interface web servida na mesma origem. O sistema reúne persistência compartilhada, inteligência de mercado, análises multiagentes, gestão de risco e simulações. A execução de ordens financeiras permanece **desativada**.

## Arquitetura atual

- API FastAPI em `central/server.py`; interface em `central/web/index.html`.
- Banco PostgreSQL quando `CENTRAL_DATABASE_URL` está configurada; SQLite é alternativa local por `CENTRAL_DATABASE_PATH`.
- Painel servido pelo próprio FastAPI em `/`, sem precisar hospedar a interface separadamente.
- Sessão de operador iniciada com `CENTRAL_API_TOKEN`; o token é trocado por cookie de sessão `HttpOnly`, `Secure`, `SameSite=Strict` com validade de 12 horas.
- Auditoria de alterações, snapshot com controle de revisão e proteção contra sobrescrita concorrente.
- Rotas de inteligência de mercado usam dados públicos da Binance Spot, indicadores técnicos, contexto macroeconômico e comunicados oficiais disponíveis.
- Simulações de paper trading, cálculo de risco, backtesting, diário de previsões e observações de aprendizado.

## Equipe de IA

A execução multiagente possui sete papéis em fluxo hierárquico:

1. Grupo 1 — Macro e Notícias; Analista Técnico; Volume e Liquidez.
2. Grupo 2 — Gestão de Risco; Revisor Cético; Síntese e Relatórios.
3. Gerente-Geral — recebe as seis análises, confronta divergências e entrega a síntese ao CEO.

Cada papel pode ser direcionado a provedores compatíveis configurados no servidor. O registro atual inclui Groq, Gemini, SambaNova e OpenRouter; Cloudflare Workers AI é opcional e exige também `CLOUDFLARE_ACCOUNT_ID`. A presença de uma variável de ambiente indica apenas que a credencial foi cadastrada, não que a chamada ao provedor foi validada. A verificação deve ser feita pelo painel.

O sistema não chama a API do ChatGPT/OpenAI nem Claude nesta implementação. Nenhum agente recebe ferramentas de corretora ou permissão para executar ordens.

## Rotas principais

- `GET /health` — sonda rápida de prontidão; não consulta o banco remoto.
- `GET /api/system/diagnostics` — diagnóstico autenticado de conectividade do banco.
- `POST /api/session/login` e `POST /api/session/logout` — iniciar/encerrar sessão.
- `GET /api/agents/ai-status` — provedores configurados e modelos atribuídos.
- `POST /api/agents/ai-status/check` — uma chamada curta para verificar conectividade de IA.
- `GET /api/market/analysis` — análise técnica somente leitura.
- `GET /api/market/agents` — fluxo hierárquico dos sete papéis.
- `GET/POST /api/paper/trades` e rotas relacionadas — simulações, nunca ordens reais.
- `GET/POST /api/learning/observations` — hipóteses e avaliação posterior.

As rotas autenticadas aceitam a sessão segura do navegador ou o token Bearer no contexto de integração.

## Executar localmente

1. Instale as dependências: `pip install -r requirements-central.txt`.
2. Configure `CENTRAL_API_TOKEN` com um segredo aleatório de pelo menos 32 caracteres.
3. Opcionalmente configure `CENTRAL_DATABASE_URL` para PostgreSQL; sem ela, será usado SQLite local.
4. Configure as chaves dos provedores de IA somente no ambiente do servidor, se desejar ativar os agentes.
5. Inicie com `uvicorn central.server:app --host 0.0.0.0 --port 8000`.
6. Abra `http://localhost:8000` e valide `/health`.

Nunca coloque tokens, chaves de IA, credenciais de corretora ou URLs de conexão em HTML, JavaScript, arquivos versionados, capturas de tela ou mensagens públicas.

## Limites e segurança

- A sessão é de operador único baseada em segredo compartilhado; ainda não há usuários individuais, MFA, recuperação de conta ou RBAC completo.
- A conectividade de cada provedor depende da validade da chave, disponibilidade e cotas do plano gratuito.
- Dados de mercado e comunicados podem estar indisponíveis ou atrasados; cada análise deve mostrar suas limitações.
- A integração privada Binance, quando habilitada, deve usar chave com permissão somente de leitura. Não habilite permissão de trade.
- Não há envio de ordens, execução automática, nem conexão operacional com IQ Option, Quotex ou MetaTrader.
- Planos gratuitos podem suspender o serviço, impor cotas ou alterar limites. A aplicação não oferece SLA nem substitui backups.

Consulte [DEPLOYMENT.md](DEPLOYMENT.md) para a configuração de Render e Neon.


## Conexão pessoal de corretoras — desenvolvimento

- A primeira conexão de conta em desenvolvimento é Binance Spot, restrita à sessão única do CEO.
- Binance não fornece OAuth de conta varejista para este fluxo; utiliza API Key + Secret com permissão somente de leitura.
- As credenciais são armazenadas com AES-256-GCM no cofre de estado operacional; `CENTRAL_CREDENTIAL_ENCRYPTION_KEY` é obrigatória e permanece fora do banco.
- Rotas: `GET /api/exchange/binance/spot/status`, `POST /api/exchange/binance/spot/credentials`, `POST /api/exchange/binance/spot/test`, `DELETE /api/exchange/binance/spot/credentials`.
- A UI nunca recebe o segredo de volta; o formulário não usa localStorage. A auditoria registra eventos sem valores secretos.
- A conexão é somente leitura. Execução real permanece desativada. IQ Option e Quotex não são conectadas por login automatizado ou protocolo privado; seguem pendentes de integração oficialmente autorizada.
- A branch de desenvolvimento ainda requer CI, revisão, merge, configuração da chave mestra no Render e deploy manual antes de uso.
