-- MODAVO database foundation — Cloudflare D1 / SQLite
-- Migration 0001. Schema only; no marketplace API credentials or live affiliate data.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS marketplaces (
  marketplace_id TEXT PRIMARY KEY CHECK (marketplace_id IN ('mercadolivre','shopee','amazon')),
  display_name TEXT NOT NULL,
  enabled INTEGER NOT NULL DEFAULT 0 CHECK (enabled IN (0,1)),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

INSERT OR IGNORE INTO marketplaces (marketplace_id, display_name, enabled) VALUES
  ('mercadolivre','Mercado Livre',1),
  ('shopee','Shopee',0),
  ('amazon','Amazon',0);

CREATE TABLE IF NOT EXISTS categories (
  category_id TEXT PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0,1))
);

INSERT OR IGNORE INTO categories (category_id,name) VALUES
  ('correntes-cordoes','Correntes e Cordões'),
  ('pulseiras','Pulseiras'),
  ('aneis','Anéis'),
  ('pingentes-escapularios','Pingentes e Escapulários'),
  ('braceletes','Braceletes');

CREATE TABLE IF NOT EXISTS products (
  product_id TEXT PRIMARY KEY,
  legacy_id TEXT,
  title TEXT NOT NULL,
  description TEXT,
  category_id TEXT NOT NULL REFERENCES categories(category_id),
  status TEXT NOT NULL DEFAULT 'draft'
    CHECK (status IN ('draft','under_review','active','paused','archived')),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS offers (
  offer_id TEXT PRIMARY KEY,
  product_id TEXT NOT NULL REFERENCES products(product_id) ON DELETE CASCADE,
  marketplace_id TEXT NOT NULL REFERENCES marketplaces(marketplace_id),
  marketplace_item_id TEXT NOT NULL,
  listing_url TEXT,
  affiliate_url TEXT,
  affiliate_link_status TEXT NOT NULL DEFAULT 'pending'
    CHECK (affiliate_link_status IN ('pending','user_confirmed','evidence_verified','rejected')),
  commission_percent REAL CHECK (commission_percent IS NULL OR (commission_percent >= 0 AND commission_percent <= 100)),
  commission_status TEXT NOT NULL DEFAULT 'pending'
    CHECK (commission_status IN ('pending','confirmed','rejected')),
  price_brl INTEGER CHECK (price_brl IS NULL OR price_brl >= 0),
  currency TEXT NOT NULL DEFAULT 'BRL' CHECK (currency = 'BRL'),
  seller_name TEXT,
  seller_reputation TEXT,
  stock_status TEXT NOT NULL DEFAULT 'unknown'
    CHECK (stock_status IN ('unknown','in_stock','low_stock','out_of_stock')),
  offer_status TEXT NOT NULL DEFAULT 'draft'
    CHECK (offer_status IN ('draft','under_review','eligible','published','paused','blocked','expired')),
  source_checked_at TEXT,
  evidence_reference TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (marketplace_id, marketplace_item_id),
  UNIQUE (offer_id, marketplace_id)
);

-- One product may have different offers/affiliate URLs on ML, Shopee and Amazon.
-- Never infer or rebuild affiliate URLs from item IDs.
CREATE TABLE IF NOT EXISTS offer_media (
  media_id TEXT PRIMARY KEY,
  offer_id TEXT NOT NULL REFERENCES offers(offer_id) ON DELETE CASCADE,
  image_url TEXT NOT NULL,
  alt_text TEXT,
  position INTEGER NOT NULL DEFAULT 0,
  UNIQUE (offer_id, position)
);

CREATE TABLE IF NOT EXISTS affiliate_click_events (
  event_id TEXT PRIMARY KEY,
  offer_id TEXT NOT NULL REFERENCES offers(offer_id),
  marketplace_id TEXT NOT NULL REFERENCES marketplaces(marketplace_id),
  occurred_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  source_page TEXT,
  campaign_tag TEXT,
  -- Avoid storing IP addresses or personal identifiers in this basic event table.
  session_key_hash TEXT
);

CREATE TABLE IF NOT EXISTS marketplace_sales_reports (
  report_row_id TEXT PRIMARY KEY,
  offer_id TEXT NOT NULL REFERENCES offers(offer_id),
  marketplace_id TEXT NOT NULL REFERENCES marketplaces(marketplace_id),
  external_order_reference TEXT,
  reported_at TEXT NOT NULL,
  units INTEGER NOT NULL DEFAULT 1 CHECK (units > 0),
  gross_value_brl INTEGER CHECK (gross_value_brl IS NULL OR gross_value_brl >= 0),
  commission_value_brl INTEGER CHECK (commission_value_brl IS NULL OR commission_value_brl >= 0),
  report_source TEXT NOT NULL,
  verification_status TEXT NOT NULL DEFAULT 'pending'
    CHECK (verification_status IN ('pending','verified','rejected')),
  UNIQUE (marketplace_id, external_order_reference)
);

CREATE INDEX IF NOT EXISTS idx_products_category_status ON products(category_id,status);
CREATE INDEX IF NOT EXISTS idx_offers_marketplace_status ON offers(marketplace_id,offer_status);
CREATE INDEX IF NOT EXISTS idx_offers_product ON offers(product_id);
CREATE INDEX IF NOT EXISTS idx_clicks_offer_date ON affiliate_click_events(offer_id,occurred_at);
CREATE INDEX IF NOT EXISTS idx_sales_marketplace_date ON marketplace_sales_reports(marketplace_id,reported_at);

-- Commercial release guard: publication requires validated affiliate destination
-- and confirmed commission (MODAVO's current minimum is configured in app policy).
CREATE VIEW IF NOT EXISTS publishable_offers AS
SELECT o.*
FROM offers o
JOIN marketplaces m ON m.marketplace_id = o.marketplace_id
WHERE m.enabled = 1
  AND o.offer_status = 'eligible'
  AND o.affiliate_link_status IN ('user_confirmed','evidence_verified')
  AND o.affiliate_url IS NOT NULL
  AND o.commission_status = 'confirmed'
  AND o.commission_percent >= 12;
