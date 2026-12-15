#!/usr/bin/env python3
"""Valida a publicação e ordena a auditoria da MODAVO."""
import csv
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLICATION_STATUSES = {"aprovado"}
EXCLUDED_STATUSES = {"excluido comercial"}
MINIMUM_COMMISSION_PERCENT = 12
SALES_PATTERN = re.compile(r"(\d[\d.]*)\s*\+?\s*(?:vendidos?|vendas?)", re.I)


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def pap_approval_is_verified(item):
    """Fail-closed contract: approval must be verifiable from a PAP snapshot."""
    approval = item.get("pap_approval")
    if not isinstance(approval, dict):
        return False
    return (
        approval.get("source") == "PAP"
        and approval.get("meta_key") == "_modavo_publicacao_aprovada"
        and str(approval.get("meta_value") or "") == "1"
        and str(approval.get("pap_id") or "").strip().isdigit()
        and bool(str(approval.get("verified_at") or "").strip())
        and bool(str(approval.get("evidence_ref") or "").strip())
    )


def number(value):
    """Converte números brasileiros ou simples; rejeita ausentes, inválidos e não finitos."""
    if value is None:
        return None
    raw = str(value).strip().replace("%", "").replace(" ", "")
    if not raw:
        return None
    if "," in raw:
        raw = raw.replace(".", "").replace(",", ".")
    try:
        parsed = float(raw)
    except (TypeError, ValueError, OverflowError):
        return None
    return parsed if math.isfinite(parsed) else None


def commission_is_publishable(value):
    """Publicação exige comissão numérica confirmada de pelo menos 12%."""
    commission = number(value)
    return commission is not None and commission >= MINIMUM_COMMISSION_PERCENT


def inventory_record_is_publishable(record):
    """O inventário mestre precisa estar aprovado e cumprir o piso de comissão."""
    return (
        str(record.get("status") or "").strip().lower() in PUBLICATION_STATUSES
        and commission_is_publishable(record.get("comissao_percentual"))
    )


def validate_public_catalog(errors, inventory):
    catalog_path = ROOT / "catalogo-publico.json"
    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"Catálogo público inválido ou indisponível: {exc}")
        return 0
    products = catalog.get("products", []) if isinstance(catalog, dict) else catalog
    if not isinstance(products, list):
        errors.append("Catálogo público precisa conter uma lista products.")
        return 0

    inventory_by_pap_id = {}
    for record in inventory:
        pap_id = str(record.get("pap_id") or "").strip()
        if pap_id.isdigit():
            if pap_id in inventory_by_pap_id:
                errors.append(f"Inventário contém pap_id duplicado: {pap_id}.")
            inventory_by_pap_id[pap_id] = record

    seen_items, seen_urls = set(), set()
    for position, item in enumerate(products, 1):
        if not isinstance(item, dict) or not pap_approval_is_verified(item):
            errors.append(f"Catálogo público item {position}: sem evidência de aprovação PAP verificada.")
            continue

        approval = item["pap_approval"]
        pap_id = str(approval.get("pap_id") or "").strip()
        master_record = inventory_by_pap_id.get(pap_id)
        if master_record is None:
            errors.append(f"Catálogo público item {position}: PAP ID {pap_id} não localizado no inventário mestre.")
        else:
            master_status = str(master_record.get("status") or "").strip().lower()
            if master_status not in PUBLICATION_STATUSES:
                errors.append(f"Catálogo público item {position}: Link {master_record.get('id_link', 'sem-id')} não está aprovado no inventário mestre.")
            if not commission_is_publishable(master_record.get("comissao_percentual")):
                errors.append(f"Catálogo público item {position}: comissão do PAP ID {pap_id} ausente, pendente ou abaixo de 12%.")

        item_id = str(item.get("item_id") or "").strip().upper()
        url = str(item.get("affiliate_url") or item.get("url") or "").strip().lower()
        if not item_id or not re.fullmatch(r"MLB\d+", item_id):
            errors.append(f"Catálogo público item {position}: item_id MLB ausente ou inválido.")
        elif item_id in seen_items:
            errors.append(f"Catálogo público item {position}: anúncio duplicado {item_id}.")
        else:
            seen_items.add(item_id)
        if not re.fullmatch(r"https://meli\.la/[a-z0-9]+", url):
            errors.append(f"Catálogo público item {position}: link afiliado inválido.")
        elif url in seen_urls:
            errors.append(f"Catálogo público item {position}: URL afiliada duplicada.")
        else:
            seen_urls.add(url)

    index_source = (ROOT / "index.html").read_text(encoding="utf-8")
    required_gate = (
        "papApproval.source === 'PAP'",
        "papApproval.meta_key === '_modavo_publicacao_aprovada'",
        "String(papApproval.meta_value || '') === '1'",
        "papApproval.evidence_ref",
    )
    if not all(token in index_source for token in required_gate):
        errors.append("index.html não contém o contrato completo fail-closed de aprovação PAP.")
    return len(products)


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


