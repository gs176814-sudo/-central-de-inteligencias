# Interface web da Central de Inteligências

A interface está em `index.html` e é servida pelo backend FastAPI na mesma origem quando executada por `Dockerfile.central`.

## Modo conectado

- Acesse a URL HTTPS do serviço FastAPI.
- Use **Conectar banco** e informe o token de operador configurado em `CENTRAL_API_TOKEN`.
- O backend troca o token por cookie de sessão seguro; o token não é salvo no armazenamento local.
- O painel sincroniza agentes, tarefas, projetos, aprovações e memória com o banco PostgreSQL configurado no servidor.
- Em caso de divergência entre dados locais e remotos, a sincronização é pausada para evitar sobrescrita automática. Faça backup antes de escolher uma cópia.
- Os módulos de mercado e IA chamam rotas autenticadas no backend; as chaves de IA ficam somente no ambiente do servidor.

## Modo local

Se o arquivo for aberto diretamente, sem o backend, o painel funciona apenas como demonstração local com armazenamento do navegador. Não haverá sincronização entre dispositivos, consulta autenticada ao mercado nem chamadas aos provedores de IA.

## Inteligência de mercado e IA

- A análise usa dados públicos da Binance Spot e fontes macroeconômicas/notícias oficiais quando disponíveis.
- Os sete papéis de IA são executados em dois grupos de três e uma etapa final do Gerente-Geral.
- Provedores suportados no código: Groq, Gemini, SambaNova e OpenRouter; Cloudflare Workers AI é opcional e requer identificador da conta.
- A configuração de uma chave não prova conectividade. Use o teste de conexão no painel e confira o estado de cada papel na execução.
- O sistema não chama ChatGPT/OpenAI API nem Claude nesta versão.

## Segurança e limites

- Não cole chaves de IA, token de sessão ou credenciais Binance em campos do painel ou em arquivos.
- Se configurar a leitura privada de conta Binance, use chave somente leitura; não conceda permissão de negociação ou saque.
- Paper trading, backtesting e cálculo de risco são simulações. Nenhuma ordem real é enviada.
- O CEO é a autoridade de aprovação. O Gerente-Geral consolida os pareceres e não substitui a decisão humana.
- A sessão atual é de operador único; não há ainda usuários individuais, MFA ou RBAC completo.
- Hospedagem gratuita pode suspender o serviço e impor limites. Não é uma plataforma de disponibilidade contínua.

## Desenvolvimento local

Na raiz do repositório:
```bash
pip install -r requirements-central.txt
export CENTRAL_API_TOKEN="use-um-segredo-aleatorio-com-32-caracteres-ou-mais"
uvicorn central.server:app --host 0.0.0.0 --port 8000
```
Abra `http://localhost:8000`. Configure `CENTRAL_DATABASE_URL` e as chaves dos provedores somente no ambiente do processo, nunca no código.
