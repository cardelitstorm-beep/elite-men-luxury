#!/usr/bin/env python3
"""Valida a fila de publicação da ELITE MEN LUXURY conforme a régua operacional atual."""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def money(value):
    try:
        return float((value or "").replace(",", "."))
    except ValueError:
        return None

inventory = rows("inventario.csv")
eligible = [r for r in inventory if (r.get("status") or "").strip().lower() in {"aprovado", "liberado para teste"}]
errors = []
warnings = []
seen = {}

for item in eligible:
    url = (item.get("url_original") or "").strip()
    title = (item.get("produto_identificado") or "").strip()
    price = money(item.get("preco_brl"))
    notes = (item.get("observacoes") or "").lower()
    link_id = item.get("id_link", "sem-id")

    if not url.startswith("https://meli.la/"):
        errors.append(f"Link {link_id}: URL afiliada ausente ou inválida")
    if not title:
        errors.append(f"Link {link_id}: produto sem identificação")
    if price is None or price < 80:
        errors.append(f"Link {link_id}: preço ausente ou abaixo do piso de R$80")
    if re.search(r"envio internacional|origem internacional|china", notes):
        errors.append(f"Link {link_id}: origem/envio internacional incompatível")
    if url in seen:
        errors.append(f"Link {link_id}: URL duplicada também registrada em {seen[url]}")
    elif url:
        seen[url] = link_id

    if not item.get("vendedor"):
        warnings.append(f"Link {link_id}: vendedor a acompanhar")
    if not item.get("comissao_percentual") or "pendente" in item.get("comissao_percentual", "").lower():
        warnings.append(f"Link {link_id}: comissão a acompanhar")

print(f"Inventário total: {len(inventory)} registros")
print(f"Produtos liberados para teste/publicação: {len(eligible)}")
print(f"Pendências monitoráveis: {len(warnings)}")
if errors:
    print("BLOQUEIOS:")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)
print("Validação concluída: nenhum item liberado viola os bloqueios operacionais.")
if warnings:
    print("Acompanhar após publicação:")
    for warning in warnings:
        print(f"- {warning}")
