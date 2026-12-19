-- MODAVO (elite-men-luxury) - Schema inicial D1 (modavo-db)
-- Regra de governança: sem preços fixos persistidos; exige rastreio PAP e auditoria de destino.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS catalog_items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  seq_code TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  category TEXT NOT NULL,
  seller_name TEXT,
  ml_item_id TEXT,
  affiliate_url TEXT NOT NULL,
  commission_pct REAL NOT NULL CHECK (commission_pct >= 12.0),
  has_valid_pap_approval INTEGER NOT NULL DEFAULT 0 CHECK (has_valid_pap_approval IN (0, 1)),
  publish_status TEXT NOT NULL DEFAULT 'frozen' CHECK (publish_status IN ('frozen', 'approved', 'blocked')),
  variant_notes TEXT,
  sales_rank INTEGER,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS link_audits (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  item_id INTEGER NOT NULL REFERENCES catalog_items(id) ON DELETE CASCADE,
  source_url TEXT NOT NULL,
  resolved_url TEXT,
  http_status INTEGER,
  destination_type TEXT NOT NULL DEFAULT 'unknown' CHECK (destination_type IN ('product', 'social', 'profile', 'error', 'unknown')),
  is_verified INTEGER NOT NULL DEFAULT 0 CHECK (is_verified IN (0, 1)),
  audit_notes TEXT,
  checked_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS pap_approvals (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  item_id INTEGER NOT NULL REFERENCES catalog_items(id) ON DELETE CASCADE,
  pap_status TEXT NOT NULL CHECK (pap_status IN ('pending', 'approved', 'rejected', 'expired')),
  reviewed_by TEXT,
  notes TEXT,
  reviewed_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS deploy_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  branch_name TEXT NOT NULL,
  wrangler_binding TEXT NOT NULL DEFAULT 'DB',
  database_id TEXT NOT NULL,
  zero_trust_state TEXT NOT NULL DEFAULT 'enforced',
  status TEXT NOT NULL CHECK (status IN ('pending', 'verified', 'failed')),
  notes TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_catalog_status ON catalog_items(publish_status, has_valid_pap_approval);
CREATE INDEX IF NOT EXISTS idx_catalog_sales_rank ON catalog_items(sales_rank);
CREATE INDEX IF NOT EXISTS idx_audits_item_checked ON link_audits(item_id, checked_at DESC);
CREATE INDEX IF NOT EXISTS idx_pap_item_status ON pap_approvals(item_id, pap_status);

-- Registro inicial de prontidão do banco (sem liberar publicação automática)
INSERT INTO deploy_events (branch_name, wrangler_binding, database_id, zero_trust_state, status, notes)
VALUES (
  'main',
  'DB',
  'a7985daf-018d-491c-80f4-2cbac18ed628',
  'enforced',
  'pending',
  'Schema inicial preparado; aguarda confirmação de deploy com binding DB ativo.'
);
