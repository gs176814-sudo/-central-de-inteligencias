# API da Central de Inteligências

Backend inicial para persistência compartilhada de agentes, tarefas, projetos,
aprovações e memória. Esta API **não** chama provedores de IA, não consulta
corretoras e não executa operações financeiras.

## Estado desta entrega

- API FastAPI em `central/server.py`.
- Banco SQLite persistente, configurável por `CENTRAL_DATABASE_PATH`.
- Recursos permitidos: `agents`, `tasks`, `projects`, `approvals`, `memory`.
- Autenticação por token Bearer no servidor.
- Registro de auditoria para criação, alteração e exclusão.
- Endpoint público `GET /health` que informa se a autenticação está configurada.
- Endpoints de dados exigem token com pelo menos 32 caracteres configurado no servidor.

## Executar em ambiente Python

1. Instale as dependências do projeto com `pip install -r requirements.txt`.
2. Defina no ambiente do servidor um segredo aleatório forte em
   `CENTRAL_API_TOKEN` (mínimo de 32 caracteres).
3. Opcionalmente defina `CENTRAL_DATABASE_PATH` (padrão: `data/central.sqlite3`).
4. Defina `CENTRAL_ALLOWED_ORIGINS` com a origem HTTPS exata do frontend,
   separando múltiplas origens por vírgula. Não use curinga em produção.
5. Inicie com `uvicorn central.server:app --host 127.0.0.1 --port 8000`.
6. Consulte `/health` e `/docs` no ambiente local.

Não publique o token, não o coloque no HTML/JavaScript, no GitHub ou em
capturas de tela. Use HTTPS ao expor a API pela internet.

## Rotas autenticadas

- `GET /api/{resource}`
- `POST /api/{resource}` com corpo `{"data": {...}}`
- `PUT /api/{resource}/{id}` com corpo `{"data": {...}}`
- `DELETE /api/{resource}/{id}`
- `GET /api/audit/events`

O token Bearer é uma credencial compartilhada de operador único, não substitui
uma identidade individual forte, MFA, gestão de sessões ou recuperação de
conta. A API ainda não está conectada ao painel estático.

Consulte também [`DEPLOYMENT.md`](DEPLOYMENT.md) para execução em container e requisitos de hospedagem.

## Limites e próximos passos

SQLite é adequado para desenvolvimento e uma instância pequena; não é uma
solução de alta disponibilidade nem para múltiplas réplicas concorrentes.
Antes de disponibilizar a API publicamente, validar hospedagem gratuita,
persistência de disco, TLS, limites, política de suspensão e exigência de
cartão. A integração do frontend deve ocorrer somente depois de implementar
sessão segura, configuração de endpoint e migração/importação dos dados locais.

Execução de ordens e conectores de corretoras permanecem desativados.
