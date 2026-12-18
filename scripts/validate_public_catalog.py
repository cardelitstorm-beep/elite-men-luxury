#!/usr/bin/env python3
"""Validate the public MODAVO catalog before it can be published."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "public" / "catalogo-publico.json"
ALLOWED_CATEGORIES = {
    "Colares e correntes", "Pulseiras", "Anéis",
    "Pingentes", "Kits e conjuntos", "Acessórios",
}
URL_RE = re.compile(r"^https://meli\.la/[A-Za-z0-9]+$", re.IGNORECASE)


def validate() -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"Catálogo JSON inválido: {exc}"]
    products = data.get("products") if isinstance(data, dict) else None
    if not isinstance(products, list):
        return ["O catálogo precisa conter products como lista."]
    seen_ids: set[str] = set()
    seen_urls: set[str] = set()
    for pos, item in enumerate(products, 1):
        label = f"products[{pos - 1}]"
        if not isinstance(item, dict):
            errors.append(f"{label}: registro precisa ser objeto.")
            continue
        product_id = str(item.get("id") or item.get("item_id") or item.get("mlb_id") or "").strip().casefold()
        title = str(item.get("title") or "").strip()
        url = str(item.get("affiliate_url") or item.get("url") or "").strip()
        variation = str(item.get("variation_id") or item.get("variant_id") or "").strip().casefold()
        duplicate_key = f"{product_id}::{variation}"
        if not product_id:
            errors.append(f"{label}: identificador ausente.")
        elif duplicate_key in seen_ids:
            errors.append(f"{label}: produto/variação duplicado ({product_id}).")
        else:
            seen_ids.add(duplicate_key)
        if not title:
            errors.append(f"{label}: título ausente.")
        if not URL_RE.fullmatch(url):
            errors.append(f"{label}: URL afiliada original inválida.")
        elif url.casefold() in seen_urls:
            errors.append(f"{label}: URL afiliada duplicada.")
        else:
            seen_urls.add(url.casefold())
        category = item.get("category")
        if category is not None and category not in ALLOWED_CATEGORIES:
            errors.append(f"{label}: categoria fora da taxonomia.")
        if any(key in item for key in ("commission", "commission_percent", "commission_rate")):
            errors.append(f"{label}: dado de comissão não pode ser público.")
    html_path = ROOT / "public" / "index.html"
    html = html_path.read_text(encoding="utf-8")
    if "pap_approval" in html or "papApproval" in html:
        errors.append("O renderizador ainda contém gate de aprovação legado.")
    return errors


if __name__ == "__main__":
    problems = validate()
    if problems:
        print("\n".join(problems), file=sys.stderr)
        raise SystemExit(1)
    print("Catálogo público validado; duplicidades e links inválidos: 0.")
