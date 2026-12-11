#!/usr/bin/env python3
"""Valida a publicação e ordena a auditoria da ELITE MEN LUXURY."""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLICATION_STATUSES = {"aprovado", "liberado para teste"}
EXCLUDED_STATUSES = {"excluido comercial"}
MIN_COMMISSION = 12.0
SALES_PATTERN = re.compile(r"(\d[\d.]*)\s*\+?\s*(?:vendidos?|vendas?)", re.I)


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def number(value):
    """Converte números brasileiros ou simples; retorna None se ausente/inválido."""
    raw = (value or "").strip().replace("%", "").replace(" ", "")
    if not raw:
        return None
    if "," in raw:
        raw = raw.replace(".", "").replace(",", ".")
    try:
        return float(raw)
    except ValueError:
        return None


def sales_count(item):
    """Usa coluna explícita de vendas; na ausência, extrai observações documentadas."""
    for field in ("vendas", "quantidade_vendida", "vendidos", "sales"):
        value = number(item.get(field))
        if value is not None:
            return int(value)
    match = SALES_PATTERN.search(item.get("observacoes") or "")
    if not match:
        return None
    return int(match.group(1).replace(".", ""))


inventory = rows("inventario.csv")
errors = []
warnings = []
seen = {}

publication = [
    item for item in inventory
    if (item.get("status") or "").strip().lower() in PUBLICATION_STATUSES
]

for item in publication:
    url = (item.get("url_original") or "").strip()
    title = (item.get("produto_identificado") or "").strip()
    price = number(item.get("preco_brl"))
    notes = (item.get("observacoes") or "").lower()
    link_id = item.get("id_link", "sem-id")
    commission = number(item.get("comissao_percentual"))
    commission_confirmed = bool(re.search(
        r"comiss[aã]o confirmada|comiss[aã]o(?: de \d+(?:[.,]\d+)?%)? informada pelo usu[aá]rio",
        notes
    ))
    if commission is None or commission < MIN_COMMISSION or not commission_confirmed:
        warnings.append(
            f"Link {link_id}: fora da vitrine até ter comissão confirmada de pelo menos "
            f"{MIN_COMMISSION:g}% (valor registrado: {commission if commission is not None else 'ausente'})"
        )
        continue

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
# Fila operacional: inclui também itens bloqueados/em análise para investigação.
# Apenas exclusões comerciais objetivas saem da fila; nenhum status é liberado automaticamente.
audit_queue = [
    item for item in inventory
    if (item.get("status") or "").strip().lower() not in EXCLUDED_STATUSES
]
# Prioridade principal: vendas decrescentes. Entre volumes equivalentes, maior comissão
# confirmada pode desempatar; todas as faixas a partir de 12% são elegíveis.
audit_queue.sort(key=lambda item: (
    -(sales_count(item) if sales_count(item) is not None else -1),
    -(number(item.get("comissao_percentual")) or 0),
    item.get("id_link", ""),
))

commission_eligible = sum(
    1 for item in audit_queue
    if (number(item.get("comissao_percentual")) or 0) >= MIN_COMMISSION
)
below_minimum = len(audit_queue) - commission_eligible
unknown_sales = sum(1 for item in audit_queue if sales_count(item) is None)

print(f"Inventário total: {len(inventory)} registros")
print(f"Produtos em validação de publicação: {len(publication)}")
print(f"Fila de auditoria: {len(audit_queue)} produtos elegíveis (inclui bloqueados para investigação)")
print(f"Excluídos comercialmente: {len(inventory) - len(audit_queue)} registros preservados no histórico")
print(f"Registros com comissão >= {MIN_COMMISSION:g}%: {commission_eligible}")
print(f"Registros abaixo de {MIN_COMMISSION:g}% ou sem percentual: {below_minimum}")
print(f"Produtos sem número de vendas identificável: {unknown_sales}")
print("ORDEM DE AUDITORIA (faixa de comissão; vendas decrescentes):")
for position, item in enumerate(audit_queue, 1):
    sold = sales_count(item)
    commission = number(item.get("comissao_percentual"))
    sold_label = str(sold) if sold is not None else "vendas não informadas"
    commission_label = f"{commission:g}%" if commission is not None else "comissão não confirmada"
    print(
        f"{position}. Link {item.get('id_link', 'sem-id')} | "
        f"{sold_label} | {commission_label} | "
        f"{(item.get('status') or 'sem status').strip()}"
    )

print(f"Pendências monitoráveis: {len(warnings)}")
if errors:
    print("BLOQUEIOS:")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

print(f"Validação concluída: todas as faixas de comissão confirmadas a partir de {MIN_COMMISSION:g}% são aceitas.")
if warnings:
    print("Acompanhar:")
    for warning in warnings:
        print(f"- {warning}")
