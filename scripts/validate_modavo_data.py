#!/usr/bin/env python3
"""Structural checks for MODAVO source inventory and publication separation."""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE50 = ROOT / "data/inventory/base50-recebida.csv"
PUBLIC = ROOT / "public/catalogo-publico.json"
ROOT_CATALOG = ROOT / "catalogo-publico.json"
PUBLIC_HTML = ROOT / "public/index.html"
ROOT_HTML = ROOT / "index.html"
SHORT_URL = re.compile(r"^https://meli\\.la/[A-Za-z0-9]+$", re.I)


def main():
    with BASE50.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 50, f"Base recebida deveria conter 50 registros; encontrado: {len(rows)}"
    ids = [row["source_id"] for row in rows]
    assert ids == [f"{n:02d}" for n in range(1, 51)], "source_id deve preservar a ordem 01–50"
    urls = [row["link_afiliado_original"] for row in rows]
    assert all(SHORT_URL.fullmatch(url) for url in urls), "Há URL curta ausente ou fora do padrão"
    assert len(set(urls)) == 50, "Há link afiliado repetido na base recebida"
    assert all(row["status_tecnico"] == "RECEBIDO" for row in rows)
    assert all(row["status_comercial"] == "PENDENTE" for row in rows)

    assert PUBLIC.read_bytes() == ROOT_CATALOG.read_bytes(), "Catálogo raiz diverge do catálogo público"
    assert PUBLIC_HTML.read_bytes() == ROOT_HTML.read_bytes(), "HTML raiz diverge do HTML servido em public/"
    catalog = json.loads(PUBLIC.read_text(encoding="utf-8"))
    products = catalog.get("products")
    assert isinstance(products, list), "products precisa ser uma lista"
    for position, product in enumerate(products, 1):
        assert isinstance(product, dict), f"Produto {position} não é objeto"
        assert product.get("publication_status") == "LIBERADO", f"Produto {position} sem liberação comercial explícita"
        assert product.get("affiliate_destination_status") == "CONFERIDO", f"Produto {position} sem destino afiliado conferido"
        assert product.get("commission_status") == "CONFERIDO", f"Produto {position} sem comissão conferida"
        assert float(product.get("commission_percent", 0)) >= 12, f"Produto {position} abaixo do piso de comissão"
        assert SHORT_URL.fullmatch(str(product.get("affiliate_url", ""))), f"Produto {position} com URL afiliada inválida"
    print(f"OK: {len(rows)} registros recebidos preservados; {len(products)} produtos liberados no catálogo público.")


if __name__ == "__main__":
    main()
