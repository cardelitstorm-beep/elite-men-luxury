# MODAVO

Vitrine digital masculina de curadoria e ofertas afiliadas.

## Arquitetura vigente

- **Hospedagem e edge runtime:** Cloudflare Workers + Static Assets.
- **Código e histórico:** este repositório GitHub.
- **Catálogo e rastreamento:** Cloudflare D1 (schema em `migrations/0001_initial.sql`).
- **Marketplace ativo na primeira fase:** Mercado Livre.
- **Marketplace futuro:** Shopee, preparado como expansão posterior; não publicar ofertas Shopee nesta fase.

## Regras de publicação

1. Publicar somente ofertas validadas pelo processo comercial da MODAVO.
2. O link principal da vitrine é a lista pública oficial do Mercado Livre: https://meli.la/2DAvARU.
3. O link da lista é o CTA prioritário da vitrine; links individuais reais são complementares e usados nos cards de destaque.
4. Não converter nem presumir que uma URL comum seja link de afiliado individual.
5. Preço e disponibilidade devem ser consultados no anúncio, pois podem mudar.
6. O catálogo público não recebe dados internos de comissão, auditoria ou credenciais.
7. Não usar integrações não autorizadas, scraping autenticado ou credenciais de API no código público.

## Estrutura

- `public/index.html`: vitrine responsiva.
- `public/catalogo-publico.json`: feed público inicial e configuração da lista principal.
- `src/index.js`: API Worker para catálogo, health check e eventos.
- `migrations/0001_initial.sql`: estrutura D1 de produtos e eventos.

## Situação da estreia

A base oficial recebida em 17/12/2026 contém 75 produtos, identificados de R001 a R076, com R005 excluído. A lista pública principal foi fornecida: https://meli.la/2DAvARU. Os links individuais continuam complementares e só serão usados nos cards quando forem fornecidos e validados. Duplicidades R044, R065 e R074 permanecem pendentes de decisão.

O catálogo individual permanece sem cards até que existam links individuais de afiliado confirmados. A vitrine, entretanto, já pode encaminhar o visitante para a lista oficial completa pelo CTA principal.

## Configuração pendente de infraestrutura

- Criar o banco D1 `modavo-db` na conta Cloudflare e adicionar o binding `DB` no Wrangler.
- Executar a migration `0001_initial.sql`.
- Configurar os secrets GitHub `CLOUDFLARE_API_TOKEN` e `CLOUDFLARE_ACCOUNT_ID`.
- Validar o domínio `modavo.com.br` na Cloudflare antes de anunciar a vitrine.

O Worker já mantém fallback para o feed estático enquanto o binding D1 não estiver configurado; eventos de analytics não são persistidos até a ativação do banco.
