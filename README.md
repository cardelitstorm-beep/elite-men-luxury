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
- `wrangler.jsonc`: configuração Cloudflare Workers + Static Assets.
- `.github/workflows/deploy-cloudflare.yml`: implantação automática ao atualizar `main`.

## Situação da estreia

A base oficial recebida em 17/12/2026 contém 75 produtos, identificados de R001 a R076, com R005 excluído. A lista pública principal foi fornecida: https://meli.la/2DAvARU. Os links individuais continuam complementares e só serão usados nos cards quando forem fornecidos e validados. Duplicidades R044, R065 e R074 permanecem pendentes de decisão.

O catálogo individual permanece sem cards até que existam links individuais de afiliado confirmados. A vitrine encaminha o visitante para a lista oficial completa pelo CTA principal.

## Configuração obrigatória da Cloudflare

### 1. Provisionamento automático do D1

O `wrangler.jsonc` já declara o binding `DB`, o banco `modavo-db` e a pasta `migrations`, sem um ID fictício. O Wrangler provisiona o D1 na primeira implantação e associa o recurso ao Worker. A Cloudflare informa que, em provisionamento via GitHub, o ID do recurso fica disponível no painel, sem ser gravado automaticamente no repositório.

### 2. Configurar os secrets do GitHub

No repositório, abra **Settings → Secrets and variables → Actions → New repository secret** e cadastre:

- `CLOUDFLARE_API_TOKEN`: token de API com permissões mínimas necessárias para implantar Workers e acessar D1.
- `CLOUDFLARE_ACCOUNT_ID`: ID da conta Cloudflare onde o Worker e o D1 serão criados.

Nunca coloque o token no código, em arquivos do repositório ou nesta conversa.

### 3. Publicar e aplicar a migration

Depois de revisar e mesclar o PR para `main`, o workflow `Deploy MODAVO to Cloudflare Workers` provisiona o Worker e o D1, publica os Static Assets e aplica automaticamente a migration remota. Também pode ser iniciado manualmente em **Actions → Deploy MODAVO to Cloudflare Workers → Run workflow**, selecionando `main`.

### 4. Validar em produção

Após o deploy, testar:

- `/api/health`: deve responder `ok: true`, `databaseConfigured: true` e `databaseReady: true`.
- `/api/products`: deve responder com catálogo e `primary_list_url`.
- Página inicial: deve carregar e exibir o botão da lista oficial.
- `/api/events`: deve aceitar eventos e informar `stored: true`.

Não anunciar a vitrine como pronta enquanto os testes de produção e o rastreamento do link de afiliado não forem confirmados.

## Fallback sem D1

O Worker mantém fallback para o feed estático enquanto o binding D1 não estiver configurado. Nesse estado, a página pode carregar o link principal, mas analytics não é persistido e o catálogo de produtos não usa o banco. Esse modo é apenas contingência, não a configuração final de produção.
