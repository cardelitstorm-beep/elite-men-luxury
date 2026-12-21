-- MODAVO additive storefront fields and metrics; preserves the existing catalog_items/link_audits/pap_approvals model.
ALTER TABLE catalog_items ADD COLUMN listing_url TEXT;
ALTER TABLE catalog_items ADD COLUMN price_brl REAL;
ALTER TABLE catalog_items ADD COLUMN rating REAL;
ALTER TABLE catalog_items ADD COLUMN review_count INTEGER;
ALTER TABLE catalog_items ADD COLUMN sales_text TEXT;
ALTER TABLE catalog_items ADD COLUMN stock INTEGER;
ALTER TABLE catalog_items ADD COLUMN image_url TEXT;
ALTER TABLE catalog_items ADD COLUMN marketplace TEXT NOT NULL DEFAULT 'mercado_livre';
ALTER TABLE catalog_items ADD COLUMN commission_confirmed INTEGER NOT NULL DEFAULT 0 CHECK (commission_confirmed IN (0,1));
ALTER TABLE catalog_items ADD COLUMN commission_evidence_ref TEXT;
ALTER TABLE catalog_items ADD COLUMN price_exception_ref TEXT;

CREATE INDEX IF NOT EXISTS idx_catalog_public_gate
ON catalog_items(publish_status, marketplace, commission_pct, commission_confirmed, category);

CREATE TABLE IF NOT EXISTS click_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  item_id INTEGER NOT NULL REFERENCES catalog_items(id) ON DELETE CASCADE,
  referrer TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_click_events_item_date ON click_events(item_id, created_at);

CREATE TABLE IF NOT EXISTS conversion_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  item_id INTEGER REFERENCES catalog_items(id) ON DELETE SET NULL,
  order_reference TEXT,
  commission_brl REAL,
  source TEXT NOT NULL DEFAULT 'manual',
  confirmed INTEGER NOT NULL DEFAULT 0 CHECK (confirmed IN (0,1)),
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_conversion_events_item_date ON conversion_events(item_id, created_at);
CREATE INDEX IF NOT EXISTS idx_conversion_events_date ON conversion_events(created_at);

CREATE INDEX IF NOT EXISTS idx_link_audits_latest_source ON link_audits(item_id, source_url, checked_at DESC, id DESC);
CREATE INDEX IF NOT EXISTS idx_pap_approvals_latest ON pap_approvals(item_id, reviewed_at DESC, id DESC);
