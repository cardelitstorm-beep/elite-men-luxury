-- MODAVO D1 initial schema. Affiliate URLs are preserved verbatim.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS products (
  id TEXT PRIMARY KEY,
  listing_id TEXT,
  title TEXT NOT NULL,
  category TEXT NOT NULL,
  price_brl REAL,
  rating REAL,
  review_count INTEGER,
  sales_text TEXT,
  seller TEXT,
  stock INTEGER,
  listing_url TEXT,
  affiliate_url TEXT,
  image_url TEXT,
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','approved','paused','rejected')),
  source TEXT NOT NULL DEFAULT 'mercado_livre',
  commission_rate REAL,
  commission_confirmed INTEGER NOT NULL DEFAULT 0 CHECK (commission_confirmed IN (0,1)),
  notes TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_products_status_category ON products(status, category);
CREATE INDEX IF NOT EXISTS idx_products_listing_id ON products(listing_id);

CREATE TABLE IF NOT EXISTS click_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  product_id TEXT NOT NULL,
  event_type TEXT NOT NULL DEFAULT 'affiliate_click',
  referrer TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_click_events_product_date ON click_events(product_id, created_at);

CREATE TABLE IF NOT EXISTS conversion_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  product_id TEXT,
  order_reference TEXT,
  commission_brl REAL,
  source TEXT NOT NULL DEFAULT 'manual',
  confirmed INTEGER NOT NULL DEFAULT 0 CHECK (confirmed IN (0,1)),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE SET NULL
);
CREATE INDEX IF NOT EXISTS idx_conversion_events_date ON conversion_events(created_at);

CREATE VIEW IF NOT EXISTS product_metrics AS
SELECT p.id, p.title, p.category, p.status,
       COUNT(DISTINCT c.id) AS clicks,
       COUNT(DISTINCT v.id) AS conversions,
       COALESCE(SUM(CASE WHEN v.confirmed = 1 THEN v.commission_brl ELSE 0 END), 0) AS confirmed_commission_brl
FROM products p
LEFT JOIN click_events c ON c.product_id = p.id
LEFT JOIN conversion_events v ON v.product_id = p.id
GROUP BY p.id;
