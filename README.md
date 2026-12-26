# Central de Inteligências

Plataforma executiva em desenvolvimento para coordenar agentes de IA, projetos, tarefas, memória institucional e aprovações do CEO.

> **Estado honesto:** o MVP web está pronto para teste local e publicação estática. Ainda não é uma plataforma multiagente de produção: não há autenticação real, backend compartilhado, APIs de IA conectadas, conectores de corretoras ou execução de ordens. Nenhuma operação externa é executada.

## Começar agora — sem instalar nada

1. Abra [o painel web](central/web/index.html) no GitHub.
2. Baixe o arquivo `index.html` e abra-o em um navegador moderno.
3. Cadastre projetos, agentes e tarefas. As respostas dos agentes devem ser coladas manualmente.
4. Use **Exportar dados** para fazer backup em JSON.

Os dados ficam no armazenamento local do navegador. Não sincronizam entre computador e celular. Limpar os dados do site pode apagá-los.

## Publicar o painel pelo GitHub Pages

O repositório inclui um workflow para publicar `central/web/` no GitHub Pages após habilitar a origem **GitHub Actions**:

1. Abra **Settings → Pages** no repositório.
2. Em **Build and deployment → Source**, selecione **GitHub Actions**.
3. Confirme que Actions está permitido para o repositório.
4. O workflow será executado em um push para `main`; acompanhe em **Actions**.
5. Quando o deploy terminar, o endereço aparecerá em **Settings → Pages**.

O site será público. Não coloque nele dados pessoais, senhas, tokens ou chaves de API. A ativação do Pages e a exposição pública precisam ser feitas pelo proprietário da conta.

## O que existe no MVP

- Painel executivo responsivo.
- Cadastro local de agentes e especialidades.
- Gestão local de tarefas, projetos e respostas manuais.
- Memória institucional local.
- Registro local de pedidos e decisões de aprovação.
- Backup e restauração JSON.
- Núcleo Python com modelos de domínio multi-mercado, contrato de conectores e regra de aprovação de escopo exato.
- Testes automatizados em GitHub Actions.

## Limitações e segurança

- O registro de aprovação no navegador é **administrativo**, não é autenticação nem autorização criptográfica para executar ações.
- A aprovação Python atual é um protótipo em memória, sem identidade autenticada, persistência durável ou trilha de auditoria de produção.
- Gemini, Claude e ChatGPT não são invocados automaticamente pela página.
- Não há dados de mercado em tempo real nem conexão com Binance, IQ Option, Quotex ou MetaTrader nesta versão.
- Nenhuma ordem, publicação, mensagem, compra ou movimentação financeira é enviada.
- Não inserir credenciais ou dados sensíveis na aplicação.

## Arquitetura e próximos marcos

1. Backend e banco de dados compartilhado, com cota gratuita e sem cartão comprovados.
2. Autenticação forte e papéis de acesso do CEO.
3. Memória institucional com trilha de auditoria.
4. Integrações de IA oficiais, com limites e termos verificados.
5. Dados de mercado somente leitura e paper trading.
6. Testes de segurança independentes.
7. Execução externa permanece desativada até revisão e aprovação específica.

## Estrutura relevante

- `central/web/`: MVP web estático.
- `central/`: núcleo Python da Central.
- `docs/ARCHITECTURE_CENTRAL.md`: decisões de arquitetura.
- `tests/`: testes automatizados.
- Arquivos legados do robô de trading de referência permanecem no repositório e **não devem ser confundidos com funcionalidades da Central**. Não foram habilitados para execução por este MVP.

## Custo

O MVP não exige hospedagem paga, API paga ou cartão para ser executado localmente. GitHub Pages depende da disponibilidade/configuração da conta e da exposição pública do repositório. Serviços externos futuros só serão adotados após validar cotas, termos e custos.