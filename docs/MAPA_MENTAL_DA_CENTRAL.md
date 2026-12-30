> **Espelho público para consulta — 30/12/2026.**
> Este arquivo é uma cópia de consulta do mapa mantido no repositório privado gs176814-sudo/central-obsidian.
> A fonte oficial permanece privada. Atualizações futuras do mapa devem ser refletidas neste espelho.

---
> **Atualização de continuidade — 30/12/2026, após PR #172:**
> - **PR #170:** histórico de previsões paginado; interface carrega 50 por vez, API aceita até 500 por página e o resumo estatístico usa janela limitada aos 1.000 registros recentes. Merge `3abd5e667c6f8eccd758bda36c5a5c41069db652`; deploy Render registrado como live (`dep-dcqduf7lot8c7381mva0`).
> - **PR #171:** contrato de paginação, janela estatística e separação da avaliação histórica documentados. Merge `abcc278d46e97bb38c18cef4c48cc6e1f20f3a30`.
> - **PR #172:** cache de dependências Python adicionado ao CI. CI aprovado; merge `8ba8705cd83a28ab4811494302f22ac4b8e92807`. Alteração apenas de CI, sem necessidade de deploy de runtime.
> - **Espelho público de consulta:** `docs/MAPA_MENTAL_DA_CENTRAL.md` no repositório público `gs176814-sudo/-central-de-inteligencias`; commit de publicação `0e4d543b03cb99f009341f3ff303a7fdff10709d`. A fonte canônica continua neste repositório privado.
> - **Regra de sincronização:** após cada mudança relevante neste mapa, atualizar também o espelho público e verificar o link publicado.

---

> **Auditoria de continuidade do mapa — 30/12/2026, após PR #172:**
> - Estado de referência confirmado: PRs #145 e #149–#172 integradas; PR #170 está no deploy Render `dep-dcqduf7lot8c7381mva0` (`live`). PRs #171–#172 são documentação/CI e não exigem novo deploy de runtime.
> - PR #173 (`fix/forecast-evaluation-rotating-cursor`) está aberta e não integrada. O CI inicial `52736491543` falhou porque o novo teste não tinha o decorator de mock para `evaluate`; correção aplicada no commit `a481da1e3073b544409d801682ff0d3b3d4f1454`, com novo CI `52748327338` em execução na última consulta. Não marcar como concluída nem publicar até CI aprovado e revisão do desenho.
> - Auditoria estática da PR #173 também identificou limites ainda não resolvidos: cursor mantido apenas em variável JavaScript (perde-se ao recarregar), avanço de apenas `limit=3` apesar da janela de 500 itens e contagem `pending` restrita à janela consultada. Corrigir o desenho de retomada/contagem, não apenas o teste.
> - PRs #150–#152 concluíram arquitetura da informação, reconciliação da matriz/roadmap e inventário estático das 12 páginas/rotas. PR #153 agrupou navegação; PRs #154–#159 adicionaram navegação contextual; PR #163 definiu Visão Geral como página inicial.
> - A validação manual visual/E2E do CEO permanece adiada por decisão explícita; é uma etapa de aceite posterior, não autorização para parar a engenharia nem evidência de conclusão funcional.
> - **PR #174 — Visão Geral/Gerente-Geral:** integrada por squash em `0ee70cde8eadcde78b5d9244ff808abce78d91f7`. O único chat persistente foi movido para a Visão Geral; Radar e análise guiada permanecem em página separada. CSS do chat usa tokens de tema e altura compacta no painel inicial. Teste estático impede duplicação de IDs/formulários. CI pré-merge `52750051296` aprovado: 419 testes. Render exige deploy manual porque AutoDeploy está desligado; publicar após a sequência de alterações visuais, sem confundir CI com deploy.
> - **Auditoria dos sete papéis:** `central/agent_runtime.py` persiste o rótulo do grupo; a PR #175 agrupou os resultados em três blocos reais. A referência de estado continua sendo a última execução persistida, não monitoramento em tempo real.
> - **PR #175 — painéis dos sete papéis:** integrada por squash em `687bb8f31a3498b1a2919621c9a32bc8d06568be`. Os cartões são agrupados pelos rótulos reais do runtime (Grupo 1, Grupo 2 e Gerência-Geral), com contagem e estados vazios explícitos, sem fabricar agentes. Mantém provedor, modelo, latência e falha/fallback. CI pré-merge `52750984426` aprovado: 420 testes. O CI anterior `52750627109` registrou uma falha apenas na asserção estática; corrigida no commit `b3110065eede728f5368b8f5dcb833d3d0a43661`.
> - **PR #176 — reorganização da Inteligência de Mercado:** integrada por squash em `c2a5f12820467ca36fe5e8439484c17ab85e5ad6`. Divide visualmente a página em Mercado, Derivativos, Fontes, Estudo, Contexto e Conta; adiciona cabeçalhos explicativos e preserva os dez painéis/IDs/rotas. Corrige o título de comunicados para não sugerir cobertura mundial de imprensa. CI pré-merge `52751342980` aprovado: 421 testes.
> - **PR #177 — eficiência do CI:** integrada por squash em `1dcf383c0127220f52497b67ca05313493663f67`. Filtros de caminho executam a suíte Python em mudanças de código, testes, dependências, build ou no próprio workflow; alterações exclusivamente documentais não disparam a bateria. `workflow_dispatch` permite execução manual completa. CI pré-merge `52751883636` aprovado: 421 testes.
> - **PR #178 — navegação mobile:** integrada por squash em `154d4ba2cecc22efbb3d9714691abf89c9b7b035`. Preserva rótulos dos sete grupos no menu horizontal em mobile/tablet, usa rolagem com snap e alvos de toque de 40–42 px; desktop permanece inalterado. IDs e destinos não mudam. CI pré-merge `52752273911` aprovado: 422 testes.
> - **Arquitetura multi-IA transversal:** requisito do CEO para atender projetos atuais e futuros, com ChatGPT como coordenador, distribuição especializada, auditoria independente e consolidação no mapa de cada projeto. Documento inicial criado em `00 - Central de Comando/Arquitetura Multi-IA Transversal.md` (commit `28a4eb1fbafac2fe54a06366a0018036c21cdf39`); os sete papéis internos da Central de Inteligências continuam sendo uma arquitetura específica do produto de trading.
> - Este mapa contém blocos históricos preservados de 29/12. Só os trechos explicitamente identificados como históricos devem ser usados para reconstruir estados antigos; não tratá-los como estado operacional atual.
> **Estado de continuidade — 30/12/2026, atualização após PR #160:** PR #145 integrada e publicada; PR #149 integrada e publicada (`0dbb4116e7e2e256d772214047c5462cb42b1ad2`, CI `52726189588` aprovado); PR #150 integrada (`5d253156a2d56584f66952fbb0aea59dee90bf54`); PR #151 integrada (`69fa10df41e5da65a15809449328b00872a880d6`); PR #152 integrada (`0fa492d48702339d43a8d27cb888f7f8dde1f044`); PR #153 integrada e publicada (`61f6dcf37437e36ee21cb5a0c30afb6748ec4796`).
>
> **PR #154 — Visão Geral:** integrada por squash em `c27c7d1b94962dae2a06b34bca2848636a037f6c`. A Visão Geral passou a ser centro de comando orientado ao mercado, com quatro atalhos funcionais para Mercado, Plataformas, Equipe de IA e Operações. Métricas internas foram mantidas separadas de métricas de mercado. Handler `data-page` preserva todos os seletores e sincroniza navegação ativa.
>
> **PR #155 — Mercado:** integrada por squash em `f77cc536a5e871c65aecf4b970978875f306b1d9`. Navegação contextual para nove painéis: Spot, Futures, Options, Margin, MT5, CSV, backtest, calendário e notícias.
>
> **PR #156 — Operações:** integrada por squash em `03c6076d3efe4093aa1c15cff295dca548762f7a`. Navegação contextual para propostas, paper trading/risco e auditoria; atalho para aprovações internas.
>
> **PR #157 — Equipe de IA:** integrada por squash em `686c7cccba586384608d36046802470b83e88675`. Navegação para últimas execuções e orquestração/provedores, com atalhos para cadastro de agentes, tarefas e projetos.
>
> **PR #158 — documentação:** integrada por squash em `2b15df6ed4ae86007a3287efc22ee1a59ebecd0f`. README, roadmap e inventário atualizados até PR #157.
>
> **PR #159 — Plataformas:** integrada por squash em `b4e226827e6c3bf7074f4cf669f27041bacafc43`. Navegação por âncoras para oito cartões: Binance Spot, Futures, Options, Cross Margin, MT5, IQ Option, Quotex e outras plataformas.
>
> **PR #160 — reconciliação documental:** integrada por squash em `9f2dc6776857b98a1f143adb5d37cce3aa82f5b0`. Corrigidos estados antigos das PRs #146–#148 (encerradas sem merge e substituídas pela #149), publicação da #143 e pendência específica de spread de saída após #145.
>
> **PR #161 — confirmação documental de publicação:** integrada por squash em `9cae54cefb64c6d4aebdd534e287ea539500f8fe`. README e roadmap registram deploy #159 como live e evidência de `GET /` HTTP 200.
>
> **PR #162 — regressões de linhagem de fonte:** integrada por squash em `9c24a331c2644381991f279c5d54a2165dc6b397`. CI run `52729804991` aprovado (406 testes): valida persistência de rótulo de fonte, separação estatística entre origens e bloqueio de avaliação cruzada. Corrigida também a descrição dos provedores de IA independentes na Visão Geral, preservando contrato de teste.
>
> **PR #163 — página inicial executiva:** integrada por squash em `ff2d6c27b5834a768ef8be17e80f1bd3b148b25d`. Visão Geral passa a ser a página ativa no carregamento; Gerente-Geral permanece no menu e ganha atalho destacado. CI run `52730027175` aprovado.
>
> **PR #164 — tipo de fonte persistido:** integrada por squash em `eba7f47ea93c0a5a762a58c9aa5b948db0aa730b`. Novas previsões persistem `market_data_source`; avaliação histórica usa esse tipo estruturado para MT5/CSV e preserva fallback para registros antigos pelo campo `source`. Painel mostra tipo e rótulo separadamente. CI run `52730133917` aprovado.
>
> **PR #165 — documentação de linhagem:** integrada por squash em `f83c2bd47b0c97ef9acda1680a886291b8be1362`. README, roadmap, inventário e documento de avaliação reconciliados; registros antigos sem `market_data_source` não são retroativamente preenchidos.
>
> **Render — deploy atual live:** `dep-dcqdnn8473hc73aojl30`, commit `eba7f47ea93c0a5a762a58c9aa5b948db0aa730b`, status `live`. Logs confirmam inicialização completa, `GET /` HTTP 200 e `GET /health` HTTP 200. AutoDeploy desligado.
>
> **PR #166 — confirmação documental do deploy:** integrada por squash em `8a296c77a1466a336edc2871c7a8199d14ac1f66`. README e roadmap agora registram o deploy #164 como live, com evidências de health e página principal.
>
> **PR #167 — amostra maior para backtest:** integrada por squash em `11d09ab37349653dd9dbeda7c43ef1342765ae84`. Backtest SMA e walk-forward aceitam até 999 candles fechados. A consulta pública Binance pede `limit=1000`, descarta a vela em formação e conserva até 999 fechados. Testes cobrem o limite, rejeição de 1000 candles fechados e ambos os caminhos; CI run `52730942744` aprovado.
>
> **PR #168 — metodologia de backtest:** integrada por squash em `a2e9b5ad4672243d4a5b81b59f836a55ade565e1`. Criado `docs/BACKTESTING.md` com premissas SMA20/SMA50, custos, execução no candle seguinte, walk-forward e limites estatísticos.
>
> **PR #169 — reconciliação final de backtest:** integrada por squash em `c2df8d64b991f5d03d0f2fcc13865cd12bac8125`. README/roadmap confirmam o deploy #167 como live; documento aponta o limite oficial de 1000 linhas da Binance Spot.
>
> **Render — deploy atual live:** `dep-dcqdq3flk1mc73auq8b0`, commit `11d09ab37349653dd9dbeda7c43ef1342765ae84`, status `live`. Logs confirmam startup completo, `GET /` HTTP 200 e `GET /health` HTTP 200. AutoDeploy desligado.
>
> **PR #170 — paginação do histórico:** integrada por squash em `3abd5e667c6f8eccd758bda36c5a5c41069db652`. Histórico de previsões agora usa `limit/offset`, ordenação estável, contagem total, `has_more` e botão “Carregar mais” de 50 registros. API aceita até 500 por página; métricas usam janela limitada aos 1.000 registros mais recentes. CI run `52732415474` aprovado.
>
> **PR #171 — documentação do histórico:** integrada por squash em `abcc278d46e97bb38c18cef4c48cc6e1f20f3a30`. Novo `docs/FORECAST_HISTORY.md` descreve contrato, paginação, janela estatística e separa avaliação automática (até 3 previsões por chamada, varredura recente limitada) da navegação do histórico.
>
> **PR #172 — cache de dependências CI:** integrada por squash em `8ba8705cd83a28ab4811494302f22ac4b8e92807`. `actions/setup-python` usa cache pip com chave de requirements/workflow; instalação prefere wheels binários e desativa checagem de versão. CI run `52732884633` aprovado. PR #172 altera apenas CI/documentação, sem novo deploy de runtime.
>
> **Render — deploy atual live:** `dep-dcqduf7lot8c7381mva0`, commit `3abd5e667c6f8eccd758bda36c5a5c41069db652`, status `live`. Logs confirmam startup, `GET /` HTTP 200 e `GET /health` HTTP 200. AutoDeploy desligado.
>
> **Pendências de engenharia ainda abertas:** avaliação automática processa até 3 previsões por chamada e varre os 500 registros mais recentes; ampliar o backlog exige cursor persistente/idempotência. Seleção walk-forward ainda pode sobreajustar; spread de saída automático não dispõe de histórico bid-ask sincronizado com o candle do gatilho. Não substituir essas lacunas por estimativas não verificáveis.
>
> **Validação manual:** testes visuais/E2E do CEO permanecem adiados. Nenhuma credencial, permissão, dado Neon ou execução financeira real foi alterada.
>
> **Render — publicação atual confirmada:** deploy `dep-dcqdkhp42hec73bctpf0`, commit `b4e226827e6c3bf7074f4cf669f27041bacafc43`, status `live`. Logs pós-deploy registram `GET /` HTTP 200 e URL primária disponível. AutoDeploy desligado. PR #160 é somente documentação e não exige novo deploy de runtime.
>
> **Estado da experiência:** navegação contextual adicionada às áreas principais; as 12 páginas e seus fluxos permanecem. Validação visual/E2E manual do CEO continua adiada. Não houve alteração de credenciais, permissões, dados Neon ou execução financeira real.
>
> **Próxima prioridade:** revisar os fluxos restantes com foco em integridade de fonte nos históricos/relatórios e melhorar a hierarquia interna dos painéis, sem ativar ordens reais nem alterar integrações sem evidência.

