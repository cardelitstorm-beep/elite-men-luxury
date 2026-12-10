-- ELITE MEN LUXURY | five-product pilot taxonomy and seed data
-- All five are test-released in the commercial inventory but remain DRAFT on the public site.
insert into public.product_types (name,slug,sort_order) values
 ('Anéis','aneis',1),('Correntes','correntes',2),('Pulseiras','pulseiras',3),('Kits e conjuntos','kits-conjuntos',4)
on conflict (slug) do update set name=excluded.name, sort_order=excluded.sort_order;

insert into public.product_topics (product_type_id,name,slug,sort_order)
select id,'Maçônico','simbolos-maconicos',1 from public.product_types where slug='aneis'
on conflict (slug) do nothing;
insert into public.product_topics (product_type_id,name,slug,sort_order)
select id,'Religioso','correntes-religiosas',1 from public.product_types where slug='correntes'
on conflict (slug) do nothing;
insert into public.product_topics (product_type_id,name,slug,sort_order)
select id,'Riviera e zircônias','riviera-zirconias',1 from public.product_types where slug='pulseiras'
on conflict (slug) do nothing;
insert into public.product_topics (product_type_id,name,slug,sort_order)
select id,'Grumet','pulseiras-grumet',2 from public.product_types where slug='pulseiras'
on conflict (slug) do nothing;
insert into public.product_topics (product_type_id,name,slug,sort_order)
select id,'Conjuntos coordenados','conjuntos-coordenados',1 from public.product_types where slug='kits-conjuntos'
on conflict (slug) do nothing;

insert into public.product_niches (topic_id,name,slug,sort_order)
select id,'Anel maçônico em aço 316L','anel-maconico-aco-316l',1 from public.product_topics where slug='simbolos-maconicos'
on conflict (slug) do nothing;
insert into public.product_niches (topic_id,name,slug,sort_order)
select id,'Corrente com pingente São Jorge','corrente-pingente-sao-jorge',1 from public.product_topics where slug='correntes-religiosas'
on conflict (slug) do nothing;
insert into public.product_niches (topic_id,name,slug,sort_order)
select id,'Riviera preta com ródio negro','riviera-preta-rodio-negro',1 from public.product_topics where slug='riviera-zirconias'
on conflict (slug) do nothing;
insert into public.product_niches (topic_id,name,slug,sort_order)
select id,'Pulseira Grumet Flat 6 mm','grumet-flat-6mm',1 from public.product_topics where slug='pulseiras-grumet'
on conflict (slug) do nothing;
insert into public.product_niches (topic_id,name,slug,sort_order)
select id,'Kit corrente, pulseira e cruz','kit-corrente-pulseira-cruz',1 from public.product_topics where slug='conjuntos-coordenados'
on conflict (slug) do nothing;

insert into public.sellers (display_name,verification_status,notes)
values
 ('Vendedor não confirmado - Link 106','pending','Link 106: vendedor efetivo e comissão precisam ser conferidos.'),
 ('Vendedor não confirmado - Link 146','pending','Link 146: vendedor efetivo precisa ser confirmado; perfil afiliado não é vendedor.'),
 ('RUZZIO ACESSÓRIOS','pending','Link 165: vendedor indicado no anúncio; validar origem e demais dados.'),
 ('MATRI JOIAS','pending','Links 195 e 200: vendedor indicado no inventário; validar origem e condições.')
on conflict (marketplace, marketplace_seller_id) do nothing;

-- Seed rows use stable marketplace item IDs. Legacy ID 200 is disambiguated as 200-KIT
-- so it cannot collide with the separate bracelet that also used legacy ID 200.
insert into public.products (
 legacy_inventory_id, marketplace_item_id, source_url, affiliate_url, seller_id,
 product_type_id, topic_id, niche_id, title, slug, headline, short_description,
 full_description, price, commission_percent, sales_label, rating, material_claim,
 shipping_origin_status, curation_status, publication_status, availability_status,
 reported_quantity, stock_source, stock_checked_at, price_checked_at,
 seo_title, meta_description, seo_keywords, is_featured
)
select v.legacy_id, v.item_id, v.url, v.url, s.id, pt.id, tp.id, ni.id,
 v.title, v.slug, v.headline, v.short_desc, v.full_desc, v.price, v.commission,
 v.sales, v.rating, v.material, 'unknown', 'test_released', 'draft', v.availability,
 v.quantity, 'marketplace_listing_observation', '2026-12-10T12:30:00-03:00',
 '2026-12-10T12:30:00-03:00', v.seo_title, v.meta_description, v.keywords, v.featured
