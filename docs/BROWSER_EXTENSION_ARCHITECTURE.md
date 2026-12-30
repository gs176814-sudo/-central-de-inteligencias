# Controle de navegador pela Central — arquitetura e fases

## Objetivo

Permitir que a Central de Inteligências coordene ações autorizadas no Chrome do CEO, sem depender de ChatGPT Work ou de assinatura paga.

## Estado desta entrega

A extensão Manifest V3 em `browser_extension/` é um MVP local: o usuário inicia cada clique ou inserção de texto no popup e a extensão atua na aba ativa. Isso valida o mecanismo DOM básico, mas **não implementa comunicação remota Central → extensão**.

## Arquitetura-alvo

1. **Central (FastAPI):** cria tarefas de navegador com identificador, domínio permitido, ação tipada, parâmetros limitados, prazo de expiração e estado.
2. **Canal autenticado:** extensão pareada consulta tarefas pendentes e envia recibos/resultados; sem endpoint público anônimo e sem segredo CEO embutido no código.
3. **Extensão Chrome MV3:** valida domínio, aba, seletor e tipo de ação; executa somente ações permitidas, sem `eval`, scripts arbitrários ou leitura ampla da página.
4. **Auditoria:** registra solicitante, aprovação, domínio, ação, timestamps, resultado e motivo de bloqueio.
5. **Aprovação humana:** tarefas sensíveis exigem confirmação específica; negociação, pagamentos, saques, exclusões e envio de formulários permanecem bloqueados por padrão.

## Fases

- [x] Criar esqueleto Manifest V3 e ações locais limitadas (clique e digitação).
- [ ] Testar instalação e ações locais em página inofensiva no Chrome do CEO.
- [ ] Implementar pareamento de dispositivo com token dedicado, revogável e armazenado como hash no servidor.
- [ ] Implementar fila persistente de tarefas, lease/expiração, idempotência e recibos.
- [ ] Implementar allowlist de domínios e catálogo de ações tipadas.
- [ ] Integrar painel da Central para solicitar tarefas e exibir resultados.
- [ ] Testar desconexão, replay, comandos expirados, domínio não permitido e falhas de execução.
- [ ] Publicar extensão e backend; confirmar deploy e smoke tests.
- [ ] Aceite E2E pelo CEO.

## Regras de segurança

- Não armazenar token CEO nem credenciais de sites na extensão.
- Token de dispositivo individual, revogável e com escopo exclusivo de automação do navegador.
- HTTPS obrigatório para backend remoto.
- A extensão nunca executa código arbitrário recebido da Central.
- Sem acesso a páginas `chrome://`, extensões, lojas ou arquivos locais.
- Sem permissão `debugger`; usar permissões mínimas e consentimento do usuário.
- Sem ações financeiras reais; operações em corretoras permanecem fora do escopo.
- Log append-only das tarefas e resultados.
- Falha de autenticação, autorização, domínio ou validade deve bloquear a execução (fail-closed).

## Custo

A arquitetura não exige ChatGPT Work nem serviço pago. O funcionamento remoto dependerá dos limites gratuitos existentes no hosting e no banco da Central; não se deve ativar cobrança automática.
