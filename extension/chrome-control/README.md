# Central — extensão Chrome com controle remoto restrito

## Instalação de desenvolvimento
1. Baixe o repositório e localize `extension/chrome-control`.
2. No Chrome, abra `chrome://extensions`.
3. Ative **Modo do desenvolvedor**.
4. Clique em **Carregar sem compactação** e selecione a pasta `extension/chrome-control`.
5. Abra a Central, conecte a sessão CEO e entre em **Controle do navegador**.

## Pareamento e autorização
1. Na Central, informe uma ou mais origens HTTPS públicas e não financeiras.
2. Gere o código temporário (uso único, validade de cinco minutos).
3. No popup da extensão, cole o código e pareie o dispositivo.
4. Abra uma aba de uma origem permitida e clique em **Autorizar esta aba para tarefas remotas**.
5. Na Central, envie uma tarefa tipada. A extensão só atua enquanto a aba autorizada estiver ativa e na mesma origem.

## Ações permitidas
- Inspecionar título, URL e texto visível limitado.
- Clicar em controles simples fora de formulários.
- Preencher campos comuns de texto, busca ou URL sem enviar formulários.
- Navegar somente dentro da mesma origem autorizada.

## Segurança
- O token CEO nunca é entregue à extensão.
- Cada dispositivo recebe token próprio, guardado no Chrome e armazenado como hash no servidor; o CEO pode revogá-lo.
- Código de pareamento é de uso único e expira em cinco minutos.
- Comandos são persistidos no banco, idempotentes, expiram e usam lease para recuperação.
- A execução é sequencial; a extensão consulta uma tarefa por vez.
- Somente HTTPS e origens explicitamente incluídas na allowlist.
- Sites financeiros/corretoras, senhas, formulários, pagamentos, saques, transferências, ordens e ações destrutivas são bloqueados.
- Não há `eval`, `new Function`, permissão `debugger` ou execução de JavaScript arbitrário.
- Navegação não pode sair da origem autorizada.
- A autorização da aba é explícita e local, concedida pelo popup do Chrome.
- Nenhuma ordem financeira real pode ser criada ou enviada.

## Limitações atuais
- O polling em segundo plano usa alarmes do Chrome (intervalo nominal de 30 segundos); o Chrome pode suspender o service worker e atrasar a execução.
- A autorização `activeTab` é temporária e vinculada à aba; após fechar/reabrir ou mudar de origem, é necessário autorizar novamente.
- A inspeção lê apenas texto visível da página, limitado a 4.000 caracteres; não captura screenshots nem lê valores de campos.
- O resultado de clique confirma que o evento foi acionado, não que a mudança visual esperada ocorreu. A confirmação visual final deve ser feita na aba.
- O teste de ponta a ponta depende de instalar/atualizar a extensão no Chrome do CEO e parear com a Central publicada.

## Testes
Os testes automatizados do backend e dos contratos da extensão ficam em `tests/test_browser_control.py` e `tests/test_browser_extension.py`. Não repetir esses testes no mesmo commit após aprovação; executar novamente somente após mudanças relevantes ou conforme o seletor de CI.
