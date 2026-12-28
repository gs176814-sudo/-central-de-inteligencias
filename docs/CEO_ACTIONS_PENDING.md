# Pendências que exigem ação do CEO

**Revisão:** 28/12/2026  
**Regra:** não compartilhar tokens, senhas, chaves de API ou connection strings no chat, em issues ou no repositório. Inserir credenciais somente nos painéis oficiais.

Esta lista contém somente ações que não podem ser concluídas pela equipe técnica sem uma interação autenticada do CEO.

## Ação pendente — validação funcional autenticada

1. Abrir a Central: https://central-de-inteligencias-2vea.onrender.com
2. Conectar usando o token de CEO diretamente na interface. Não enviar o token ao assistente.
3. Abrir **Inteligência de mercado** e executar uma análise multiagente de BTCUSDT no intervalo 1h.
4. Aguardar a resposta e salvar uma captura de tela ou o relatório exibido para compartilhar na conversa.

### O que será verificado após a execução

- resposta de cada um dos seis especialistas;
- execução e conclusão do Gerente-Geral;
- bloqueio de proposta quando algum papel essencial falhar;
- identificação do provedor principal ou do fallback OpenRouter Free;
- registro da previsão no histórico do painel;
- persistência real em `market_forecasts` no PostgreSQL Neon;
- ausência de qualquer ordem real ou operação financeira.

**Por que depende do CEO:** a rota exige a sessão autenticada do CEO. A equipe técnica não possui nem deve obter o token privado ou assumir a sessão do navegador.

## Ações que NÃO são necessárias agora

- Não criar novas contas ou contratar planos.
- Não adicionar cartão ou crédito.
- Não enviar credenciais pelo chat.
- Não habilitar execução real.
- Não provisionar novos serviços no Render ou Neon.

## Critério para retirar esta pendência

A pendência só será encerrada depois que uma análise autenticada for executada e o respectivo registro for confirmado no banco Neon. HTTP 200 em `/health` ou deploy publicado não substituem esse teste.
