import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "sincronizar_mercadolivre.py"
SPEC = importlib.util.spec_from_file_location("modavo_sync", SCRIPT)
sync = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sync)


class SyncDryRunTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old_cwd = os.getcwd()
        os.chdir(self.temp.name)
        Path("public").mkdir()
        self.catalog = {
            "products": [{
                "item_id": "MLB123456789",
                "title": "Título anterior",
                "affiliate_url": "https://meli.la/abc123",
            }]
        }
        Path("catalogo-publico.json").write_text(
            json.dumps(self.catalog, ensure_ascii=False), encoding="utf-8"
        )
        sync.CATALOG = "catalogo-publico.json"
        sync.PUBLIC_CATALOG = "public/catalogo-publico.json"

    def tearDown(self):
        os.chdir(self.old_cwd)
        self.temp.cleanup()

    def run_sync(self, dry_run):
        item = {
            "id": "MLB123456789",
            "title": "Título atualizado",
            "status": "active",
            "condition": "new",
            "pictures": [{"secure_url": "https://http2.mlstatic.com/image.jpg"}],
            "available_quantity": 8,
            "permalink": "https://produto.mercadolivre.com.br/MLB-123456789",
        }
        env = {
            "MERCADOLIBRE_ACCESS_TOKEN": "test-token",
            "ML_ITEM_ID": "MLB123456789",
            "ML_DRY_RUN": dry_run,
        }
        output = io.StringIO()
        with patch.dict(os.environ, env, clear=True), patch.object(
            sync, "get_item", return_value=item
        ), patch.object(sync.time, "sleep"), contextlib.redirect_stdout(output):
            sync.main()
        return json.loads(output.getvalue().splitlines()[-1])

    def test_dry_run_does_not_write_either_catalog_copy(self):
        before = Path("catalogo-publico.json").read_bytes()
        result = self.run_sync("true")
        self.assertTrue(result["dry_run"])
        self.assertFalse(result["saved"])
        self.assertEqual(Path("catalogo-publico.json").read_bytes(), before)
        self.assertFalse(Path("public/catalogo-publico.json").exists())

    def test_explicit_live_sync_updates_both_catalog_copies(self):
        result = self.run_sync("false")
        self.assertFalse(result["dry_run"])
        self.assertTrue(result["saved"])
        root = Path("catalogo-publico.json").read_bytes()
        public = Path("public/catalogo-publico.json").read_bytes()
        self.assertEqual(root, public)
        updated = json.loads(root)
        product = updated["products"][0]
        self.assertEqual(product["title"], "Título atualizado")
        self.assertEqual(product["affiliate_url"], "https://meli.la/abc123")
        self.assertEqual(product["url"], "https://meli.la/abc123")


if __name__ == "__main__":
    unittest.main()