# Mapa mental interno de engenharia — Central de Inteligências

> **Destinatário e uso:** ChatGPT responsável por coordenar o desenvolvimento, arquitetura e continuidade do projeto.
> **Não é destinado ao Gerente-Geral de IA que existe dentro da aplicação.**
> **Revisão de varredura:** 29/12/2026, após PRs #115, #116, #118 e #120.
> **Fonte oficial deste mapa:** este arquivo no repositório `gs176814-sudo/central-obsidian`.

## Separação obrigatória

- Este mapa é a referência estratégica de engenharia do ChatGPT: arquitetura, dependências, riscos, prioridades, decisões, estado comprovado e pendências.
- O Gerente-Geral da aplicação é um dos sete papéis do produto e possui contexto/memória próprios.
- A memória persistente da aplicação no Neon não substitui este mapa.
- Não inserir este mapa no prompt ou na memória do Gerente-Geral da aplicação.
- CEO decide e aprova; ChatGPT coordena análise, arquitetura, implementação, testes e acompanhamento.
- Distinguir sempre: planejado, implementado, integrado, implantado e validado funcionalmente.
- Consultar este arquivo no início de cada nova sessão técnica e atualizá-lo depois de mudanças relevantes verificadas. Isso é sincronização operacional por turnos, não atualização automática em segundo plano.

## Mapa mental

```mermaid
mindmap
  root((MAPA INTERNO DE ENGENHARIA))
    Governança
      CEO decide e aprova
      ChatGPT coordena engenharia
      Evidência antes de concluir
      Sem custos ou upgrades
      Execução financeira real desabilitada
    Produto
      Inteligência de mercado multi-plataforma
      Análise e sinais manuais
      Propostas sujeitas à aprovação
      Paper trading
      Não é chatbot genérico
    Inteligência
      Macro e notícias
      Analista técnico e price action
      Volume e liquidez
      Gestão de risco
      Revisor cético
      Síntese e relatórios
      Gerente-Geral da aplicação
      Ciclo determinístico de sete papéis
    Dados
      OHLCV e candles fechados
      HH HL LH LL e pivôs
      Rompimentos por fechamento
      Suporte e resistência
      Volume spread e profundidade
      Fonte e timestamp
      Frescor e integridade
      Histórico e amostra estatística
    Plataformas
      Binance Spot público
      Binance Futures contexto público
      Binance Options dados públicos
      Cross Margin leitura condicional
      MT5 ponte local read-only
      IQ Option CSV
      Quotex CSV
    Operações
      Gates de dados
      Gates de risco
      Proposta hash e validade
      Aprovação CEO vinculada
      Revalidação e uso único
      Paper trade
      Auditoria
      PnL líquido e custos
      Execução real desabilitada
    Infraestrutura
      FastAPI e dashboard
      Render Free
      Neon PostgreSQL
      GitHub CI e PRs
      Chat persistente
      Memória persistente
      Sessão CEO
    Segurança
      Segredos fora do código
      Privilégio mínimo
      Sem contornar bloqueios
      Legado de ordens isolado
      Idempotência e concorrência
      Dados obsoletos bloqueiam proposta
    Validação
      369 testes CI aprovados no PR #127
      Deploy Render da versão anterior live; atualização pendente
      Health check
      Logs
      Teste funcional do CEO pendente
      Métricas ainda imaturas
    Backlog
      Validar sessão chat e memória
      Revisar sizing e slippage
      Validar proposta para paper trade
      Auditar sincronização do snapshot
      Evoluir volume e liquidez
      Atualizar documentação divergente
      Revisar código legado
      Melhorar UX mobile
      Validar MT5 opcional
      Sync Obsidian Android
```

