# Atualização de estado — 30/12/2026

## PR #130 / Volume & Liquidez

- PR #130 integrada por squash na branch `main`.
- Commit de integração: `25a1d1f06d1d181ad4b9402f3bde4c33c8e5698e`.
- CI pós-merge: workflow `Python tests`, run [52650411321](https://github.com/gs176814-sudo/-central-de-inteligencias/actions/runs/52650411321), concluído com `success`.
- Job `unit-tests`: concluído com `success`; etapa “Run complete unit-test suite” também concluída com `success`.
- A PR #129 foi encerrada sem merge como substituída pela #130; branch/histórico preservados.

## Capacidades integradas

- Validação de ordenação estrita dos níveis bids/asks e rejeição de níveis duplicados.
- Preservação de `lastUpdateId` como identificador do snapshot e do limite de profundidade solicitado.
- Métricas descritivas do topo do livro, incluindo microprice e profundidade recebida.
- Microprice permanece métrica instantânea do topo; não representa fluxo de negócios executados, agressão/absorção nem sinal calibrado.
- Escopo: Binance Spot público, somente leitura.

## Publicação e validação

- Nenhum deploy após PR #130 foi iniciado.
- AutoDeploy do Render permanece desligado.
- O CI verde comprova integração e testes automatizados, não publicação nem validação funcional em produção.
- Próximo gate: autorização explícita do CEO para deploy manual; após autorização, acompanhar deploy, logs e endpoints `/` e `/health`.
- Testes visuais/E2E manuais do CEO continuam adiados.

## Governança

- Nenhuma alteração em Neon, credenciais, permissões de trading ou configurações sensíveis.
- Execução financeira real permanece proibida; somente análise e paper trading.
