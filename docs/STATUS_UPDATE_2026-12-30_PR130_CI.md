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

- CEO autorizou deploy manual em 30/12/2026.
- Deploy Render `dep-dcq5iq3l550s73ak38d0` concluído com status `live`.
- Commit implantado: `9fd58a6b289f4b89d44a6965e35b2e11f1b6fd27` (branch `main`, contendo PR #128 e PR #130).
- Logs confirmam inicialização completa, `HEAD /` HTTP 200, `GET /health` HTTP 200 e `GET /` HTTP 200.
- AutoDeploy do Render permanece desligado.
- Publicação e saúde básica estão confirmadas; validação funcional visual/E2E pelo CEO continua adiada.
- Testes visuais/E2E manuais do CEO continuam adiados.

## Governança

- Nenhuma alteração em Neon, credenciais, permissões de trading ou configurações sensíveis.
- Execução financeira real permanece proibida; somente análise e paper trading.
