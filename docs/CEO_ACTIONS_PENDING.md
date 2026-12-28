# Pendências que exigem ação do CEO

**Revisão:** 28/12/2026  
**Regra:** não compartilhar tokens, senhas, chaves de API ou connection strings no chat, em issues ou no repositório. Inserir credenciais somente nos painéis oficiais.

Esta lista separa o único bloqueio imediato das ações futuras que só serão necessárias quando seus respectivos conectores estiverem prontos.

## Ação imediata — validação funcional autenticada

1. Abrir a Central: https://central-de-inteligencias-2vea.onrender.com
2. Conectar usando o token de CEO diretamente na interface. Não enviar o token ao assistente.
3. Abrir **Inteligência de mercado** e executar uma análise multiagente de BTCUSDT no intervalo 1h.
4. Aguardar o relatório e compartilhar uma captura de tela ou o resultado exibido na conversa.

### O que será verificado

- resposta dos seis especialistas;
- execução e conclusão do Gerente-Geral;
- bloqueio de proposta quando faltarem análises essenciais;
- provedor principal ou fallback OpenRouter Free;
- criação do registro no histórico;
- persistência real em `market_forecasts` no PostgreSQL Neon;
- ausência de qualquer ordem real ou operação financeira.

**Avaliação posterior:** a Central já avalia os resultados em 1h, 4h, 12h e 24h usando candles públicos Binance Spot. Depois que cada horizonte amadurecer, atualizar o histórico no painel; a avaliação processa até três previsões maduras por atualização. Os resultados são variação bruta, não PnL líquido.

**Por que depende do CEO:** a análise exige sessão autenticada. A equipe técnica não possui nem deve obter o token privado ou assumir a sessão do navegador.

## Ações futuras — ainda não executar

| Módulo | O que poderá depender do CEO | Quando será necessário |
|---|---|---|
| MetaTrader 5 | Depois do deploy, executar `local/mt5_bridge/setup.bat`, copiar o `MT5_BRIDGE_TOKEN` do `.env` para Render → Environment, abrir o terminal MT5 já conectado e executar `run.bat` | Após a PR da ponte estar publicada; não enviar o token pelo chat |
| Binance Spot privado | Consultar o suporte oficial sobre a resposta HTTP 451 e elegibilidade regional | Antes de qualquer leitura de conta privada; nunca contornar restrições |
| Binance Margin / Options | Confirmar disponibilidade regional e criar credenciais de privilégio mínimo, se forem necessárias e autorizadas | Depois que os conectores somente leitura forem desenvolvidos |
| IQ Option | Solicitar ao suporte documentação oficial e autorização para integração externa | Somente se houver API oficial documentada; até lá, sinais externos para decisão manual |
| Quotex | Nenhuma automação de conta deve ser ativada; manter análise externa e decisão manual | Não implementar bots ou automação contrária às regras oficiais |

## Ações que NÃO são necessárias agora

- Não criar novas contas ou contratar planos.
- Não adicionar cartão ou crédito.
- Não enviar credenciais pelo chat.
- Não habilitar execução real.
- Não provisionar novos serviços no Render ou Neon.
- Não instalar ferramentas locais antes de a ponte correspondente estar pronta.

## Critério para retirar a pendência imediata

A pendência só será encerrada depois que uma análise autenticada for executada e o respectivo registro for confirmado no banco Neon. HTTP 200 em `/health` ou deploy publicado não substituem esse teste.
