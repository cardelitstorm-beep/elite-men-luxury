import csv
import json
import os
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class ImporterSqlTests(unittest.TestCase):
    def test_two_runs_are_idempotent_and_preserve_urls(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            sql1, report1 = tmp / "run1.sql", tmp / "run1.json"
            sql2, report2 = tmp / "run2.sql", tmp / "run2.json"
            script = ROOT / "scripts" / "importar_catalogo_staging.mjs"
            for sql_path, report_path in ((sql1, report1), (sql2, report2)):
                subprocess.run([
                    "node", str(script), "--output", str(sql_path), "--report", str(report_path)
                ], cwd=ROOT, check=True, capture_output=True, text=True)

            first = json.loads(report1.read_text())
            second = json.loads(report2.read_text())
            self.assertEqual(first["expected_imported"], 94)
            self.assertEqual(first["expected_quarantined"], 52)
            self.assertNotEqual(first["run_id"], second["run_id"])

            db = sqlite3.connect(":memory:")
            db.execute("PRAGMA foreign_keys=ON")
            db.executescript("""
              CREATE TABLE catalog_products(
                id TEXT PRIMARY KEY, canonical_key TEXT UNIQUE, title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '', category TEXT NOT NULL,
                attributes_json TEXT NOT NULL DEFAULT '{}'
              );
              CREATE TABLE marketplace_offers(
                id TEXT PRIMARY KEY, product_id TEXT NOT NULL, marketplace TEXT NOT NULL,
                external_id TEXT, title_override TEXT, affiliate_url TEXT NOT NULL,
                affiliate_link_verified INTEGER NOT NULL DEFAULT 0, price_brl REAL,
                commission_percent REAL, seller_name TEXT, status TEXT NOT NULL DEFAULT 'draft',
                validation_status TEXT NOT NULL DEFAULT 'pending', validation_notes TEXT NOT NULL DEFAULT '',
                source_snapshot_hash TEXT, FOREIGN KEY(product_id) REFERENCES catalog_products(id),
                UNIQUE(marketplace,external_id), UNIQUE(marketplace,affiliate_url)
              );
            """)
            db.executescript((ROOT / "migrations" / "0005_import_ledger_quarantine.sql").read_text())
            db.executescript(sql1.read_text())
            urls_before = dict(db.execute("SELECT id,affiliate_url FROM marketplace_offers"))
            self.assertEqual(len(urls_before), 94)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM catalog_products").fetchone()[0], 94)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM modavo_import_rows").fetchone()[0], 146)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM modavo_import_quarantine").fetchone()[0], 52)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM marketplace_offers WHERE status='draft' AND validation_status='pending' AND affiliate_link_verified=0 AND commission_percent IS NULL").fetchone()[0], 94)

            db.executescript(sql2.read_text())
            urls_after = dict(db.execute("SELECT id,affiliate_url FROM marketplace_offers"))
            self.assertEqual(urls_after, urls_before)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM marketplace_offers").fetchone()[0], 94)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM catalog_products").fetchone()[0], 94)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM modavo_import_rows").fetchone()[0], 146)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM modavo_import_quarantine").fetchone()[0], 52)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM modavo_import_runs").fetchone()[0], 2)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM modavo_import_run_rows").fetchone()[0], 292)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM modavo_import_run_rows WHERE action='already_seen'").fetchone()[0], 146)

            reason_counts = dict(db.execute("SELECT reason,COUNT(*) FROM modavo_import_quarantine GROUP BY reason"))
            self.assertEqual(reason_counts, {
                "missing_mlb":36, "missing_affiliate_url":1, "missing_title":1,
                "conflict_multi_mlb":1, "duplicate_external_id":4, "excluded_commercial":9
            })
            self.assertEqual(db.execute("SELECT COUNT(*) FROM modavo_import_quarantine WHERE source_key='128' AND reason='conflict_multi_mlb'").fetchone()[0], 1)
            for source_id in ("148","204","203","214"):
                self.assertEqual(db.execute("SELECT COUNT(*) FROM modavo_import_quarantine WHERE source_key=? AND reason='duplicate_external_id'", (source_id,)).fetchone()[0], 1)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM marketplace_offers WHERE status='published' OR validation_status='approved'").fetchone()[0], 0)

            # Simula falha entre a criação da oferta e o ledger: a próxima execução reconstitui o ledger sem duplicar nem reescrever URL.
            recovered_source_id = first["imported_source_ids"][0]
            db.execute("DELETE FROM modavo_import_rows WHERE source_key=?", (recovered_source_id,))
            sql3, report3 = tmp / "run3.sql", tmp / "run3.json"
            subprocess.run(["node", str(script), "--output", str(sql3), "--report", str(report3)], cwd=ROOT, check=True, capture_output=True, text=True)
            third = json.loads(report3.read_text())
            db.executescript(sql3.read_text())
            self.assertEqual(db.execute("SELECT COUNT(*) FROM marketplace_offers").fetchone()[0], 94)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM catalog_products").fetchone()[0], 94)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM modavo_import_rows").fetchone()[0], 146)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM modavo_import_run_rows WHERE run_id=? AND action='imported'", (third["run_id"],)).fetchone()[0], 1)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM modavo_import_run_rows WHERE run_id=? AND action='already_seen'", (third["run_id"],)).fetchone()[0], 145)

            # Every imported original URL is byte-for-byte equal to the inventory CSV value.
            with (ROOT / "inventario.csv").open(encoding="utf-8", newline="") as handle:
                source_rows = {row["id_link"]: row["url_original"] for row in csv.DictReader(handle)}
            stored = db.execute("""
              SELECT r.source_key,r.original_affiliate_url,o.affiliate_url
              FROM modavo_import_rows r JOIN marketplace_offers o ON o.id=r.offer_id
              WHERE r.disposition='imported'
            """).fetchall()
            self.assertEqual(len(stored), 94)
            for source_id, original, stored_url in stored:
                self.assertEqual(original, source_rows[source_id])
                self.assertEqual(stored_url, source_rows[source_id])

            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE marketplace_offers SET affiliate_url='https://meli.la/changed' WHERE id=?", (next(iter(urls_before)),))
            db.close()

if __name__ == "__main__":
    unittest.main()
