# Provedores de IA da Central

**Revisão:** 28/12/2026  
**Política:** manter custo em R$ 0, sem cartão e sem credenciais no navegador.

## Roteamento padrão dos sete papéis

| Papel | Provedor preferencial |
|---|---|
| Macro e Notícias | Google Gemini |
| Analista Técnico | Groq |
| Volume e Liquidez | Google Gemini |
| Gestão de Risco | Google Gemini |
| Revisor Cético | Google Gemini |
| Síntese e Relatórios | Groq |
| Gerente-Geral / Orquestrador | Groq |

O roteador usa o provedor preferencial quando a credencial está configurada. Se a credencial preferencial não estiver configurada, tenta Groq e depois Gemini, SambaNova, Cloudflare e OpenRouter, conforme disponibilidade. O campo `CENTRAL_AGENT_PROVIDER_<NOME_DO_PAPEL>` permite sobrescrever o destino de um papel. O nome do papel é convertido para maiúsculas, com caracteres não alfanuméricos substituídos por sublinhado.

**Fallback em falha recuperável:** se o provedor preferencial estiver configurado, mas falhar por HTTP 401/402/403/404/408/425/429/5xx, erro de rede ou esgotamento do limitador diário Groq, a chamada pode ser repetida no modelo fixo `openrouter/free`, desde que `OPENROUTER_API_KEY` esteja configurada. O fallback não ocorre para HTTP 413, payload inválido, JSON inválido ou resposta incompatível. Se o fallback também falhar, o motivo é registrado em `fallback_attempt`, o papel permanece indisponível e o Gerente-Geral continua bloqueado. O modelo de fallback é fixado em `openrouter/free`; não usar modelo pago.

Cada provedor possui limitador de concorrência e intervalo próprios. Os três integrantes de um grupo podem iniciar em paralelo; chamadas ao mesmo provedor são serializadas. Uma falha ou cota esgotada em um provedor não deve consumir a cota dos demais. Se algum dos seis especialistas ou o Gerente-Geral falhar, a proposta permanece bloqueada.

## Provedores e limites gratuitos observados

Os limites podem mudar e alguns dependem do projeto, conta, modelo e região. A Central não presume que uma cota genérica esteja disponível na conta do CEO; o painel de cada fornecedor é a referência final.

| Provedor | Variáveis de ambiente | Limites/condições gratuitas observadas |
|---|---|---|
| Groq | `GROQ_API_KEY` | Já integrado. Limites por modelo/organização; consultar console. |
| Gemini API | `GEMINI_API_KEY` | Modelo padrão `gemini-3.5-flash-lite`; texto elegível no Free Tier, mas cotas e elegibilidade dependem da conta/projeto. Conferir AI Studio. |
| SambaNova Cloud | `SAMBANOVA_API_KEY` | Mantido no registro, mas fora do roteamento padrão: uma chamada real retornou HTTP 402 Payment Required. Não presumir disponibilidade gratuita nesta conta. |
| OpenRouter | `OPENROUTER_API_KEY` | Fallback apenas. Variantes gratuitas: limite observado de 20 RPM e 50 RPD em contas sem compras elegíveis; tentativas com falha podem contar. Usar somente modelos/rotas gratuitas. |

### Painéis oficiais

- Groq: https://console.groq.com/keys
- Google AI Studio: https://aistudio.google.com/
- SambaNova Cloud: https://cloud.sambanova.ai/
- OpenRouter: https://openrouter.ai/

## Migração de modelos Gemini\n\n`gemini-2.5-flash` e `gemini-2.5-pro` foram descontinuados no AI Studio a partir de 1º de dezembro de 2026. A Central usa `gemini-3.5-flash-lite` como padrão. Se o projeto Google não tiver elegibilidade ao Free Tier, o provedor pode retornar 403/429; a Central tenta `openrouter/free` quando o erro é recuperável e não habilita billing nem prepayment.\n\nReferência oficial: https://aistudio.google.com/docs/deprecations\n\n## Provedores fora do escopo gratuito

Claude API, Mistral API, Together AI e Cerebras não foram incluídos na rota gratuita permanente porque as condições verificadas exigiam crédito, pagamento ou ofereciam apenas crédito temporário. Interfaces gratuitas de chat não equivalem a acesso gratuito à API.

## Configuração no Render

Adicionar somente as variáveis do provedor escolhido em **Render → Environment**:
https://dashboard.render.com/web/srv-dco4dr4ipgvc73e945r0/env

- Não enviar chaves por chat, issue, commit ou frontend.
- Não criar permissões financeiras.
- Não habilitar execução de ordens.
- Os nomes de modelos podem ser substituídos por `CENTRAL_GEMINI_MODEL`, `CENTRAL_SAMBANOVA_MODEL`, `CENTRAL_OPENROUTER_MODEL`. Groq continua configurável por `CENTRAL_AI_MODEL`.

**Estado atual:** as credenciais Groq, Gemini, OpenRouter e SambaNova já estão configuradas no serviço Render. Nenhuma chave deve ser enviada pelo chat. O CEO só precisará intervir se o teste final mostrar que a conta Google não tem elegibilidade Free Tier ou se a própria OpenRouter Free estiver indisponível; nesse caso, não habilitar billing, cartão ou créditos pagos.
