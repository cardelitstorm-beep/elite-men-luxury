-- MODAVO D1 - migration 0002
-- Additive migration: preserves the catalog_items model established by 0001_init.sql.
-- Wrangler records successful application in its D1 migration history (d1_migrations).
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS click_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  item_id INTEGER NOT NULL REFERENCES catalog_items(id) ON DELETE CASCADE,
  event_key TEXT UNIQUE,
  event_type TEXT NOT NULL DEFAULT 'affiliate_click'
    CHECK (event_type IN ('affiliate_click')),
  referrer TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_click_events_item_created
  ON click_events(item_id, created_at DESC);

CREATE TABLE IF NOT EXISTS conversion_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  item_id INTEGER REFERENCES catalog_items(id) ON DELETE SET NULL,
  order_reference TEXT,
  commission_brl REAL CHECK (commission_brl IS NULL OR commission_brl >= 0),
  source TEXT NOT NULL DEFAULT 'manual'
    CHECK (source IN ('manual', 'marketplace_report', 'api_import')),
  confirmed INTEGER NOT NULL DEFAULT 0 CHECK (confirmed IN (0, 1)),
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_conversion_order_reference_unique
  ON conversion_events(order_reference)
  WHERE order_reference IS NOT NULL AND order_reference <> '';

CREATE INDEX IF NOT EXISTS idx_conversion_item_created
  ON conversion_events(item_id, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_conversion_confirmed_created
  ON conversion_events(confirmed, created_at DESC);

-- One authoritative PAP decision per item: the newest approval record (highest id).
-- Keep the denormalized catalog flag synchronized with that decision.
CREATE TRIGGER IF NOT EXISTS trg_pap_insert_sync_catalog
AFTER INSERT ON pap_approvals
BEGIN
  UPDATE catalog_items
     SET has_valid_pap_approval = CASE
           WHEN (SELECT pap_status FROM pap_approvals
                  WHERE item_id = NEW.item_id ORDER BY id DESC LIMIT 1) = 'approved'
           THEN 1 ELSE 0 END,
         publish_status = CASE
           WHEN COALESCE((SELECT pap_status FROM pap_approvals
                  WHERE item_id = NEW.item_id ORDER BY id DESC LIMIT 1), '') <> 'approved'
                AND publish_status = 'approved'
           THEN 'frozen' ELSE publish_status END,
         updated_at = datetime('now')
   WHERE id = NEW.item_id;
END;

CREATE TRIGGER IF NOT EXISTS trg_pap_update_sync_catalog
AFTER UPDATE OF item_id, pap_status ON pap_approvals
BEGIN
  UPDATE catalog_items
     SET has_valid_pap_approval = CASE
           WHEN (SELECT pap_status FROM pap_approvals
                  WHERE item_id = NEW.item_id ORDER BY id DESC LIMIT 1) = 'approved'
           THEN 1 ELSE 0 END,
         publish_status = CASE
           WHEN COALESCE((SELECT pap_status FROM pap_approvals
                  WHERE item_id = NEW.item_id ORDER BY id DESC LIMIT 1), '') <> 'approved'
                AND publish_status = 'approved'
           THEN 'frozen' ELSE publish_status END,
         updated_at = datetime('now')
   WHERE id = NEW.item_id;

  UPDATE catalog_items
     SET has_valid_pap_approval = CASE
           WHEN (SELECT pap_status FROM pap_approvals
                  WHERE item_id = OLD.item_id ORDER BY id DESC LIMIT 1) = 'approved'
           THEN 1 ELSE 0 END,
         publish_status = CASE
           WHEN COALESCE((SELECT pap_status FROM pap_approvals
                  WHERE item_id = OLD.item_id ORDER BY id DESC LIMIT 1), '') <> 'approved'
                AND publish_status = 'approved'
           THEN 'frozen' ELSE publish_status END,
         updated_at = datetime('now')
   WHERE id = OLD.item_id AND OLD.item_id <> NEW.item_id;
END;

CREATE TRIGGER IF NOT EXISTS trg_pap_delete_sync_catalog
AFTER DELETE ON pap_approvals
BEGIN
  UPDATE catalog_items
     SET has_valid_pap_approval = CASE
           WHEN (SELECT pap_status FROM pap_approvals
                  WHERE item_id = OLD.item_id ORDER BY id DESC LIMIT 1) = 'approved'
           THEN 1 ELSE 0 END,
         publish_status = CASE
           WHEN COALESCE((SELECT pap_status FROM pap_approvals
                  WHERE item_id = OLD.item_id ORDER BY id DESC LIMIT 1), '') <> 'approved'
                AND publish_status = 'approved'
           THEN 'frozen' ELSE publish_status END,
         updated_at = datetime('now')
   WHERE id = OLD.item_id;
END;

-- The denormalized flag is not an independent approval source.
CREATE TRIGGER IF NOT EXISTS trg_catalog_require_pap_flag_on_insert
BEFORE INSERT ON catalog_items
WHEN NEW.has_valid_pap_approval = 1
BEGIN
  SELECT RAISE(ABORT, 'PAP approval required for has_valid_pap_approval');
END;

CREATE TRIGGER IF NOT EXISTS trg_catalog_require_pap_flag_on_update
BEFORE UPDATE OF has_valid_pap_approval ON catalog_items
WHEN NEW.has_valid_pap_approval = 1
 AND COALESCE((
   SELECT pap_status FROM pap_approvals
    WHERE item_id = NEW.id ORDER BY id DESC LIMIT 1
 ), '') <> 'approved'
BEGIN
  SELECT RAISE(ABORT, 'PAP approval required for has_valid_pap_approval');
END;

-- Defense in depth: publication status cannot be set without a latest approved PAP record.
CREATE TRIGGER IF NOT EXISTS trg_catalog_require_pap_before_approve
BEFORE UPDATE OF publish_status ON catalog_items
WHEN NEW.publish_status = 'approved'
 AND COALESCE((
   SELECT pap_status FROM pap_approvals
    WHERE item_id = NEW.id ORDER BY id DESC LIMIT 1
 ), '') <> 'approved'
BEGIN
  SELECT RAISE(ABORT, 'PAP approval required before catalog publication');
END;

-- Metrics view avoids join multiplication between click and conversion rows.
CREATE VIEW IF NOT EXISTS catalog_item_metrics AS
SELECT
  c.id AS item_id,
  c.seq_code,
  c.title,
  c.category,
  c.publish_status,
  (SELECT COUNT(*) FROM click_events ce WHERE ce.item_id = c.id) AS clicks,
  (SELECT COUNT(*) FROM conversion_events ve WHERE ve.item_id = c.id) AS conversions,
  (SELECT COUNT(*) FROM conversion_events ve
    WHERE ve.item_id = c.id AND ve.confirmed = 1) AS confirmed_conversions,
  (SELECT COALESCE(SUM(ve.commission_brl), 0)
     FROM conversion_events ve
    WHERE ve.item_id = c.id AND ve.confirmed = 1) AS confirmed_commission_brl
FROM catalog_items c;
