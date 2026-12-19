-- Add explicit marketplace identity without changing existing product IDs or URLs.
ALTER TABLE products
  ADD COLUMN marketplace TEXT NOT NULL DEFAULT 'mercado_livre'
  CHECK (marketplace IN ('mercado_livre', 'shopee', 'amazon'));

UPDATE products
SET marketplace = source
WHERE source IN ('mercado_livre', 'shopee', 'amazon');

CREATE INDEX IF NOT EXISTS idx_products_marketplace_listing
  ON products(marketplace, listing_id);

ALTER TABLE conversion_events
  ADD COLUMN marketplace TEXT NOT NULL DEFAULT 'mercado_livre'
  CHECK (marketplace IN ('mercado_livre', 'shopee', 'amazon'));

CREATE INDEX IF NOT EXISTS idx_conversion_events_marketplace_date
  ON conversion_events(marketplace, created_at);
