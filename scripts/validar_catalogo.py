#!/usr/bin/env python3
"""Valida o feed público da MODAVO sem dependências legadas de PAP."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "public" / "catalogo-publico.json"
AFFILIATE_RE = re.compile(r"^https://meli\.la/[a-z0-9]+$", re.I)
IMAGE_RE = re.compile(r"^https://", re.I)
LIST_RE = re.compile(r"^https://(www\.)?(mercadolivre\.com\.br|meli\.la)/", re.I)
ALLOWED_CATEGORIES = {
    "Colares e correntes", "Pulseiras", "Anéis", "Pingentes",
    "Kits e conjuntos", "Acessórios",
}


def fail(message):
    print(f"ERRO: {message}")
    sys.exit(1)


def main():
    try:
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"catálogo público inválido: {exc}")

    if not isinstance(catalog, dict):
        fail("o catálogo precisa ser um objeto JSON.")
    if catalog.get("schemaVersion") != 1:
        fail("schemaVersion precisa ser 1.")
    if catalog.get("marketplace") != "mercado_livre":
        fail("a primeira fase aceita somente Mercado Livre.")
    products = catalog.get("products")
    if not isinstance(products, list):
        fail("products precisa ser uma lista.")

    list_url = catalog.get("primary_list_url", "")
    if list_url and not LIST_RE.fullmatch(list_url):
        fail("primary_list_url precisa ser uma URL HTTPS oficial do Mercado Livre.")

    seen_ids, seen_urls = set(), set()
    for pos, product in enumerate(products, 1):
        if not isinstance(product, dict):
            fail(f"produto {pos}: registro inválido.")
        product_id = str(product.get("id") or "").strip()
        title = str(product.get("title") or "").strip()
        affiliate_url = str(product.get("affiliate_url") or "").strip()
        category = str(product.get("category") or "").strip()
        marketplace = str(product.get("marketplace") or "mercado_livre").lower()
        status = str(product.get("status") or "").lower()

        if not product_id or not title:
            fail(f"produto {pos}: ID e título são obrigatórios.")
        if product_id in seen_ids:
            fail(f"produto {pos}: ID duplicado {product_id}.")
        seen_ids.add(product_id)
        if marketplace != "mercado_livre":
            fail(f"produto {pos}: marketplace diferente do Mercado Livre.")
        if status != "published":
            fail(f"produto {pos}: somente status published pode estar no feed público.")
        if not AFFILIATE_RE.fullmatch(affiliate_url):
            fail(f"produto {pos}: link afiliado real inválido ou ausente.")
        if affiliate_url in seen_urls:
            fail(f"produto {pos}: URL afiliada duplicada.")
        seen_urls.add(affiliate_url)
        if category not in ALLOWED_CATEGORIES:
            fail(f"produto {pos}: categoria não reconhecida: {category}.")
        image_url = str(product.get("image_url") or "").strip()
        if image_url and not IMAGE_RE.match(image_url):
            fail(f"produto {pos}: imagem precisa usar HTTPS.")

    print(f"Catálogo MODAVO válido: {len(products)} oferta(s) publicável(is).")
    print("Marketplace ativo: Mercado Livre. Shopee permanece desativada.")
    print("Nenhuma URL comum é aceita como link de afiliado.")


if __name__ == "__main__":
    main()
