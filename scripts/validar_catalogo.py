#!/usr/bin/env python3
"""Valida a publicação e ordena a auditoria da MODAVO."""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLICATION_STATUSES = {"aprovado"}
EXCLUDED_STATUSES = {"excluido comercial"}
MIN_COMMISSION = 12.0
SALES_PATTERN = re.compile(r"(\d[\d.]*)\s*\+?\s*(?:vendidos?|vendas?)", re.I)


def rows(name, root=ROOT):
    with (root / name).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


PILOT_IDS = {"001", "012", "015", "028", "029", "030", "035"}
PUBLIC_FIELDS = {"id", "title", "affiliate_url", "category"}
PUBLIC_CATEGORIES = {"Pulseiras", "Kits e conjuntos", "Colares e correntes", "Anéis", "Pingentes", "Acessórios"}


def validate_public_catalog(errors, mode="audit", root=ROOT):
    catalog_path = root / "catalogo-publico.json"
    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"Catálogo público inválido ou indisponível: {exc}")
        return 0
    if not isinstance(catalog, dict) or not isinstance(catalog.get("products"), list):
        errors.append("Catálogo público precisa conter uma lista products.")
        return 0
    products = catalog["products"]
    if mode == "audit":
        if products:
            errors.append("Modo auditoria exige catálogo vazio.")
        return len(products)
    if mode not in {"pilot", "release"}:
        errors.append(f"Modo de validação desconhecido: {mode}")
        return len(products)
    if mode == "release" and not products:
        errors.append("Modo release exige ao menos um produto.")
    if set(catalog) - {"updatedAt", "categories", "pricePolicy", "products", "publicationPolicy"}:
        errors.append("Catálogo contém campos de topo não autorizados.")
    categories = catalog.get("categories")
    if not isinstance(categories, list) or not categories or len(categories) != len(set(categories)):
        errors.append("Catálogo precisa declarar categories como lista única.")
        categories = []
    if set(categories) != PUBLIC_CATEGORIES:
        errors.append("Taxonomia categories diverge da lista canônica.")
    inventory = {r.get("id_link", "").strip(): r for r in rows("inventario.csv", root)}
    classes = {r.get("id_link", "").strip(): r for r in rows("catalogo/classificacao_inventario.csv", root)}
    found = []
    seen_urls = set()
    for index, product in enumerate(products):
        label = f"products[{index}]"
        if not isinstance(product, dict):
            errors.append(f"{label} deve ser objeto.")
            continue
        if set(product) - PUBLIC_FIELDS:
            errors.append(f"{label}: campos não públicos/internos: {sorted(set(product) - PUBLIC_FIELDS)}")
        product_id = str(product.get("id", "")).strip()
        found.append(product_id)
        source, classification = inventory.get(product_id), classes.get(product_id)
        if source is None or classification is None:
            errors.append(f"{label}: ID {product_id!r} não existe unicamente nos dois CSVs.")
            continue
        expected = {
            "title": source.get("produto_identificado", "").strip(),
            "affiliate_url": source.get("url_original", "").strip(),
            "category": classification.get("categoria_principal", "").strip(),
        }
        for field, value in expected.items():
            if not value or product.get(field) != value:
                errors.append(f"{label}: {field} diverge da fonte documental do ID {product_id}.")
        if product.get("category") not in categories:
            errors.append(f"{label}: categoria não pertence à taxonomia canônica.")
        url = product.get("affiliate_url", "")
        if not isinstance(url, str) or not re.fullmatch(r"https://meli[.]la/[A-Za-z0-9]+", url):
            errors.append(f"{label}: URL meli.la inválida.")
        elif url in seen_urls:
            errors.append(f"{label}: URL duplicada.")
        else:
            seen_urls.add(url)
    if len(found) != len(set(found)):
        errors.append("Catálogo contém IDs duplicados.")
    if mode == "pilot" and (set(found) != PILOT_IDS or len(found) != len(PILOT_IDS)):
        errors.append(f"Modo piloto exige exatamente os IDs autorizados: {sorted(PILOT_IDS)}.")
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


def main():
    parser = argparse.ArgumentParser(description="Validação MODAVO em modo auditoria ou piloto.")
    parser.add_argument("--mode", choices=("audit", "pilot", "release"), default="audit")
    args = parser.parse_args()
    
    inventory = rows("inventario.csv")
    errors = []
    warnings = []
    seen = {}
    public_catalog_count = validate_public_catalog(errors, mode=args.mode)
    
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
    
    print(f"Catálogo público: {public_catalog_count} produtos (modo {args.mode})")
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
    

if __name__ == "__main__":
    main()
