#!/usr/bin/env python3
"""Valida a publicação e ordena a auditoria da MODAVO."""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLICATION_STATUSES = {"aprovado"}
EXCLUDED_STATUSES = {"excluido comercial"}
SALES_PATTERN = re.compile(r"(\d[\d.]*)\s*\+?\s*(?:vendidos?|vendas?)", re.I)


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def publication_gate_is_verified(item):
    """Exige proveniência PAP e liberação interna MODAVO como evidências distintas."""
    pap = item.get("pap_evidence")
    release = item.get("modavo_showcase_release")
    pap_ok = (
        isinstance(pap, dict)
        and pap.get("source") == "PAP"
        and str(pap.get("pap_id") or "").strip().isdigit()
        and bool(str(pap.get("verified_at") or "").strip())
        and bool(str(pap.get("evidence_ref") or "").strip())
    )
    release_ok = (
        isinstance(release, dict)
        and release.get("source") == "MODAVO"
        and release.get("meta_key") == "_modavo_publicacao_aprovada"
        and str(release.get("meta_value") or "") == "1"
        and bool(str(release.get("verified_at") or "").strip())
        and bool(str(release.get("evidence_ref") or "").strip())
    )
    return pap_ok and release_ok

def validate_public_catalog(errors):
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
    seen_items, seen_urls = set(), set()
    for position, item in enumerate(products, 1):
        if not isinstance(item, dict) or not publication_gate_is_verified(item):
            errors.append(f"Catálogo público item {position}: sem evidência de aprovação PAP verificada.")
            continue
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
        "papEvidence.source === 'PAP'",
        "papEvidence.evidence_ref",
        "showcaseRelease.source === 'MODAVO'",
        "showcaseRelease.meta_key === '_modavo_publicacao_aprovada'",
        "String(showcaseRelease.meta_value || '') === '1'",
        "showcaseRelease.evidence_ref",
    )
    if not all(token in index_source for token in required_gate):
        errors.append("index.html não contém o contrato completo fail-closed de aprovação PAP.")
    return len(products)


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


# Self-test: PAP é proveniência; liberação é decisão interna MODAVO.
_valid_gate = {"pap_evidence": {"source": "PAP", "pap_id": "123", "verified_at": "2026-12-14T00:00:00Z", "evidence_ref": "pap-snapshot:abc"}, "modavo_showcase_release": {"source": "MODAVO", "meta_key": "_modavo_publicacao_aprovada", "meta_value": "1", "verified_at": "2026-12-14T00:01:00Z", "evidence_ref": "modavo-release:abc"}}
assert publication_gate_is_verified(_valid_gate)
assert not publication_gate_is_verified({"pap_evidence": _valid_gate["pap_evidence"], "modavo_showcase_release": {**_valid_gate["modavo_showcase_release"], "meta_value": "0"}})
assert not publication_gate_is_verified({"pap_evidence": _valid_gate["pap_evidence"]})
assert not publication_gate_is_verified({"modavo_showcase_release": _valid_gate["modavo_showcase_release"]})
assert not publication_gate_is_verified({})

inventory = rows("inventario.csv")
errors = []
warnings = []
seen = {}
public_catalog_count = validate_public_catalog(errors)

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

    commission = number(item.get("comissao_percentual"))
    if commission is None:
        warnings.append(f"Link {link_id}: comissão não confirmada; acompanhar no painel")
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

print("Validação concluída: comissão não recebe prioridade especial; o piso vigente para publicação é 12%.")
if warnings:
    print("Acompanhar:")
    for warning in warnings:
        print(f"- {warning}")
