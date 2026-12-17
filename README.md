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
2. O link de afiliado precisa ser o link real gerado pelo Mercado Livre. Não converter nem presumir que uma URL comum seja afiliada.
3. A lista pública principal do Mercado Livre poderá ser configurada em `primary_list_url` quando seu endereço público for confirmado.
4. Links individuais são complementares e só entram em cards quando forem confirmados.
5. Preço e disponibilidade devem ser consultados no anúncio, pois podem mudar.
6. O catálogo público não recebe dados internos de comissão, auditoria ou credenciais.
7. Não usar integrações não autorizadas, scraping autenticado ou credenciais de API no código público.

## Estrutura

- `public/index.html`: vitrine responsiva.
- `public/catalogo-publico.json`: feed público inicial e configuração da lista principal.
- `src/index.js`: API Worker para catálogo, health check e eventos.
- `migrations/0001_initial.sql`: estrutura D1 de produtos e eventos.
- `.github/workflows/deploy-cloudflare.yml`: publicação no Cloudflare.

## Situação da estreia

O lote prioritário 01 contém oito ofertas comercialmente validadas em 17/12/2026: R076, R032, R034, R056, R073, R059, R035 e R070. Os links individuais de afiliado ainda precisam ser gerados pelo fluxo oficial de compartilhamento do Mercado Livre. Até que o link público principal da lista ou links individuais reais sejam confirmados, os produtos permanecem fora dos cards públicos.

## Configuração pendente de infraestrutura

- Criar o banco D1 `modavo-db` na conta Cloudflare e adicionar o binding `DB` no Wrangler.
- Executar a migration `0001_initial.sql`.
- Configurar os secrets GitHub `CLOUDFLARE_API_TOKEN` e `CLOUDFLARE_ACCOUNT_ID`.
- Validar o domínio `modavo.com.br` na Cloudflare antes de anunciar a vitrine.

O Worker já mantém fallback para o feed estático enquanto o binding D1 não estiver configurado; eventos de analytics não são persistidos até a ativação do banco.
