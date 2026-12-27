# Central de Inteligências

Plataforma executiva em evolução para organizar projetos, agentes, tarefas, memória institucional e aprovações do CEO, com backend persistente e base preparada para inteligência de mercado e trading.

## Estado atual — versão de teste

A aplicação web está publicada no Render e o backend FastAPI possui integração com PostgreSQL via `CENTRAL_DATABASE_URL`, mantendo SQLite como alternativa local.

**Importante:** a publicação da correção mais recente do PostgreSQL e a sincronização inicial dos dados locais ainda precisam ser confirmadas. Não considerar a persistência validada até concluir um teste real de gravação e leitura.

Painel: https://central-de-inteligencias-2vea.onrender.com

## O que já existe

- Painel web responsivo em português.
- Cadastro de agentes e especialidades.
- Gestão de tarefas, projetos, memória e aprovações administrativas.
- Exportação e importação de backup JSON.
- Backend FastAPI com autenticação por token Bearer.
- API para leitura e gravação de registros e snapshots.
- PostgreSQL via Neon e SQLite para desenvolvimento local.
- Trilha de auditoria e controle de concorrência de snapshots.
- Testes automatizados no GitHub Actions.
- Serviço web no Render com plano gratuito.

## O que ainda não está implementado

- Invocação automática de ChatGPT, Gemini, Claude ou outros modelos.
- Orquestração real de agentes com debates e validação cruzada.
- Dados de mercado em tempo real e motor de análise completo.
- Integrações operacionais validadas com Binance, MetaTrader, IQ Option ou Quotex.
- Paper trading integrado e avaliação histórica de estratégias.
- Execução de ordens financeiras.

O código legado de robôs e estratégias que possa existir no repositório não deve ser confundido com funcionalidades integradas e validadas da Central.

## Como testar a versão publicada

1. Acesse o painel acima.
2. Faça backup dos dados locais usando **Exportar dados** antes de qualquer sincronização.
3. Use **Conectar banco** somente quando a versão corrigida estiver publicada.
4. Quando o banco estiver vazio e o navegador oferecer enviar os dados locais, escolha essa opção apenas depois de confirmar o backup.
5. Confirme que os registros aparecem após recarregar a página e em outro dispositivo.

Nunca compartilhe o token da API, senhas ou connection strings. O token deve ser inserido somente no painel e mantido em segredo.

## Direção do produto

A Central é especializada em inteligência de mercado e trading, com dois modos:

1. **Inteligência e sinais:** análises, cenários, evidências, probabilidades, riscos e invalidações para decisão e execução manual pelo CEO.
2. **Operações sob aprovação:** preparar operações para eventual execução, sempre exigindo aprovação específica do CEO antes de qualquer ordem.

A análise deve considerar contexto macroeconômico, notícias, tendência, estrutura de preço, suportes e resistências, volume, liquidez, indicadores, psicologia do mercado e gestão de risco. A plataforma deve expor incertezas e hipóteses contrárias, sem prometer resultados.

## Plano de evolução — publicar, testar e corrigir

1. Confirmar o deploy corrigido e sincronizar os dados sem perdas.
2. Validar o CRUD e a persistência no PostgreSQL.
3. Evoluir o painel para o fluxo de inteligência de mercado.
4. Implementar o primeiro agente real e o coordenador.
5. Conectar fontes de dados de mercado somente leitura.
6. Criar análises, alertas, sinais e paper trading.
7. Integrar plataformas gradualmente, conforme APIs oficiais e viabilidade.
8. Avaliar segurança e controles antes de qualquer execução externa.

A estratégia é entregar versões utilizáveis cedo, testar com uso real, corrigir falhas e evoluir continuamente. Não esperar perfeição para publicar.

## Segurança e limites

- Orçamento inicial: R$ 0; usar planos gratuitos e respeitar limites.
- Não contratar serviços, aceitar cobranças ou ativar planos pagos sem autorização.
- Não inserir credenciais no frontend, em commits ou em arquivos públicos.
- Não apagar dados existentes sem autorização.
- Aprovações administrativas no painel não equivalem, por si só, a uma autorização criptográfica para executar operações.
- Execução financeira permanece desativada até existir autenticação, controles, auditoria, testes e aprovação específica do CEO.
