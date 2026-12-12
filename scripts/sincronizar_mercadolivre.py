#!/usr/bin/env python3
"""Diagnóstico seguro e sincronização controlada do catálogo MODAVO."""
import json
import os
import sys
import time
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

CATALOG = "catalogo-publico.json"
API = "https://api.mercadolibre.com/"


def api_get(path, token):
    req = Request(
        API + path,
        headers={
            "Accept": "application/json",
            "Authorization": f"Bearer {token}",
            "User-Agent": "MODAVO-catalog-sync/1.2",
        },
    )
    with urlopen(req, timeout=25) as response:
        return json.loads(response.read().decode("utf-8"))


def fail_http(label, exc):
    # Registra somente uma amostra da resposta; nunca imprime o token.
    detail = exc.read().decode("utf-8", errors="replace")[:300]
    raise SystemExit(
        f"{label}: HTTP {exc.code} {exc.reason}. "
        f"Resposta da API (trecho): {detail or '(vazia)'}"
    )


def main():
    token = os.environ.get("MERCADOLIBRE_ACCESS_TOKEN", "").strip()
    if not token:
        raise SystemExit("Secret MERCADOLIBRE_ACCESS_TOKEN ausente; nada foi alterado.")

    dry_run = os.environ.get("ML_DRY_RUN", "true").strip().lower() != "false"
    requested_id = os.environ.get("ML_ITEM_ID", "").strip()
    if dry_run and not requested_id:
        raise SystemExit("Diagnóstico exige ML_ITEM_ID de um único anúncio; nada foi alterado.")
    if requested_id and (
        not requested_id.startswith("MLB")
        or not requested_id[3:].isdigit()
    ):
        raise SystemExit("ML_ITEM_ID inválido; informe um ID no formato MLB seguido de números. Nada foi alterado.")

    try:
        account = api_get("users/me", token)
        print(
            "AUTENTICACAO_OK: "
            f"user_id={account.get('id')} nickname={account.get('nickname', 'não informado')}"
        )
    except HTTPError as exc:
        fail_http("Falha no endpoint /users/me (autenticação/autorização)", exc)
    except (URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Falha de conexão/autenticação: {type(exc).__name__}: {exc}")

    with open(CATALOG, "r", encoding="utf-8") as file:
        catalog = json.load(file)

    products = catalog.get("products", [])
    if requested_id:
        products = [p for p in products if p.get("item_id") == requested_id]
        if not products:
            raise SystemExit(f"Item {requested_id} não existe no catálogo; nada alterado.")
        if len(products) != 1:
            raise SystemExit(
                f"Item {requested_id} aparece {len(products)} vezes no catálogo; "
                "corrija a duplicidade antes de continuar. Nada foi alterado."
            )

    if dry_run:
        product = products[0]
        item_id = product.get("item_id", "")
        try:
            item = api_get("items/" + item_id, token)
        except HTTPError as exc:
            fail_http(f"Autenticação passou, mas consulta do anúncio {item_id} falhou", exc)
        except (URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise SystemExit(f"Consulta do anúncio falhou: {type(exc).__name__}: {exc}")
        if item.get("id") != item_id:
            raise SystemExit("ID retornado não corresponde ao anúncio testado; nada alterado.")
        print(
            "DIAGNOSTICO_OK: "
            f"item_id={item_id} status={item.get('status', 'não informado')}. "
            "Modo de teste: catálogo não foi gravado."
        )
        return

    now = datetime.now(timezone.utc).isoformat()
    errors = []
    synced = 0

    for product in products:
        item_id = product.get("item_id", "")
        affiliate_url = product.get("affiliate_url") or product.get("url")
        if not item_id or not affiliate_url or not affiliate_url.startswith("https://meli.la/"):
            errors.append(f"{item_id or 'sem ID'}: ID/link afiliado ausente ou inválido")
            continue
        try:
            item = api_get("items/" + item_id, token)
            if item.get("id") != item_id:
                raise ValueError("ID retornado pela API não corresponde ao cadastro")
            pictures = item.get("pictures") or []
            image = next(
                (p.get("secure_url") or p.get("url") for p in pictures
                 if p.get("secure_url") or p.get("url")),
                None,
            )
            product["title"] = item.get("title") or product.get("title")
            if image:
                product["image_url"] = image
            product["item_status"] = item.get("status")
            product["item_condition"] = item.get("condition") or item.get("item_condition")
            product["available_quantity"] = item.get("available_quantity")
            product["permalink_reference"] = item.get("permalink")
            product["last_api_check"] = now
            product["api_sync_status"] = (
                "ok" if item.get("status") == "active"
                and product["item_condition"] == "new"
                else "review_required"
            )
            product["approved_for_display"] = product["api_sync_status"] == "ok"
            product["affiliate_url"] = affiliate_url
            product["url"] = affiliate_url
            # Não altera price nem price_policy: preserva o dado já existente.
            synced += 1
            print(f"OK: {item_id} | {product['api_sync_status']}")
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:300]
            errors.append(f"{item_id}: HTTP {exc.code} {exc.reason}; {detail}")
        except (URLError, TimeoutError, ValueError, KeyError, json.JSONDecodeError) as exc:
            errors.append(f"{item_id}: {type(exc).__name__}: {exc}")
        time.sleep(0.2)

    if errors or synced != len(products):
        for error in errors:
            print("ERRO:", error, file=sys.stderr)
        raise SystemExit(
            f"Lote incompleto ({synced}/{len(products)}). "
            "Nenhuma gravação realizada; catálogo preservado."
        )

    catalog["last_api_sync"] = now
    catalog["api_sync_summary"] = {
        "checked": len(products), "responded": synced, "errors": 0,
        "scope": "single_item" if requested_id else "all_items",
    }
    with open(CATALOG, "w", encoding="utf-8") as file:
        json.dump(catalog, file, ensure_ascii=False, indent=2)
        file.write("\n")
    print(json.dumps(catalog["api_sync_summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()
