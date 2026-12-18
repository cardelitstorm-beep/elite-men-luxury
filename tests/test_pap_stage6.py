import csv
import json
import tempfile
import unittest
from pathlib import Path

from scripts.auditar_snapshot_pap import audit_snapshot
from scripts.pipeline_pap import reconcile, run_pipeline


class PapStage6Tests(unittest.TestCase):
    def write_inventory(self, path, rows):
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=[
                "id_link", "url_original", "produto_identificado", "status"
            ])
            writer.writeheader()
            writer.writerows(rows)

    def test_exact_url_match_only_and_no_commercial_inference(self):
        audit = {"results": [
            {"id": 10, "affiliate_url": "https://meli.la/a1/", "decision": "pendente"},
            {"id": 11, "affiliate_url": "https://meli.la/a2", "decision": "pendente"},
            {"id": 12, "affiliate_url": "https://meli.la/not-in-inventory", "decision": "pendente"},
        ]}
        inventory = [
            {"id_link": "001", "url_original": "https://meli.la/a1",
             "produto_identificado": "A", "status": "em análise"},
            {"id_link": "002", "url_original": "https://meli.la/a2",
             "produto_identificado": "Título semelhante, não prova vínculo", "status": "em análise"},
        ]
        result = reconcile(audit, inventory)
        self.assertEqual([x["inventory_id"] for x in result["matched"]], ["001", "002"])
        self.assertEqual(len(result["unmatched_pap"]), 1)
        self.assertFalse(result["matched"][0]["commercial_fields_are_independently_verified"])
        self.assertTrue(result["safety"]["does_not_approve_or_publish"])

    def test_duplicate_inventory_url_is_quarantined_not_matched(self):
        audit = {"results": [{"id": 10, "affiliate_url": "https://meli.la/a1"}]}
        inventory = [
            {"id_link": "001", "url_original": "https://meli.la/a1"},
            {"id_link": "002", "url_original": "https://meli.la/a1"},
        ]
        result = reconcile(audit, inventory)
        self.assertEqual(result["matched"], [])
        self.assertEqual(result["ambiguous_duplicate_urls"][0]["inventory_ids"], ["001", "002"])

    def test_duplicate_pap_ids_remain_pending(self):
        result = audit_snapshot({"items": [
            {"id": 10, "status": "publish", "meta": {}},
            {"id": 10, "status": "publish", "meta": {}},
        ]})
        self.assertTrue(all(x["decision"] == "pendente" for x in result["results"]))
        self.assertTrue(all("id_pap_duplicado_no_snapshot" in x["issues"] for x in result["results"]))

    def test_rerun_is_report_idempotent_but_records_each_execution(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            snapshot = root / "snapshot.json"
            inventory = root / "inventario.csv"
            snapshot.write_text(json.dumps({"items": [{
                "id": 1, "title": "Item", "status": "publish",
                "content": "", "meta": {"papafpro_affiliate_link": "https://meli.la/a1"}
            }]}), encoding="utf-8")
            self.write_inventory(inventory, [{
                "id_link": "001", "url_original": "https://meli.la/a1",
                "produto_identificado": "Item", "status": "em análise"
            }])
            output = root / "out"
            history = root / "history.jsonl"
            first = run_pipeline(snapshot, inventory, output, history)
            audit_first = (output / "auditoria-pap.json").read_bytes()
            reconcile_first = (output / "conciliacao-pap-inventario.json").read_bytes()
            second = run_pipeline(snapshot, inventory, output, history)
            self.assertEqual(audit_first, (output / "auditoria-pap.json").read_bytes())
            self.assertEqual(reconcile_first, (output / "conciliacao-pap-inventario.json").read_bytes())
            self.assertNotEqual(first["run_id"], second["run_id"])
            records = [json.loads(line) for line in history.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(records), 2)

    def test_invalid_snapshot_recovers_without_partial_outputs_or_history(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            snapshot = root / "snapshot.json"
            inventory = root / "inventario.csv"
            snapshot.write_text("{invalid", encoding="utf-8")
            self.write_inventory(inventory, [])
            output = root / "out"
            history = root / "history.jsonl"
            with self.assertRaises(json.JSONDecodeError):
                run_pipeline(snapshot, inventory, output, history)
            self.assertFalse(output.exists())
            self.assertFalse(history.exists())

    def test_missing_inventory_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            snapshot = root / "snapshot.json"
            snapshot.write_text(json.dumps({"items": []}), encoding="utf-8")
            with self.assertRaises(FileNotFoundError):
                run_pipeline(snapshot, root / "missing.csv", root / "out", root / "history.jsonl")
            self.assertFalse((root / "out").exists())
            self.assertFalse((root / "history.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
