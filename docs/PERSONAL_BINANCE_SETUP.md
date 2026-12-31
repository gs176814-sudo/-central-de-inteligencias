# Configuração segura da conexão pessoal Binance Spot

**Escopo:** uso pessoal do CEO, leitura privada somente.  
**Execução:** desabilitada. Nenhuma ordem é enviada por este fluxo.

## Antes de começar

- A PR #211 está integrada à `main`, mas o Render usa deploy manual e ainda precisa receber a publicação aprovada.
- Não inserir API Key/Secret antes de configurar a chave mestra do cofre.
- Não enviar API Key, API Secret ou chave mestra pelo ChatGPT, WhatsApp, e-mail ou GitHub.
- Criar uma API Key Binance separada, com permissão somente de leitura. Não habilitar Spot Trading, Margin, Futures, saque ou transferência.
- Respeitar a disponibilidade regional da API. Se a API responder HTTP 451, interromper e consultar o suporte da Binance; não usar VPN, proxy ou outro mecanismo de contorno.

## 1. Gerar a chave mestra localmente

No PC Windows com Python 3 instalado, abra o PowerShell e execute:

```powershell
python -c "import secrets,base64; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())"
```

Copie o resultado para um gerenciador de senhas confiável. Essa chave é exclusiva do cofre da Central e não é a API Key da Binance. Se ela for perdida, os registros cifrados não poderão ser recuperados.

## 2. Configurar no Render

1. Acesse o [serviço Central no Render](https://dashboard.render.com/web/srv-dco4dr4ipgvc73e945r0).
2. Abra **Environment**.
3. Adicione a variável `CENTRAL_CREDENTIAL_ENCRYPTION_KEY`.
4. Cole o valor gerado localmente no campo Value.
5. Salve a alteração. Não publique nem compartilhe o valor em nenhum outro lugar.
6. Como AutoDeploy está desligado, faça o deploy manual somente quando o commit aprovado estiver disponível e a revisão final estiver concluída.

## 3. Criar API Key somente leitura na Binance

1. Entre diretamente no site/aplicativo oficial da Binance.
2. Abra gerenciamento de API e crie uma chave exclusiva para a Central.
3. Ative somente a permissão de leitura necessária para consultar dados da conta.
4. Mantenha desativadas permissões de trading, saque, transferência, margem e futuros.
5. Se a Binance exigir restrição de IP para a permissão desejada, não desative a proteção. Pare e valide o método permitido com o suporte.
6. Guarde a API Secret com segurança; a Binance pode exibi-la apenas uma vez.

## 4. Cadastrar e testar na Central

Após a publicação e a confirmação de que o status informa `encryption_ready=true`:

1. Abra **Minhas Corretoras e fontes**.
2. No cartão Binance Spot, selecione **Conectar minha conta**.
3. Insira a API Key e API Secret nos campos mascarados.
4. Salve. A Central deve limpar os campos do formulário após a resposta.
5. Execute **Testar conexão**. A operação consulta somente a rota privada de leitura da conta.
6. Se houver erro, registre código e mensagem sem copiar credenciais ou cabeçalhos de autenticação.

## 5. Critérios de aceitação

- O status informa conexão configurada sem expor credenciais.
- O teste de leitura privada retorna sucesso ou um erro rastreável e sanitizado.
- O armazenamento persistente contém ciphertext/nonce, nunca valores em texto claro.
- A auditoria não inclui API Key, API Secret ou chave mestra.
- A chave Binance continua read-only.
- Nenhum endpoint de criação/cancelamento de ordem é chamado.
- A execução real permanece desabilitada.

## Recuperação e revogação

- Se houver suspeita de vazamento, revogue a API Key diretamente na Binance e remova a conexão na Central.
- Para rotacionar a chave mestra, primeiro planeje migração/recriptografia dos registros existentes. Não substitua a variável diretamente: ciphertext antigo ficará ilegível.
- A exclusão da conexão apaga o ciphertext utilizável do estado operacional, mas não substitui a revogação da API Key no painel Binance.

## Estado operacional conhecido

- A API privada Binance retornou HTTP 451 em validações anteriores. Isso pode impedir o teste real mesmo com credenciais corretas.
- A configuração da chave mestra e o deploy são ações do CEO; não foram executados automaticamente.
- Não há suporte OAuth Fast API habilitado. O fluxo atual usa API Key/Secret do titular.
