# Bolt + Supabase — ELITE MEN LUXURY

## Objetivo
Este pacote inicia o protótipo privado com cinco produtos-piloto e uma estrutura Supabase pronta para receber o catálogo. Nenhum produto é publicado automaticamente.

## Arquivos
- \`bolt-prototype/index.html\`: protótipo navegável da vitrine e painel demonstrativo.
- \`supabase/migrations/20261210123000_initial_catalog.sql\`: tabelas, relações, índices lógicos, RLS e políticas.
- \`supabase/seed.sql\`: taxonomia e cinco produtos-piloto.
- \`inventario.csv\`: permanece como inventário histórico e fonte de auditoria nesta fase.

## Cinco produtos-piloto
1. Link 106 — Anel maçônico em aço 316L (nicho maçônico).
2. Link 146 — Corrente com pingente São Jorge (nicho religioso).
3. Link 165 — Pulseira Riviera preta com ródio negro (nicho Riviera).
4. Link 195 — Pulseira Grumet Flat 6 mm (nicho Grumet clássico).
5. Link 200-KIT — Kit corrente, pulseira e cruz (conjuntos masculinos).

O Link 200-KIT é uma chave interna desambiguada: o inventário já possui outro produto diferente com o identificador legado 200. O link afiliado do kit permanece https://meli.la/33kBhKf.

## Conectar no Bolt
1. Abra o projeto ELITE MEN LUXURY já sincronizado com este repositório.
2. Abra a pasta \`bolt-prototype\` para revisar a primeira vitrine. O arquivo é uma demonstração estática; ainda não grava nem consulta dados.
3. Conecte o projeto a um projeto Supabase próprio pela integração oficial do Bolt.
4. No Supabase SQL Editor, execute primeiro a migration e depois \`supabase/seed.sql\`.
5. Configure autenticação Supabase para os administradores.
6. Depois do primeiro login administrativo, cadastre o usuário em \`public.admin_users\` com role \`admin\` (feito pelo SQL Editor por um proprietário do projeto).
7. Só então evolua a tela administrativa para ler e gravar no Supabase.

## Segurança e operação
- Nunca colocar \`service_role\` key no navegador. Usar apenas a chave pública anon/publishable no frontend e políticas RLS.
- Produtos com \`curation_status = 'test_released'\` entram na área de teste, mas \`publication_status = 'draft'\` mantém a vitrine pública fechada.
- Estoque é disponibilidade informada pelo marketplace, não estoque próprio da ELITE MEN LUXURY.
- \`reported_quantity\` fica nulo quando o anúncio não informa quantidade. O número 5 do Link 165 é uma observação de últimas unidades, não garantia de disponibilidade atual.
- Comissão nula significa pendente de confirmação. Comissão inferior a 32% não bloqueia o produto, conforme regra comercial atual.
- Preço e disponibilidade são snapshots datados; ainda não há integração automática com Mercado Livre.
- Antes de publicação pública, revisar fotos oficiais, preço vigente, vendedor, origem, garantia, comissão e textos SEO.

## Modelo de dados
- Taxonomia: \`product_types -> product_topics -> product_niches\`.
- Catálogo: \`products\` referencia tipo, tópico, nicho e vendedor.
- Histórico: \`product_stock_history\`, \`product_price_history\` e \`product_audit_log\`.
- Conversão: \`product_clicks\`.
- Permissões: \`admin_users\` e RLS; visitantes leem apenas produtos publicados.
