# Central de Inteligências — Chrome Companion

Extensão Chrome Manifest V3, versão inicial 0.1.0.

## Estado desta versão

- Somente leitura dos metadados da aba ativa: título, URL e domínio.
- A leitura acontece quando o usuário abre o popup.
- Exportação manual por botão de cópia.
- Nenhuma transmissão de rede.
- Nenhuma leitura de texto da página, campos, cookies, formulários ou credenciais.
- Nenhuma escrita, clique automatizado, envio de formulário ou execução de comandos.
- Sem permissões de host e sem acesso persistente às páginas.

## Instalação para teste

1. Abra `chrome://extensions`.
2. Ative **Modo do desenvolvedor**.
3. Escolha **Carregar sem compactação**.
4. Selecione esta pasta `chrome-extension/`.
5. Abra uma página qualquer e clique no ícone da extensão.

## Segurança

A permissão `activeTab` concede acesso temporário à aba ativa após uma ação explícita do usuário. A extensão não se conecta ao backend nesta versão. A integração remota só deve ser adicionada depois que a API da Central estiver publicada, autenticada e protegida por escopos de leitura.

## Próximos passos

- Implementar autenticação e API de leitura da Central.
- Exibir status de conexão sem transmitir conteúdo de páginas por padrão.
- Adicionar lista de domínios permitidos somente quando necessária.
- Criar mecanismo de aprovação separado para qualquer ação de escrita futura.
