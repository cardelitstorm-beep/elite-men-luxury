#!/usr/bin/env python3
"""Auditoria conservadora do inventário MODAVO. Somente leitura."""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "inventario.csv"
MIN_PRICE = 80.0
MIN_COMMISSION = 12.0
REQUIRED = {"id_link", "url_original", "produto_identificado", "preco_brl",
            "comissao_percentual", "vendedor", "status", "observacoes"}


def parse_number(value):
    raw = (value or "").strip().replace("%", "").replace(" ", "")
    if not raw:
        return None
    if "," in raw:
        raw = raw.replace(".", "").replace(",", ".")
    try:
        return float(raw)
    except ValueError:
        return None


def commission_confirmed_in_panel(notes):
    # Não aceitar comissão apenas informada pelo usuário, histórica ou a confirmar.
    return bool(re.search(
        r"\bcomiss[aã]o\s+(?:de\s+)?(?:\d+(?:[.,]\d+)?%\s+)?confirmad[ao]\s+no\s+painel\b",
        (notes or "").lower(),
    ))


def main():
    if not SOURCE.exists():
        print("ERRO: inventario.csv não encontrado")
        return 2
    with SOURCE.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = sorted(REQUIRED - set(reader.fieldnames or []))
        if missing:
            print("ERRO: colunas obrigatórias ausentes: " + ", ".join(missing))
            return 2
        rows = list(reader)

    totals = {"registros": len(rows), "duplicidades_url": 0,
              "preco_ausente_ou_baixo": 0, "comissao_nao_confirmada": 0,
              "vendedor_ausente": 0, "url_invalida": 0,
              "produto_sem_identificacao": 0}
    seen = {}
    print("AUDITORIA SOMENTE LEITURA — nenhum cadastro ou status será alterado.")
    for row in rows:
        ref = (row.get("id_link") or "sem-id").strip()
        url = (row.get("url_original") or "").strip()
        title = (row.get("produto_identificado") or "").strip()
        seller = (row.get("vendedor") or "").strip()
        notes = row.get("observacoes") or ""
        price = parse_number(row.get("preco_brl"))
        commission = parse_number(row.get("comissao_percentual"))
        issues = []

        if not url.startswith("https://meli.la/"):
            totals["url_invalida"] += 1
            issues.append("URL afiliada ausente/inválida")
        elif url in seen:
            totals["duplicidades_url"] += 1
            issues.append("URL repetida também em " + seen[url])
        else:
            seen[url] = ref
        if not title:
            totals["produto_sem_identificacao"] += 1
            issues.append("produto sem identificação")
        if price is None or price < MIN_PRICE:
            totals["preco_ausente_ou_baixo"] += 1
            issues.append("preço ausente ou abaixo do piso de R$" + format(MIN_PRICE, ".2f"))
        if commission is None or commission < MIN_COMMISSION or not commission_confirmed_in_panel(notes):
            totals["comissao_nao_confirmada"] += 1
            issues.append("comissão não comprovada no painel")
        if not seller:
            totals["vendedor_ausente"] += 1
            issues.append("vendedor efetivo não identificado")
        if issues:
            print("- Link " + ref + ": " + "; ".join(issues))

    print("\nRESUMO")
    for label, value in totals.items():
        print(label + ": " + str(value))
    print("\nEste relatório aponta pendências documentais; não confirma estoque, origem, reputação, garantia, material ou atribuição afiliada.")
    print("Não aprova, publica, restaura nem altera registros.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
