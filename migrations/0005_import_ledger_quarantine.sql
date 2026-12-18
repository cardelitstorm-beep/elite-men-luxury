-- MODAVO: trilha idempotente de importacao e quarentena para staging.
CREATE TABLE IF NOT EXISTS modavo_import_runs (
  run_id TEXT PRIMARY KEY,
  source_sha256 TEXT NOT NULL,
  source_rows INTEGER NOT NULL,
  expected_imported INTEGER NOT NULL,
  expected_quarantined INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'prepared' CHECK(status IN ('prepared','applied','failed')),
  started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  finished_at TEXT
);

CREATE TABLE IF NOT EXISTS modavo_import_rows (
  source_key TEXT NOT NULL,
  source_hash TEXT NOT NULL,
  first_run_id TEXT NOT NULL,
  disposition TEXT NOT NULL CHECK(disposition IN ('imported','quarantined')),
  reason TEXT,
  product_id TEXT,
  offer_id TEXT,
  original_affiliate_url TEXT,
  payload_json TEXT NOT NULL,
  first_seen_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY(source_key, source_hash),
  FOREIGN KEY(first_run_id) REFERENCES modavo_import_runs(run_id)
);

CREATE TABLE IF NOT EXISTS modavo_import_run_rows (
  run_id TEXT NOT NULL,
  source_key TEXT NOT NULL,
  source_hash TEXT NOT NULL,
  action TEXT NOT NULL CHECK(action IN ('imported','quarantined','already_seen','source_changed')),
  reason TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY(run_id, source_key),
  FOREIGN KEY(run_id) REFERENCES modavo_import_runs(run_id)
);

CREATE TABLE IF NOT EXISTS modavo_import_quarantine (
  id TEXT PRIMARY KEY,
  source_key TEXT NOT NULL,
  source_hash TEXT NOT NULL,
  reason TEXT NOT NULL,
  first_run_id TEXT NOT NULL,
  original_affiliate_url TEXT,
  payload_json TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(source_key, source_hash, reason),
  FOREIGN KEY(first_run_id) REFERENCES modavo_import_runs(run_id)
);

CREATE INDEX IF NOT EXISTS idx_modavo_import_rows_source
ON modavo_import_rows(source_key, first_seen_at);
CREATE INDEX IF NOT EXISTS idx_modavo_import_quarantine_reason
ON modavo_import_quarantine(reason, source_key);

-- Um link afiliado importado e uma identidade imutavel. Trocas exigem nova oferta.
CREATE TRIGGER IF NOT EXISTS marketplace_offers_affiliate_url_immutable
BEFORE UPDATE OF affiliate_url ON marketplace_offers
WHEN NEW.affiliate_url IS NOT OLD.affiliate_url
BEGIN
  SELECT RAISE(ABORT, 'affiliate_url_is_immutable_create_new_offer');
END;

-- Impede que o ledger declare importacao se a URL gravada divergir do CSV original.
CREATE TRIGGER IF NOT EXISTS modavo_import_rows_offer_url_guard
BEFORE INSERT ON modavo_import_rows
WHEN NEW.disposition='imported'
 AND EXISTS (
   SELECT 1 FROM marketplace_offers
   WHERE id=NEW.offer_id
     AND (
       affiliate_url IS NOT NEW.original_affiliate_url
       OR product_id IS NOT NEW.product_id
       OR external_id IS NOT substr(NEW.product_id,3)
       OR marketplace IS NOT 'mercado_livre'
       OR status IS NOT 'draft'
       OR validation_status IS NOT 'pending'
       OR affiliate_link_verified IS NOT 0
       OR commission_percent IS NOT NULL
     )
 )
BEGIN
  SELECT RAISE(ABORT, 'import_affiliate_url_mismatch');
END;
