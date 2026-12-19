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
       COUNT(DISTINCT c.id) AS clicks,
       COUNT(DISTINCT v.id) AS conversions,
       COALESCE(SUM(CASE WHEN v.confirmed = 1 THEN v.commission_brl ELSE 0 END), 0) AS confirmed_commission_brl
FROM products p
LEFT JOIN click_events c ON c.product_id = p.id
LEFT JOIN conversion_events v ON v.product_id = p.id
GROUP BY p.id;
