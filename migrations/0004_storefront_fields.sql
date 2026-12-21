-- MODAVO D1 - migration 0004
-- Additive storefront fields. Click and conversion events already exist in migration 0002.
ALTER TABLE catalog_items ADD COLUMN listing_url TEXT;
ALTER TABLE catalog_items ADD COLUMN price_brl REAL;
ALTER TABLE catalog_items ADD COLUMN rating REAL;
ALTER TABLE catalog_items ADD COLUMN review_count INTEGER;
ALTER TABLE catalog_items ADD COLUMN sales_text TEXT;
ALTER TABLE catalog_items ADD COLUMN stock INTEGER;
ALTER TABLE catalog_items ADD COLUMN image_url TEXT;
ALTER TABLE catalog_items ADD COLUMN marketplace TEXT NOT NULL DEFAULT 'mercado_livre';
ALTER TABLE catalog_items ADD COLUMN commission_confirmed INTEGER NOT NULL DEFAULT 0
  CHECK (commission_confirmed IN (0, 1));
ALTER TABLE catalog_items ADD COLUMN commission_evidence_ref TEXT;
ALTER TABLE catalog_items ADD COLUMN price_exception_ref TEXT;
CREATE INDEX IF NOT EXISTS idx_catalog_public_gate
  ON catalog_items(publish_status, marketplace, commission_pct, commission_confirmed, category);
CREATE INDEX IF NOT EXISTS idx_link_audits_latest_source
  ON link_audits(item_id, source_url, checked_at DESC, id DESC);
