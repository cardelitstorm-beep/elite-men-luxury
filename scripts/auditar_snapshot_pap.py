#!/usr/bin/env python3
"""Audita snapshot autenticado do PAP em modo somente leitura.

Entrada JSON:
{"items": [{"id": 123, "title": "...", "status": "publish",
 "modified": "...", "content": "...", "meta": {...}}],
 "field_map": {"commission": "CHAVE_META_CONFIRMADA", ...}}

Os nomes dos campos de comissão, vendedor e evidência só são lidos quando
mapeados explicitamente após confirmação no PAP. Este script não autentica,
não acessa a rede e nunca altera o PAP.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

MIN_PRICE = 80.0
MIN_COMMISSION = 12.0
DEFAULT_FIELD_MAP = {
    "affiliate_url": "papafpro_affiliate_link",
    "structured_price": "papafpro_affiliate_price",
    "rating": "papafpro_rating",
    "approval": "_modavo_publicacao_aprovada",
    "seo_title": "jetpack_seo_html_title",
    "seo_description": "advanced_seo_description",
}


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


def parse_percentage(value):
    if value is None:
        return None
    raw = str(value).strip().replace("%", "").replace(",", ".")
    try:
        return float(raw)
    except ValueError:
        return None


def price_from_content(content):
    match = re.search(r"R\$\s*([\d.]+,\d{2}|\d+(?:\.\d{2})?)", content or "")
    return parse_brl(match.group(1)) if match else None


def valid_affiliate_url(value):
    return bool(re.fullmatch(r"https://meli\.la/[A-Za-z0-9]+/?", (value or "").strip()))


def audit_item(item, field_map=None):
    field_map = {**DEFAULT_FIELD_MAP, **(field_map or {})}
    meta = item.get("meta") or {}
    content = item.get("content") or ""
    issues = []
    structured_price = parse_brl(meta.get(field_map["structured_price"]))
    displayed_price = price_from_content(content)
    commission_key = field_map.get("commission")
    seller_key = field_map.get("seller")
    evidence_key = field_map.get("evidence")
    commission = parse_percentage(meta.get(commission_key)) if commission_key else None
    seller = (meta.get(seller_key) or "").strip() if seller_key else ""
    evidence = meta.get(evidence_key) or "" if evidence_key else ""
    rating_evidence_key = field_map.get("rating_evidence")
    rating_evidence = (meta.get(rating_evidence_key) or "").strip() if rating_evidence_key else ""
    affiliate_url = meta.get(field_map["affiliate_url"]) or ""
    rating_raw = meta.get(field_map["rating"], 0)
    try:
        rating = float(rating_raw or 0)
    except (TypeError, ValueError):
        rating = 0
    featured_media = item.get("featured_media") or 0
    seo_title = (meta.get(field_map["seo_title"]) or "").strip()
    seo_description = (meta.get(field_map["seo_description"]) or "").strip()
    approved = meta.get(field_map["approval"]) is True

    if not valid_affiliate_url(affiliate_url):
        issues.append("link_afiliado_ausente_ou_invalido")
    if structured_price is None:
        issues.append("preco_estruturado_ausente")
    elif structured_price < MIN_PRICE:
        issues.append("preco_estruturado_abaixo_minimo")
    if displayed_price is not None and structured_price is None:
        issues.append("preco_no_conteudo_nao_substitui_campo_estruturado")
    if not commission_key:
        issues.append("campo_comissao_nao_mapeado_no_pap")
    elif commission is None or commission < MIN_COMMISSION:
        issues.append("comissao_ausente_ou_abaixo_minimo")
    if not seller_key:
        issues.append("campo_vendedor_nao_mapeado_no_pap")
    elif not seller:
        issues.append("vendedor_ausente")
    if not evidence_key:
        issues.append("campo_evidencia_nao_mapeado_no_pap")
    elif not evidence:
        issues.append("evidencia_ausente")
    if rating < 4:
        issues.append("avaliacao_minima_nao_comprovada_no_pap")
    if not rating_evidence:
        issues.append("avaliacao_sem_evidencia_de_origem")
    if not featured_media:
        issues.append("imagem_destacada_ausente")
    if not seo_title:
        issues.append("seo_title_ausente")
    if not seo_description:
        issues.append("seo_description_ausente")
    if not approved:
        issues.append("aprovacao_interna_desligada")
        if item.get("status") == "publish":
            issues.append("publicado_sem_liberacao_interna")

    return {
        "id": item.get("id"),
        "title": item.get("title") or "",
        "status": item.get("status") or "",
        "modified": item.get("modified") or "",
        "affiliate_url": affiliate_url,
        "featured_media": featured_media,
        "seo_title": seo_title,
        "seo_description": seo_description,
        "structured_price": structured_price,
        "displayed_price": displayed_price,
        "commission": commission,
        "seller": seller,
        "rating": rating,
        "approved_flag": approved,
        "issues": issues,
        "decision": "pendente" if issues else "elegivel_para_revisao_humana",
    }


def audit_snapshot(snapshot):
    items = snapshot.get("items")
    if not isinstance(items, list):
        raise ValueError("JSON deve conter uma lista 'items'")
    field_map = snapshot.get("field_map") or {}
    results = [audit_item(item, field_map) for item in items]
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
        "field_map_used": {**DEFAULT_FIELD_MAP, **field_map},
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
