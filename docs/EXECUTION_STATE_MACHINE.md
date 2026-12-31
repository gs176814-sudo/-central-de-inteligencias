# Máquina de estados e gateway de execução simulados

## Escopo e garantias

- Implementação exclusivamente simulada; aceita persistência opcional no `CentralStore` via `runtime_state` para sobreviver a reinícios.
- O ledger é serializado por transação: advisory lock no PostgreSQL e `BEGIN IMMEDIATE` no SQLite; instâncias concorrentes recarregam o estado antes de aplicar cada evento. A submissão simulada inteira (criação, aprovação, pré-checagem, submissão e acknowledgement) é atômica, evitando corrida de dupla criação.
- Snapshot persistido inclui ordens, auditoria e IDs de eventos já processados. Estado corrompido falha fechado; transição inválida faz rollback sem alterar o registro durável.
- A persistência é para o simulador; não habilita execução nem substitui ledger operacional auditado para produção.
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
- Eventos com o mesmo `event_id` são idempotentes e a deduplicação sobrevive ao reinício quando o store durável está habilitado.
- Divergência de reconciliação só pode ser registrada após a ordem entrar em estado de submissão/acknowledgement; estados anteriores são bloqueados.
- Reconciliação de fills parciais/finais exige quantidade e preço médio válidos.

## Limitações conhecidas

Sem `store` configurado, o estado permanece em memória. Com `CentralStore` configurado, o snapshot e a trilha de eventos são recuperáveis após reinício e serializados entre processos pelo banco. A reconciliação continua recebendo evidências simuladas, não consulta corretora. Não há assinatura criptográfica de aprovação, sandbox/testnet, adaptador de corretora ou revisão de segurança independente. O snapshot persistido não deve ser confundido com um ledger de produção imutável. Nenhum desses componentes autoriza execução real.

## Validação

A cobertura automatizada está em `tests/test_execution_state_machine.py`: fluxo nominal, transições fora de ordem, timeout antes/depois da submissão, reconciliação ausente/divergente, fills parciais e totais, excesso de quantidade, cancelamento confirmado/rejeitado, deduplicação de eventos, gates do gateway, kill switch ativo/indisponível, recuperação após reinício, estado corrompido, rollback de falha e submissão concorrente idempotente. O módulo contém 31 métodos de teste após esta ampliação. O status de aprovação deve ser lido no CI do SHA da PR correspondente; a existência dos testes não equivale a execução aprovada.
