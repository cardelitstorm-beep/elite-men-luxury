-- ELITE MEN LUXURY | Supabase initial schema
-- Execute in Supabase SQL Editor after connecting the project to Bolt.
create extension if not exists pgcrypto;

create table if not exists public.product_types (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  slug text not null unique,
  sort_order int not null default 0,
  active boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists public.product_topics (
  id uuid primary key default gen_random_uuid(),
  product_type_id uuid not null references public.product_types(id) on delete restrict,
  name text not null,
  slug text not null unique,
  sort_order int not null default 0,
  active boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists public.product_niches (
  id uuid primary key default gen_random_uuid(),
  topic_id uuid not null references public.product_topics(id) on delete restrict,
  name text not null,
  slug text not null unique,
  sort_order int not null default 0,
  active boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists public.sellers (
  id uuid primary key default gen_random_uuid(),
  marketplace text not null default 'mercado_livre',
  marketplace_seller_id text,
  display_name text not null,
  seller_url text,
  verification_status text not null default 'pending'
    check (verification_status in ('pending','verified','warning','blocked')),
  notes text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (marketplace, marketplace_seller_id)
);

create table if not exists public.products (
  id uuid primary key default gen_random_uuid(),
  legacy_inventory_id text,
  marketplace text not null default 'mercado_livre',
  marketplace_item_id text,
  source_url text not null,
  affiliate_url text not null,
  seller_id uuid references public.sellers(id) on delete set null,
  product_type_id uuid not null references public.product_types(id),
  topic_id uuid not null references public.product_topics(id),
  niche_id uuid not null references public.product_niches(id),
  title text not null,
  slug text not null unique,
  headline text,
  short_description text,
  full_description text,
  price numeric(12,2) check (price is null or price >= 0),
  currency char(3) not null default 'BRL',
  commission_percent numeric(5,2) check (commission_percent is null or (commission_percent >= 0 and commission_percent <= 100)),
  sales_label text,
  rating numeric(2,1) check (rating is null or (rating >= 0 and rating <= 5)),
  image_url text,
  material_claim text,
  shipping_origin_status text not null default 'unknown'
    check (shipping_origin_status in ('unknown','national','international')),
  curation_status text not null default 'under_review'
    check (curation_status in ('under_review','test_released','approved','blocked','commercially_excluded')),
  publication_status text not null default 'draft'
    check (publication_status in ('draft','published','paused','archived')),
  availability_status text not null default 'unknown'
    check (availability_status in ('unknown','listing_active','low_stock','out_of_stock','listing_paused')),
  reported_quantity integer check (reported_quantity is null or reported_quantity >= 0),
  stock_source text,
  stock_checked_at timestamptz,
  price_checked_at timestamptz,
  seo_title text,
  meta_description text,
  seo_keywords text[] not null default '{}',
  canonical_url text,
  is_featured boolean not null default false,
  published_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (marketplace, marketplace_item_id)
);

create table if not exists public.product_stock_history (
  id bigint generated always as identity primary key,
  product_id uuid not null references public.products(id) on delete cascade,
  availability_status text not null,
  reported_quantity integer,
  source text not null,
  checked_at timestamptz not null default now(),
  details jsonb not null default '{}'::jsonb
);

create table if not exists public.product_price_history (
  id bigint generated always as identity primary key,
  product_id uuid not null references public.products(id) on delete cascade,
  price numeric(12,2) not null,
  source text not null,
  checked_at timestamptz not null default now()
);

create table if not exists public.product_clicks (
  id bigint generated always as identity primary key,
  product_id uuid not null references public.products(id) on delete cascade,
  clicked_at timestamptz not null default now(),
  referrer text,
  campaign text
);

create table if not exists public.admin_users (
  user_id uuid primary key references auth.users(id) on delete cascade,
  role text not null default 'admin' check (role in ('admin','editor')),
  created_at timestamptz not null default now()
);

create table if not exists public.product_audit_log (
  id bigint generated always as identity primary key,
  product_id uuid references public.products(id) on delete set null,
  action text not null,
  old_data jsonb,
  new_data jsonb,
  changed_by uuid references auth.users(id) on delete set null,
  changed_at timestamptz not null default now()
);

create or replace function public.set_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

drop trigger if exists products_set_updated_at on public.products;
create trigger products_set_updated_at before update on public.products
for each row execute function public.set_updated_at();

drop trigger if exists sellers_set_updated_at on public.sellers;
create trigger sellers_set_updated_at before update on public.sellers
for each row execute function public.set_updated_at();

create or replace function public.is_catalog_admin()
returns boolean language sql stable security definer
set search_path = public
as $$
  select exists (
    select 1 from public.admin_users
    where user_id = auth.uid() and role in ('admin','editor')
  );
$$;

alter table public.product_types enable row level security;
alter table public.product_topics enable row level security;
alter table public.product_niches enable row level security;
alter table public.sellers enable row level security;
alter table public.products enable row level security;
alter table public.product_stock_history enable row level security;
alter table public.product_price_history enable row level security;
alter table public.product_clicks enable row level security;
alter table public.admin_users enable row level security;
alter table public.product_audit_log enable row level security;

-- Public storefront reads only published products and active taxonomy.
drop policy if exists "public reads active product types" on public.product_types;
create policy "public reads active product types" on public.product_types
for select using (active or public.is_catalog_admin());

drop policy if exists "public reads active topics" on public.product_topics;
create policy "public reads active topics" on public.product_topics
for select using (active or public.is_catalog_admin());

drop policy if exists "public reads active niches" on public.product_niches;
create policy "public reads active niches" on public.product_niches
for select using (active or public.is_catalog_admin());

drop policy if exists "public reads published products" on public.products;
create policy "public reads published products" on public.products
for select using (publication_status = 'published' or public.is_catalog_admin());

-- Only authenticated catalog admins/editors can mutate catalog and see operational data.
do $$
declare t text;
begin
  foreach t in array array['product_types','product_topics','product_niches','sellers','products',
    'product_stock_history','product_price_history','product_clicks','admin_users','product_audit_log']
  loop
    execute format('drop policy if exists "catalog admins manage %I" on public.%I', t, t);
    execute format('create policy "catalog admins manage %I" on public.%I for all using (public.is_catalog_admin()) with check (public.is_catalog_admin())', t, t);
  end loop;
end $$;

-- Anonymous visitors may register a product click; no personal data is collected here.
drop policy if exists "visitors register product clicks" on public.product_clicks;
create policy "visitors register product clicks" on public.product_clicks
for insert with check (
  exists (select 1 from public.products p where p.id = product_id and p.publication_status = 'published')
);

comment on table public.products is 'Master catalog. Test-released products remain draft until an administrator publishes them.';
comment on column public.products.reported_quantity is 'Marketplace-reported quantity only; never treat as owned inventory.';
comment on column public.products.affiliate_url is 'Affiliate destination URL; purchase is completed on the partner marketplace.';
