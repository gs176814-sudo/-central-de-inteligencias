# Escopo operacional — Macro e Notícias

**Estado:** baseline implementado e integrado ao ciclo de análise; cobertura deliberadamente delimitada.
**Princípio:** usar fontes institucionais primárias e gratuitas, preservar data/fuso/fonte e nunca converter manchete ou evento em sinal automático.

## Indicadores quantitativos

Fonte: Banco Central do Brasil, Sistema Gerenciador de Séries Temporais (SGS).

| Indicador | Código SGS | Frequência | Uso |
|---|---:|---|---|
| Meta Selic | 432 | Diária | Contexto de política monetária brasileira |
| USD/BRL — taxa de venda | 1 | Diária | Referência cambial oficial, não cotação intradiária |
| IBC-Br | 24363 | Mensal | Indicador contemporâneo de atividade econômica |

Cada série preserva data de observação, unidade, observações recentes, variação ante a observação anterior, status, erro individual e idade do dado em dias. O limite de frescor é explícito: 7 dias para séries diárias e 90 dias para a série mensal do IBC-Br; dados fora do limite são marcados como stale, não ocultados. Falha de uma série não apaga as demais. Valores futuros, inválidos, fora de ordem ou respostas malformadas são rejeitados.

## Publicações institucionais

Feeds RSS/Atom somente leitura:
- Banco Central do Brasil — atas do Copom.
- Federal Reserve — comunicados e publicações oficiais.
- Banco Central Europeu — comunicados e publicações oficiais.

Cada fonte informa status, itens publicados e horário de consulta (observed_at e fetched_at). Cada item preserva instituição, título, data publicada fornecida pela origem, resumo, URL do item e URL do feed. Falha de uma fonte não invalida as outras.

## Calendário econômico

- Copom: agenda oficial publicada pelo BCB.
- FOMC: agenda oficial publicada pelo Federal Reserve; eventos de reunião de estratégia não são tratados como decisões de taxa.
- BLS: calendário de divulgações via ICS oficial, com parsing de fuso horário e conversão para UTC.

Eventos carregam fonte, horário UTC, fuso original, URL e classificação heurística explícita. A classificação de impacto é regra editorial da Central, não classificação oficial nem previsão de volatilidade. Datas futuras podem ser provisórias e devem ser conferidas na fonte oficial.

## Integração com os agentes

O snapshot da análise inclui séries macro, publicações institucionais e próximos eventos. O contexto compacto encaminhado aos sete papéis preserva os itens mais relevantes, datas, fontes, status e limites. O papel Macro e Notícias deve separar:
1. observação macro publicada;
2. comunicado já publicado;
3. evento futuro agendado;
4. hipótese de transmissão ao ativo.

Não pode inferir causalidade ou direção de preço sem canal e evidência. Dados ausentes ou feeds indisponíveis devem ser declarados.

## Limites assumidos desta entrega

- Indicadores quantitativos: Brasil, não painel quantitativo completo de EUA, zona do euro ou China.
- Notícias: fontes institucionais primárias selecionadas; não é agregador de imprensa mundial, redes sociais ou notícias comerciais.
- Calendário: Copom, FOMC e BLS; não cobre todos os bancos centrais, estatísticas e eventos de todos os países.
- Não há análise automática de sentimento, surpresa versus consenso ou impacto causal calibrado.
- Nenhuma notícia/evento cria sinal, proposta ou ordem. Execução financeira real continua desabilitada.
- Disponibilidade depende das fontes externas gratuitas; falhas são reportadas por fonte.

## Critérios de manutenção

A capacidade deixa de ser pendência de implementação. Manutenção rotineira permanece: atualizar agendas quando as instituições publicarem revisões, preservar fontes oficiais, corrigir falhas de parsing e manter testes de integridade temporal, fuso e indisponibilidade parcial.