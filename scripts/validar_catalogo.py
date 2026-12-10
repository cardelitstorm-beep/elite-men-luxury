#!/usr/bin/env python3
"""Validações locais do catálogo ELITE MEN LUXURY. Não acessa o Mercado Livre."""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def percent(value):
    match = re.search(r"(\d+(?:[.,]\d+)?)\s*%", value or "")
    return float(match.group(1).replace(",", ".")) if match else None

def money(value):
    try:
        return float((value or "").replace(",", "."))
    except ValueError:
        return None

inventory = rows("inventario.csv")
audits = rows("auditoria.csv")
errors = []
approved = [r for r in inventory if (r.get("status") or "").strip().lower() == "aprovado"]

for item in approved:
    url = item.get("url_original", "")
    price = money(item.get("preco_brl"))
    commission = percent(item.get("comissao_percentual"))
    if not url.startswith("https://meli.la/"):
        errors.append(f"{url}: URL curta ausente ou inválida")
    if not item.get("produto_identificado"):
        errors.append(f"{url}: produto sem identificação")
    if not item.get("vendedor"):
        errors.append(f"{url}: vendedor não identificado")
    if price is None or price < 100:
        errors.append(f"{url}: preço ausente ou abaixo de R$100")
    if commission is None or commission < 12:
        errors.append(f"{url}: comissão ausente ou abaixo de 12%")
    matches = [a for a in audits if a.get("url") == url]
    if not matches:
        errors.append(f"{url}: auditoria não cadastrada")
        continue
    audit = matches[0]
    required = {
        "preco_minimo_ok": "sim",
        "comissao_minima_confirmada": "sim",
        "material_comprovado": "sim",
        "reputacao_e_reclamacoes": "aprovado",
        "descricao_e_fotos": "aprovado",
        "entrega_e_prazo": "aprovado",
        "status": "aprovado",
        "decisao": "aprovado",
    }
    for field, expected in required.items():
        if (audit.get(field) or "").strip().lower() != expected:
            errors.append(f"{url}: {field} precisa ser '{expected}'")

print(f"Inventário: {len(inventory)} links | Produtos aprovados: {len(approved)}")
if errors:
    print("FALHAS:")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)
print("Validação concluída: nenhum produto aprovado viola os bloqueios mínimos.")
