#!/usr/bin/env python3
"""Exercise the MODAVO D1 schema against SQLite without remote access."""
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[2]
MIGRATIONS = ROOT / "migrations"

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.execute("PRAGMA foreign_keys = ON")

for migration in (
    "0001_init.sql",
    "0002_events_and_metrics.sql",
    "0003_retire_legacy_approval.sql",
    "0004_storefront_fields.sql",
):
    db.executescript((MIGRATIONS / migration).read_text(encoding="utf-8"))

# Legacy approval machinery must not remain in the active catalog schema.
tables = {
    row["name"]
    for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
}
assert "pap_approvals" not in tables
columns = {
    row["name"] for row in db.execute("PRAGMA table_info(catalog_items)")
}
assert "has_valid_pap_approval" not in columns
required_storefront_columns = {
    "listing_url", "price_brl", "rating", "review_count", "sales_text",
    "stock", "image_url", "marketplace", "commission_confirmed",
    "commission_evidence_ref", "price_exception_ref",
}
assert required_storefront_columns <= columns, required_storefront_columns - columns
triggers = {
    row["name"]
    for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'trigger'")
}
assert not any("pap" in name.lower() for name in triggers)

# Publication status is no longer coupled to a legacy approval record.
db.execute(
    """INSERT INTO catalog_items
       (seq_code, title, category, affiliate_url, commission_pct, publish_status)
       VALUES (?, ?, ?, ?, ?, 'approved')""",
    ("RTEST", "Item de teste", "pulseiras", "https://meli.la/teste", 12.0),
)
item_id = db.execute(
    "SELECT id FROM catalog_items WHERE seq_code = 'RTEST'"
).fetchone()["id"]

db.execute(
    "UPDATE catalog_items SET publish_status = 'frozen' WHERE id = ?", (item_id,)
)
db.execute(
    "UPDATE catalog_items SET publish_status = 'approved' WHERE id = ?", (item_id,)
)

# Clicks and conversions persist and aggregate independently (no join multiplication).
db.execute(
    "INSERT INTO click_events (item_id, event_key, referrer) VALUES (?, ?, ?)",
    (item_id, "click-1", "https://modavo.example"),
)
try:
    db.execute(
        "INSERT INTO click_events (item_id, event_key) VALUES (?, ?)",
        (item_id, "click-1"),
    )
    raise AssertionError("Duplicate click event key was accepted")
except sqlite3.IntegrityError:
    pass

db.execute(
    """INSERT INTO conversion_events
       (item_id, order_reference, commission_brl, source, confirmed)
       VALUES (?, ?, ?, 'marketplace_report', 1)""",
    (item_id, "order-1", 18.50),
)
try:
    db.execute(
        """INSERT INTO conversion_events
           (item_id, order_reference, commission_brl)
           VALUES (?, ?, ?)""",
        (item_id, "order-1", 18.50),
    )
    raise AssertionError("Duplicate order reference was accepted")
except sqlite3.IntegrityError:
    pass

metrics = db.execute(
    "SELECT * FROM catalog_item_metrics WHERE item_id = ?", (item_id,)
).fetchone()
assert metrics["clicks"] == 1
assert metrics["conversions"] == 1
assert metrics["confirmed_conversions"] == 1
assert abs(metrics["confirmed_commission_brl"] - 18.50) < 1e-9

print("D1 migrations 0001 + 0002 + 0003 + 0004: PASS (approval retired, storefront fields, events, uniqueness, metrics).")