# Self-tests do contrato PAP e da trava comercial: executados também no CI.
_valid_approval = {"pap_approval": {"source": "PAP", "meta_key": "_modavo_publicacao_aprovada", "meta_value": "1", "pap_id": "123", "verified_at": "2026-12-14T00:00:00Z", "evidence_ref": "snapshot:abc"}}
assert pap_approval_is_verified(_valid_approval)
assert not pap_approval_is_verified({"pap_approval": {**_valid_approval["pap_approval"], "meta_value": "0"}})
assert not pap_approval_is_verified({"pap_approval": {**_valid_approval["pap_approval"], "meta_value": ""}})
assert not pap_approval_is_verified({})
assert commission_is_publishable("12%")
assert commission_is_publishable("32")
assert not commission_is_publishable("11.99%")
assert not commission_is_publishable("0%")
assert not commission_is_publishable("")
assert not commission_is_publishable("pendente")
assert inventory_record_is_publishable({"status": "aprovado", "comissao_percentual": "12%"})
assert inventory_record_is_publishable({"status": "aprovado", "comissao_percentual": "32%"})
assert not inventory_record_is_publishable({"status": "liberado para teste", "comissao_percentual": "32%"})
assert not inventory_record_is_publishable({"status": "aprovado", "comissao_percentual": "11%"})
assert not inventory_record_is_publishable({"status": "aprovado", "comissao_percentual": ""})

inventory = rows("inventario.csv")
errors = []
warnings = []
seen = {}
public_catalog_count = validate_public_catalog(errors, inventory)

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

    if not commission_is_publishable(item.get("comissao_percentual")):
        errors.append(
            f"Link {link_id}: comissão ausente, não confirmada ou abaixo do piso de "
            f"{MINIMUM_COMMISSION_PERCENT}%"
        )
    if not item.get("vendedor"):
        warnings.append(f"Link {link_id}: vendedor a acompanhar")

# Fila operacional: inclui também itens bloqueados/em análise para investigação.
# Apenas exclusões comerciais objetivas saem da fila; nenhum status é liberado automaticamente.
audit_queue = [
    item for item in inventory
    if (item.get("status") or "").strip().lower() not in EXCLUDED_STATUSES
]
# Prioridade operacional: volume de vendas decrescente. Comissão não altera a ordem
# nem cria faixa especial; o piso vigente de 12% é verificado para publicação.
audit_queue.sort(key=lambda item: (
    -(sales_count(item) if sales_count(item) is not None else -1),
    item.get("id_link", ""),
))

unknown_sales = sum(1 for item in audit_queue if sales_count(item) is None)

print(f"Catálogo público: {public_catalog_count} produtos com contrato de aprovação PAP")
print(f"Inventário total: {len(inventory)} registros")
print(f"Produtos em validação de publicação: {len(publication)}")
print(f"Fila de auditoria: {len(audit_queue)} produtos elegíveis (inclui bloqueados para investigação)")
print(f"Excluídos comercialmente: {len(inventory) - len(audit_queue)} registros preservados no histórico")
print(f"Produtos sem número de vendas identificável: {unknown_sales}")
print("ORDEM DE AUDITORIA (vendas decrescentes; sem faixa especial de comissão):")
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

print("Validação concluída: comissão mínima confirmada de 12%; status e evidência PAP são obrigatórios.")
if warnings:
    print("Acompanhar:")
    for warning in warnings:
        print(f"- {warning}")
