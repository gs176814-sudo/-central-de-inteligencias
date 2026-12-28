# Pendências que exigem ação do CEO

**Revisão:** 28/12/2026  
**Regra:** não compartilhar tokens, senhas, chaves de API ou connection strings no chat, em issues ou no repositório. Inserir credenciais somente nos painéis oficiais.

## Validação multiagente — concluída

Em 28/12/2026, o CEO executou uma análise autenticada de BTCUSDT no intervalo 1h. A consulta direta ao Neon confirmou:
- 6 especialistas e Gerente-Geral concluídos (7/7 papéis);
- validação independente aprovada: 17 verificações, zero falhas;
- Revisor Cético e Síntese liberados;
- decisão final `sem_entrada`, sem níveis de ordem;
- forecast persistido em `public.market_forecasts`;
- execução financeira desabilitada.

Esta etapa não precisa ser repetida para provar a correção do Gerente-Geral. O teste comprova a execução do fluxo, não acurácia preditiva ou rentabilidade.

## Chat do Gerente-Geral — PR #98 integrada e publicada

A PR #98 foi integrada e publicada no Render em 28/12/2026. Deploy: `dep-dcpcf87lk1mc739hpl90` (commit `6f30e42919e72415bfacf46fd1f29f1193854a75`). O Render iniciou a aplicação e respondeu ao health check com HTTP 200:
- O CEO acessa o painel e autentica com a sessão já existente.
- O chat aparece na primeira tela, acima dos indicadores executivos.
- As conversas ficam persistidas em tabela própria e são identificadas por conversa.
- O provedor/modelo efetivo aparece na interface.
- O Gerente-Geral recebe um recorte somente leitura do snapshot persistido: projetos, tarefas, agentes, aprovações pendentes, memória institucional e três previsões recentes. O contexto é identificado como histórico, não como leitura em tempo real.
- O chat usa a API configurada no servidor (papel Gerente-Geral, atualmente roteado conforme a política de provedores); não utiliza automaticamente a assinatura ChatGPT do CEO.
- A versão inicial é conversacional e não possui ferramentas para alterar GitHub, Render, Neon ou corretoras. Não executa ordens.

**Validação manual final do CEO:** após o deploy, abrir o painel, conectar a sessão e enviar uma mensagem simples. Essa etapa depende da sessão autenticada do CEO; o desenvolvimento e os testes automatizados não dependem dela.

## Ações reservadas para a etapa final

| Módulo | Ação necessária do CEO | Quando será necessário |
|---|---|---|
| Sincronização do painel | Fazer login no painel e confirmar que o snapshot local do navegador corresponde aos registros remotos; exportar backup antes de qualquer sincronização | Antes de considerar a persistência completa do estado do painel validada |
| MetaTrader 5 | Executar `local/mt5_bridge/setup.bat`, copiar o `MT5_BRIDGE_TOKEN` local para Render → Environment, abrir o terminal MT5 já conectado e executar `run.bat` | Somente se quiser ativar o feed contínuo MT5; exige Windows, terminal e conexão do broker |
| Binance Spot privado | Consultar o suporte oficial sobre a resposta HTTP 451 e elegibilidade regional | Antes de qualquer leitura de conta privada; nunca contornar restrições |
| IQ Option / Quotex | Exportar candles da própria plataforma e importar CSV pelo painel | Somente quando quiser analisar esses feeds; importação manual já está implementada |

## Ações que NÃO são necessárias agora

- Não criar novas contas ou contratar planos.
- Não adicionar cartão ou crédito.
- Não enviar credenciais pelo chat.
- Não habilitar execução real.
- Não provisionar novos serviços no Render ou Neon.
- Não instalar a ponte MT5 se não for usar o conector.
- Não repetir a análise multiagente apenas para verificar se o Gerente-Geral funciona.

## Avaliação das previsões

O diário avalia previsões em 1h, 4h, 12h e 24h usando candles posteriores da mesma fonte registrada. Quando houver previsões maduras, a atualização do histórico poderá ser feita pelo painel. Os resultados são variação bruta e não representam PnL líquido, taxa de acerto calibrada ou expectativa estatística robusta.

## Critério de encerramento das pendências do CEO

A sincronização do painel só será considerada validada após backup, login autenticado, confirmação de revisão/contagem, recarga da página e nova leitura dos dados remotos. A ponte MT5 e a leitura privada Binance são opcionais e não bloqueiam o modo de inteligência baseado em dados públicos/manual.

## Nova etapa — assistente guiado e aprovação de propostas

**Ações reservadas para o CEO após a publicação e validação técnica:**

| Ação | Quando | Observação |
|---|---|---|
| Validar a interface guiada | Após o deploy final, entrar no painel pelo PC e celular | Confirmar que o radar, a seleção de ativo e a revisão multiagente aparecem corretamente na sessão autenticada |
| Decidir propostas | Somente quando a Central apresentar uma proposta válida | A decisão fica registrada e vinculada ao hash exato da proposta; a aprovação expira em 10 minutos e revalida cotação/fonte |
| Definir parâmetros da simulação | Depois de aprovar uma proposta | Informar patrimônio simulado, risco máximo e quantidade. Sem esses dados, a proposta fica aprovada, mas não abre uma posição simulada |
| Ativar fontes opcionais | Somente se desejar | MT5 exige ponte local; IQ Option e Quotex exigem CSV exportado da própria plataforma |

A aprovação não envia ordens e não cria posição real. O fluxo atual registra a decisão e mostra os níveis no painel; a abertura de paper trade depende da etapa explícita de dimensionamento, que permanece separada.
