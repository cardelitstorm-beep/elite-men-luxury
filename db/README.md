# MODAVO — base de dados multi-marketplace

## Preparação criada
A migração `db/migrations/0001_core_multi_marketplace.sql` define a estrutura inicial compatível com Cloudflare D1 (SQLite). Inclui Mercado Livre, Shopee e Amazon como canais separados. Mercado Livre está marcado como habilitado no seed de canais; Shopee e Amazon permanecem desabilitados até integração e validação.

## Modelo
- `products`: entidade única da peça, categoria MODAVO e status editorial.
- `offers`: anúncio específico por marketplace; guarda o ID nativo, URL do anúncio e URL afiliada vinculada individualmente. Restrição única impede duplicar ID de anúncio no mesmo canal.
- `offer_media`: imagens relacionadas a uma oferta.
- `affiliate_click_events`: eventos de clique para futura medição; não armazena IP.
- `marketplace_sales_reports`: importação futura de relatórios de vendas/comissões, com status de verificação.
- `publishable_offers`: view de liberação; requer canal habilitado, link afiliado confirmado, comissão confirmada >= 12% e oferta elegível.

## Segurança e operação
- Não inserir tokens, cookies, senhas ou credenciais nas migrations, arquivos JSON ou HTML.
- As URLs afiliadas não podem ser reconstruídas a partir de IDs. Cada URL deve ser capturada e confirmada por canal.
- A preparação do esquema não significa que API de Shopee/Amazon foi conectada, que métricas já são coletadas ou que um banco D1 foi provisionado.
- Para ativar D1: criar o banco no Cloudflare, obter o `database_id`, adicionar binding `DB` no `wrangler.jsonc` e executar `wrangler d1 migrations apply` no ambiente correto. Não preencher ID fictício.
- Antes da ativação, testar migrations, fluxo de leitura do catálogo, acesso e isolamento de segredos; depois ligar o feed público à consulta controlada.
- Shopee/Amazon só habilitam após credenciais válidas, programa afiliado aprovado, link do item comprovado e requisitos de publicação confirmados.

## Estado
Schema/migration preparado no branch de trabalho. Não provisionado nem aplicado a uma instância D1, sem credenciais ou conexão live de marketplaces.
