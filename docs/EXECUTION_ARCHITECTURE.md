# Arquitetura-alvo de execução financeira — Central de Inteligências

**Data:** 31/12/2026  
**Escopo atual:** uso exclusivo do CEO; expansão multiusuário futura.  
**Estado:** especificação técnica em construção. Nenhuma ordem real é enviada.

## 1. Objetivo

A Central deve evoluir de consultor/simulador para uma plataforma que analisa dados reais, gera uma intenção de ordem, aplica controles independentes e, somente após autorização, envia e reconcilia a ordem na corretora do CEO.

Os modelos de IA nunca terão acesso direto às chaves nem chamarão endpoints de trading. A IA produz uma intenção estruturada; o serviço de risco e o gateway de execução validam e controlam a operação.

## 2. Restrição de infraestrutura e decisão arquitetural

A hospedagem atual é Render Free e o requisito de custo é R$0.

- A Binance Fast API OAuth existe, mas o onboarding exige conta empresarial verificada no Binance Developer Center, Entity KYB e OAuth Security KYB aprovados, Client ID/Client Secret e escopos autorizados.
- A criação de API key pela Fast API devolve API Key/Secret criptografadas com uma chave pública RSA do integrador; o integrador precisa descriptografar com a chave privada protegida.
- A documentação da Fast API exige IP restriction quando qualquer permissão de trading é concedida. Para chaves HMAC criadas manualmente, a Binance informa que chaves com IP irrestrito ficam somente em leitura; outras permissões exigem restrição IP, chave autogerada RSA/Ed25519 ou alteração dos controles de segurança. A Central não deve desativar os controles de segurança.
- Render Free usa ranges outbound compartilhados. IPs dedicados do Render exigem workspace Pro e adicional pago; portanto, não são compatíveis com o requisito R$0.
- Não se deve contornar a restrição de IP, usar proxy compartilhado, nem habilitar chave de trading com IP irrestrito.

**Decisão provisória:** manter a Central web no Render para UI, dados de mercado e orquestração; avaliar um agente local Windows como gateway de execução para Binance. O agente mantém a conexão outbound autenticada com a Central, guarda credenciais localmente e executa apenas comandos assinados/validados. O PC precisa estar ligado, conectado e autorizado pela Binance via IP allowlist. Se o IP residencial mudar, a allowlist deverá ser atualizada pelo titular.

## 3. Separação de credenciais

- **Chave de leitura:** escopo USER_DATA/read-only para consultar saldo, conta e histórico; nunca habilitar saque, transferência ou trading.
- **Chave de trading:** credencial separada, criada apenas quando a fase de execução estiver aprovada. Preferir chave autogerada Ed25519 ou RSA com private key protegida localmente, IP allowlist e somente permissão Spot necessária; sem saque/transferência. Se a Binance agrupar Spot & Margin, não presumir isolamento Spot-only; validar permissões efetivas antes de habilitar.
- **Fast API OAuth:** caminho preferencial de onboarding se a Central obtiver aprovação empresarial/KYB da Binance. Não é requisito para a primeira fase pessoal e não pode ser anunciado como disponível antes da aprovação.
- **Armazenamento:** AES-GCM com chave mestra separada do ciphertext; para agente local, usar Windows DPAPI/armazenamento protegido pelo sistema ou chave externa local. Segredos nunca vão para logs, navegador, localStorage, GitHub, chat ou banco em texto claro.

## 4. Componentes

1. **AI Orchestrator:** reúne análise técnica, volume, liquidez, macro e revisão cética; produz apenas uma intenção de ordem estruturada.
2. **Risk Gate independente:** verifica limites e rejeita intenções fora da política.
3. **Approval Service:** registra aprovação humana ou política automática explicitamente habilitada; aprovação vinculada ao hash imutável do payload e com expiração.
4. **Persistent Order Ledger:** persiste intenção, hash, idempotency key, estado, IDs externos, fills, taxas, timestamps e reconciliações.
5. **Local Broker Bridge:** agente Windows pareado; mantém canal outbound, recebe comandos com TTL e assinatura, valida destinatário/nonce e aplica kill switch local.
6. **Binance Spot Adapter:** assina chamadas REST oficiais; começa por TESTNET/demo quando disponível e só evolui para live após gates.
7. **Reconciler:** consulta REST e User Data Stream; resolve estado remoto e local.
8. **Audit Trail:** eventos imutáveis sem segredos; registro de quem/qual política aprovou e de cada resposta da corretora.

## 5. Ciclo de ordem

Estados mínimos:
- draft
- approved
- preflight_passed
- submitted
- acknowledged
- partially_filled
- filled
- cancel_requested
- canceled
- rejected
- unknown
- reconciliation_required

Fluxo:
1. Criar intenção e hash SHA-256 determinístico.
2. Validar aprovação e validade temporal.
3. Fazer preflight com snapshot recente de preço, livro, saldo e exchangeInfo.
4. Aplicar limites de exposição, perda diária, tamanho, spread, profundidade e número de ordens.
5. Persistir estado submitted e clientOrderId idempotente antes do envio.
6. Enviar uma única requisição assinada.
7. Persistir resposta da corretora e transitar para acknowledged/rejected/unknown.
8. Acompanhar executionReport no User Data Stream e confirmar por REST.
9. Registrar fills parciais, preço médio ponderado, comissão/ativo da comissão e quantidade restante.
10. Em cancelamento, distinguir solicitação de cancelamento e confirmação final.
11. Em timeout ou HTTP 5XX, marcar unknown; consultar ordem por clientOrderId e reconciliar antes de qualquer nova tentativa. Nunca reenviar cegamente.

