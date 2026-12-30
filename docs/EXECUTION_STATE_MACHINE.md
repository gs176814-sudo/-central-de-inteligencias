# Máquina de estados e gateway de execução simulados

## Escopo e garantias

- Implementação local/in-memory, exclusivamente simulada.
- Sem HTTP, WebSocket, SDK de corretora, credenciais ou adaptador externo.
- `execution_enabled` é sempre `false`; construtores rejeitam `true`.
- O gateway exige resultado `dry_run_ready` do simulador anterior, hash idêntico ao payload e flags explícitas de não execução.
- O gateway exige `kill_switch_active=False`; kill switch ativo ou indisponível bloqueia em fail-closed.
- O ID de cliente e o hash do payload são usados para idempotência.
- O módulo não reserva saldo, não envia ordens e não representa execução em mercado.

## Estados

Fluxo nominal: `draft → approved → preflight_passed → submitted → acknowledged`.

Desfechos: `partially_filled → filled`, `cancel_requested → canceled`, `rejected`, `unknown` e `reconciliation_required`.

- Timeout antes de submissão confirmada: `rejected` com motivo `timeout_before_submission`.
- Timeout depois da submissão: `unknown`; nunca autoriza repetição cega.
- Fill parcial atualiza quantidade executada, restante e preço médio ponderado.
- Cancelamento só vira `canceled` após confirmação simulada. Rejeição retorna a `acknowledged` ou `partially_filled`.
- Reconciliação `not_found` permanece em `reconciliation_required`; status divergente não é corrigido silenciosamente.
- Eventos com o mesmo `event_id` são idempotentes dentro da instância.

## Limitações conhecidas

O estado e a auditoria permanecem em memória e se perdem no reinício. A reconciliação recebe evidências simuladas, não consulta corretora. Persistência durável, concorrência entre processos, assinatura criptográfica de aprovação, sandbox/testnet e revisão independente não estão implementadas. Nenhum desses componentes autoriza execução real.

## Validação

A cobertura automatizada está em `tests/test_execution_state_machine.py`. O status de aprovação deve ser lido no CI do SHA da PR correspondente; a existência dos testes não equivale a execução aprovada.
