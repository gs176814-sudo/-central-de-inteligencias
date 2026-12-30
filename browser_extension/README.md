# Extensão Chrome — Controle do Navegador

MVP local da extensão Manifest V3 para validar ações DOM limitadas na aba ativa.

## Instalação para desenvolvimento

1. Baixe/clonе o repositório.
2. Abra `chrome://extensions`.
3. Ative **Modo do desenvolvedor**.
4. Clique em **Carregar sem compactação** e selecione a pasta `browser_extension`.
5. Abra uma página de teste, clique no ícone da extensão e informe um seletor CSS.
6. Teste primeiro em uma página sem dados pessoais.

## Capacidades atuais

- Clique iniciado explicitamente pelo usuário no popup.
- Inserção de texto em campos comuns, sem envio do formulário.
- Atua somente na aba ativa HTTP/HTTPS.
- Não executa JavaScript arbitrário recebido da página ou do servidor.
- Não lê nem preenche senhas, e-mail, telefone, cartão ou campos numéricos.
- Bloqueia elementos reconhecidos como financeiros, de negociação ou destrutivos.
- Não possui conexão com a API da Central nesta versão.

## Limite importante

Este MVP **não permite que o Gerente-Geral ou o backend da Central disparem ações remotamente**. É a primeira etapa para validar a execução local com permissões mínimas. A integração Central → extensão exigirá pareamento de dispositivo, fila autenticada, expiração de comandos, allowlist de domínios, auditoria e aprovação explícita antes de qualquer ação sensível.

Não usar em corretoras ou páginas com operações financeiras. Nenhuma ordem deve ser criada ou transmitida por esta extensão.
