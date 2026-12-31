# Implantação — Central de Inteligências

## Arquitetura de produção pretendida

- Serviço web: Render, Docker, plano Free.
- Banco: Neon PostgreSQL, plano Free, branch de produção.
- Container: `Dockerfile.central` na raiz do repositório.
- Aplicação e interface web são servidas na mesma origem HTTPS pelo FastAPI.
- Health check do Render: `/health`.

O uso de planos gratuitos é sujeito a suspensão, cotas, limites e mudanças do fornecedor. Não há garantia de disponibilidade. A região do serviço web e a do banco podem ser diferentes; medir latência antes de qualquer migração. Não criar serviços pagos, adicionar cartão ou aceitar upgrade sem autorização expressa do CEO.

## Variáveis de ambiente

Obrigatórias para a operação conectada:

- `CENTRAL_API_TOKEN`: segredo aleatório forte com pelo menos 32 caracteres.
- `CENTRAL_DATABASE_URL`: URL PostgreSQL do Neon com SSL, por exemplo com parâmetro `sslmode=require`.
- `CENTRAL_CREDENTIAL_ENCRYPTION_KEY`: chave mestra Base64 URL-safe que decodifica exatamente 32 bytes; obrigatória antes de aceitar credenciais pessoais de corretoras. Gere com `python -c "import secrets,base64; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())"` e cadastre diretamente no Render → Environment. Nunca coloque o valor no Git, frontend, logs ou chat. Perder/rotacionar essa chave sem recriptografar o cofre torna as credenciais armazenadas irrecuperáveis.

Alternativa local:
- `CENTRAL_DATABASE_PATH`: caminho SQLite; padrão do container `/data/central.sqlite3`. Em hospedagem sem disco persistente, não usar SQLite como armazenamento de produção.

`MT5_BRIDGE_TOKEN` — segredo separado de pelo menos 32 caracteres, necessário somente se o CEO ativar a ponte local somente leitura do MetaTrader 5. Não reutilizar o token de CEO.

Provedores de IA opcionais:
- `GROQ_API_KEY`
- `GEMINI_API_KEY`
- `SAMBANOVA_API_KEY`
- `OPENROUTER_API_KEY`
- Cloudflare Workers AI exige `CLOUDFLARE_API_TOKEN` e `CLOUDFLARE_ACCOUNT_ID`.

Integração privada Binance opcional:
- `BINANCE_API_KEY` — leitura privada Spot (quando elegível); também é usada como cabeçalho `MARKET_DATA` no contexto Cross Margin.
- `BINANCE_API_SECRET` — somente para a consulta assinada de saldos Spot; nunca é usado no módulo Margin.

Use para Binance apenas uma chave com permissão de leitura. Não habilite saque ou negociação. A presença das chaves não significa que a conectividade foi testada. Não compartilhar os valores com o GitHub, painel público, código-fonte, logs ou chat.

As credenciais devem ser cadastradas diretamente no painel de Environment do Render. A interface usa sessão de navegador; não coloque o token em variáveis de frontend nem no HTML.

## Render

1. Vincule o serviço ao repositório e branch desejados.
2. Configure o diretório raiz vazio e o Dockerfile `./Dockerfile.central`.
3. Configure o health check `/health`.
4. Mantenha o plano Free e revise qualquer aviso de custo antes de confirmar.
5. Para implantação controlada pelo CEO, mantenha deploy automático desligado e dispare um deploy manual somente após revisar a alteração aprovada.
6. Aguarde o deploy atingir estado `live`; build concluído ou container iniciado não bastam.
7. Teste `https://SEU-SERVICO.onrender.com/health` (sonda rápida, sem consulta ao banco) e abra a interface na raiz do mesmo domínio.

O Render Free pode suspender o serviço após inatividade. A primeira requisição depois da suspensão pode demorar. O sistema não deve ser tratado como monitoramento 24/7.

## Neon PostgreSQL

