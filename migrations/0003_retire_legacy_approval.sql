-- MODAVO D1 - migration 0003
-- Retire the legacy approval subsystem without rewriting migrations already recorded.
-- The catalog publication status is now managed by the MODAVO operating workflow.

DROP TRIGGER IF EXISTS trg_pap_insert_sync_catalog;
DROP TRIGGER IF EXISTS trg_pap_update_sync_catalog;
DROP TRIGGER IF EXISTS trg_pap_delete_sync_catalog;
DROP TRIGGER IF EXISTS trg_catalog_require_pap_flag_on_insert;
DROP TRIGGER IF EXISTS trg_catalog_require_pap_flag_on_update;
DROP TRIGGER IF EXISTS trg_catalog_require_pap_before_approve;

DROP INDEX IF EXISTS idx_pap_item_status;
DROP INDEX IF EXISTS idx_catalog_status;
DROP TABLE IF EXISTS pap_approvals;

ALTER TABLE catalog_items DROP COLUMN has_valid_pap_approval;
CREATE INDEX IF NOT EXISTS idx_catalog_publish_status ON catalog_items(publish_status);
