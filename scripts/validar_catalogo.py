#!/usr/bin/env python3
"""Valida os requisitos comerciais e as evidências do feed público MODAVO."""
import json
import math
import re
import sys
from datetime import datetime
from pathlib import Path

CATALOG_PATH = Path("catalogo-publico.json")
DEFAULT_MINIMUM_COMMISSION = 12
DEFAULT_MINIMUM_PRICE = 80
ALLOWED_CATEGORIES = {"Correntes e Cordões", "Pulseiras", "Anéis", "Pingentes e Escapulários", "Braceletes"}


def first(product, *keys):
    for key in keys:
        if key in product and product[key] is not None:
            return product[key]
    return None


def is_timestamp(value):
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def validate_catalog(catalog):
    errors = []
    if not isinstance(catalog, dict):
        return ["A raiz do catálogo precisa ser um objeto JSON."]
    products = catalog.get("products")
    if not isinstance(products, list):
        return ["'products' precisa ser uma lista."]

    minimum_commission = catalog.get("minimumCommission", DEFAULT_MINIMUM_COMMISSION)
    if isinstance(minimum_commission, bool) or not isinstance(minimum_commission, (int, float)) or not math.isfinite(minimum_commission) or minimum_commission < DEFAULT_MINIMUM_COMMISSION:
        return ["minimumCommission precisa ser número finito e não pode ser inferior a 12%."]

    minimum_price = catalog.get("minimumPriceBRL", DEFAULT_MINIMUM_PRICE)
    if isinstance(minimum_price, bool) or not isinstance(minimum_price, (int, float)) or not math.isfinite(minimum_price) or minimum_price < DEFAULT_MINIMUM_PRICE:
        return ["minimumPriceBRL precisa ser número finito e não pode ser inferior a R$ 80,00."]

    seen_ids = set()
    for index, product in enumerate(products, start=1):
        prefix = f"Produto {index}"
        if not isinstance(product, dict):
            errors.append(f"{prefix}: registro precisa ser um objeto.")
            continue

        item_id = str(first(product, "item_id", "itemId", "id") or "").strip().upper()
        title = str(first(product, "title", "titulo", "name") or "").strip()
        affiliate_url = str(first(product, "affiliate_url", "affiliateUrl", "link_afiliado") or "").strip()
        listing_url = str(first(product, "listing_url", "listingUrl") or "").strip()
        category = str(first(product, "category", "categoria") or "").strip()

        if not item_id:
            errors.append(f"{prefix}: ID do anúncio ausente.")
        elif item_id in seen_ids:
            errors.append(f"{prefix}: ID de anúncio duplicado ({item_id}).")
        if item_id:
            seen_ids.add(item_id)
        if not title:
            errors.append(f"{prefix}: título original ausente.")
        if not re.fullmatch(r"https://meli\\.la/[a-z0-9]+", affiliate_url, re.IGNORECASE):
            errors.append(f"{prefix}: link afiliado meli.la ausente ou inválido.")
        if first(product, "affiliate_link_validated", "affiliateLinkValidated", "link_afiliado_validado") is not True:
            errors.append(f"{prefix}: destino afiliado não está confirmado.")
        if str(first(product, "affiliate_destination_item_id", "affiliateDestinationItemId") or "").strip().upper() != item_id:
            errors.append(f"{prefix}: ID de destino do link afiliado não corresponde ao anúncio.")
        if not is_timestamp(first(product, "affiliate_verified_at", "affiliateVerifiedAt")):
            errors.append(f"{prefix}: data/hora da confirmação do link afiliado ausente ou inválida.")

        if not listing_url.lower().startswith("https://"):
            errors.append(f"{prefix}: URL original do anúncio ausente ou inválida.")
        if str(first(product, "listing_item_id", "listingItemId") or "").strip().upper() != item_id:
            errors.append(f"{prefix}: ID da URL original não corresponde ao anúncio.")

        commission = first(product, "commission_percent", "commissionPercent", "comissao_percentual")
        if first(product, "commission_confirmed", "commissionConfirmed", "comissao_confirmada") is not True:
            errors.append(f"{prefix}: comissão não está confirmada.")
        if isinstance(commission, bool) or not isinstance(commission, (int, float)) or not math.isfinite(commission) or commission < minimum_commission:
            errors.append(f"{prefix}: comissão ausente, inválida ou abaixo de {minimum_commission:g}%.")
        if not is_timestamp(first(product, "commission_verified_at", "commissionVerifiedAt")):
            errors.append(f"{prefix}: data/hora da confirmação da comissão ausente ou inválida.")

        price = first(product, "price_brl", "priceBRL", "preco_brl")
        if isinstance(price, bool) or not isinstance(price, (int, float)) or not math.isfinite(price) or price < minimum_price:
            errors.append(f"{prefix}: preço ausente, inválido ou abaixo de R$ {minimum_price:.2f}.")
        if not is_timestamp(first(product, "price_checked_at", "priceCheckedAt")):
            errors.append(f"{prefix}: data/hora da conferência do preço ausente ou inválida.")

        stock = first(product, "stock_quantity", "stockQuantity", "estoque")
        if isinstance(stock, bool) or not isinstance(stock, int) or stock <= 0:
            errors.append(f"{prefix}: estoque não confirmado ou indisponível.")
        if not is_timestamp(first(product, "stock_checked_at", "stockCheckedAt")):
            errors.append(f"{prefix}: data/hora da conferência do estoque ausente ou inválida.")

        image_url = str(first(product, "image_url", "imageUrl", "imagem") or "").strip()
        if not image_url.lower().startswith("https://"):
            errors.append(f"{prefix}: URL HTTPS da imagem ausente ou inválida.")
        if first(product, "image_verified", "imageVerified") is not True:
            errors.append(f"{prefix}: correspondência da foto com o anúncio não está confirmada.")
        if str(first(product, "image_source_item_id", "imageSourceItemId") or "").strip().upper() != item_id:
            errors.append(f"{prefix}: imagem não está vinculada ao mesmo ID do anúncio.")
        if not is_timestamp(first(product, "image_verified_at", "imageVerifiedAt")):
            errors.append(f"{prefix}: data/hora da conferência da imagem ausente ou inválida.")

        if first(product, "details_verified", "detailsVerified") is not True:
            errors.append(f"{prefix}: especificações do produto não estão conferidas.")
        if str(first(product, "details_source_item_id", "detailsSourceItemId") or "").strip().upper() != item_id:
            errors.append(f"{prefix}: especificações não estão vinculadas ao mesmo ID do anúncio.")
        if not is_timestamp(first(product, "details_verified_at", "detailsVerifiedAt")):
            errors.append(f"{prefix}: data/hora da conferência das especificações ausente ou inválida.")

        if category not in ALLOWED_CATEGORIES:
            errors.append(f"{prefix}: categoria inválida ({category or 'vazia'}).")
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
