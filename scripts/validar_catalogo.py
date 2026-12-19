#!/usr/bin/env python3
"""Valida os critérios comerciais e de publicação do catálogo público MODAVO."""
import json
import math
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

CATALOG_PATH = Path("catalogo-publico.json")
MINIMUM_COMMISSION = 12.0
MINIMUM_PRICE_BRL = 80.0
MARKETPLACE = "Mercado Livre"
ALLOWED_CATEGORIES = {
    "Correntes e colares", "Correntes e Cordões", "Pulseiras", "Pulseiras e braceletes",
    "Braceletes", "Anéis", "Pingentes e escapulários", "Pingentes e Escapulários",
}


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) else None


def _valid_affiliate_url(value):
    if not isinstance(value, str):
        return False
    parsed = urlsplit(value.strip())
    return (parsed.scheme == "https" and parsed.netloc.lower() == "meli.la"
            and bool(re.fullmatch(r"/[A-Za-z0-9]+/?", parsed.path))
            and not parsed.username and not parsed.password and not parsed.query and not parsed.fragment)


def _complete_price_exception(product):
    exception = product.get("price_exception")
    if not isinstance(exception, dict):
        return False
    values = (exception.get("reason"), exception.get("evidence"),
              exception.get("responsible"), exception.get("date"))
    if not all(isinstance(value, str) and value.strip() for value in values):
        return False
    try:
        parsed = date.fromisoformat(exception["date"])
    except ValueError:
        return False
    return parsed.isoformat() == exception["date"]


def validate_product(product, index=1, minimum_commission=MINIMUM_COMMISSION):
    """Retorna uma lista de erros; não altera o registro recebido."""
    errors = []
    if not isinstance(product, dict):
        return [f"Produto {index}: registro precisa ser um objeto."]

    item_id = str(product.get("item_id") or product.get("id") or "").strip()
    title = str(product.get("title") or product.get("titulo") or "").strip()
    marketplace = str(product.get("marketplace") or "").strip()
    affiliate_url = product.get("affiliate_url") or product.get("link_afiliado")
    image_url = product.get("image_url") or product.get("imageUrl")
    category = str(product.get("category") or product.get("categoria") or "").strip()
    price = _number(product.get("price_brl", product.get("preco_brl")))
    commission = _number(product.get("commission_percent", product.get("commissionPercent")))

    if not item_id:
        errors.append(f"Produto {index}: ID do anúncio ausente.")
    if not title:
        errors.append(f"Produto {index}: título ausente.")
    if marketplace != MARKETPLACE:
        errors.append(f"Produto {index}: marketplace deve ser exclusivamente {MARKETPLACE}.")
    if not _valid_affiliate_url(affiliate_url):
        errors.append(f"Produto {index}: link deve ser uma URL https://meli.la/ válida.")
    if product.get("affiliate_link_validated") is not True:
        errors.append(f"Produto {index}: destino do link afiliado não está validado.")
    if not isinstance(image_url, str) or not image_url.startswith("https://"):
        errors.append(f"Produto {index}: imagem HTTPS ausente ou inválida.")
    if category not in ALLOWED_CATEGORIES:
        errors.append(f"Produto {index}: categoria inválida ({category or 'vazia'}).")
    if price is None or price <= 0:
        errors.append(f"Produto {index}: preço BRL ausente ou inválido.")
    elif price < MINIMUM_PRICE_BRL and not _complete_price_exception(product):
        errors.append(f"Produto {index}: preço abaixo de R$ {MINIMUM_PRICE_BRL:.2f} sem exceção auditável completa.")

    if product.get("commission_confirmed") is not True:
        errors.append(f"Produto {index}: commission_confirmed precisa ser true.")
    if commission is None or commission < minimum_commission:
        errors.append(f"Produto {index}: comissão ausente, inválida ou abaixo de {minimum_commission:g}%.")
    if product.get("product_approved") is not True:
        errors.append(f"Produto {index}: product_approved precisa ser true.")
    if product.get("publication_eligible") is not True:
        errors.append(f"Produto {index}: publication_eligible precisa ser true.")
    return errors


def _normalized_affiliate_url(value):
    """Canonicaliza para comparação sem alterar o URL original."""
    if not isinstance(value, str):
        return None
    parsed = urlsplit(value.strip())
    if parsed.scheme.lower() != "https" or parsed.netloc.lower() != "meli.la":
        return None
    path = parsed.path.rstrip("/")
    if not re.fullmatch(r"/[A-Za-z0-9]+", path):
        return None
    return f"https://meli.la{path}"


def validate_catalog(catalog):
    if not isinstance(catalog, dict):
        return ["Catálogo inválido: a raiz precisa ser um objeto JSON."]
    products = catalog.get("products")
    if not isinstance(products, list):
        return ["Catálogo inválido: 'products' precisa ser uma lista."]
    minimum = _number(catalog.get("minimumCommission", MINIMUM_COMMISSION))
    if minimum is None or minimum < MINIMUM_COMMISSION:
        return [f"minimumCommission não pode ser inferior a {MINIMUM_COMMISSION:g}%."]

    errors, seen_ids = [], set()
    seen_affiliate_urls = {}
    listing_affiliate_map = {}
    for index, product in enumerate(products, start=1):
        errors.extend(validate_product(product, index, minimum))
        if not isinstance(product, dict):
            continue
        item_id = str(product.get("item_id") or product.get("id") or "").strip()
        listing_id = str(product.get("listing_id") or item_id).strip()
        affiliate_url = product.get("affiliate_url") or product.get("link_afiliado")
        normalized_url = _normalized_affiliate_url(affiliate_url)
        if item_id and item_id in seen_ids:
            errors.append(f"Produto {index}: ID duplicado ({item_id}).")
        if item_id:
            seen_ids.add(item_id)
        if normalized_url:
            prior_item = seen_affiliate_urls.get(normalized_url)
            if prior_item and prior_item != item_id:
                errors.append(f"Produto {index}: URL afiliada duplicada normalizada ({normalized_url}) já vinculada ao ID {prior_item}.")
            elif item_id:
                seen_affiliate_urls[normalized_url] = item_id
        if listing_id and normalized_url:
            prior_url = listing_affiliate_map.get(listing_id)
            if prior_url and prior_url != normalized_url:
                errors.append(f"Produto {index}: conflito inverso — anúncio {listing_id} vinculado a URLs afiliadas diferentes.")
            else:
                listing_affiliate_map[listing_id] = normalized_url
    return errors


def main():
    if not CATALOG_PATH.is_file():
        raise SystemExit(f"Catálogo não encontrado: {CATALOG_PATH}")
    try:
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Não foi possível ler o catálogo JSON: {exc}")
    errors = validate_catalog(catalog)
    if errors:
        print("\n".join(f"ERRO: {error}" for error in errors), file=sys.stderr)
        products = catalog.get("products", []) if isinstance(catalog, dict) else []
        raise SystemExit(f"Catálogo reprovado: {len(errors)} pendência(s) em {len(products)} produto(s).")
    print(f"Catálogo MODAVO válido. Produtos liberados: {len(catalog['products'])}")


if __name__ == "__main__":
    main()