## 1. Missão, produto e fluxo

Plataforma especializada em inteligência de mercado e trading multi-plataforma, não um chatbot genérico. Dois modos:
1. Análise e sinais para execução manual pelo CEO.
2. Propostas de operação que só avançam após aprovação explícita do CEO. Na fase atual, o avanço permitido é somente paper trading.

Fluxo esperado: selecionar plataforma/modo, ativo ou scan, timeframe e objetivo; coletar dados com fonte e timestamp; executar os seis especialistas e o Gerente-Geral; validar qualidade e risco; apresentar relatório, evidências, incertezas e invalidação; retornar SEM ENTRADA quando qualquer gate falhar. Aprovação não envia ordem real.

## 2. Arquitetura e componentes encontrados

| Camada | Arquivos/componentes | Responsabilidade observada |
|---|---|---|
| API e persistência | `central/server.py` | FastAPI, autenticação/sessão CEO, store, snapshots, auditoria, chat, memória, propostas, paper trades, forecasts e conectores |
| Interface | `central/web/index.html` | Dashboard responsivo, páginas/abas, fluxo guiado, radar, chat, propostas, simulações, auditoria e gráfico de candles |
| Runtime de agentes | `central/agent_runtime.py`, `central/analysis_workflow.py` | Orquestração hierárquica, compactação de contexto, chamadas e fallback de provedores |
| Validação independente | `central/agent_validation.py` | Recalcula indicadores e verifica unidades, timestamps, consistência e gates estruturados |
| Provedores | `central/ai_providers.py` | Roteamento por papel, compatibilidade de respostas e limites/fallbacks |
| Mercado | `central/market_intelligence.py` | Candles, indicadores, price action, livro de ofertas, spread e profundidade |
| Macro e notícias | `central/macro_intelligence.py`, `central/global_news.py` | BCB SGS 432/1/24363 (Selic, USD/BRL, IBC-Br), RSS institucional BCB/Fed/BCE, timestamps e frescor de 7/90 dias |
| Calendário | `central/economic_calendar.py` | Copom/BCB, FOMC e BLS; ICS/JSON, fusos; FOMC outubro/2027 é reunião de estratégia, sem decisão de taxa |
| Risco e simulação | `central/risk_engine.py`, `central/paper_trading.py`, `central/backtesting.py` | Dimensionamento long Spot, paper trades, custos e backtest SMA20/SMA50 |
| Propostas | `central/approval.py` e store/rotas em `central/server.py` | Modelo de aprovação, hash, validade e consumo; aprovação em memória isoladamente não é autorização de produção |
| Histórico | `central/forecast_journal.py`, `central/forecast_evaluation.py`, `central/learning_engine.py` | Diário de previsões, avaliação por horizontes e observações de aprendizado |
| Conectores | `central/binance_*.py`, `central/connectors.py`, `local/mt5_bridge/` | Dados públicos/condicionais, importação CSV e ponte MT5 read-only |
| Testes | `tests/` | 36 módulos de testes automatizados; CI do PR #127 passou com 369 testes |
| Deploy | `Dockerfile.central`, `render.yaml`, `.github/workflows/` | Container da Central, configuração Render e CI |

### Sete papéis de IA

1. Macro & Notícias.
2. Analista Técnico.
3. Volume & Liquidez.
4. Gestão de Risco.
5. Revisor Cético.
6. Síntese & Relatórios.
7. Gerente-Geral (orquestrador e camada executiva da aplicação).

Dois grupos de três especialistas alimentam a revisão/síntese e o Gerente-Geral. É um ciclo determinístico de sete papéis, não sete modelos autônomos independentes. O roteamento por papel suporta Groq, Gemini, SambaNova e OpenRouter Free; Cloudflare Workers AI aparece como opção adicional na documentação/configuração. A presença de credencial não prova que a chamada real esteja funcionando. É necessário teste pelo painel.

A validação multiagente de 28/12/2026 comprovou 7/7 papéis, 17 verificações independentes aprovadas e zero falhas em uma análise BTCUSDT/1h. Isso comprova o fluxo, não acurácia ou rentabilidade.

### Limite da análise visual

Há análise algorítmica de OHLCV, identificação de pivôs/HH-HL/LH-LL, rompimento por fechamento, corpo/pavio, compressão e renderização SVG de candles. O runtime recebe dados OHLCV compactados. Não há evidência de inspeção multimodal real da imagem do gráfico; não declarar visão computacional ou leitura visual humana do gráfico.

### Limite de volume e liquidez

O sistema possui volume de candle, spread, livro/profundidade quando a fonte oferece e contexto de Futures. Isso não equivale automaticamente a fluxo completo de negócios executados, agressão compradora/vendedora, footprint ou absorção comprovada. Hipóteses de absorção/rejeição devem continuar explicitamente rotuladas como hipóteses até haver dados adequados.

## 3. Integrações e limites

| Fonte | Estado | Limite / próxima validação |
|---|---|---|
| Binance Spot público | Implementado | Candles, cotação, indicadores e livro; monitorar frescor e disponibilidade |
| Binance USD-M Futures | Contexto público read-only | Mark/index, funding e open interest; não revela liquidez Spot nem exposição de conta |
| Binance Options | Contexto público read-only | Cadeia, mark, IV/Greeks; não calcula payoff completo nem envia ordens |
| Binance Cross Margin | Read-only condicional | Requer chave com permissão MARKET_DATA; não lê dívida/saldo/juros personalizados |
| Binance Spot conta privada | Bloqueado anteriormente por HTTP 451 | Não contornar; somente suporte oficial e elegibilidade |
| MetaTrader 5 | Ponte local read-only implementada | Depende de Windows, terminal conectado, token separado e execução manual do bridge; sem conta/posições/ordens |
| IQ Option | CSV manual implementado | Sem API pública oficial varejista confirmada; sem scraping, sessão ou senha |
| Quotex | CSV manual implementado | Sem API pública oficial varejista confirmada; sem automação de navegador ou ordens |
| Outras plataformas | Não avaliadas individualmente | API oficial, gratuita, permitida, dados verificáveis e privilégio mínimo |

MT5 envia candles fechados e bid/ask. O tick_volume não deve ser tratado como volume negociado real; liquidez fica parcial sem profundidade completa. IQ Option/Quotex exigem dados exportados pelo CEO. Para opções binárias/OTC, exigir feed e preço de liquidação da própria plataforma, payout, expiração e histórico/ticks; caso contrário, SEM ENTRADA/SEM AVALIAÇÃO.

## 4. Governança, risco e integridade

- Execução financeira real desabilitada; paper trading atual é Spot long-only.
- Propostas vinculadas a hash imutável, validade de até 10 minutos, uso único, revalidação e auditoria.
- Entrada, stop e alvo são server-owned no fluxo de criação de paper trade a partir de proposta aprovada.
- Revalidar cotação, livro, idade da fonte e drift antes do paper trade.
- Bloquear dados vencidos, preço inválido, divergência e risco excessivo.
- Distinguir retorno bruto de PnL líquido; revisar possível dupla contagem de taxa, slippage e spread no dimensionamento e no resultado.
- Drift de 0,20% é limite operacional inicial, ainda não calibrado estatisticamente.
- Diário de previsões avalia 1h/4h/12h/24h com candles de 5 minutos da fonte registrada. Retorno direcional bruto não é PnL líquido.
- Menos de 30 observações por horizonte é amostra insuficiente conforme documentação; mesmo acima disso, métrica é descritiva, não probabilidade calibrada.
- O backtest da Central é SMA20/SMA50 long-only demonstrativo; não prova vantagem nem rentabilidade.
- Os agentes são consultivos; não têm ferramentas de corretora nem autorização para executar ordens.
- Nenhuma chave, senha, token ou connection string deve ser incluída no mapa, frontend, commit ou conversa.

## 5. Varredura do repositório e documentação

### Repositório e separação do legado

- Repositório da aplicação: https://github.com/gs176814-sudo/-central-de-inteligencias
- Visibilidade confirmada na consulta: **público**.
- O container de produção usa `Dockerfile.central`, que copia somente a pasta `central/` e inicia `central.server:app`.
- A raiz ainda contém código legado de outro bot, incluindo `main.py`, `executor.py`, `config.py`, `crypto_bot.service` e módulos antigos. O arquivo `executor.py` contém chamadas CCXT de criação/cancelamento de ordens reais.
- A busca no código atual de `central/` não encontrou `order_send` nem `create_order`; o executor legado está fora do container da Central. **Não executar os arquivos legados como se fossem a Central.**
- A documentação de arquitetura também afirma que o executor legado permanece isolado e requer auditoria específica.
- A inspeção pontual de `config.py` e `.env.example` identificou variáveis de ambiente/placeholders, não valores de chaves expostos no trecho verificado. Isso não substitui varredura histórica integral de segredos. Como o repositório é público, qualquer segredo real que tenha sido commitado em qualquer momento deve ser considerado comprometido e rotacionado.
- `.gitignore` exclui `.env`, bancos locais e configuração local MT5; ainda assim, não presumir que isso apaga arquivos que já tenham entrado no histórico Git.

### Documentação que precisa ser reconciliada

