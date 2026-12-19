#!/usr/bin/env python3
"""Valida o feed público MODAVO sem depender de sistemas externos."""
import json
import math
import sys
from pathlib import Path

CATALOG_PATH = Path("catalogo-publico.json")
ALLOWED_CATEGORIES = {
    "Correntes e colares",
    "Pulseiras e braceletes",
    "Anéis",
    "Pingentes e escapulários",
    "Kits e conjuntos",
    "correntes",
    "pulseiras",
    "aneis",
    "pingentes",
    "kits",
}


def first(product, *keys):
    for key in keys:
        if key in product and product[key] is not None:
            return product[key]
    return None


def main():
    if not CATALOG_PATH.is_file():
        raise SystemExit(f"Catálogo não encontrado: {CATALOG_PATH}")

    try:
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Não foi possível ler o catálogo JSON: {exc}")

    if not isinstance(catalog, dict):
        raise SystemExit("Catálogo inválido: a raiz precisa ser um objeto JSON.")

    products = catalog.get("products")
    if not isinstance(products, list):
        raise SystemExit("Catálogo inválido: 'products' precisa ser uma lista.")

    minimum = catalog.get("minimumCommission", 12)
    if isinstance(minimum, bool) or not isinstance(minimum, (int, float)) or not math.isfinite(minimum):
        raise SystemExit("minimumCommission precisa ser um número finito.")
    if minimum < 12:
        raise SystemExit("O piso de comissão do catálogo não pode ser inferior a 12%.")

    errors = []
    seen_ids = set()
    for index, product in enumerate(products, start=1):
        if not isinstance(product, dict):
            errors.append(f"Produto {index}: registro precisa ser um objeto.")
            continue

        item_id = str(first(product, "item_id", "itemId", "id") or "").strip()
        title = str(first(product, "title", "titulo", "name") or "").strip()
        affiliate_url = str(first(product, "affiliate_url", "affiliateUrl", "link_afiliado", "url") or "").strip()
        image_url = str(first(product, "image_url", "imageUrl", "imagem") or "").strip()
        category = str(first(product, "category", "categoria") or "").strip()
        commission = first(product, "commission_percent", "commissionPercent", "comissao_percentual")
        commission_confirmed = first(product, "commission_confirmed", "commissionConfirmed", "comissao_confirmada")
        affiliate_validated = first(product, "affiliate_link_validated", "affiliateLinkValidated", "link_afiliado_validado")

        if not item_id:
            errors.append(f"Produto {index}: ID do anúncio ausente.")
        elif item_id in seen_ids:
            errors.append(f"Produto {index}: ID duplicado ({item_id}).")
        seen_ids.add(item_id)

        if not title:
            errors.append(f"Produto {index}: título ausente.")
        if not affiliate_url.startswith("https://meli.la/"):
            errors.append(f"Produto {index}: link afiliado meli.la ausente ou inválido.")
        if affiliate_validated is not True:
            errors.append(f"Produto {index}: destino afiliado não está confirmado.")
        if commission_confirmed is not True:
            errors.append(f"Produto {index}: comissão não está confirmada.")
        if isinstance(commission, bool) or not isinstance(commission, (int, float)) or not math.isfinite(commission) or commission < minimum:
            errors.append(f"Produto {index}: comissão ausente, inválida ou abaixo de {minimum:g}%.")
        if not image_url.startswith("https://"):
            errors.append(f"Produto {index}: imagem HTTPS ausente.")
        if category not in ALLOWED_CATEGORIES:
            errors.append(f"Produto {index}: categoria inválida ({category or 'vazia'}).")

    if errors:
        print("\n".join(f"ERRO: {error}" for error in errors), file=sys.stderr)
        raise SystemExit(f"Catálogo reprovado: {len(errors)} pendência(s) em {len(products)} produto(s).")

    print(f"Catálogo MODAVO válido. Produtos liberados: {len(products)}")


if __name__ == "__main__":
    main()
