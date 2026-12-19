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

DROP VIEW IF EXISTS product_metrics;
CREATE VIEW product_metrics AS
SELECT p.id, p.title, p.category, p.status, p.marketplace,
       (SELECT COUNT(*) FROM click_events c WHERE c.product_id = p.id) AS clicks,
       (SELECT COUNT(*) FROM conversion_events v WHERE v.product_id = p.id) AS conversions,
       (SELECT COALESCE(SUM(v.commission_brl), 0)
          FROM conversion_events v
         WHERE v.product_id = p.id AND v.confirmed = 1) AS confirmed_commission_brl
FROM products p;