- `ROADMAP.md` foi substituído por um roadmap atual da Central; o conteúdo antigo de julho/2026 foi preservado em `docs/LEGACY_ROADMAP_2026-07.md` para rastreabilidade. Não usar o documento legado como plano atual.
- `docs/CEO_ACTIONS_PENDING.md` e issue #29 foram reconciliadas até PR #171; após PR #172, este mapa registra a atualização e a PR #173 em CI falho/aberto. Manter todos os três alinhados.
- A tela `Dados, segurança e limites` em `central/web/index.html` contém texto de versão antigo que afirma que ainda não há APIs de IA nem corretoras, e marca corretoras como desativadas. Isso contradiz parcialmente os endpoints e painéis de dados públicos/CSV já existentes; atualizar os textos para descrever capacidades reais por nível, sem sugerir que execução esteja ativa.
- Correção de orientação sobre HTTP 451 e fonte padrão deve ser julgada pelo estado integrado atual: PR #149 define Binance Spot explicitamente como padrão e `source=auto` opt-in legado. Não orientar contorno de bloqueio nem solicitar credenciais no chat.
- A página inicial também afirma genericamente que corretoras ainda não estão conectadas, embora existam feeds públicos Binance, bridge MT5 e importação CSV. Substituir o aviso por status individual por plataforma e fonte.
- `docs/ARCHITECTURE_CENTRAL.md` descreve uma arquitetura futura que inclui adaptadores de execução; isso é intenção de longo prazo, não capacidade disponível hoje.
- Issue #34 permanece aberta como checklist de segurança para eventual execução real; não é autorização para implementá-la nem habilitar ordens.
- PR #111 fechada sem merge como redundante: a única expectativa de ordenação proposta já estava no main.
- README e `docs/PLATFORM_INTEGRATION_MATRIX.md` foram reconciliados após PR #122: seleção explícita Binance Spot/MT5/CSV integrada; mercados não Spot continuam limitados às capacidades documentadas.

## 6. Registro histórico de estado operacional — 29/12/2026

> **Histórico, não estado atual.** Use a fonte de verdade no cabeçalho deste mapa e a issue #29 para o estado de 30/12/2026. As informações abaixo foram preservadas para rastreabilidade.

### GitHub e CI

