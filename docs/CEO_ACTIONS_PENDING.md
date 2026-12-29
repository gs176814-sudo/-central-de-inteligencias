# Pendências da Central de Inteligências

**Revisão:** 29/12/2026  
**Regra:** não compartilhar tokens, senhas, chaves de API ou connection strings no chat, em issues ou no repositório. Inserir credenciais somente nos painéis oficiais.

## Estado publicado — evidência técnica

- Código funcional mais recente no main: 6eee2d04d43bdb9c13e58debc5675008906d4c60. Render ainda serve deploy anterior da PR #120; AutoDeploy está desligado. A PR #121 também aguarda CI/revisão; não publicar até CI aprovado e revisão concluída.
- PR #115 integrada: tema claro/escuro e quatro cores de destaque, preferências persistidas.
- PR #116 integrada: Central de Corretoras com status/capacidades por plataforma.
- PR #118 integrada: painel dos sete papéis baseado na última execução persistida; não representa monitoramento em tempo real.
- PR #120 integrada: atalhos IQ Option/Quotex abrem importação CSV com origem pré-selecionada.
- CI #120: run 52631472764, sucesso, 357 testes.
- Render: deploy dep-dcq3k9h42hec73ad2djg live; logs com GET / e GET /health HTTP 200.
- A evidência acima não substitui teste funcional visual pelo CEO nem E2E autenticado.

## Engenharia em andamento

- [ ] **PR #121 — seleção explícita de fonte:** branch nova criada sobre main atual, 8 arquivos (397 adições/36 remoções), draft e mergeable=true. Preserva mudanças recentes de UI e aviso Binance HTTP 451. CI run 52636926210 enfileirado; aguardar resultado e revisar diff/testes antes de marcar pronta. PR #117 encerrada como obsoleta, sem merge.
- [x] **PR #111 — ordenação do endpoint de auditoria:** fechada como redundante após confirmar que main já espera `updated` antes de `created`; o diff da PR alterava somente essa expectativa.
- [x] Corrigir o aviso de configuração da conta privada Binance: a interface deixou de instruir criar chave antes de confirmar elegibilidade; backend e UI agora orientam consultar o suporte oficial e não contornar HTTP 451. Commits 579eb924 e 6eee2d04. A publicação e validação funcional ficam pendentes.
- [x] Reconciliar README, matriz de integrações e demais documentos com o código atual sobre Binance HTTP 451 e seleção explícita de fonte. Revisão documental contínua permanece necessária.
- [ ] Continuar auditoria de requisitos históricos de UX, navegação, tema, agentes, corretoras, memória, tarefas, aprovações e relatórios.

## Validação manual do CEO — adiada a pedido do CEO

Não executar nem solicitar estes testes nesta etapa. Permanecem pendentes para quando o CEO decidir retomar:
- [ ] Login/sessão e navegação autenticada no celular e PC.
- [ ] Tema, acento, Central de Corretoras, atalhos CSV e painel dos sete papéis.
- [ ] Chat com pergunta que dependa de memória persistida; confirmar recuperação correta.
- [ ] Fluxo guiado e seleção explícita da fonte/plataforma.
- [ ] Sincronização do snapshot local com Neon, sempre após exportar backup.
- [ ] Radar, gates de dados e fluxo de proposta.
- [ ] Proposta legítima válida → aprovação → paper trade; não fabricar oportunidade.
- [ ] E2E sessão + Neon + provedor IA + sete papéis + forecast + auditoria.

## Infraestrutura e dados — preservar

- Render Free; deploy manual; AutoDeploy desligado.
- Neon projeto summer-feather-93843327, branch br-falling-smoke-b6h6a632; não migrar região nem alterar configuração sem medição e necessidade.
- Consulta somente leitura em 29/12: 9 records, 1 snapshot_meta, 6 market_forecasts, 8 manager_chat_messages, 0 paper_trades, 0 trade_proposals, 9 assistant_memory_documents, 9 assistant_memory_events e 15 audit_log.
- Nenhum registro foi criado, atualizado ou apagado na varredura.
- /health não verifica banco; diagnóstico autenticado e E2E continuam necessários, mas estão adiados junto aos testes.
- Não realizar sincronização ou sobrescrita de snapshot sem backup e autorização.

## Limites de integração

- Binance Spot público: candles, indicadores e livro quando disponível; conta privada bloqueada anteriormente por HTTP 451. Não contornar.
- Binance Futures/Options: contexto público read-only, não execução.
- Cross Margin: leitura condicional; não presumir acesso a saldo, dívida ou juros personalizados.
- MT5: bridge local read-only, depende de Windows/terminal e ativação manual.
- IQ Option/Quotex: importação CSV; sem scraping, senha, sessão automatizada ou API varejista oficial confirmada.
- Nenhum conector tem autorização para enviar ordens reais.

## Ações opcionais futuras do CEO

| Ação | Quando | Observação |
|---|---|---|
| Ativar MT5 read-only | Somente se desejar | Requer Windows, terminal conectado, bridge local e token configurado no Render; não é necessário para Binance Spot público. |
| Consultar suporte Binance | Antes de qualquer leitura de conta privada | Entender HTTP 451 e elegibilidade regional; não contornar bloqueios. |
| Importar CSV IQ Option/Quotex | Quando desejar analisar esses feeds | Exportar da própria plataforma; sem prometer CALL/PUT. |
| Validar experiência final | Quando decidir retomar os testes | Usar celular e PC; compartilhar prints/erros, sem credenciais. |

## Regras permanentes

- Orçamento R$ 0; não contratar serviços nem aceitar cobranças.
- Não alterar permissões, credenciais, região ou planos.
- Não apagar, sobrescrever ou migrar dados sem backup e autorização.
- Não habilitar execução real.
- Paper trading e backtests são simulações; não representam lucro futuro ou vantagem estatística.
- Separar evidência técnica de validação funcional do CEO.