## 6. Preflight obrigatório

- Símbolo ativo e negociável conforme exchangeInfo.
- PRICE_FILTER, LOT_SIZE, MARKET_LOT_SIZE, MIN_NOTIONAL/NOTIONAL, PERCENT_PRICE e filtros aplicáveis.
- Quantidade e preço arredondados por Decimal, nunca float.
- Saldo livre confirmado no ativo de cotação/base.
- Quote/book fresco, spread dentro do limite e profundidade suficiente.
- Limite máximo por ordem, por ativo e exposição total.
- Perda diária máxima e limite de ordens abertas.
- Nenhuma ordem conflitante ou duplicada.
- Relógio sincronizado, assinatura válida, permissão e IP allowlist confirmados.
- Kill switch remoto e local disponíveis e desligados; se qualquer estado for desconhecido, bloquear.

## 7. Política inicial de segurança

- Execução live desabilitada por padrão em código e ambiente.
- Primeira fase de gateway: testes locais e Binance Spot Testnet/demo quando disponível, sem conta real.
- Primeira fase live, após aprovação: ordem LIMIT pequena, aprovação manual por operação, sem MARKET, sem margem, sem futuros, sem opções, sem alavancagem.
- Nenhuma IA pode ativar execução, elevar limites ou desabilitar o kill switch.
- Uma ordem com resultado incerto não pode ser duplicada; deve ser reconciliada.
- A Central deve mostrar claramente estado remoto, fills, taxas e discrepâncias.
- Botão de emergência bloqueia novas ordens e cancela ordens abertas apenas após confirmação do estado remoto; o cancelamento também deve ser reconciliado.

## 8. Testes de aceitação antes de live

- Chave ausente, errada, revogada, sem escopo, IP não permitido e clock drift.
- Rejeição de símbolo, filtro, saldo insuficiente, notional mínimo, tick/step inválidos.
- Timeout antes do envio e depois do envio; HTTP 5XX com estado desconhecido.
- Resposta duplicada, clientOrderId repetido e idempotency conflict.
- Partial fill, fill completo, cancelamento com fill tardio e cancelamento rejeitado.
- Queda de rede, reinício do agente local, reconexão e replay de comandos expirados.
- Kill switch remoto/local ativo ou indisponível.
- Falha do banco antes/depois do envio e recuperação/reconciliação.
- Verificação de que logs, erros, screenshots, navegador e banco não contêm API Key/Secret ou tokens.
- Testes automatizados com HTTP mock; depois testnet/demo; nunca usar ordens reais como teste de software.

## 9. Limites de outras plataformas

- **IQ Option:** não foi localizada documentação pública oficial de API retail/OAuth para conta externa. Conteúdo oficial sobre bots de terceiros não equivale a API autorizada. Solicitar confirmação escrita do suporte antes de qualquer login, leitura de conta ou execução externa.
- **Quotex:** as Regras oficiais de operações, seção 2.5.2, vedam software automatizado que opere sem participação direta do cliente. Execução automática fica bloqueada até haver API oficial e autorização contratual explícita.
- **MetaTrader 5:** ponte local read-only existente; avaliar execução em módulo separado e sem misturar com o leitor atual. A API Python oficial comunica-se com terminal Windows em execução.

## 10. Fontes técnicas primárias

- Binance Fast API overview: https://developers.binance.info/en/docs/products/oms/Fast-API/overview
- Binance Fast API REST: https://developers.binance.info/en/docs/catalog/vip-and-institutional-oms/api/rest-api/fast-api
- Binance Spot REST API: https://developers.binance.info/en/docs/products/spot/rest-api
- Binance Spot filters: https://developers.binance.info/en/docs/products/spot/filters
- Binance FAQ oficial de criação de API Keys e restrições de IP: https://www.binance.com/pt-BR/support/faq/detail/360002502072
- Binance guia oficial de tipos de chave e permissões: https://www.binance.com/pt-BR/academy/articles/what-are-api-keys-and-security-types
- Binance User Data Stream / executionReport: https://github.com/binance/binance-spot-api-docs/blob/master/user-data-stream.md
- Render outbound IP ranges: https://render.com/docs/outbound-ip-addresses
- Render dedicated IPs: https://render.com/docs/dedicated-ips
- Quotex rules: https://quotex.io/documents/pt/Rules_of_Trading_operations_QTX.pdf

## 11. CEO gates pendentes

- Confirmar se há possibilidade de conta empresarial/KYB aprovada na Binance para Fast API OAuth; caso contrário, seguir agente local com API key criada pelo titular e IP allowlist.
- Configurar a chave mestra do cofre Binance read-only no Render somente após o CEO confirmar a configuração; não enviar segredos pelo chat.
- Disponibilizar PC Windows para pareamento e validação real do agente local.
- Não ativar execução live nem conceder permissão TRADE nesta fase.
