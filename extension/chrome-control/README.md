# Extensão Chrome — Controle do Navegador

Pacote Manifest V3 inicial para a Central de Inteligências.

## Estado e arquitetura

- Ponte página Central → content script → service worker: implementada no pacote.
- Seleção da aba controlável: autorização manual pelo popup, uma aba por vez.
- Ações suportadas: inspecionar página, clicar por seletor CSS, preencher campo de texto e navegar.
- Bloqueio explícito de domínios financeiros: Binance, IQ Option, Quotex e MetaTrader.
- Campos de senha/ocultos e submissão de formulários são bloqueados.
- Não existe acesso a credenciais nem execução de ordens financeiras.

## Instalação local

1. Abra `chrome://extensions`.
2. Ative **Modo do desenvolvedor**.
3. Clique em **Carregar sem compactação**.
4. Selecione esta pasta `extension/chrome-control`.
5. Abra a aba de destino e clique no ícone da extensão.
6. Clique em **Autorizar esta aba**.
7. A Central poderá enviar comandos para a aba autorizada depois que a interface integrar a ponte.

## Protocolo da ponte

A página da Central envia um evento `window.postMessage` com:
- `channel: "CENTRAL_BROWSER_REQUEST"`
- `id`: identificador único da solicitação
- `action`: `status | inspect | click | type | navigate`
- `selector`, `value` ou `url`, conforme a ação

A resposta chega por `CENTRAL_BROWSER_RESPONSE` com o mesmo `id`.

## Limitações importantes

Este commit entrega o pacote da extensão e a ponte isolada. A interface da Central ainda precisa chamar o protocolo e exibir respostas. A integração completa e os cliques reais ainda não foram validados em navegador. O popup exige autorização explícita por aba; a autorização não habilita domínios financeiros. O acesso a todos os sites é solicitado pelo manifesto do Chrome e deve ser concedido pelo usuário.

## Segurança

A extensão não deve ser usada para confirmar ordens, compras, pagamentos, saques ou transferências. O backend não recebe senhas ou conteúdo de formulários por esta ponte.
