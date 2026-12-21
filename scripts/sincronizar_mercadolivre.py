#!/usr/bin/env python3
"""Sincroniza metadados de anúncios MODAVO pela API oficial do Mercado Livre.

Requer MERCADOLIBRE_ACCESS_TOKEN. Preserva sempre o link afiliado meli.la.
A consulta à API não valida o destino afiliado, não confirma comissão e não
aprova nem publica produtos automaticamente.
Por segurança, exige ML_ITEM_ID para teste ou ALLOW_BATCH_SYNC=1 para lote.
"""
import json
import os
import sys
import time
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

CATALOG = "catalogo-publico.json"
PUBLIC_CATALOG = "public/catalogo-publico.json"
API = "https://api.mercadolibre.com/items/"


def get_item(item_id, token):
    req = Request(
        API + item_id,
        headers={
            "Accept": "application/json",
            "Authorization": f"Bearer {token}",
            "User-Agent": "MODAVO-catalog-sync/1.3",
        },
    )
    with urlopen(req, timeout=25) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    token = os.environ.get("MERCADOLIBRE_ACCESS_TOKEN", "").strip()
    if not token:
        raise SystemExit(
            "Configuração ausente: adicione MERCADOLIBRE_ACCESS_TOKEN "
            "nos GitHub Actions Secrets. Nenhum anúncio foi consultado."
        )

    requested_id = os.environ.get("ML_ITEM_ID", "").strip()
    dry_run = os.environ.get("ML_DRY_RUN", "true").strip().lower() not in {"0", "false", "no", "off"}
    allow_batch = os.environ.get("ALLOW_BATCH_SYNC", "").strip() == "1"
    if not requested_id and not allow_batch:
        raise SystemExit(
            "Bloqueio de segurança: informe ML_ITEM_ID para teste unitário "
            "ou ALLOW_BATCH_SYNC=1 para lote. Nenhum anúncio foi consultado."
        )

    with open(CATALOG, "r", encoding="utf-8") as file:
        catalog = json.load(file)
    if not isinstance(catalog, dict) or not isinstance(catalog.get("products", []), list):
        raise SystemExit("Catálogo inválido; nenhuma alteração foi gravada.")

    products = catalog.get("products", [])
    if requested_id:
        products = [p for p in products if p.get("item_id") == requested_id]
        if not products:
            raise SystemExit(f"Item {requested_id} não existe no catálogo; nada alterado.")

    synced = 0
    errors = []
    now = datetime.now(timezone.utc).isoformat()

    for product in products:
        item_id = str(product.get("item_id", "")).strip()
        affiliate_url = str(product.get("affiliate_url") or product.get("url") or "").strip()
        if not item_id or not affiliate_url.startswith("https://meli.la/"):
            errors.append(f"{item_id or 'sem ID'}: ID/link afiliado ausente ou inválido")
            continue
        try:
            item = get_item(item_id, token)
            if item.get("id") != item_id:
                raise ValueError("ID retornado pela API não corresponde ao cadastro")
            condition = item.get("condition") or item.get("item_condition")
            pictures = item.get("pictures") or []
            image = next(
                (p.get("secure_url") or p.get("url") for p in pictures
                 if p.get("secure_url") or p.get("url")),
                None,
            )
            product["title"] = item.get("title") or product.get("title")
            product["image_url"] = image
            product["item_status"] = item.get("status")
            product["item_condition"] = condition
            product["available_quantity"] = item.get("available_quantity")
            product["permalink_reference"] = item.get("permalink")
            product["last_api_check"] = now
            product["api_sync_status"] = (
                "ok" if item.get("status") == "active" and condition == "new"
                else "review_required"
            )
            # Preserva o link recebido; a API de anúncios não confirma destino afiliado.
            product["affiliate_url"] = affiliate_url
            product["url"] = affiliate_url
            product["price"] = None
            synced += 1
            print(f"OK: {item_id} | {product['api_sync_status']} | publicação não alterada")
        except HTTPError as exc:
            req_id = exc.headers.get("x-request-id") if exc.headers else None
            detail = exc.read().decode("utf-8", errors="replace")[:300]
            errors.append(f"{item_id}: HTTP {exc.code} {exc.reason} req_id={req_id}; resp={detail}")
        except (URLError, TimeoutError, ValueError, KeyError, json.JSONDecodeError) as exc:
            errors.append(f"{item_id}: {type(exc).__name__}: {exc}")
        time.sleep(0.2)

    should_save = synced and (requested_id or not errors) and not dry_run
    if should_save:
        catalog["last_api_sync"] = now
        catalog["api_sync_summary"] = {
            "checked": len(products),
            "responded": synced,
            "errors": len(errors),
            "scope": "single_item" if requested_id else "all_items",
        }
        serialized = json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"
        for destination in (CATALOG, PUBLIC_CATALOG):
            os.makedirs(os.path.dirname(destination) or ".", exist_ok=True)
            with open(destination, "w", encoding="utf-8") as file:
                file.write(serialized)

    for error in errors:
        print("ERRO:", error, file=sys.stderr)
    print(json.dumps({
        "checked": len(products),
        "responded": synced,
        "errors": len(errors),
        "scope": "single_item" if requested_id else "all_items",
        "dry_run": dry_run,
        "saved": bool(should_save),
    }, ensure_ascii=False))
    if synced == 0 or (not requested_id and errors):
        raise SystemExit("Sincronização incompleta ou sem sucesso; catálogo preservado.")


if __name__ == "__main__":
    main()
