# Ponte local da Central — fase de pareamento

Esta primeira versão estabelece um canal outbound autenticado entre o PC Windows e a Central.

**Capacidade atual:** parear dispositivo, manter heartbeat por polling e responder a um comando inofensivo de ping.

**Não faz:** não conecta à Binance, não lê saldo, não guarda API Key/Secret, não envia, altera ou cancela ordens. Nenhuma operação financeira pode ocorrer nesta versão.

## Pré-requisitos
- Windows 10/11.
- Python 3.11 x64 com Python Launcher (py).
- Central publicada com os endpoints de ponte desta versão.

## Instalação
1. Baixe a pasta local/execution_bridge do repositório.
2. Execute setup.bat.
3. Na Central, abra Minhas Corretoras e fontes e gere um código de pareamento da ponte local.
4. Cole o código no campo EXECUTION_BRIDGE_PAIRING_CODE do arquivo .env.
5. Execute run.bat. O código é trocado por um token de dispositivo e removido do .env.
6. Mantenha a janela aberta enquanto quiser que o dispositivo permaneça conectado.

O token do dispositivo é salvo em .env e permite apenas polling de comandos de ponte. Não compartilhe o arquivo.

## Revogação
A Central poderá revogar o dispositivo. Após revogação, o token deixa de autenticar. Para parear novamente, gere um novo código.

## Limites desta fase
- Só existe o comando ping.
- Comandos desconhecidos são marcados como falha sem executar qualquer ação.
- Não há integração Binance nesta fase.
- Execução live permanece desabilitada.
