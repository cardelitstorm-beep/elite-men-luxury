import csv
import json
import tempfile
import unittest
from pathlib import Path

from scripts.pipeline_pap import reconcile, run_pipeline


class PapPipelineTests(unittest.TestCase):
    def test_reconciliation_uses_exact_url_and_does_not_claim_approval(self):
        audit = {"results": [
            {"id": 7, "affiliate_url": "https://meli.la/abc/", "decision": "pendente"},
            {"id": 8, "affiliate_url": "https://meli.la/missing", "decision": "pendente"}
        ]}
        inventory = [
            {"id_link": "001", "url_original": "https://meli.la/abc",
             "produto_identificado": "Item", "status": "em análise"}
        ]
        result = reconcile(audit, inventory)
        self.assertEqual(len(result["matched"]), 1)
        self.assertEqual(result["matched"][0]["match_method"], "exact_affiliate_url")
        self.assertFalse(result["matched"][0]["commercial_fields_are_independently_verified"])
        self.assertEqual(len(result["unmatched_pap"]), 1)
        self.assertTrue(result["safety"]["does_not_approve_or_publish"])

    def test_ambiguous_inventory_url_is_not_matched(self):
        audit = {"results": [{"id": 7, "affiliate_url": "https://meli.la/abc"}]}
        inventory = [
            {"id_link": "001", "url_original": "https://meli.la/abc"},
            {"id_link": "002", "url_original": "https://meli.la/abc"}
        ]
        result = reconcile(audit, inventory)
        self.assertEqual(result["matched"], [])
        self.assertEqual(len(result["ambiguous_duplicate_urls"]), 1)

    def test_pipeline_writes_audit_reconciliation_and_history(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            snapshot = root / "snapshot.json"
            inventory = root / "inventario.csv"
            snapshot.write_text(json.dumps({"items": [{
                "id": 1, "title": "Produto", "status": "publish",
                "content": "", "meta": {"papafpro_affiliate_link": "https://meli.la/abc"}
            }]}), encoding="utf-8")
            with inventory.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=[
                    "id_link", "url_original", "produto_identificado", "status"
                ])
                writer.writeheader()
                writer.writerow({"id_link": "001", "url_original": "https://meli.la/abc",
                                 "produto_identificado": "Produto", "status": "em análise"})
            out = root / "out"
            history = root / "history" / "runs.jsonl"
            result = run_pipeline(snapshot, inventory, out, history)
            self.assertEqual(result["audit_items"], 1)
            self.assertEqual(result["matched"], 1)
            self.assertTrue((out / "auditoria-pap.json").exists())
            self.assertTrue((out / "conciliacao-pap-inventario.json").exists())
            self.assertEqual(len(history.read_text(encoding="utf-8").splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
