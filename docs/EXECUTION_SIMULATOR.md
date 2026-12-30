# Simulador de execução — escopo estritamente dry-run

Esta entrega implementa a primeira máquina de avaliação simulada prevista em `docs/EXECUTION_SAFETY.md`.

- Não existe adaptador de corretora, cliente HTTP, endpoint de envio ou acesso a credenciais.
- O construtor rejeita qualquer tentativa de iniciar o simulador com `execution_enabled=True`.
- O fluxo valida aprovação explícita, hash SHA-256 do payload, validade temporal, oito gates de pré-checagem e chave idempotente.
- Resultado `dry_run_ready` significa somente que os dados fornecidos passaram pela simulação; não significa ordem enviada, reserva de saldo ou execução.
- Repetição com a mesma chave e payload retorna o resultado anterior; reutilização da chave com payload diferente é rejeitada.
- A auditoria registra apenas hash, chave idempotente, estado, contagem de motivos e timestamp; não armazena o payload.

A aprovação simulada e os gates são evidências fornecidas ao componente, não consultas independentes à corretora. Saldo, filtros e profundidade não são verificados em ambiente real. Não usar esta entrega para operar capital.
