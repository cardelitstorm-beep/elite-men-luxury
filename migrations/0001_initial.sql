CREATE TABLE IF NOT EXISTS products (
  id TEXT PRIMARY KEY,
  marketplace TEXT NOT NULL CHECK (marketplace = 'mercado_livre'),
  external_id TEXT,
  title TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  category TEXT NOT NULL,
  affiliate_url TEXT NOT NULL,
  image_url TEXT,
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'published', 'paused')),
  featured INTEGER NOT NULL DEFAULT 0 CHECK (featured IN (0, 1)),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CHECK (status <> 'published' OR affiliate_url LIKE 'https://meli.la/%')
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_products_affiliate_url ON products(affiliate_url);
CREATE INDEX IF NOT EXISTS idx_products_publication ON products(status, marketplace, featured);

CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  event_type TEXT NOT NULL CHECK (event_type IN ('page_view', 'product_click')),
  product_id TEXT,
  source TEXT NOT NULL DEFAULT 'storefront',
  page_path TEXT NOT NULL DEFAULT '/',
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (product_id) REFERENCES products(id)
);

CREATE INDEX IF NOT EXISTS idx_events_created_at ON events(created_at);
CREATE INDEX IF NOT EXISTS idx_events_product ON events(product_id, event_type);

CREATE TABLE IF NOT EXISTS site_settings (
  setting_key TEXT PRIMARY KEY,
  setting_value TEXT NOT NULL,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

INSERT OR IGNORE INTO site_settings (setting_key, setting_value)
VALUES ('primary_list_url', 'https://meli.la/2DAvARU');
