#!/usr/bin/env python3
"""Audita snapshot autenticado do PAP em modo somente leitura.

Entrada JSON:
{"items": [{"id": 123, "title": "...", "status": "publish",
 "modified": "...", "content": "...", "meta": {...}}]}

O snapshot deve ser obtido por uma sessão WordPress autenticada. Este script
não autentica, não acessa a rede e nunca altera o PAP.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

MIN_PRICE = 80.0
MIN_COMMISSION = 12.0


def parse_brl(value):
    if value is None:
        return None
    raw = str(value).strip().replace("R$", "").replace(" ", "")
    if not raw:
        return None
    if "," in raw:
        raw = raw.replace(".", "").replace(",", ".")
    try:
        return float(raw)
    except ValueError:
        return None


def price_from_content(content):
    match = re.search(r"R\$\s*([\d.]+,\d{2}|\d+(?:\.\d{2})?)", content or "")
    return parse_brl(match.group(1)) if match else None


def valid_affiliate_url(value):
    return bool(re.fullmatch(r"https://meli\.la/[A-Za-z0-9]+/?", (value or "").strip()))


def audit_item(item):
    meta = item.get("meta") or {}
    content = item.get("content") or ""
    issues = []
    structured_price = parse_brl(meta.get("papafpro_affiliate_price"))
    displayed_price = price_from_content(content)
    commission = parse_brl(meta.get("papafpro_commission"))
    seller = (meta.get("papafpro_seller") or "").strip()
    evidence = meta.get("papafpro_evidence") or meta.get("papafpro_evidence_url") or ""
    affiliate_url = meta.get("papafpro_affiliate_link") or ""

    if not valid_affiliate_url(affiliate_url):
        issues.append("link_afiliado_ausente_ou_invalido")
    if structured_price is None:
        issues.append("preco_estruturado_ausente")
    elif structured_price < MIN_PRICE:
        issues.append("preco_estruturado_abaixo_minimo")
    if displayed_price is not None and structured_price is None:
        issues.append("preco_no_conteudo_nao_substitui_campo_estruturado")
    if commission is None or commission < MIN_COMMISSION:
        issues.append("comissao_ausente_ou_abaixo_minimo")
    if not seller:
        issues.append("vendedor_ausente")
    if not evidence:
        issues.append("evidencia_ausente")
    if (meta.get("papafpro_rating") or 0) < 4:
        issues.append("avaliacao_minima_nao_comprovada_no_pap")
    if meta.get("_modavo_publicacao_aprovada") is not True:
        issues.append("aprovacao_interna_desligada")

    return {
        "id": item.get("id"),
        "title": item.get("title") or "",
        "status": item.get("status") or "",
        "modified": item.get("modified") or "",
        "affiliate_url": affiliate_url,
        "structured_price": structured_price,
        "displayed_price": displayed_price,
        "commission": commission,
        "seller": seller,
        "rating": meta.get("papafpro_rating", 0),
        "approved_flag": meta.get("_modavo_publicacao_aprovada") is True,
        "issues": issues,
        "decision": "pendente" if issues else "elegivel_para_revisao_humana",
    }


def audit_snapshot(snapshot):
    items = snapshot.get("items")
    if not isinstance(items, list):
        raise ValueError("JSON deve conter uma lista 'items'")
    results = [audit_item(item) for item in items]
    ids = [row["id"] for row in results]
    duplicates = {key for key, count in Counter(ids).items() if count > 1}
    for row in results:
        if row["id"] in duplicates:
            row["issues"].append("id_pap_duplicado_no_snapshot")
            row["decision"] = "pendente"
    return {
        "source": "snapshot_pap_autenticado",
        "items_read": len(results),
        "items_pending": sum(row["decision"] == "pendente" for row in results),
        "results": results,
        "safety": {
            "read_only": True,
            "does_not_approve": True,
            "does_not_publish_restore_or_delete": True,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    try:
        snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
        result = audit_snapshot(snapshot)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