- Main atualizado: `8536d7b1b7d850e90aa9423ce6927afa4d92264b` (PR #127). O commit publicado no Render permanece anterior (`323991f20ca6928b5694ceb88b86e3b434a96e1a`) até o deploy manual da nova versão.
- CI do PR #127: run `52644313794`, conclusão `success`, 369 testes. Workflow pós-merge `52644538387` também concluiu com sucesso, 369 testes.
- A árvore continha 36 módulos `tests/test_*.py` na varredura anterior; CI do PR #120 passou com 357 testes. Não executar novos testes nesta etapa por decisão do CEO.
- PR #127 integrada por squash. PRs #124–#126 foram encerradas como tentativas substituídas; PR #111 foi fechada como redundante. PR #122 já integrou a seleção explícita de fonte.
- Histórico recente também contém uma execução de CI que falhou antes da execução final bem-sucedida; o estado de referência é o run de sucesso no HEAD atual.

### Render

- Serviço: https://central-de-inteligencias-2vea.onrender.com
- Dashboard: https://dashboard.render.com/web/srv-dco4dr4ipgvc73e945r0
- Serviço `srv-dco4dr4ipgvc73e945r0`, plano Free, região Oregon, branch main, Dockerfile `./Dockerfile.central`, health check `/health`.
- AutoDeploy desligado (`autoDeploy=no`); deploy manual.
- Deploy atual: `dep-dcq3k9h42hec73ad2djg`, commit `63d6b0fa950c7a4eb628be36022a15c9105e5984`, status `live`; logs confirmaram GET / e GET /health HTTP 200. Workflow Python tests do commit main: run `52631671188`, success; workflow Pages: `52631671282`, success.
- Logs consultados mostraram requisições repetidas `GET /health` com HTTP 200; consulta de warnings/erros no intervalo consultado retornou vazia.
- Limite importante: `/health` é sonda rápida e não consulta o banco. A confirmação do banco exige diagnóstico autenticado (`/api/system/diagnostics`) e teste funcional.
- Plano Free pode suspender por inatividade e não oferece SLA/monitoramento 24/7.

### Neon — leitura somente, sem alteração de dados

- Projeto: `summer-feather-93843327`; branch de produção consultada: `br-falling-smoke-b6h6a632`; banco `neondb`.
- PostgreSQL 18; região `aws-sa-east-1` (São Paulo). O serviço Render está em Oregon: há distância regional e possível latência a medir, sem migrar nada antes de medir.
- Tabelas de aplicação observadas: `assistant_memory_documents`, `assistant_memory_events`, `audit_log`, `learning_observations`, `manager_chat_messages`, `manual_market_snapshots`, `market_forecasts`, `mt5_market_snapshots`, `paper_trades`, `records`, `snapshot_meta`, `trade_proposals`.
- Contagens obtidas por SELECT somente leitura em 29/12:
  - `records`: 9
  - `snapshot_meta`: 1
  - `market_forecasts`: 6
  - `manager_chat_messages`: 8
  - `paper_trades`: 0
  - `trade_proposals`: 0
  - `assistant_memory_documents`: 9
  - `assistant_memory_events`: 9
  - `audit_log`: 15
- Nenhum registro foi criado, atualizado ou apagado nesta varredura.
- As 9 memórias e 9 eventos persistentes confirmam seed/gravação, mas ainda falta provar que uma resposta real do chat recupera e utiliza corretamente essas memórias.

### Entregas técnicas recentes

- PR #115: tema claro/escuro e quatro cores de destaque, com preferências persistidas no navegador.
- PR #116: página Central de Corretoras, com capacidades e status por plataforma; não cria conectores novos.
- PR #118: painel individual dos sete papéis baseado na última execução persistida; não é monitoramento em tempo real e não expõe chain-of-thought.
- PR #120: atalhos IQ Option/Quotex abrem importação CSV com plataforma pré-selecionada.
- PR #105: diagnósticos do Radar e lock transacional de inicialização Postgres.
- PR #106: análise de price action OHLCV e gráfico de candles.
- PR #107: normalização de respostas dos provedores sem vazamento de reasoning.
- PR #108: fechamento concorrente seguro de paper trade.
- PR #109: auditoria do ciclo de vida de paper trades.
- PR #110: timeline de auditoria CEO; CEO validou visualmente 13 eventos em 29/12.
- PR #112: vínculo de paper trade a proposta aprovada com hash, validade, revalidação, CAS e auditoria. Deploy live; rota ainda não foi exercitada com proposta válida. Atualmente há zero propostas e zero paper trades no Neon.
- PR #113: renovação deslizante de sessão e recuperação de 401; CI/deploy live; falta confirmação visual do CEO depois da correção.
- PR #114: memória persistente do assistente da aplicação, versionamento, eventos append-only, API autenticada e inclusão de até oito memórias no contexto do Gerente-Geral da aplicação. CI/deploy live; 9 documentos e 9 eventos no Neon; falta teste funcional da resposta do chat.
- PR #115, #116, #118 e #120: CI aprovado e deploy final live; validação visual/E2E do CEO permanece pendente e foi adiada.
- PR #117: aberta; propõe seleção explícita Binance Spot/MT5/CSV, sem fallback silencioso e com propostas/paper trading restritos ao fluxo Binance Spot. Não integrada.
- PR #111: fechada sem merge em 29/12, após verificar que a única alteração proposta (expectativa newest-first no teste de auditoria) já estava no main. Comentário de fechamento registrado na PR.
- App chat persiste mensagens; o contexto do snapshot é leitura histórica, não tempo real. A memória persistente é um sistema separado do snapshot e deste mapa.

## 7. Backlog técnico priorizado

### P0 — validação funcional, integridade e segurança

- [ ] CEO: abrir o site e confirmar sessão/login após PR #113; testar chat e painéis autenticados no celular.
- [ ] CEO: enviar pergunta de teste cuja resposta dependa de uma memória já gravada; confirmar que o Gerente-Geral da aplicação recupera o conteúdo correto sem inventar fatos.
- [ ] Engenharia: revisar sizing, taxa, spread e slippage no fluxo proposta → paper trade → fechamento → PnL, procurando dupla contagem e divergência de unidade.
- [ ] CEO/engenharia: validar PR #112 com proposta válida quando surgir oportunidade apropriada. Não fabricar trade nem abrir simulação sem necessidade; segunda tentativa deve ser rejeitada por uso único.
- [ ] CEO: conferir Radar e fluxo guiado na interface real; reportar erro/print se algo não aparecer.
- [ ] Engenharia: testar gates de dados vencidos, indisponíveis, inconsistentes, candle aberto, preço fora da faixa e divergência de fonte.
- [ ] CEO: exportar backup do painel antes de qualquer sincronização; comparar snapshot local e remoto, confirmar contagem/revisão, recarregar e validar novamente. Não substituir snapshot sem backup.
- [ ] Engenharia: teste ponta a ponta controlado envolvendo sessão, Neon, provedor de IA, sete papéis, persistência do forecast e auditoria. Não usar ordem real.
- [ ] Engenharia: fazer varredura histórica de segredos do repositório público e orientar rotação somente se algum segredo real for encontrado; não exibir valores no relatório.

### P1 — inteligência e evidência estatística

- [x] Macro & Notícias: baseline concluído na PR #127; BCB SGS (Selic, USD/BRL, IBC-Br), RSS institucional BCB/Fed/BCE, timestamps/frescor e contexto enviado aos sete papéis. Limites documentados: sem cobertura mundial de imprensa, séries macro quantitativas globais ou sentimento calibrado.
- [x] Calendário: Copom/BCB, FOMC e BLS integrados com fonte, horário/fuso e impacto heurístico identificado; corrigida a reunião de estratégia do FOMC em outubro/2027 para não ser tratada como decisão de juros. Manutenção de agenda continua sendo rotina, não pendência de implementação.
- [ ] Volume & Liquidez: distinguir volume de candle, tick volume, negócios executados, spread e profundidade; só afirmar fluxo/agressão/absorção se a fonte realmente oferecer dados adequados.
- [ ] Analista Técnico: confrontar estrutura OHLCV com indicadores e explicitar conflitos, pivôs não confirmados e rompimentos falsos.
- [ ] Definir avaliação por ativo, timeframe, regime, fonte e provedor; manter amostras de treino e avaliação separadas.
- [ ] Não usar as seis previsões atuais como evidência de acurácia; aguardar amostra madura e intervalos de confiança.
- [ ] Radar: garantir que só mostre candidatos com dados frescos e gates aprovados; registrar motivo por símbolo quando indisponível.

### P2 — produto, documentação e operação

- [x] Reconciliar `ROADMAP.md` com o produto Central atual e separar/arquivar roadmap do bot legado (PRs #150–#151; legado preservado em `docs/LEGACY_ROADMAP_2026-07.md`).
- [x] Reconciliar `docs/CEO_ACTIONS_PENDING.md`, issue #29 e README com o estado técnico e as pendências manuais do CEO (reconciliações documentais até PR #172; revisar novamente após cada mudança relevante).
- [x] PR #111 encerrada sem merge como redundante após verificação do main.
- [ ] Medir latência Render Oregon ↔ Neon São Paulo e avaliar impacto; não migrar região sem evidência e aprovação.
- [ ] Melhorar fluxo guiado e UX mobile sem remover recursos existentes.
- [ ] Revisar e documentar isolamento do bot legado; nunca executar `main.py`, `executor.py` ou `crypto_bot.service` como parte da Central.
- [ ] Confirmar backups e procedimento de restauração do Neon; não presumir que retenção/branching substituem backup testado.
- [ ] Revisar limites de rate limit, fallback, quotas gratuitas e comportamento quando todos os provedores falham.
- [ ] Avaliar observabilidade/alertas sem serviço pago e sem prometer disponibilidade 24/7.

### P3 — integrações e futuro

- [ ] Validar ponte MT5 read-only quando o CEO configurar Windows/terminal.
- [ ] Manter IQ Option/Quotex via CSV até API oficial permitida e economicamente viável ser comprovada.
- [ ] Avaliar integrações adicionais somente com API oficial, custo R$ 0, dados verificáveis e privilégio mínimo.
- [ ] Backtests mais robustos, walk-forward e avaliação fora da amostra; a estratégia didática SMA20/SMA50 não é estratégia validada.
- [ ] Execução real somente em projeto futuro separado, com issue #34 como checklist inicial, revisão independente, testes sandbox, kill switch, reconciliação e autorização explícita do CEO. Não iniciar nem habilitar agora.
- [ ] Pagamentos/Pix somente depois que o núcleo estiver funcional; não iniciar agora.

## 8. Pendências do CEO

- [ ] Testar sessão, chat, memória e painéis no site, sem enviar credenciais ao ChatGPT.
- [ ] Testar Radar/fluxo guiado e compartilhar apenas resultado, mensagem de erro ou captura sem segredos.
- [ ] Fazer backup/exportação antes de validar sincronização do snapshot local com Neon.
- [ ] Configurar Easy Git e validar Obsidian Android ↔ GitHub; sincronização ainda não confirmada.
- [ ] MT5 é opcional e depende do PC Windows, terminal e configuração local.
- [ ] Binance privado: consultar suporte oficial sobre HTTP 451, se quiser acesso; nunca contornar bloqueio.
- [ ] IQ Option/Quotex: exportar CSV da própria plataforma apenas quando desejar analisar esses dados.

## 9. Regras de segurança para o trabalho técnico

- Não contratar serviços, mudar plano, adicionar cartão, aceitar cobrança ou alterar região sem autorização expressa.
- Não executar ordens financeiras reais; não habilitar permissões de negociação, saque, transferência ou margem.
- Não ler, copiar, imprimir ou solicitar segredos no chat.
- Não executar código legado da raiz como se fosse o backend da Central.
- Não alterar dados de produção para “testar”; usar testes isolados ou dados de demonstração.
- Não apagar, recriar ou migrar tabelas/snapshots sem backup e autorização.
- Mudanças de código devem ocorrer em branch/PR isolada, com diff revisado, testes, CI e deploy confirmado.
- A aprovação administrativa registrada no painel não é autorização técnica para enviar ordem.
- Se fonte ou provedor falhar, sinalizar indisponibilidade; não fabricar dados nem fazer fallback silencioso.




## Registro de trabalho — sessão 29/12/2026

- Mapa consultado antes de iniciar o trabalho; a fonte oficial é este arquivo.
- Branch de produto criada: `feat/dashboard-appearance-preferences` no repositório da aplicação.
- PR #115 integrada: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/115
- Commit integrado na main: `91ab4abe7a5d7185b0d852d935d4f6c599d4ca1b`.
- Entregas em revisão: tema claro/escuro, quatro cores de destaque (azul, violeta, verde-azulado e âmbar), preferência salva no navegador e separada da sincronização Neon; atualização das informações de capacidade dos provedores e plataformas; correção do aviso genérico de corretoras desconectadas; testes estáticos adicionados.
- CI run `52628251020` passou (355 testes). PR #115 foi squash-merged. Render deploy `dep-dcq3alnlot8c73ev416g` está `live`; logs confirmam startup completo, `HEAD /` 200, `GET /` 200 e `/health` 200. A preferência visual ainda precisa de validação manual do CEO no navegador.
- Não houve alteração em dados do Neon, credenciais, configuração de corretoras ou execução financeira.
- Validação do deploy do catálogo: Render `dep-dcq3hj0473hc739nd2s0` ficou `live`; logs confirmam `GET /` 200 e `/health` 200 após o restart. Não houve alteração em dados operacionais ou credenciais.
- PR #118 integrada: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/118 — CI run `52631087008` passou. Merge commit `b028a801200f3fcc800cfbe2f788cec130cf6813`. Acrescenta painel de última execução persistida dos sete papéis, mostrando status, provedor, modelo, latência e fallback; usa somente GET autenticado do diário e explicita que não é monitoramento em tempo real. Deploy Render `dep-dcq3hj0473hc739nd2s0` foi validado `live`, com `GET /` 200 e `/health` 200. A validação manual de tema no navegador do CEO ainda está pendente.
- PR #119 foi fechada sem merge porque sua base ficou desatualizada após a integração da PR #118. Correção reaplicada sobre o HEAD atual em PR #120: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/120 — branch `fix/manual-csv-shortcuts-rebased`, HEAD `9ea4c89cdf51be19c09cb39298af00fecd1c5599`. CI run `52631472764` estava `queued` na última consulta. A correção faz os atalhos IQ Option/Quotex selecionarem a origem CSV correspondente.


- PR #116 integrada: https://github.com/gs176814-sudo/-central-de-inteligencias/pull/116 — CI run `52628711172` passou; squash merge commit `82bece598f5a44ddf9533032d5b85c60227b0b64`. Adiciona página Central de Corretoras, cartões para Binance Spot/Futures/Options/Margin, MT5, IQ Option e Quotex, com status por capacidade e links aos painéis existentes. Não cria novas integrações nem libera operações. Render deploy `dep-dcq3c3flot8c73ev8iig` iniciou; aguardar status live e health checks.

- Próxima etapa depois da validação: Central de Corretoras como área de produto e reorganização do dashboard; em paralelo, desenhar o painel de sete agentes com estados reais do runtime. Não exibir status decorativo.

## 11. Auditoria de produto, interface e experiência do CEO — ampliada em 29/12/2026

Esta seção compara o que o usuário já pediu, o que a interface atual realmente apresenta e o que ainda falta. Não confundir responsividade básica com redesign completo, nem painel de cadastro com integração operacional.

### Requisitos explícitos recuperados das conversas

- O CEO não gostou do design atual e pediu mudança de design e inclusão de corretoras/plataformas.
- Dashboard profissional, com o chat do Gerente-Geral na tela inicial.
- Área visual que mostre os sete agentes, com estados e atividade, não apenas texto descrevendo os grupos.
- Gráficos e painéis operacionais mais claros.
- Navegação e organização dos módulos melhores.
- Uso adequado em celular e computador.
- Tema claro e possibilidade de mudar cores fazem parte dos itens que o CEO acabou de apontar como ausentes e devem entrar no escopo de redesign.
- Manter a Central como plataforma de inteligência de mercado/trading, não transformá-la em chatbot genérico.
- Corretoras/plataformas-alvo mencionadas: Binance Spot, Futures, Options e Margin; MetaTrader 5; IQ Option; Quotex; avaliar outras integrações oficiais viáveis.
- Distinguir sempre: seleção visual da plataforma, feed de dados, leitura de conta, paper trading e execução real. Um item em um menu não significa integração completa.
- Execução real continua proibida nesta fase. O desejo futuro de automação só poderá ser avaliado depois de segurança, validação e autorização expressa.

### Requisitos históricos adicionais recuperados das conversas

- O produto deve ser um sistema funcional de colaboração e gestão de inteligências, não apenas um dashboard visual ou chatbot: backend, banco, agentes, histórico, segurança, auditoria, aprovações e expansão.
- Módulos explicitamente pedidos ao longo do projeto: painel executivo; cadastro, gestão e distribuição de agentes; comunicação entre agentes; debates e contraposições; memória compartilhada; projetos; atividades/tarefas; aprovações; relatórios; histórico de decisões; integrações externas; inteligência de mercado; gestão financeira e operacional.
- O CEO deve poder comparar análises, visualizar divergências, exigir contrapontos e receber consolidação com justificativas; não basta mostrar respostas isoladas.
- A arquitetura original deveria operar pelo navegador em computador e celular, com experiência intuitiva e profissional, evitando exigir terminal ou instalações para o uso comum. A ponte MT5 atual depende de Windows/terminal e, portanto, é uma exceção técnica que precisa ser tratada como opcional ou substituída futuramente por uma integração browser/cloud oficial permitida.
- Modelos inicialmente mencionados pelo CEO incluíam Gemini, Claude e outros; o produto atual tem roteamento técnico por provedores específicos. Não declarar Claude integrado sem implementação e teste reais.
- A exigência de orçamento R$ 0,00, sem cartão, plano pago ou serviço pago, permanece obrigatória.
- Operações externas e financeiras exigem aprovação específica do CEO. A fase atual permanece sem execução financeira real, mesmo que o conceito futuro preveja operações preparadas para aprovação.

### Auditoria do escopo funcional além do trading

| Capacidade do produto | Estado observado | Lacuna a fechar |
|---|---|---|
| Gestão e distribuição de agentes | Cadastro local e ciclo determinístico de sete papéis existem | Painel único de gestão, distribuição, saúde e execução real por papel; separar agentes de cadastro manual |
| Comunicação entre agentes | Orquestração transmite contexto estruturado no ciclo | Não há evidência de sala de debate persistente ou troca livre entre agentes; desenhar debate controlado, com rastreabilidade e limites |
| Debates e contraposições | Revisor Cético e síntese exercem contraponto no workflow | Mostrar divergências e evidências em formato executivo; não expor chain-of-thought |
| Comparação de análises | Comparação entre leituras pode ocorrer no relatório consolidado | Falta uma tela/visão dedicada para comparar pareceres, cenários, fontes, confiança e invalidação |
| Memória compartilhada | Memória persistente da aplicação no Neon e notas locais | Testar recuperação real no chat, governança, origem, versão e separação de memórias |
| Projetos e tarefas | CRUD local e snapshot persistido existem | Verificar fluxo completo, atribuição a agentes, estados, dependências, execução e histórico |
| Aprovações | Aprovações locais genéricas e aprovação de proposta de trading existem | Unificar aprovações por escopo/risco, mantendo separação entre tarefas internas e propostas financeiras |
| Relatórios e histórico de decisões | Chat, forecasts, propostas e trilha de auditoria existem | Relatório executivo exportável, timeline consolidada e comparação de decisões versus resultado |
| Gestão financeira e operacional | Paper trading e sizing parcial existem | Falta painel de risco consolidado, exposição por plataforma, custos, limites, orçamento de operação e reconciliação simulada |
| Integrações externas | Algumas fontes de mercado e provedores estão conectados | Catálogo, saúde, permissões, limites, cobertura e monitoramento de cada integração |

### Estado visual comprovado no código atual

| Requisito | Estado encontrado | Conclusão |
|---|---|---|
| Tema claro | PR #115 adicionou seletor claro/escuro e tokens de aparência | Implementado no código; validação visual pelo CEO pendente |
| Tema escuro | PR #115 adicionou seletor claro/escuro | Implementado no código; validação visual pendente |
| Troca de cor/acento | PR #115 oferece quatro cores de destaque | Implementado no código; validação visual pendente |
| Preferência de aparência persistente | PR #115 persiste preferências no navegador | Implementado no código; validar após recarga posteriormente |
| Dashboard profissional | Há cards, tabelas, avisos e painéis funcionais, mas o visual é uma interface técnica simples | Existe base; redesign solicitado pendente |
| Página inicial e Gerente-Geral | PR #163 define Visão Geral como página inicial e mantém Gerente-Geral no menu com atalho destacado | Navegação inicial implementada; incorporar melhor o chat do Gerente-Geral à Visão Geral ainda pendente |
| Área visual dos sete agentes | PR #118 mostra estado individual da última execução persistida, provedor, modelo e latência | Implementado; não é monitoramento em tempo real; validação visual pendente |
| Cadastro de agentes | Tela separada permite cadastro manual; texto alerta que cadastro não significa integração | Não confundir com painel de agentes reais |
| Navegação | Menu lateral desktop; em telas menores vira faixa horizontal rolável | Funcional, mas precisa redesign e validação mobile |
| Responsividade | CSS tem breakpoints 900px e 560px | Existe responsividade básica; não comprova boa experiência completa em todos os aparelhos |
| Gráficos | Gráfico OHLCV de candles existe na área de análise | Implementado; falta integrar em painel executivo mais claro |
| Configurações de interface | PR #115 adiciona preferências de tema/acento persistidas; página Dados e Limites mantém controles técnicos | Preferências visuais implementadas; validar persistência e experiência visual no navegador |

### Estado real das corretoras e modalidades na interface

- PR #149 tornou Binance Spot a fonte padrão explícita em análise/agentes; `source=auto` permanece opt-in legado. MT5/CSV explicitamente selecionados não fazem fallback silencioso para Binance. A lacuna restante é unificar a seleção explícita de plataforma/mercado/ativo/timeframe no fluxo guiado, proposta e paper trade; o fluxo operacional continua limitado ao Spot validado.


O seletor do fluxo guiado no código atual habilita somente Binance Spot. MetaTrader 5 e IQ Option/Quotex aparecem desabilitados no seletor guiado, embora existam painéis separados para status MT5 e importação CSV. Futures, Options e Cross Margin têm painéis de contexto próprios, mas as opções correspondentes estão desabilitadas no seletor da análise guiada. Isso é uma diferença relevante entre ter endpoints/painéis isolados e oferecer uma operação multi-plataforma integrada.

| Plataforma/modalidade | Presença atual na interface | Capacidade comprovada | Trabalho faltante |
|---|---|---|---|
| Binance Spot | Selecionável no fluxo guiado e área de mercado | Dados públicos, análise multiagente e paper trading Spot long-only; leitura de conta privada bloqueada/condicional | Consolidar seleção da fonte, status de conexão, cobertura e experiência operacional |
| Binance USD-M Futures | Painel de contexto público; modalidade guiada desabilitada | Funding, basis e open interest em leitura pública | Integrar feed, modo, análise, risco e simulação próprios antes de liberar seleção guiada |
| Binance Options | Painel de cadeia/Greeks; modalidade guiada desabilitada | Dados públicos selecionados, sem payoff/ordens | Modelo de payoff, expiração, custos, risco e paper trading específico |
| Binance Cross Margin | Painel de contexto; modalidade guiada desabilitada | Elegibilidade/índice com chave MARKET_DATA | Somente evoluir se leitura adicional autorizada estiver disponível; modelar juros, dívida e margem antes de qualquer simulação |
| MetaTrader 5 | Painel de status da ponte; opção guiada desabilitada | Bridge local read-only para candles fechados e bid/ask | Ativação pelo CEO, feed validado, seletor guiado, mapeamento de símbolos/timeframes e teste end-to-end |
| IQ Option | Seletor de origem CSV em painel separado; opção guiada desabilitada | Importação manual de candles CSV | UX de fonte, validação, histórico, payout/expiração/liquidação e modelo específico antes de qualquer proposta |
| Quotex | Seletor de origem CSV em painel separado; opção guiada desabilitada | Importação manual de candles CSV | Mesmos gates; não automatizar conta nem contornar regras da plataforma |
| Outras corretoras | Não há catálogo ou seletor de corretoras adicionais | Não avaliado | Criar matriz de candidatos e só adicionar após API oficial, custo zero, permissões, cobertura, termos e testes |

### Redesign — escopo mínimo a construir

1. **Sistema visual:** criar tokens de tema e paletas; oferecer tema claro, escuro e preferência de cor/acento. Garantir contraste, legibilidade, estados de erro/alerta e gráficos coerentes. Persistir a preferência do usuário sem tocar em dados de trading.
2. **Dashboard inicial:** manter o Gerente-Geral acessível na primeira tela; organizar resumo do mercado, status das fontes, alertas, risco, propostas, paper trades e atividade. Não inventar métricas quando dados não existem.
3. **Painel dos sete agentes:** sete cartões/indicadores individuais com nome, papel, provedor/modelo efetivo, estado (aguardando, executando, concluído, falhou), latência e último resultado permitido. Exibir dependências entre os dois grupos e o Gerente-Geral. Não revelar chain-of-thought ou conteúdo interno privado; mostrar resumo auditável e motivo de indisponibilidade.
4. **Central de corretoras:** catálogo único com cartões e status por plataforma/mercado: não configurado, aguardando ponte/CSV, somente leitura, dados disponíveis, indisponível ou não suportado. Diferenciar Spot, margem, futuros, opções e instrumentos específicos.
5. **Fluxo guiado:** a plataforma escolhida determina apenas os mercados realmente validados. Não deixar opção visualmente selecionável se o backend não suporta a sequência completa; explicar por que está bloqueada.
6. **Painéis de mercado:** gráficos, timeframe, fonte, timestamp, frescor, spread, volume e profundidade quando disponíveis; mostrar claramente quando dados são parciais ou indisponíveis.
7. **Operações:** propostas, aprovações, paper trading, sizing, custos, PnL líquido, exposição, drawdown e auditoria em uma visão coerente; nunca misturar conta real com carteira simulada.
8. **Navegação:** reorganizar por áreas do produto: Visão Geral, Mercado, Corretoras, Equipe de IA, Estratégias/Backtest, Operações/Paper Trading, Histórico/Auditoria e Configurações. Evitar duplicidade entre Cadastro de Agentes e Equipe de IA.
9. **Mobile e desktop:** navegação apropriada a toque, tabelas com alternativas responsivas, cards sem overflow, formulários legíveis, gráfico utilizável e ações críticas com confirmação/feedback.
10. **Acessibilidade:** contraste, foco visível, navegação por teclado, labels, estados acessíveis e não depender apenas de cor para comunicar status.

### Backlog adicional de produto/UX

**Atualização:** PR #115 implementou tema/acento; PR #116 criou Central de Corretoras; PR #118 implementou painel dos sete papéis; PR #120 corrigiu atalhos CSV. Essas entregas não encerram o redesign completo nem a validação mobile/desktop.

#### P0 — requisito de produto e definição

- [x] Formalizar arquitetura de informação e mapa de telas (`docs/INFORMATION_ARCHITECTURE.md`, PR #150).
- [x] Inventariar páginas/rotas e reconciliar requisitos históricos de interface e plataformas (PRs #151–#152; inventário estático das 12 páginas/rotas).
- [ ] Definir o catálogo de corretoras/plataformas e a matriz de capacidade por mercado: dados, conta, análise, paper e execução (execução continua bloqueada).
- [ ] Não liberar no fluxo guiado opções cujo caminho de dados/análise/risco/paper ainda não esteja validado.

#### P1 — experiência e interface

- [ ] Redesenhar o dashboard com aparência profissional, hierarquia visual clara e chat do Gerente-Geral em destaque na tela inicial.
- [x] Implementar tema claro/escuro, quatro cores de destaque e persistência (PR #115; validação visual pendente).
- [x] Criar painel dos sete papéis com dados da última execução persistida, provedor, modelo e latência (PR #118; não é monitoramento em tempo real; validação visual pendente).
- [x] Criar página Central de Corretoras com capacidades e status por plataforma (PR #116; não representa integração nova).
- [ ] Reorganizar navegação e eliminar duplicidade/confusão entre equipe de IA, cadastro de agentes, memória e tarefas.
- [ ] Revisar responsividade real em Android e desktop, com testes de navegação, gráficos, formulários e tabelas.
- [ ] Unificar o contexto de seleção de corretora, mercado, ativo e timeframe entre radar, análise, proposta e paper trade.

#### P2 — expansão multi-plataforma

- [ ] Binance Futures: análise e paper trading próprios, somente após integrar dados e controles.
- [ ] Binance Options: payoff, risco, expiração, custos e simulação específicos.
- [ ] Binance Margin: avaliar dados de conta/juros/exposição permitidos; não liberar operação sem controles completos.
- [ ] MT5: concluir ativação da ponte local e integrar a seleção no fluxo guiado.
- [x] Corrigir atalhos IQ Option/Quotex para abrir importação CSV com origem pré-selecionada (PR #120). [ ] Validar UX depois; manter bloqueio de sinal acionável sem payout, expiração e liquidação.
- [ ] Avaliar outras corretoras por API oficial, disponibilidade no Brasil, mercados, custo e limites gratuitos.

## 12. Critérios de aceite do redesign e do catálogo de corretoras

Uma entrega de interface só pode ser marcada concluída após:
- [ ] Tema claro e escuro alternáveis e legíveis.
- [ ] Cor/acento alterável e preferência preservada após recarregar.
- [ ] Dashboard inicial apresenta Gerente-Geral, status de mercado e resumo operacional com dados reais ou estados vazios explícitos.
- [ ] Sete agentes identificados individualmente, com status vindo do runtime real, não dados decorativos.
- [ ] Catálogo mostra plataformas/mercados e seus níveis de integração verdadeiros.
- [ ] Nenhum mercado não suportado pode ser selecionado como se estivesse pronto.
- [ ] Navegação e formulários testados em largura mobile e desktop.
- [ ] Contraste, foco, mensagens de erro e estados de carregamento validados.
- [ ] Testes automatizados para preferências visuais e seleção de plataforma.
- [ ] CEO valida visualmente a experiência final no celular e no PC.

Uma integração de corretora só pode ser marcada concluída após documentação/API oficial revisada, fonte e timestamps, mapeamento de instrumentos, limites e termos, testes de falha, análise, risco, simulação, auditoria e validação funcional. Um cartão no dashboard ou uma opção no select não é integração.


## 10. Protocolo de manutenção do mapa

1. No início de cada sessão técnica, consultar este arquivo no GitHub e verificar HEAD/PRs atuais.
2. Revalidar estado por GitHub, CI, Render, Neon e testes pertinentes.
3. Mapear dependências e riscos antes de alterar código.
4. Implementar em branch/PR isolada; preservar dados e configurações.
5. Rodar testes pertinentes e revisar diff.
6. Integrar com CI aprovado e critérios de segurança satisfeitos.
7. Confirmar deploy live, health checks e logs.
8. Separar validação técnica de validação funcional do CEO.
9. Atualizar este mapa com evidências, links, hashes, contagens e pendências.
10. Nunca marcar [x] apenas por intenção, código escrito ou deploy iniciado.

**Regra de ouro:** este mapa é a bússola de engenharia do ChatGPT. A memória da aplicação é outro sistema, com outro destinatário e outra finalidade.

## 14. Inventário oficial de testes e política para evitar repetição

**Última reconciliação:** 30/12/2026, após merge da PR #173.
**Base de código:** 70075de2f38e262340c7b9ecb70df3f694613528.
**Suíte automatizada:** 35 módulos tests/test_*.py; CI confirmou 418 testes aprovados no commit integrado.
**Comando oficial do CI:**

~~~bash
python -m unittest discover -s tests -p "test_*.py" -v
~~~

Workflow: .github/workflows/central-tests.yml — Python 3.12. Após PR #177, os gatilhos usam filtros de caminho: mudanças em código, testes, dependências, arquivos de build ou no próprio workflow executam a suíte; alterações exclusivamente documentais não. workflow_dispatch permanece disponível para uma execução completa deliberada. Verificação: a cópia pública do mapa no commit `0fbf8f27c918c5db2a1361155ef940f234543eb8` alterou somente documentação e não gerou execução Python após o filtro.

### Catálogo de todos os módulos de teste

| Módulo | Cobertura principal | Quando executar isoladamente |
|---|---|---|
| test_agent_runtime.py | Execução dos agentes, payloads, limites/fallback de provedores e gates da análise | Runtime, coordenação ou regras de chamada dos modelos |
| test_agent_validation.py | Auditoria determinística dos dados, validação independente, divergências e gates | Validadores ou critérios de aprovação |
| test_ai_providers.py | Registro/roteamento de provedores, normalização de respostas e proteção de segredos | Adaptadores, modelos, provedores ou parser de respostas |
| test_analysis_workflow.py | Fluxo integrado dos sete papéis, macro, notícias e livro | Sequência de análise ou síntese multiagente |
| test_anomaly_alerts.py | Alertas de anomalia e acionamento por estado crítico | Alertas, monitoramento ou circuitos de despertar |
| test_assistant_memory.py | Memória persistente, versões, eventos append-only, isolamento e API autenticada | Memória, versionamento ou contexto persistido |
| test_attribution.py | Atribuição de resultados, direção, calibração e métricas por grupo | Atribuição, placar ou avaliação de contribuições |
| test_backtesting.py | Backtest, custos, candles, walk-forward e separação treino/teste | Motor de backtest, janelas ou premissas |
| test_binance_account.py | Consulta read-only de conta Spot, sanitização e respostas de erro | Conector de conta Binance |
| test_binance_futures.py | Contexto público de Futures, funding, basis e open interest | Feed ou parser de Futures |
| test_binance_margin.py | Elegibilidade Cross Margin e contexto de mercado | Conector/contexto de Margin |
| test_binance_options.py | Cadeia pública de opções, IV, Greeks e degradação parcial | Catálogo ou cálculos de contexto Options |
| test_central_core.py | Registro de conectores, aprovação com escopo exato e bloqueio de execução real | Núcleo, permissões ou ciclo de aprovação |
| test_central_store.py | Persistência, CRUD, snapshot, auditoria, concorrência, sessão, previsões e estado operacional | Banco, store, schema, transações ou persistência |
| test_central_web.py | Estrutura da interface, preferências, navegação e contratos estáticos | HTML/CSS/JS, navegação ou interface |
| test_circuit_breakers.py | Limites de perda, drawdown, sequência de perdas e bloqueios | Circuit breakers ou risco operacional |
| test_economic_calendar.py | Parsing de calendário, fusos, eventos e fontes oficiais | Calendário econômico ou parsing ICS |
| test_forecast_evaluation.py | Maturidade dos horizontes, retornos, acertos e estatísticas por amostra | Avaliação de previsões ou cálculo estatístico |
| test_forecast_journal.py | Persistência de previsão, origem, proveniência e bloqueios de proposta | Diário de previsões e criação de propostas |
| test_gate_alert.py | Gatilhos de alerta, direção e registro de eventos | Gates e alertas de sinal |
| test_global_news.py | Parsing RSS/Atom, limites e fontes parciais de notícias | Feeds ou agregação de notícias |
| test_learning_engine.py | Observações, resolução de resultados e feedback por fonte/horizonte | Aprendizado, feedback ou estatísticas de observações |
| test_log_format.py | Formatação de logs e níveis de ruído HTTP | Configuração e formatação de logging |
| test_macro_intelligence.py | Séries oficiais BCB, IBC-Br, timestamps e dados macro parciais | Indicadores macro ou adaptadores BCB |
| test_manager_chat.py | Persistência, isolamento de conversas, autenticação e validação do chat | Chat do Gerente-Geral ou armazenamento de mensagens |
| test_manual_market_data.py | Parsing CSV, timezone, OHLC, espaçamento e frescor | Importação manual e validação de candles |
| test_market_api.py | Endpoints de mercado, autenticação, fontes explícitas, previsões e propostas | Rotas de mercado, contratos API ou seleção de fonte |
| test_market_intelligence.py | Candles, indicadores, estrutura de preço, OHLCV e fetch Spot | Pipeline de inteligência técnica ou dados Spot |
| test_mt5_bridge.py | Ponte MT5 read-only, candles fechados e token separado | Ponte local MT5 ou contrato de snapshots |
| test_order_book.py | Spread, profundidade, desequilíbrio, microprice e integridade do livro | Livro de ofertas e métricas de liquidez |
| test_paper_risk_api.py | API de sizing simulado, premissas, spread e bloqueio por perda | API de risco/paper sizing |
| test_paper_trading.py | Ciclo paper trade, custos, slippage, fechamento, monitor e idempotência | Ciclo de simulação, liquidação ou monitoramento |
| test_risk_engine.py | Dimensionamento, limites de exposição, perda e recompensa líquida | Fórmulas ou limites do motor de risco |
| test_sizing.py | Multiplicadores de tamanho, drawdown e limites de posição | Regras de ajuste de quantidade |
| test_take_profit.py | Venda de saída, notional mínimo, rejeições e saúde da execução | Take-profit e tratamento de rejeição da corretora |

### Matriz de seleção: qual teste rodar primeiro

| Tipo de alteração | Testes focados mínimos |
|---|---|
| Runtime de agentes/provedores | test_agent_runtime, test_ai_providers, test_agent_validation; incluir test_analysis_workflow se alterar coordenação |
| Chat/memória | test_manager_chat, test_assistant_memory, test_central_store |
| Banco, schema, store, concorrência | test_central_store e testes de API do recurso alterado |
| API de mercado/fonte de dados | test_market_api, test_market_intelligence e módulo específico da plataforma |
| Binance Spot/livro | test_market_intelligence, test_order_book, test_market_api; test_binance_account só se o conector de conta mudar |
| Futures/Margin/Options | módulo da modalidade alterada e test_market_api se a rota mudar |
| MT5/CSV | test_mt5_bridge ou test_manual_market_data; incluir test_market_api quando integrar o fluxo |
| Macro/notícias/calendário | test_macro_intelligence, test_global_news ou test_economic_calendar; incluir test_analysis_workflow se mudar o contexto dos agentes |
| Backtest/previsões | test_backtesting, test_forecast_evaluation, test_forecast_journal; incluir test_market_api/test_central_store se mudar persistência/rota |
| Risco/paper trading | test_risk_engine, test_sizing, test_paper_risk_api, test_paper_trading; incluir test_circuit_breakers ou test_take_profit conforme o componente |
| HTML/CSS/JS/navegação | test_central_web; incluir test_market_api só se o contrato/API também mudar |
| Núcleo/aprovações/permissões | test_central_core, test_central_store, test_market_api e testes do fluxo afetado |

Comandos focados:

~~~bash
python -m unittest tests.test_market_api -v
python -m unittest tests.test_central_store tests.test_market_api -v
~~~

### Política obrigatória de execução — não repetir sem motivo

1. **Antes de alterar código:** consultar este inventário e localizar o teste existente que já cobre o comportamento. Não criar teste equivalente sem demonstrar uma lacuna.
2. **Durante a alteração:** executar primeiro somente os módulos diretamente afetados. Se falhar, corrigir e repetir o teste afetado; não rodar a suíte inteira a cada edição pequena.
3. **Na PR:** usar o CI automático como execução da suíte completa. Não disparar manualmente o mesmo comando no mesmo SHA se o CI já concluiu com sucesso.
4. **Após merge:** usar o CI do commit integrado como confirmação final. Repetir somente se houver novo commit, falha, cancelamento, flaky test comprovado ou mudança relevante de dependência/infraestrutura.
5. **Alterações transversais:** executar testes focados durante o trabalho e uma única suíte completa no marco de integração. Mudanças em schema, autenticação, roteamento de provedores, contratos compartilhados ou dependências exigem revisão mais ampla.
6. **Teste já aprovado:** registrar SHA, módulo/comando, resultado, quantidade, data e link do CI. Reutilizar essa evidência enquanto o código testado não mudar.
7. **Não confundir evidências:** CI aprovado comprova testes automatizados; deploy live comprova publicação; /health 200 comprova disponibilidade HTTP básica. Nenhum deles substitui teste funcional visual/E2E.
8. **Testes do CEO:** login, mobile/desktop, chat real, recuperação de memória e sincronização do cofre permanecem adiados conforme instrução do CEO. Não simular nem marcar como aprovados.
9. **Testes financeiros reais:** não executar. Paper trading é simulação e não autoriza ordens reais.

### Registro de evidências — baseline atual

| Referência | Commit | Resultado | Uso |
|---|---|---|---|
| CI PR #173 — run 52749070033 | 986a88f202463cb70f144d1bf8cad87ffbbf9ce4 | 418 testes aprovados | Suíte completa antes do merge |
| CI após merge — run 52749377591 | 70075de2f38e262340c7b9ecb70df3f694613528 | 418 testes aprovados | Baseline oficial da main após integração |
| PR #173 | Merge 70075de2f38e262340c7b9ecb70df3f694613528 | Integrada | Cursor persistente da avaliação de previsões e proteção contra atualização concorrente |
| CI PR #174 — run 52750051296 | fef3ffc07253adc23c14fbf28af458e979d3af8f | 419 testes aprovados | Chat do Gerente-Geral incorporado à Visão Geral |
| CI PR #175 inicial — run 52750627109 | 318027724e620c5dbc8d55a155d956418d3e0530 | 420 testes; uma falha na asserção estática | Falha do teste de texto, corrigida sem alterar runtime |
| CI PR #175 corrigido — run 52750984426 | b3110065eede728f5368b8f5dcb833d3d0a43661 | 420 testes aprovados | Painéis agrupados por grupo real do runtime |
| PR #175 | Merge 687bb8f31a3498b1a2919621c9a32bc8d06568be | Integrada | Agrupamento dos cartões por Grupo 1, Grupo 2 e Gerência-Geral |
| CI pós-merge PR #175 — run 52751197682 | 687bb8f31a3498b1a2919621c9a32bc8d06568be | 420 testes aprovados | Baseline da main após integração dos painéis agrupados |
| CI PR #176 — run 52751342980 | f4f07f72a01a3df880f849a4f2d9a0f8d4492f6e | 421 testes aprovados | Reorganização da página Inteligência de Mercado |
| PR #176 | Merge c2a5f12820467ca36fe5e8439484c17ab85e5ad6 | Integrada | Navegação por Mercado, Derivativos, Fontes, Estudo, Contexto e Conta |
| CI pós-merge PR #176 — run 52751576590 | c2a5f12820467ca36fe5e8439484c17ab85e5ad6 | 421 testes aprovados | Baseline da main após reorganização de Mercado |
| CI docs-only antes dos filtros — run 52751619537 | 6784f17ab6c63bd1bc17e9f96e6b202e0950d57b | 421 testes aprovados | Execução redundante disparada por espelho documental; exemplo da execução evitada após PR #177 |
| CI PR #177 — run 52751883636 | 1a449148d89f6be191b1c3bf86d2b34576f11b69 | 421 testes aprovados | Validação do filtro por caminhos e execução manual via workflow_dispatch |
| PR #177 | Merge 1dcf383c0127220f52497b67ca05313493663f67 | Integrada | Python CI não executa em mudanças exclusivamente documentais |
| CI pós-merge PR #177 — run 52752193379 | 1dcf383c0127220f52497b67ca05313493663f67 | 421 testes aprovados | Workflow com filtros de caminho validado na main |
| CI PR #178 — run 52752273911 | 04a14c78a268ccd0d96b7d192f2df75568feccd9 | 422 testes aprovados | Navegação mobile com grupos preservados e áreas de toque maiores |

Links de evidência:
- https://github.com/gs176814-sudo/-central-de-inteligencias/actions/runs/52749070033
- https://github.com/gs176814-sudo/-central-de-inteligencias/actions/runs/52749377591
- https://github.com/gs176814-sudo/-central-de-inteligencias/pull/173

**Regra de manutenção:** novo módulo, remoção, mudança de escopo ou teste relevante deve ser registrado neste inventário no mesmo ciclo em que for implementado. Antes de criar teste novo, pesquisar por cobertura equivalente neste catálogo.
