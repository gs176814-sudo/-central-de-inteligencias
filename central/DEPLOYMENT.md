# Implantação do backend da Central

## O que esta entrega permite
O backend pode ser executado em container Docker, com banco SQLite em volume persistente. A API serve também a interface web na mesma origem (`/`), evitando expor o token ao JavaScript público. A API exige `CENTRAL_API_TOKEN` para todas as rotas de dados e mantém a execução financeira desativada.

**Importante sobre GitHub Pages:** GitHub Pages hospeda apenas arquivos estáticos; não executa FastAPI nem fornece banco de dados. A página publicada ali funciona somente como demonstração local e desativa o botão de conexão. Para sincronização real entre aparelhos, publique o container FastAPI em um host HTTPS com armazenamento persistente e abra a URL desse serviço.

## Variáveis obrigatórias
- `CENTRAL_API_TOKEN`: segredo aleatório forte, mínimo de 32 caracteres. Configure no painel de segredos do host; nunca no Git.
- `CENTRAL_DATABASE_PATH`: por padrão `/data/central.sqlite3`.
- `CENTRAL_ALLOWED_ORIGINS`: origem HTTPS exata do painel, separada por vírgulas.

## Container
Construa com `docker build -f Dockerfile.central -t central-api .` e execute com um volume persistente montado em `/data`, publicando a porta 8000 somente atrás de HTTPS/reverse proxy. Não exponha a porta diretamente à internet sem TLS e controles de rede.

## Hospedagem e custo
O repositório não cria contas, não aceita termos em nome do CEO, não adiciona cartão e não provisiona serviços externos. Antes de publicar, confirme no fornecedor se o plano atual é realmente gratuito, não exige cartão, permite volume persistente e não suspende o serviço de modo incompatível com o uso. SQLite com volume local exige uma única instância; para múltiplas réplicas, migrar para PostgreSQL.

## Limites atuais
- Token Bearer compartilhado: ainda não é login individual, MFA, gestão de sessão ou recuperação de conta.
- A publicação no GitHub Pages é apenas demonstração estática; a sincronização exige abrir a URL do backend FastAPI.
- Não há provedor de IA nem corretora conectados.
- Não há execução de operações.
- Não use o serviço com dados sensíveis até implementar identidade individual, gestão de segredos, backups e revisão de segurança.
