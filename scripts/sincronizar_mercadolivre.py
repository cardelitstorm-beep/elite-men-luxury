#!/usr/bin/env python3
"""Sincroniza metadados públicos dos anúncios MODAVO com a API do Mercado Livre.
Preserva sempre o link de afiliado meli.la; nunca substitui por permalink comum.
Não publica preço: o valor final pode variar por promoção, contexto e comprador.
"""
import json
import os
import sys
import time
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

CATALOG = "catalogo-publico.json"
API = "https://api.mercadolibre.com/items/"

def get_item(item_id):
    req = Request(API + item_id, headers={"Accept": "application/json", "User-Agent": "MODAVO-catalog-sync/1.0"})
    with urlopen(req, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    with open(CATALOG, "r", encoding="utf-8") as file:
        catalog = json.load(file)
    synced = 0
    errors = []
    now = datetime.now(timezone.utc).isoformat()
    for product in catalog.get("products", []):
        item_id = product.get("item_id", "")
        affiliate_url = product.get("affiliate_url") or product.get("url")
        if not item_id or not affiliate_url or not affiliate_url.startswith("https://meli.la/"):
            product["api_sync_status"] = "blocked_missing_id_or_affiliate_link"
            errors.append(product.get("title", "produto") + ": ID/link ausente")
            continue
        try:
            item = get_item(item_id)
            if item.get("id") != item_id:
                raise ValueError("ID retornado pela API não corresponde ao cadastro")
            condition = item.get("condition") or item.get("item_condition")
            pictures = item.get("pictures") or []
            image = next((p.get("secure_url") or p.get("url") for p in pictures if p.get("secure_url") or p.get("url")), None)
            product["title"] = item.get("title") or product.get("title")
            product["image_url"] = image
            product["item_status"] = item.get("status")
            product["item_condition"] = condition
            product["available_quantity"] = item.get("available_quantity")
            product["permalink_reference"] = item.get("permalink")
            product["last_api_check"] = now
            product["api_sync_status"] = "ok" if item.get("status") == "active" and condition == "new" else "review_required"
            product["approved_for_display"] = product["api_sync_status"] == "ok"
            # Nunca trocar o link rastreável pelo permalink retornado pela API.
            product["affiliate_url"] = affiliate_url
            product["url"] = affiliate_url
            # Não exibir preço antigo nem assumir que o preço base é o preço final do cliente.
            product["price"] = None
            synced += 1
        except HTTPError as exc:
            product["last_api_check"] = now
            product["api_sync_status"] = "http_error"
            product["approved_for_display"] = False
            try:
                detail = exc.read().decode("utf-8", errors="replace")[:500]
            except Exception:
                detail = ""
            errors.append(f"{item_id}: HTTP {exc.code} {exc.reason}; resposta={detail}")
        except (URLError, TimeoutError, ValueError, KeyError, json.JSONDecodeError) as exc:
            product["last_api_check"] = now
            product["api_sync_status"] = "error"
            product["approved_for_display"] = False
            errors.append(f"{item_id}: {type(exc).__name__}: {exc}")
        except Exception as exc:
            product["last_api_check"] = now
            product["api_sync_status"] = "unexpected_error"
            product["approved_for_display"] = False
            errors.append(f"{item_id}: {type(exc).__name__}: {exc}")
        time.sleep(0.15)
    catalog["last_api_sync"] = now
    catalog["api_sync_summary"] = {"checked": len(catalog.get("products", [])), "responded": synced, "errors": len(errors)}
    with open(CATALOG, "w", encoding="utf-8") as file:
        json.dump(catalog, file, ensure_ascii=False, indent=2)
        file.write("\n")
    print(json.dumps(catalog["api_sync_summary"], ensure_ascii=False))
    if errors:
        for error in errors:
            print("ERRO:", error, file=sys.stderr)
        # Falha parcial não apaga catálogo; deixa status de cada item explícito.
    if synced == 0:
        raise SystemExit("Nenhum anúncio pôde ser sincronizado; catálogo não deve ser liberado.")

if __name__ == "__main__":
    main()
