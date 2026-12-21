#!/usr/bin/env python3
"""Exercise the complete MODAVO D1 schema against SQLite without remote access."""
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[2]
MIGRATIONS = ROOT / "migrations"

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.execute("PRAGMA foreign_keys = ON")

for migration in ("0001_init.sql", "0002_events_pap_guard.sql"):
    db.executescript((MIGRATIONS / migration).read_text(encoding="utf-8"))

# The original catalog model remains authoritative.
db.execute(
    """INSERT INTO catalog_items
       (seq_code, title, category, affiliate_url, commission_pct)
       VALUES (?, ?, ?, ?, ?)""",
    ("RTEST", "Item de teste", "pulseiras", "https://meli.la/teste", 12.0),
)
item_id = db.execute(
    "SELECT id FROM catalog_items WHERE seq_code = 'RTEST'"
).fetchone()["id"]

# Neither the denormalized approval flag nor publication may bypass PAP records.
try:
    db.execute(
        "UPDATE catalog_items SET has_valid_pap_approval = 1 WHERE id = ?",
        (item_id,),
    )
    raise AssertionError("PAP flag was accepted without an approval record")
except sqlite3.IntegrityError as exc:
    assert "PAP approval required" in str(exc)

try:
    db.execute(
        "UPDATE catalog_items SET publish_status = 'approved' WHERE id = ?",
        (item_id,),
    )
    raise AssertionError("Publication without PAP approval was accepted")
except sqlite3.IntegrityError as exc:
    assert "PAP approval required" in str(exc)

# The latest PAP decision controls the denormalized flag and freezes publication
# when an approval is subsequently revoked.
db.execute(
    "INSERT INTO pap_approvals (item_id, pap_status) VALUES (?, 'approved')",
    (item_id,),
)
row = db.execute(
    "SELECT has_valid_pap_approval FROM catalog_items WHERE id = ?", (item_id,)
).fetchone()
assert row["has_valid_pap_approval"] == 1

db.execute(
    "UPDATE catalog_items SET publish_status = 'approved' WHERE id = ?",
    (item_id,),
)
db.execute(
    "INSERT INTO pap_approvals (item_id, pap_status) VALUES (?, 'expired')",
    (item_id,),
)
row = db.execute(
    "SELECT has_valid_pap_approval, publish_status FROM catalog_items WHERE id = ?",
    (item_id,),
).fetchone()
assert row["has_valid_pap_approval"] == 0
assert row["publish_status"] == "frozen"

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

# Moving a PAP record must recalculate both the old and new catalog items.
db.execute(
    """INSERT INTO catalog_items
       (seq_code, title, category, affiliate_url, commission_pct)
       VALUES ('RTEST2', 'Segundo item', 'aneis', 'https://meli.la/teste2', 12.0)"""
)
second_id = db.execute(
    "SELECT id FROM catalog_items WHERE seq_code = 'RTEST2'"
).fetchone()["id"]
db.execute(
    "INSERT INTO pap_approvals (item_id, pap_status) VALUES (?, 'approved')",
    (second_id,),
)
pap_id = db.execute(
    "SELECT id FROM pap_approvals WHERE item_id = ?", (item_id,)
).fetchone()["id"]
db.execute(
    "UPDATE pap_approvals SET item_id = ? WHERE id = ?", (second_id, pap_id)
)
old_flag = db.execute(
    "SELECT has_valid_pap_approval FROM catalog_items WHERE id = ?", (item_id,)
).fetchone()[0]
new_flag = db.execute(
    "SELECT has_valid_pap_approval FROM catalog_items WHERE id = ?", (second_id,)
).fetchone()[0]
assert old_flag == 0 and new_flag == 1

print("D1 migrations 0001 + 0002: PASS (schema, PAP guards, events, uniqueness, metrics, reassignment).")
