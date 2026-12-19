-- Evidence gates for MODAVO publication. Applied locally/CI only; remote D1 remains unauthorized.
ALTER TABLE products
  ADD COLUMN pap_approved INTEGER NOT NULL DEFAULT 0
  CHECK (pap_approved IN (0, 1));

ALTER TABLE products
  ADD COLUMN pap_evidence_ref TEXT;

ALTER TABLE products
  ADD COLUMN affiliate_link_verified INTEGER NOT NULL DEFAULT 0
  CHECK (affiliate_link_verified IN (0, 1));

CREATE INDEX IF NOT EXISTS idx_products_publication_gate
  ON products(
    status,
    marketplace,
    commission_rate,
    commission_confirmed,
    pap_approved,
    affiliate_link_verified
  );