from (values
 ('106','MLB965610665','https://meli.la/1H98oTH','Anel Maçom Maçônico Masculino Aço 316L Banhado a Ouro 18k','anel-macomico-aco-316l',
  'Anel maçônico masculino em aço 316L com banho de ouro 18K',
  'Uma peça de inspiração maçônica para compor o visual com personalidade. Confira medidas, acabamento e disponibilidade no anúncio.',
  'O anúncio declara aço 316L e banho de ouro 18K. Consulte as especificações e a variação de tamanho diretamente no marketplace antes da compra.',
  117.88::numeric,null::numeric,'+50 vendidos',4.5::numeric,'Aço 316L e banho de ouro 18K declarados no título','listing_active',null::int,
  'Anel maçônico masculino em aço 316L | ELITE MEN LUXURY',
  'Conheça o anel maçônico masculino em aço 316L com banho de ouro 18K declarado no anúncio. Confira tamanho, detalhes e oferta no parceiro.',
  array['anel maçônico masculino','anel aço 316L','anel dourado masculino','anel masculino'],false,
  'Vendedor não confirmado - Link 106') ,
 ('146','MLB7853228066','https://meli.la/2zmRmTT','Corrente masculina com pingente São Jorge 30 mm banhada a ouro 18K, 60 cm','corrente-sao-jorge-60cm',
  'Corrente masculina com pingente São Jorge 30 mm — 60 cm',
  'Um símbolo marcante para quem procura uma corrente masculina com pingente São Jorge.',
  'O título do anúncio declara banho de ouro 18K. Confirme composição, medidas, vendedor e condições de garantia na página do parceiro.',
  610.00::numeric,32::numeric,'Vendas não confirmadas',null::numeric,'Banho de ouro 18K declarado no título','unknown',null::int,
  'Corrente masculina São Jorge 60 cm | Pingente 30 mm',
  'Veja a corrente masculina com pingente São Jorge de 30 mm e 60 cm. Consulte preço, detalhes e disponibilidade no marketplace parceiro.',
  array['corrente masculina São Jorge','corrente religiosa masculina','pingente São Jorge 30 mm','corrente 60 cm'],true,
  'Vendedor não confirmado - Link 146'),
 ('165','MLB4450071347','https://meli.la/2RYKQKe','Pulseira Riviera masculina preta com zircônias — ródio negro','pulseira-riviera-preta-rodio-negro',
  'Pulseira Riviera masculina preta com zircônias e ródio negro',
  'Contraste e brilho discreto em uma pulseira Riviera masculina de visual contemporâneo.',
  'O anúncio descreve zircônias e acabamento em ródio negro. Consulte medidas, composição e disponibilidade no anúncio original.',
  229.00::numeric,null::numeric,'+100 vendidos',5.0::numeric,'Zircônias e ródio negro declarados na descrição','low_stock',5,
  'Pulseira Riviera preta masculina | Zircônias e ródio negro',
  'Descubra a pulseira Riviera masculina preta com zircônias e acabamento em ródio negro. Confira detalhes e disponibilidade no parceiro.',
  array['pulseira Riviera masculina','pulseira preta masculina','pulseira zircônia preta','ródio negro'],false,
  'RUZZIO ACESSÓRIOS'),
 ('195','MLB3552269945','https://meli.la/2twVDD5','Pulseira Masculina Grumet Flat 6mm Banhada a Ouro 18K','pulseira-grumet-flat-6mm',
  'Pulseira masculina Grumet Flat 6 mm banhada a ouro 18K',
  'Um clássico masculino de presença marcante: pulseira Grumet Flat de 6 mm.',
  'O título do anúncio declara banho de ouro 18K. Confira dimensões, composição, vendedor e disponibilidade diretamente no marketplace.',
  132.34::numeric,22::numeric,'+5.000 vendidos',4.6::numeric,'Banho de ouro 18K declarado no título','listing_active',null::int,
  'Pulseira masculina Grumet Flat 6 mm | Ouro 18K',
  'Encontre a pulseira masculina Grumet Flat de 6 mm. Veja preço, detalhes e disponibilidade atualizados no marketplace parceiro.',
  array['pulseira masculina Grumet','pulseira Grumet Flat 6mm','pulseira masculina dourada','acessórios masculinos'],true,
  'MATRI JOIAS'),
 ('200-KIT','MLB4529599656','https://meli.la/33kBhKf','Kit Corrente + Pulseira Banhado a Ouro 18K + Pingente Cruz','kit-corrente-pulseira-pingente-cruz',
  'Kit masculino com corrente, pulseira e pingente cruz',
  'Um conjunto coordenado para completar o visual com corrente, pulseira e pingente cruz.',
  'O título do anúncio declara banho de ouro 18K. Confira conteúdo exato do kit, medidas, composição e disponibilidade na página do parceiro.',
  259.74::numeric,22::numeric,'+1.000 vendidos',4.5::numeric,'Banho de ouro 18K declarado no título','listing_active',null::int,
  'Kit masculino corrente pulseira e cruz | ELITE MEN LUXURY',
  'Confira o kit masculino com corrente, pulseira e pingente cruz. Consulte composição, preço e disponibilidade no marketplace parceiro.',
  array['kit masculino corrente pulseira','kit corrente pulseira pingente cruz','conjunto masculino dourado','acessórios masculinos'],true,
  'MATRI JOIAS')
) as v(
 legacy_id,item_id,url,title,slug,headline,short_desc,full_desc,price,commission,sales,rating,
 material,availability,quantity,seo_title,meta_description,keywords,featured,seller_name
)
join public.product_types pt on pt.slug = case v.legacy_id
 when '106' then 'aneis' when '146' then 'correntes' when '165' then 'pulseiras'
 when '195' then 'pulseiras' else 'kits-conjuntos' end
