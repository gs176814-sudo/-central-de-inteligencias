# Central de Inteligências — arquitetura de evolução

## Produto e modos

Plataforma especializada em inteligência de mercado e operação financeira multi-mercado, com dois modos:

- **Manual:** análises e sinais; o CEO decide e executa diretamente.
- **Com aprovação:** a Central propõe uma ordem; o CEO aprova o escopo exato; um conector compatível poderá executá-la após controles e testes.

A aprovação de uma ordem não autoriza outra ordem, nem alteração de quantidade, instrumento, lado, preço ou plataforma.

## Mercados e plataformas-alvo

A arquitetura admite conectores independentes para Binance (Spot, margem, futuros e opções quando suportadas), IQ Option, Quotex, MetaTrader 4/5 e futuras plataformas. Isso é um objetivo de compatibilidade, não uma afirmação de que APIs oficiais de negociação estejam disponíveis.

Cada conector deve declarar mercados suportados; leitura de dados, paper trading e execução real como capacidades separadas; uso de API oficial; origem, horário e qualidade dos dados; restrições regionais, contratuais e regulatórias; e estado operacional.

Conectores não oficiais, scraping, automação de navegador e engenharia reversa não serão tratados como integração confiável nem ativados por padrão.

## Camadas

1. **Dados:** candles, trades, livro, funding, open interest, volatilidade, payout e eventos, sempre com fonte e timestamp.
2. **Inteligência:** agentes especializados em tendência, estrutura, volume/liquidez, macro, notícias, volatilidade e contestação.
3. **Motor de decisão:** combina evidências e apresenta cenários, probabilidades calibradas, invalidação e incerteza. Não envia ordens.
4. **Risco:** veto independente; valida exposição, alavancagem, margem, perdas, liquidez, spread, custos, limites e circuit breakers.
5. **Aprovação:** autorização do CEO vinculada ao hash e ao escopo exato de uma ordem, com validade e uso único.
6. **Execução:** adaptador específico por plataforma; inicia desabilitado e só é habilitado após validação técnica, legal e operacional.
7. **Auditoria:** registro de dados utilizados, versões, análises, decisão, aprovação, ordem, resposta da plataforma e resultado.

## Segurança e estado atual

- Nenhuma chave, segredo ou token pode ser armazenado no frontend ou em arquivos versionados.
- O repositório é público; segredos já publicados devem ser considerados comprometidos e rotacionados.
- Nenhum conector novo deve executar ordens reais por padrão.
- A camada inicial de aprovação em central/approval.py é apenas um modelo de domínio em memória. Não é persistente, não autentica a identidade do CEO e não deve ser usada como autorização de produção.
- A interface em central/connectors.py falha de forma segura; envio real de ordens não está implementado.
- O executor legado Binance Spot permanece separado até revisão e testes específicos.

## Restrição de custo

Orçamento de desenvolvimento: R$ 0,00. Toda dependência de serviço, API, hospedagem, banco e modelo deve ser avaliada por custo, cotas, cartão exigido, limites e termos atuais. GitHub Pages, sozinho, não hospeda backend Python persistente nem mantém chaves secretas.

## Sequência de implementação

1. Inventário e testes do código legado.
2. Núcleo de domínio neutro de plataforma (modelos, conectores e aprovação).
3. Persistência, identidade do CEO, auditoria e gestão de segredos.
4. Dados de mercado e paper trading por conector, começando por APIs oficiais e leitura.
5. Interface executiva ligada a dados reais.
6. Avaliação estatística e forward testing por mercado/estratégia.
7. Revisão independente e habilitação gradual de execução, somente onde permitida.

Nenhum desempenho histórico ou resultado de backtest garante resultado futuro. Não promover estratégia a capital real sem amostra fora da amostra, custos, slippage, critérios de invalidação e limites pré-definidos.
