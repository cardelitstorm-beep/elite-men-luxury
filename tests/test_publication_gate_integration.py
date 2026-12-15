import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = REPO_ROOT / "scripts" / "validar_catalogo.py"

REQUIRED_INDEX_GATES = """papApproval.source === 'PAP'
papApproval.meta_key === '_modavo_publicacao_aprovada'
String(papApproval.meta_value || '') === '1'
papApproval.evidence_ref
"""


class PublicationGateIntegrationTests(unittest.TestCase):
    """Exercise the real validator end-to-end with isolated fixture repositories."""

    def run_validator(self, *, approval=None, master_status="aprovado",
                      commission="12%", pap_id="123", include_index_gates=True,\n                      duplicate_pap_id=False):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            scripts = root / "scripts"
            scripts.mkdir()
            shutil.copy2(VALIDATOR, scripts / "validar_catalogo.py")

            inventory_fields = [
                "id_link", "url_original", "produto_identificado", "preco_brl",
                "comissao_percentual", "vendedor", "status", "observacoes",
                "pap_id", "pap_status",
            ]
            with (root / "inventario.csv").open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=inventory_fields)
                writer.writeheader()
                record = {
                    "id_link": "001",
                    "url_original": "https://meli.la/abc",
                    "produto_identificado": "Produto de teste",
                    "preco_brl": "100.00",
                    "comissao_percentual": commission,
                    "vendedor": "Vendedor de teste",
                    "status": master_status,
                    "observacoes": "",
                    "pap_id": "123",
                    "pap_status": "aprovado",
                }
                writer.writerow(record)
                if duplicate_pap_id:
                    duplicate_record = dict(record)
                    duplicate_record["id_link"] = "002"
                    writer.writerow(duplicate_record)

            if approval is None:
                approval = {
                    "source": "PAP",
                    "meta_key": "_modavo_publicacao_aprovada",
                    "meta_value": "1",
                    "pap_id": pap_id,
                    "verified_at": "2026-12-14T00:00:00Z",
                    "evidence_ref": "fixture:pap-approval-123",
                }
            product = {
                "item_id": "MLB1234567890",
                "affiliate_url": "https://meli.la/abc",
            }
            if approval is not False:
                product["pap_approval"] = approval
            catalog = {"products": [product]}
            (root / "catalogo-publico.json").write_text(
                json.dumps(catalog), encoding="utf-8"
            )
            index = REQUIRED_INDEX_GATES if include_index_gates else "<main>sem trava</main>"
            (root / "index.html").write_text(index, encoding="utf-8")

            return subprocess.run(
                [sys.executable, str(scripts / "validar_catalogo.py")],
                cwd=root, capture_output=True, text=True, check=False,
            )

    def test_false_pap_approval_is_blocked(self):
        approval = {
            "source": "PAP",
            "meta_key": "_modavo_publicacao_aprovada",
            "meta_value": "0",
            "pap_id": "123",
            "verified_at": "2026-12-14T00:00:00Z",
            "evidence_ref": "fixture:pap-approval-123",
        }
        result = self.run_validator(approval=approval)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("sem evidência de aprovação PAP verificada", result.stdout)

    def test_missing_pap_approval_is_blocked(self):
        result = self.run_validator(approval=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("sem evidência de aprovação PAP verificada", result.stdout)

    def test_pending_commission_is_blocked(self):
        result = self.run_validator(commission="pendente")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("comissão do PAP ID 123 ausente, pendente ou abaixo de 12%", result.stdout)

    def test_malformed_commission_is_blocked(self):
        result = self.run_validator(commission="doze por cento")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("comissão do PAP ID 123 ausente, pendente ou abaixo de 12%", result.stdout)

    def test_valid_pap_and_exactly_12_percent_pass(self):
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_unknown_pap_id_is_blocked(self):
        result = self.run_validator(pap_id="999")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("não localizado no inventário mestre", result.stdout)

    def test_non_approved_master_record_is_blocked(self):
        result = self.run_validator(master_status="em análise")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("não está aprovado no inventário mestre", result.stdout)

    def test_commission_below_12_percent_is_blocked(self):
        result = self.run_validator(commission="11.99%")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("abaixo de 12%", result.stdout)

    def test_missing_commission_is_blocked(self):
        result = self.run_validator(commission="")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("comissão", result.stdout.lower())

    def test_non_finite_commissions_are_blocked(self):
        for commission in ("NaN", "Infinity", "-Infinity", "1e309"):
            with self.subTest(commission=commission):
                result = self.run_validator(commission=commission)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(
                    "comissão do PAP ID 123 ausente, pendente ou abaixo de 12%",
                    result.stdout,
                )

    def test_duplicate_pap_id_in_master_inventory_is_blocked(self):
        result = self.run_validator(duplicate_pap_id=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Inventário contém pap_id duplicado: 123", result.stdout)


    def test_missing_pap_evidence_is_blocked(self):
        approval = {
            "source": "PAP",
            "meta_key": "_modavo_publicacao_aprovada",
            "meta_value": "1",
            "pap_id": "123",
            "verified_at": "2026-12-14T00:00:00Z",
            "evidence_ref": "",
        }
        result = self.run_validator(approval=approval)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("sem evidência de aprovação PAP verificada", result.stdout)

    def test_missing_frontend_pap_gate_is_blocked(self):
        result = self.run_validator(include_index_gates=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("contrato completo fail-closed", result.stdout)


if __name__ == "__main__":
    unittest.main()
