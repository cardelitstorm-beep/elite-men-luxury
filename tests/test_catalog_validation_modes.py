import csv
import json

from scripts.validar_catalogo import validate_public_catalog


IDS = ["001", "012", "015", "028", "029", "030", "035"]


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def make_fixture(root, products):
    inventory = []
    classification = []
    for product in products:
        inventory.append({"id_link": product["id"], "produto_identificado": product["title"], "url_original": product["affiliate_url"], "status": "em análise"})
        classification.append({"id_link": product["id"], "categoria_principal": product["category"]})
    write_csv(root / "inventario.csv", inventory)
    write_csv(root / "catalogo" / "classificacao_inventario.csv", classification)
    (root / "catalogo-publico.json").write_text(json.dumps({"categories": ["Pulseiras", "Kits e conjuntos", "Colares e correntes", "Anéis", "Pingentes", "Acessórios"], "products": products}), encoding="utf-8")


def test_audit_mode_requires_empty_catalog(tmp_path):
    (tmp_path / "catalogo-publico.json").write_text('{"products":[]}', encoding="utf-8")
    errors = []
    assert validate_public_catalog(errors, "audit", tmp_path) == 0
    assert errors == []


def test_pilot_mode_accepts_exact_documented_seven_products(tmp_path):
    products = [
        {"id": str(i), "title": f"Produto {i}", "affiliate_url": f"https://meli.la/code{i}", "category": "Pulseiras"}
        for i in IDS
    ]
    make_fixture(tmp_path, products)
    errors = []
    assert validate_public_catalog(errors, "pilot", tmp_path) == 7
    assert errors == []


def test_pilot_mode_rejects_price_commission_and_unapproved_ids(tmp_path):
    products = [
        {"id": str(i), "title": f"Produto {i}", "affiliate_url": f"https://meli.la/code{i}", "category": "Pulseiras"}
        for i in IDS
    ]
    products[0]["price"] = 100
    products[1]["commission_percent"] = 12
    products[2]["id"] = "036"
    make_fixture(tmp_path, products)
    errors = []
    validate_public_catalog(errors, "pilot", tmp_path)
    assert any("campos não públicos/internos" in error for error in errors)
    assert any("IDs autorizados" in error for error in errors)

def test_release_mode_accepts_nonempty_catalog_without_pilot_id_lock(tmp_path):
    products = [{"id": "R999", "title": "Produto teste", "affiliate_url": "https://meli.la/abc999", "category": "Pulseiras"}]
    make_fixture(tmp_path, products)
    errors = []
    assert validate_public_catalog(errors, "release", tmp_path) == 1
    assert errors == []
