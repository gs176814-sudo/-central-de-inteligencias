# Arquitetura de segurança para execução futura

**Estado atual: Fase 1 simulada implementada; execução financeira real permanece desabilitada.** O simulador/gateway e a máquina de estados operam sem conexão externa; o ledger durável é opcional e restrito ao modo simulado. Este documento não autoriza conexão de negociação, envio de ordens ou uso de capital real.

## 1. Princípios invioláveis

1. `execution_enabled=false` como padrão global, independente de configuração de interface.
2. Kill switch persistente e fail-closed: se o estado não puder ser lido, nenhuma ordem pode ser enviada.
3. Aprovação humana por operação, nunca por estratégia, sessão ou lote.
4. Aprovação vinculada a um payload imutável: corretora/conta, mercado, símbolo, lado, tipo de ordem, quantidade, preço/limite, validade, slippage máximo e identificador único.
5. Qualquer alteração do payload, expiração, mudança de preço além da tolerância ou mudança de estado invalida a aprovação.
6. Agentes, modelos, tarefas agendadas e automações não podem aprovar operações, elevar limites ou desligar o kill switch.
7. Nenhuma permissão de saque, transferência ou gestão de chaves pela aplicação.
8. Falha, timeout, resposta ambígua ou indisponibilidade nunca deve ser interpretada como ordem não enviada; consultar estado pela chave idempotente antes de qualquer nova tentativa.

## 2. Separação arquitetural

- **Market data:** adaptadores somente leitura, sem credenciais de negociação.
- **Proposal service:** gera proposta descritiva e registra preço, origem, timestamps, plano e hash.
- **CEO approval service:** registra decisão explícita e de uso único, com validade curta e trilha de auditoria.
- **Pre-trade risk engine:** valida limites e filtros da corretora; não envia ordens.
- **Execution gateway real:** inexistente/desativado até aprovação formal do CEO e revisão de segurança. Existe somente `SimulatedExecutionGateway`, local/dry-run, sem rede ou adaptador.
- **Broker adapter:** implementação independente por corretora e mercado; começar somente com Binance Spot se e quando houver autorização.
- **Reconciliation worker:** compara intenção, resposta da corretora e estado final; trata execução parcial e cancelamentos.
- **Audit log:** eventos append-only, com hashes e referências cruzadas; sem segredos ou dados pessoais desnecessários.

A interface não pode chamar endpoints da corretora diretamente. Somente o gateway, depois de todos os gates, poderia fazê-lo.

## 3. Conteúdo mínimo da aprovação

A aprovação deve ser assinada/registrada pelo usuário autenticado e conter:

- ID da proposta e hash SHA-256 do payload completo;
- corretora, conta lógica, mercado e símbolo;
- lado, tipo de ordem, quantidade e unidade;
- preço limite ou regra de preço, time-in-force e validade;
- slippage máximo, spread máximo e idade máxima da cotação;
- stop, alvo e risco financeiro máximo, quando aplicáveis;
- limites de exposição por ativo, exposição total e perda diária;
- nonce/ID idempotente de uso único e horário de aprovação.

Aprovação genérica (“pode operar”, “pode executar a estratégia”) não é válida.

## 4. Gates pré-negociação

Todos devem passar; caso contrário, rejeição sem envio:

- execução global habilitada por decisão explícita e kill switch desligado;
- aprovação válida, íntegra, não expirada e ainda não consumida;
- corretora/mercado/símbolo permitidos;
- cotação fresca, relógio sincronizado e mercado aberto;
- spread, profundidade e slippage estimado dentro dos limites;
- saldo livre e filtros de lote/notional/preço consultados na corretora;
- risco por operação, exposição por ativo, exposição total e perda diária abaixo dos tetos;
- stop/alvo e risco-retorno líquidos coerentes, se exigidos pela política;
- ausência de ordem conflitante ou tentativa anterior com o mesmo ID idempotente.

Não usar snapshots de profundidade como garantia de execução. Se a fonte não oferecer profundidade suficiente, a ordem deve ser bloqueada ou submetida a limite mais conservador definido pelo CEO.

## 5. Máquina de estados e idempotência

Estados sugeridos:

`draft → approved → preflight_passed → submitted → acknowledged → partially_filled / filled`

Saídas alternativas:

`rejected`, `expired`, `invalidated`, `cancel_requested`, `canceled`, `unknown`, `reconciliation_required`.

- O ID idempotente deve ser único e persistido antes do envio.
- Timeout após envio leva a `unknown`, nunca a retry cego.
- Reconciliar pelo ID do cliente e ID da corretora antes de qualquer ação.
- Execução parcial exige atualização de saldo/exposição e nova decisão para o restante; não completar automaticamente sem política previamente aprovada.
- Cancelamento é uma solicitação sujeita à confirmação da corretora, não um estado presumido.

## 6. Auditoria e proteção de segredos

Registrar, em eventos separados: proposta criada, aprovação/rejeição, pré-checagem, envio, resposta, execução parcial/final, cancelamento, reconciliação e acionamento do kill switch.

Armazenar hashes, IDs, timestamps, campos operacionais e códigos de resposta. Nunca registrar API secrets, tokens, cabeçalhos de autorização ou chaves privadas. Segredos ficam apenas em variáveis/secret manager do servidor, com menor privilégio e rotação.

## 7. Testes obrigatórios antes de qualquer piloto

- execução global desabilitada e kill switch ligado;
- banco/estado do kill switch indisponível;
- aprovação ausente, expirada, alterada, duplicada ou já consumida;
- payload divergente do hash aprovado;
- saldo insuficiente, lote/notional inválido e mercado fechado;
- spread, slippage, profundidade ou idade da cotação acima dos limites;
- limites de risco/exposição/perda diária excedidos;
- timeout antes e depois do envio, resposta ambígua e repetição de request;
- fill parcial, cancelamento rejeitado e divergência na reconciliação;
- credencial sem permissão de negociação e ausência de permissão de saque;
- concorrência entre duas solicitações para a mesma aprovação.

## 8. Fases de entrega

| Fase | Escopo | Critério de saída |
|---|---|---|
| 0 | Arquitetura, threat model, contratos e testes negativos sem adaptador de envio | Documentação e controles fail-closed definidos |
| 1 | Simulador de gateway e máquina de estados, sem conexão de ordens; ledger durável opcional para recuperação | CI aprovado para transições, gates, idempotência, concorrência e recuperação; execução real continua impossível |
| 2 | Sandbox/testnet oficial, quando disponível, sem capital real | Reconciliação e testes independentes aprovados |
| 3 | Revisão de segurança independente, limites definidos pelo CEO e checklist operacional | Aprovação explícita do CEO |
| 4 | Piloto real restrito, somente após autorização específica e credenciais mínimas | Monitoramento, kill switch e reconciliação comprovados |

**Não iniciar a Fase 4 automaticamente.** Cada avanço que envolva credenciais de negociação, habilitação do gateway ou capital real depende de autorização explícita e específica do CEO.

## 9. Situação da Central hoje

- Propostas e decisões do CEO existentes são destinadas a fluxo de aprovação e criação de paper trade.
- Dimensionamento de risco atual é simulação e não consulta saldo real.
- Paper trading é virtual e não representa ordem em corretora.
- Não existe gateway de envio de ordens ativo.
- Esta documentação não altera credenciais, banco, permissões, limites ou execução.
