# MODAVO

Vitrine digital masculina de curadoria e ofertas afiliadas.

## Arquitetura

- **Hospedagem e edge runtime:** Cloudflare Workers + Static Assets.
- **Código, revisão e CI/CD:** GitHub.
- **Persistência:** Cloudflare D1.
- **Produto central:** cadastro independente de marketplace em `catalog_products`.
- **Ofertas:** registros independentes em `marketplace_offers`, vinculados ao produto central.
- **Marketplaces previstos:** Mercado Livre, Shopee e Amazon.
- **Fase de lançamento:** somente Mercado Livre habilitado. Shopee e Amazon permanecem desativadas até validação própria de regras, links e integração.

A relação produto/oferta permite que o mesmo produto tenha ofertas distintas por marketplace sem duplicar o cadastro central. Preço, vendedor, comissão, link de afiliado, disponibilidade, evidências e histórico pertencem à oferta, não ao produto central.

## Regras de publicação

1. A publicação exige oferta aprovada, foto HTTPS utilizável, link afiliado confirmado, evidência HTTPS vigente, hash SHA-256 e proveniência auditável.
2. Na fase 1, somente ofertas Mercado Livre podem ser publicadas.
3. Critérios mínimos Mercado Livre: preço de R$ 80,00; comissão de 12%; vendedor e origem de envio nacionais; link de afiliado Mercado Livre confirmado; ID externo/MLB único; evidência dentro da validade.
4. Avaliação, política de devolução e garantia podem ser metadados de qualidade, mas não são critérios bloqueadores nesta versão.
5. Qualquer dado obrigatório ausente, evidência vencida, divergência ou alteração incompatível bloqueia a publicação.
6. O link principal da vitrine é a lista pública informada: https://meli.la/2DAvARU. Ele permanece acessível como CTA independente do catálogo individual.
7. Links individuais reais e validados são complementares e usados nos cards.
8. Preço e disponibilidade devem ser consultados no anúncio, pois podem mudar.
9. Não colocar credenciais, comissões internas ou dados de auditoria no feed público.
10. Não usar scraping autenticado nem credenciais de API no código público.

## Estrutura principal

- `public/index.html`: vitrine responsiva; CTA principal para a lista oficial.
- `public/catalogo-publico.json`: feed estático inicial, sem ofertas individuais aprovadas.
- `src/index.js`: Worker API para health, catálogo e eventos.
- `migrations/0001_initial.sql`: esquema legado, mantido para compatibilidade.
- `migrations/0002_commercial_validation.sql`: campos e bloqueios legados.
- `migrations/0003_product_offer_separation.sql`: modelo central produto/oferta, configuração dos marketplaces, histórico e eventos.
- `migrations/0004_publication_integrity.sql`: exige foto HTTPS utilizável, link afiliado verificado, hash SHA-256 válido e aprovação auditável em toda publicação.
- `scripts/validar_catalogo.py`: auditoria fail-closed do feed estático.
- `tests/test_validacao_comercial.py`: testes da política do feed.
- `wrangler.jsonc`: configuração Worker, Static Assets e binding D1.
- `.github/workflows/cloudflare-static-assets.yml`: teste das migrations em SQLite e dry-run Wrangler.
- `.github/workflows/catalogo-auditoria.yml`: auditoria do catálogo.
- `.github/workflows/deploy-cloudflare.yml`: migrations remotas e deploy ao atualizar `main`.

## Base comercial recebida

A base oficial informada contém 75 produtos, IDs R001–R076, com R005 excluído. A lista pública principal informada é https://meli.la/2DAvARU. R044, R065 e R074 permanecem como possíveis duplicidades aguardando decisão. Não publicar cards individuais sem links de afiliado gerados e validados.

## Preparação obrigatória do D1 remoto

O `database_id` real não pode ser inventado nem inferido. O campo permanece ausente até o banco ser criado na conta Cloudflare correta.

Na raiz do projeto, autenticado na conta Cloudflare correta:

```bash
npx wrangler@4 login
npx wrangler@4 d1 create modavo-db --binding DB --update-config
```

O comando cria o banco e grava o UUID real em `wrangler.jsonc`. Revise e faça commit desse arquivo. Não copie IDs de outros ambientes.

No GitHub, cadastre em **Settings → Secrets and variables → Actions**:

- `CLOUDFLARE_API_TOKEN`
- `CLOUDFLARE_ACCOUNT_ID`

Nunca coloque o token no código, em arquivos do repositório ou nesta conversa. A implantação deve usar um token restrito ao Worker e ao D1 da MODAVO.

## Ordem de implantação

1. Revisar e aprovar o PR.
2. Criar D1 e registrar o `database_id` real.
3. Configurar os dois secrets no GitHub.
4. Mesclar o PR para `main`.
5. O workflow aplica as migrations remotas antes do deploy do Worker.
6. Confirmar o workflow concluído e testar a URL real do Worker.

O deploy falha de propósito se faltar token, account ID ou database ID. Não remover essas verificações para “forçar” publicação.

## Aceitação em produção

- `/api/health`: `ok: true`, `databaseConfigured: true`, `databaseReady: true` e modelo central produto/oferta.
- `/api/products`: somente ofertas publicadas, aprovadas, vigentes, ligadas a produto central e marketplace habilitado.
- Página inicial: CTA da lista principal visível mesmo quando o D1 estiver indisponível; cards individuais dependem da API D1.
- `/api/events`: eventos persistidos em `storefront_events`.
- Confirmar clique e atribuição afiliada na plataforma de origem antes de declarar operação comercial validada.

## Comportamento sem D1

Sem binding ou sem esquema D1 válido, endpoints da API respondem com erro HTTP 503 e não publicam cards por fallback. Os arquivos estáticos ainda podem servir a página e o CTA da lista principal. Esse modo não equivale a produção operacional.
