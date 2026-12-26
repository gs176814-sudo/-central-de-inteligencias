# Interface web local — MVP

Abra `index.html` em um navegador moderno. Não exige instalação, servidor, API ou cartão.

## O que funciona nesta versão
- Painel executivo local.
- Cadastro de agentes e tarefas.
- Registro manual de respostas recebidas de agentes.
- Projetos e memória institucional local.
- Fila local de solicitações e decisões de aprovação.
- Exportação e importação de backup JSON.

## Limites importantes
- Dados ficam no armazenamento local do navegador e não sincronizam entre dispositivos.
- Não há login nem autenticação real do CEO.
- Gemini, Claude e ChatGPT não são chamados automaticamente.
- Aprovações são registros locais, não autorizações seguras para executar ações externas.
- Nenhuma corretora/plataforma é conectada; nenhuma ordem é enviada.
- Não inserir chaves de API, senhas, tokens, dados bancários ou informações sigilosas.

## Como abrir
No GitHub, entre em `central/web/index.html` e escolha visualizar/baixar o arquivo. Para hospedar publicamente em GitHub Pages será necessário configurar a publicação nas configurações do repositório e aprovar a exposição pública do endereço. Esta branch não publica nem habilita Pages automaticamente.

## Próximas etapas de engenharia
1. Backend gratuito e persistente, com custo e limites confirmados.
2. Login e autenticação do CEO.
3. Memória compartilhada entre dispositivos.
4. Integrações oficiais de IA com quotas gratuitas verificadas.
5. Conectores de dados de mercado somente leitura.
6. Motor de risco, paper trading e auditoria.
7. Execução real desativada até revisão de segurança e aprovação específica.
