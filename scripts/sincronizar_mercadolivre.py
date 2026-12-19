#!/usr/bin/env python3
"""Sincroniza metadados públicos de anúncios MODAVO usando a API oficial.
Requer MERCADOLIBRE_ACCESS_TOKEN; preserva sempre o link afiliado meli.la.
Por segurança, exige ML_ITEM_ID para teste unitário ou ALLOW_BATCH_SYNC=1 para lote.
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


def get_item(item_id, token):
    req = Request(
        API + item_id,
        headers={
            "Accept": "application/json",
            "Authorization": f"Bearer {token}",
            "User-Agent": "MODAVO-catalog-sync/1.2",
        },
    )
    with urlopen(req, timeout=25) as response:
        return json.loads(response.read().decode("utf-8"))


def has_valid_pap_approval(product):
    pap = product.get("pap_approval") or {}
    return (
        pap.get("source") == "PAP"
        and pap.get("meta_key") == "_modavo_publicacao_aprovada"
        and str(pap.get("meta_value", "")).strip() == "1"
        and str(pap.get("pap_id", "")).strip().isdigit()
        and bool(str(pap.get("verified_at", "")).strip())
        and bool(str(pap.get("evidence_ref", "")).strip())
    )


def main():
    token = os.environ.get("MERCADOLIBRE_ACCESS_TOKEN", "").strip()
    if not token:
        raise SystemExit(
            "Configuração ausente: adicione MERCADOLIBRE_ACCESS_TOKEN "
            "nos GitHub Actions Secrets. Nenhum anúncio foi consultado."
        )

    requested_id = os.environ.get("ML_ITEM_ID", "").strip()
    allow_batch = os.environ.get("ALLOW_BATCH_SYNC", "").strip() == "1"
    if not requested_id and not allow_batch:
        raise SystemExit(
            "Bloqueio de segurança: informe ML_ITEM_ID para teste unitário "
            "ou ALLOW_BATCH_SYNC=1 para lote. Nenhum anúncio foi consultado."
        )

    with open(CATALOG, "r", encoding="utf-8") as file:
        catalog = json.load(file)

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
            # Nunca aprova automaticamente sem PAP e evidência de comissão.
            product["approved_for_display"] = (
                product["api_sync_status"] == "ok" and has_valid_pap_approval(product)
            )
            product["affiliate_url"] = affiliate_url
            product["url"] = affiliate_url
            product["price"] = None
            synced += 1
            print(f"OK: {item_id} | {product['api_sync_status']} | pap_ok={product['approved_for_display']}")
        except HTTPError as exc:
            req_id = exc.headers.get("x-request-id") if exc.headers else None
            detail = exc.read().decode("utf-8", errors="replace")[:300]
            errors.append(f"{item_id}: HTTP {exc.code} {exc.reason} req_id={req_id}; resp={detail}")
        except (URLError, TimeoutError, ValueError, KeyError, json.JSONDecodeError) as exc:
            errors.append(f"{item_id}: {type(exc).__name__}: {exc}")
        time.sleep(0.2)

    if synced and (requested_id or not errors):
        catalog["last_api_sync"] = now
        catalog["api_sync_summary"] = {
            "checked": len(products),
            "responded": synced,
            "errors": len(errors),
            "scope": "single_item" if requested_id else "all_items",
        }
        with open(CATALOG, "w", encoding="utf-8") as file:
            json.dump(catalog, file, ensure_ascii=False, indent=2)
            file.write("\n")

    for error in errors:
        print("ERRO:", error, file=sys.stderr)
    print(json.dumps({
        "checked": len(products),
        "responded": synced,
        "errors": len(errors),
        "scope": "single_item" if requested_id else "all_items",
        "saved": bool(synced and (requested_id or not errors)),
    }, ensure_ascii=False))
    if synced == 0 or (not requested_id and errors):
        raise SystemExit("Sincronização incompleta ou sem sucesso; catálogo preservado.")


if __name__ == "__main__":
    main()