- Configure a URL de conexão diretamente em `CENTRAL_DATABASE_URL` no Render.
- Mantenha SSL habilitado.
- Preserve branch e banco existentes; não recrie nem apague tabelas para solucionar falhas de conexão.
- O backend cria/verifica suas tabelas na inicialização. Confirme a conexão pela resposta de `/health` e por consultas somente leitura.
- Faça backups e teste recuperação antes de armazenar dados críticos.

## Sessão e autenticação

O painel envia o token Bearer para `POST /api/session/login`; o backend emite cookie de sessão `HttpOnly`, `Secure`, `SameSite=Strict`, com validade de 12 horas. O token não deve ser salvo no navegador. A sessão não representa ainda contas individuais, MFA ou controle granular de permissões.

## Verificações após cada deploy

- Estado do deploy: `live`.
- `GET /health`: autenticação configurada, resposta rápida, banco marcado como `not_checked` e execução desativada.
- `GET /api/system/diagnostics` com sessão autenticada: confirma se o PostgreSQL/SQLite aceita uma consulta `SELECT 1` e informa `connected` ou `error`.
- Interface `/` abre sem erro.
- Login do CEO funciona e a sessão é restaurada com cookie.
- Leitura e gravação de teste em dados não críticos, com confirmação de persistência no Neon.
- `GET /api/agents/ai-status` mostra os provedores cadastrados.
- `POST /api/agents/ai-status/check` confirma pelo menos um provedor com uma chamada curta.
- A análise multiagente conclui os dois grupos e o Gerente-Geral, ou informa claramente quais papéis falharam.
- Logs recentes sem exceções inesperadas.

Não declare a Central operacional apenas porque o build terminou ou `/health` respondeu HTTP 200. Confirme também os campos de saúde, a sessão, o banco, a interface e as chamadas de IA.

## Escopo funcional e limites

O fluxo multiagente contém dois grupos de três especialistas e um Gerente-Geral obrigatório. A decisão é apresentada ao CEO; propostas são apenas informativas e podem alimentar paper trading. Nenhuma ordem é enviada.

A versão atual oferece dados públicos Binance Spot, contexto público USD-M Futures, contexto público Binance Options e contexto Cross Margin somente leitura (este último depende de API key com permissão MARKET_DATA). A consulta privada de saldo Spot está implementada em modo somente leitura, mas foi bloqueada por HTTP 451 na última verificação; não contornar restrições regionais. A ponte local MetaTrader 5 recebe candles fechados e bid/ask, sem conta/ordens, mas depende de instalação Windows e `MT5_BRIDGE_TOKEN` configurado pelo CEO. IQ Option e Quotex possuem somente importação manual de CSV exportado pelo usuário; não há login, scraping ou API direta. Consulte `docs/PLATFORM_INTEGRATION_MATRIX.md` para o estado exato de cada conector. Nenhuma dessas integrações envia ordens.

A Central não se conecta à API do ChatGPT/OpenAI nem Claude nesta implementação. O ChatGPT desta conversa atua como coordenador externo, não como uma chamada de modelo dentro da aplicação.


## Conexão pessoal Binance Spot — etapa inicial

A Central agora contém, na branch de desenvolvimento, um cofre AES-256-GCM para a API Key e API Secret da conta pessoal do CEO. O registro criptografado é armazenado no estado operacional do banco; a chave mestra fica exclusivamente em `CENTRAL_CREDENTIAL_ENCRYPTION_KEY`. A interface envia as credenciais diretamente ao backend, limpa os campos após salvar e nunca as lê novamente.

A integração Binance varejista não oferece OAuth de conta; a conexão é por API Key. A chave deve ter apenas leitura, sem trade, saque ou transferência. O endpoint privado consultado é `/api/v3/account` e a rota permanece somente leitura. O host de API usado anteriormente já apresentou HTTP 451; se a resposta persistir, a conexão deve permanecer bloqueada e a elegibilidade deve ser esclarecida com a Binance, sem proxy, VPN ou mudança artificial de região.

Esta entrega não habilita ordens. Não usar a chave global `BINANCE_API_KEY`/`BINANCE_API_SECRET` para a conexão pessoal: a rota do painel passa a usar exclusivamente o cofre. As variáveis globais existentes continuam reservadas ao contexto de mercado/Margin onde aplicável.
