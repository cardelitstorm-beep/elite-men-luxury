ALTER TABLE products ADD COLUMN price_brl REAL;
ALTER TABLE products ADD COLUMN commission_percent REAL;
ALTER TABLE products ADD COLUMN rating REAL;
ALTER TABLE products ADD COLUMN seller_name TEXT;
ALTER TABLE products ADD COLUMN seller_country TEXT;
ALTER TABLE products ADD COLUMN shipping_origin TEXT;
ALTER TABLE products ADD COLUMN return_policy_verified INTEGER NOT NULL DEFAULT 0 CHECK (return_policy_verified IN (0,1));
ALTER TABLE products ADD COLUMN warranty_verified INTEGER NOT NULL DEFAULT 0 CHECK (warranty_verified IN (0,1));
ALTER TABLE products ADD COLUMN affiliate_link_verified INTEGER NOT NULL DEFAULT 0 CHECK (affiliate_link_verified IN (0,1));
ALTER TABLE products ADD COLUMN evidence_url TEXT;
ALTER TABLE products ADD COLUMN evidence_valid_until TEXT;
ALTER TABLE products ADD COLUMN validation_status TEXT NOT NULL DEFAULT 'pending' CHECK (validation_status IN ('pending','approved','rejected'));
ALTER TABLE products ADD COLUMN validation_notes TEXT NOT NULL DEFAULT '';
ALTER TABLE products ADD COLUMN validated_at TEXT;
ALTER TABLE products ADD COLUMN validated_by TEXT;

CREATE UNIQUE INDEX IF NOT EXISTS idx_products_marketplace_external_id
ON products(marketplace, external_id)
WHERE external_id IS NOT NULL AND trim(external_id) <> '';

CREATE TABLE IF NOT EXISTS product_validation_history (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  product_id TEXT NOT NULL,
  outcome TEXT NOT NULL CHECK (outcome IN ('approved','pending','rejected')),
  criteria_json TEXT NOT NULL,
  evidence_url TEXT,
  notes TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (product_id) REFERENCES products(id)
);
CREATE INDEX IF NOT EXISTS idx_product_validation_history_product
ON product_validation_history(product_id, created_at);

CREATE TRIGGER IF NOT EXISTS products_require_commercial_approval
BEFORE INSERT ON products
WHEN NEW.status = 'published' AND (
  NEW.validation_status IS NOT 'approved'
  OR NEW.price_brl IS NULL OR NEW.price_brl < 80
  OR NEW.commission_percent IS NULL OR NEW.commission_percent < 12
  OR NEW.rating IS NULL OR NEW.rating < 4.0 OR NEW.rating > 5
  OR NEW.seller_name IS NULL OR trim(NEW.seller_name) = ''
  OR NEW.seller_country IS NOT 'BR'
  OR NEW.shipping_origin IS NOT 'BR'
  OR NEW.return_policy_verified IS NOT 1
  OR NEW.warranty_verified IS NOT 1
  OR NEW.affiliate_link_verified IS NOT 1
  OR NEW.evidence_url IS NULL OR trim(NEW.evidence_url) = ''
  OR NEW.evidence_valid_until IS NULL
  OR date(NEW.evidence_valid_until) IS NULL
  OR date(NEW.evidence_valid_until) < date('now')
  OR NEW.validated_at IS NULL OR trim(NEW.validated_at) = ''
  OR NEW.validated_by IS NULL OR trim(NEW.validated_by) = ''
  OR NEW.affiliate_url NOT LIKE 'https://meli.la/%'
)
BEGIN
  SELECT RAISE(ABORT, 'commercial_validation_required');
END;

CREATE TRIGGER IF NOT EXISTS products_require_commercial_approval_update
BEFORE UPDATE ON products
WHEN NEW.status = 'published' AND (
  NEW.validation_status IS NOT 'approved'
  OR NEW.price_brl IS NULL OR NEW.price_brl < 80
  OR NEW.commission_percent IS NULL OR NEW.commission_percent < 12
  OR NEW.rating IS NULL OR NEW.rating < 4.0 OR NEW.rating > 5
  OR NEW.seller_name IS NULL OR trim(NEW.seller_name) = ''
  OR NEW.seller_country IS NOT 'BR'
  OR NEW.shipping_origin IS NOT 'BR'
  OR NEW.return_policy_verified IS NOT 1
  OR NEW.warranty_verified IS NOT 1
  OR NEW.affiliate_link_verified IS NOT 1
  OR NEW.evidence_url IS NULL OR trim(NEW.evidence_url) = ''
  OR NEW.evidence_valid_until IS NULL
  OR date(NEW.evidence_valid_until) IS NULL
  OR date(NEW.evidence_valid_until) < date('now')
  OR NEW.validated_at IS NULL OR trim(NEW.validated_at) = ''
  OR NEW.validated_by IS NULL OR trim(NEW.validated_by) = ''
  OR NEW.affiliate_url NOT LIKE 'https://meli.la/%'
)
BEGIN
  SELECT RAISE(ABORT, 'commercial_validation_required');
END;
