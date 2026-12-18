import json
from pathlib import Path


def test_public_categories_are_canonical_and_used_by_site_filter():
    root = Path(__file__).resolve().parents[1]
    catalog = json.loads((root / "catalogo-publico.json").read_text(encoding="utf-8"))
    html = (root / "index.html").read_text(encoding="utf-8")
    categories = catalog["categories"]
    assert len(categories) == len(set(categories))
    assert all(product["category"] in categories for product in catalog["products"])
    assert "catalog.categories" in html
    assert "canonicalCategories" in html
