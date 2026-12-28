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

## Ações que dependem do CEO — reservadas para a etapa final

| Módulo | O que poderá depender do CEO | Quando será necessário |
|---|---|---|
| MetaTrader 5 | Executar `local/mt5_bridge/setup.bat`, copiar o `MT5_BRIDGE_TOKEN` do `.env` para Render → Environment, abrir o terminal MT5 já conectado e executar `run.bat` | Código publicado; depende de Windows, terminal e instalação local; não enviar o token pelo chat |
| Binance Spot privado | Consultar o suporte oficial sobre a resposta HTTP 451 e elegibilidade regional | Antes de qualquer leitura de conta privada; nunca contornar restrições |
| Binance Margin / Options | Se houver erro de permissão/região, confirmar elegibilidade com o suporte oficial; criar credencial adicional somente se o diagnóstico provar necessidade | Conectores de contexto somente leitura já estão no código; sem empréstimos, transferências ou ordens |
| IQ Option | Se desejar análise deste feed, exportar candles da própria plataforma e importar CSV no painel | Importação manual pronta; exige 60–300 candles fechados e recentes; sem API ou automação de conta |
| Quotex | Se desejar análise deste feed, exportar candles da própria plataforma e importar CSV no painel | Importação manual pronta; usar dados da própria plataforma; sem bots, login ou automação |

## Ações que NÃO são necessárias agora

- Não criar novas contas ou contratar planos.
- Não adicionar cartão ou crédito.
- Não enviar credenciais pelo chat.
- Não habilitar execução real.
- Não provisionar novos serviços no Render ou Neon.
- Não instalar ferramentas locais se não for usar o conector MT5. A ponte está pronta, mas só funciona com terminal MT5 no Windows.

## Critério para retirar a pendência imediata

A pendência só será encerrada depois que uma análise autenticada for executada e o respectivo registro for confirmado no banco Neon. HTTP 200 em `/health` ou deploy publicado não substituem esse teste.

## Ações opcionais para feeds manuais

- [Baixar modelo CSV](https://raw.githubusercontent.com/gs176814-sudo/-central-de-inteligencias/main/local/market_data_template.csv)
- [Abrir painel da Central](https://central-de-inteligencias-2vea.onrender.com)
- [Ler instruções de importação](https://github.com/gs176814-sudo/-central-de-inteligencias/blob/main/docs/MANUAL_MARKET_DATA_IMPORT.md)

Para IQ Option e Quotex, a Central fornece contexto direcional, mas bloqueia proposta CALL/PUT ou entrada operacional enquanto payout, expiração e regras de liquidação não forem modelados e validados.
