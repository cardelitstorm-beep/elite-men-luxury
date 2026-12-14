import json
import tempfile
import unittest
from pathlib import Path

from scripts.registrar_execucao_pap import append_record, build_record


class PapExecutionHistoryTests(unittest.TestCase):
    def test_record_contains_hashes_timestamp_and_counts(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            snapshot = root / "snapshot.json"
            audit = root / "audit.json"
            snapshot.write_text(json.dumps({"items": [{"id": 1}, {"id": 2}]}), encoding="utf-8")
            audit.write_text(json.dumps({
                "source": "snapshot_pap_autenticado",
                "results": [
                    {"decision": "pendente"},
                    {"decision": "elegivel_para_revisao_humana"}
                ]
            }), encoding="utf-8")
            record = build_record(snapshot, audit)
            self.assertEqual(record["snapshot_items"], 2)
            self.assertEqual(record["audited_items"], 2)
            self.assertEqual(record["pending_items"], 1)
            self.assertEqual(len(record["snapshot_sha256"]), 64)
            self.assertEqual(len(record["audit_sha256"]), 64)
            self.assertTrue(record["executed_at_utc"].endswith("+00:00"))
            self.assertTrue(record["does_not_approve_or_publish"])

    def test_history_appends_without_overwriting_previous_run(self):
        with tempfile.TemporaryDirectory() as temp:
            history = Path(temp) / "history.jsonl"
            append_record(history, {"run_id": "one"})
            append_record(history, {"run_id": "two"})
            rows = [json.loads(line) for line in history.read_text().splitlines()]
            self.assertEqual([row["run_id"] for row in rows], ["one", "two"])


if __name__ == "__main__":
    unittest.main()