join public.product_topics tp on tp.slug = case v.legacy_id
 when '106' then 'simbolos-maconicos' when '146' then 'correntes-religiosas'
 when '165' then 'riviera-zirconias' when '195' then 'pulseiras-grumet'
 else 'conjuntos-coordenados' end
join public.product_niches ni on ni.slug = case v.legacy_id
 when '106' then 'anel-maconico-aco-316l' when '146' then 'corrente-pingente-sao-jorge'
 when '165' then 'riviera-preta-rodio-negro' when '195' then 'grumet-flat-6mm'
 else 'kit-corrente-pulseira-cruz' end
left join public.sellers s on s.display_name = v.seller_name
on conflict (marketplace, marketplace_item_id) do update set
 price=excluded.price, commission_percent=excluded.commission_percent,
 sales_label=excluded.sales_label, rating=excluded.rating,
 curation_status='test_released', publication_status='draft',
 seo_title=excluded.seo_title, meta_description=excluded.meta_description,
 updated_at=now();

-- Record the source observations as history; quantities remain null unless the listing gave a specific count.
insert into public.product_stock_history (product_id,availability_status,reported_quantity,source,checked_at,details)
select id,availability_status,reported_quantity,'inventario ELITE MEN LUXURY', '2026-12-10T12:30:00-03:00',
 jsonb_build_object('note','Consulta observada no anúncio; não representa estoque próprio.')
from public.products
where marketplace_item_id in ('MLB965610665','MLB7853228066','MLB4450071347','MLB3552269945','MLB4529599656')
and not exists (select 1 from public.product_stock_history h where h.product_id=products.id);

insert into public.product_price_history (product_id,price,source,checked_at)
select id,price,'inventario ELITE MEN LUXURY','2026-12-10T12:30:00-03:00'
from public.products
where marketplace_item_id in ('MLB965610665','MLB7853228066','MLB4450071347','MLB3552269945','MLB4529599656')
and not exists (select 1 from public.product_price_history h where h.product_id=products.id);
