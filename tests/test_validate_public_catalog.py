import json
from pathlib import Path

import pytest

from scripts import validate_public_catalog as validator


@pytest.fixture
def catalog_root(tmp_path, monkeypatch):
    public = tmp_path / "public"
    public.mkdir()
    (public / "index.html").write_text("<html>MODAVO</html>", encoding="utf-8")
    catalog_path = public / "catalogo-publico.json"
    monkeypatch.setattr(validator, "ROOT", tmp_path)
    monkeypatch.setattr(validator, "CATALOG", catalog_path)
    return catalog_path


def record(product_id="001", url="https://meli.la/2hyXYX7", **extra):
    return {
        "id": product_id,
        "title": "Pulseira masculina de teste",
        "affiliate_url": url,
        "category": "Pulseiras",
        **extra,
    }


def write_catalog(path: Path, products):
    path.write_text(json.dumps({"products": products}), encoding="utf-8")


def test_accepts_valid_public_record(catalog_root):
    write_catalog(catalog_root, [record()])
    assert validator.validate() == []


def test_rejects_duplicate_product_variation(catalog_root):
    write_catalog(catalog_root, [record(), record()])
    assert any("duplicado" in error for error in validator.validate())


def test_rejects_invalid_affiliate_url(catalog_root):
    write_catalog(catalog_root, [record(url="https://example.com/product")])
    assert any("URL afiliada original inválida" in error for error in validator.validate())


def test_rejects_public_commission_fields(catalog_root):
    write_catalog(catalog_root, [record(commission_percent=12)])
    assert any("comissão" in error for error in validator.validate())


def test_rejects_category_outside_allowlist(catalog_root):
    write_catalog(catalog_root, [record(category="Brincos")])
    assert any("categoria fora da taxonomia" in error for error in validator.validate())
