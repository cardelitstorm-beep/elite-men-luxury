#!/usr/bin/env python3
"""Prepara CSV para PAP Afiliados Pro sem cadastrar nem publicar produtos.
O gerador falha fechado: sem exportação atual ou liberação explícita, não cria arquivo.

Fonte: inventario.csv + auditoria.csv + classificacao_inventario.csv.
Exige liberação explícita em pap/liberacoes.csv e exportação atual do PAP.
A saída é um artefato para revisão/importação manual no PAP. Itens inválidos são pulados individualmente e listados em relatório.
"""
from __future__ import annotations

import csv
import re
import sys
import unicodedata
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "inventario.csv"
AUDIT = ROOT / "auditoria.csv"
CLASSIFICATION = ROOT / "catalogo" / "classificacao_inventario.csv"
RELEASES = ROOT / "pap" / "liberacoes.csv"
PAP_EXPORT = ROOT / "pap" / "papafpro-export.csv"
KNOWN_PAP = ROOT / "pap" / "registros-existentes-wordpress.csv"
OUTPUT = ROOT / "dist" / "papafpro-importacao.csv"
PENDENCIES = ROOT / "dist" / "papafpro-pendencias.csv"
MAX_AGE_DAYS = 7  # Limite conservador para dados e exportação recentes.

PAP_HEADERS = [
    "ID", "Titulo", "Descricao", "Preco", "Link de Afiliado",
    "URL da Imagem", "Categoria", "Tags", "Rating", "Pros", "Cons",
    "Ranking Position", "Ranking Label",
]
BLOCKED_IDS = {"020", "033", "034", "037", "040", "042", "120", "137", "195", "198"}
BLOCKED_ITEM_IDS = {"MLB3904601045"}


def norm(value: object) -> str:
    raw = unicodedata.normalize("NFKD", str(value or ""))
    raw = "".join(ch for ch in raw if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "", raw.lower())


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise ValueError(f"Arquivo obrigatório ausente: {path.relative_to(ROOT)}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        sample = handle.read(8192)
        handle.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;")
        except csv.Error:
            dialect = csv.excel
        return list(csv.DictReader(handle, dialect=dialect))


def value(row: dict[str, str], *names: str) -> str:
    by_norm = {norm(k): (v or "").strip() for k, v in row.items() if isinstance(k, str) and isinstance(v, str)}
    for name in names:
        found = by_norm.get(norm(name), "")
        if found:
            return found
    return ""


def number(raw: str) -> float | None:
    text = (raw or "").strip().replace("R$", "").replace("%", "").replace(" ", "")
    if not text:
        return None
    if "," in text:
        text = text.replace(".", "").replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return None


def yes(raw: str) -> bool:
    return norm(raw) in {"sim", "yes", "true", "1"}


def recent_date(raw: str, label: str) -> date:
    try:
        parsed = datetime.strptime(raw.strip()[:10], "%Y-%m-%d").date()
    except (ValueError, AttributeError):
        raise ValueError(f"{label}: informe a data no formato AAAA-MM-DD.")
    age = (date.today() - parsed).days
    if age < 0 or age > MAX_AGE_DAYS:
        raise ValueError(f"{label}: data fora da janela de {MAX_AGE_DAYS} dias.")
    return parsed


def key_id(raw: str) -> str:
    return (raw or "").strip().lstrip("#").upper()


def pap_field(row: dict[str, str], name: str) -> str:
    return value(row, name)


def main() -> int:
    inventory_rows = read_csv(INVENTORY)
    audit_rows = read_csv(AUDIT)
    classification_rows = read_csv(CLASSIFICATION)
    release_rows = read_csv(RELEASES)

    # Integridade entre inventário e auditoria: comparar IDs reais, não uma contagem histórica não reconciliada.
    inventory_ids = [key_id(value(row, "id_link")) for row in inventory_rows]
    audit_ids = [key_id(value(row, "id_link")) for row in audit_rows]
    if len(inventory_ids) != len(set(inventory_ids)):
        raise ValueError("Inventário contém IDs internos duplicados; reconciliar antes do PAP.")
    if len(audit_ids) != len(set(audit_ids)):
        raise ValueError("Auditoria contém IDs internos duplicados; reconciliar antes do PAP.")
    missing_audit = sorted(set(inventory_ids) - set(audit_ids))
    missing_inventory = sorted(set(audit_ids) - set(inventory_ids))
    if missing_audit or missing_inventory:
        raise ValueError(
            "Inventário e auditoria não correspondem por ID. "
            f"Sem auditoria: {missing_audit}; sem inventário: {missing_inventory}."
        )
    if not PAP_EXPORT.exists():
        print("AGUARDANDO: pap/papafpro-export.csv ainda não foi fornecido. Nenhuma importação foi gerada.")
        return 0
    pap_rows = read_csv(PAP_EXPORT)
    known_pap_rows = read_csv(KNOWN_PAP) if KNOWN_PAP.exists() else []

    if not pap_rows:
        raise ValueError("A exportação atual do PAP está vazia; não é possível verificar duplicidades.")
    pap_headers_norm = {norm(k) for k in pap_rows[0].keys()}
    required_export = {"id", "titulo", "linkdeafiliado"}
    if not required_export.issubset(pap_headers_norm):
        raise ValueError(
            "Exportação do PAP incompatível. Esperados os campos ID, Titulo e Link de Afiliado."
        )

    inventory_by_id: dict[str, list[dict[str, str]]] = {}
    audit_by_id: dict[str, list[dict[str, str]]] = {}
    category_by_url: dict[str, str] = {}
    for row in inventory_rows:
        inventory_by_id.setdefault(key_id(value(row, "id_link")), []).append(row)
    for row in audit_rows:
        audit_by_id.setdefault(key_id(value(row, "id_link")), []).append(row)
    category_map = {
        "colaresecorrentes": "Correntes",
        "pulseiras": "Pulseiras",
        "aneis": "Anéis",
        "pingentes": "Pingentes",
        "kitseconjuntos": "Kits",
    }
    for row in classification_rows:
        url = value(row, "url_original")
        category = value(row, "categoria_principal")
        if url and norm(category) in category_map:
            category_by_url[url] = category_map[norm(category)]

    existing_titles = {norm(pap_field(row, "Titulo")) for row in pap_rows if pap_field(row, "Titulo")}
    existing_titles.update(norm(value(row, "title", "Titulo")) for row in known_pap_rows if value(row, "title", "Titulo"))
    inventory_url_counts: dict[str, int] = {}
    for row in inventory_rows:
        raw_url = value(row, "url_original").rstrip("/")
        if raw_url:
            inventory_url_counts[raw_url] = inventory_url_counts.get(raw_url, 0) + 1
    existing_urls = {
        pap_field(row, "Link de Afiliado").rstrip("/")
        for row in pap_rows if pap_field(row, "Link de Afiliado")
    }

    selected: list[dict[str, str]] = []
    seen_ids: set[str] = set()
    seen_item_ids: set[str] = set()
    seen_urls: set[str] = set()
    seen_titles: set[str] = set()
    skipped: list[str] = []

    for release in release_rows:
        if not yes(value(release, "liberado_para_pap")):
            continue

        link_id = key_id(value(release, "id_link"))
        if not link_id:
            skipped.append("Liberação sem id_link.")
            continue
        if link_id in seen_ids:
            skipped.append(f"Link {link_id}: repetido na planilha de liberações.")
            continue
        seen_ids.add(link_id)

        if link_id in BLOCKED_IDS:
            skipped.append(f"Link {link_id}: bloqueio histórico exige autorização explícita do usuário.")
            continue

        inv_matches = inventory_by_id.get(link_id, [])
        audit_matches = audit_by_id.get(link_id, [])
        if len(inv_matches) != 1 or len(audit_matches) != 1:
            skipped.append(
                f"Link {link_id}: esperado exatamente 1 registro no inventário e na auditoria "
                f"(encontrados {len(inv_matches)} e {len(audit_matches)})."
            )
            continue
        inv, audit = inv_matches[0], audit_matches[0]

        status = norm(value(inv, "status"))
        audit_status = norm(value(audit, "status"))
        if status in {"excluidocomercial", "bloqueado", "reprovado"}:
            skipped.append(f"Link {link_id}: status do inventário impede entrada no PAP.")
            continue
        if audit_status in {"bloqueado", "reprovado", "emanalise"}:
            skipped.append(f"Link {link_id}: status da auditoria impede entrada no PAP.")
            continue
        if audit_status not in {"liberadoparateste", "aprovadoparateste"}:
            skipped.append(f"Link {link_id}: auditoria não registra liberação para teste.")
            continue

        title = value(inv, "produto_identificado")
        affiliate_url = value(inv, "url_original")
        if not title:
            skipped.append(f"Link {link_id}: título ausente.")
            continue
        if not re.fullmatch(r"https://meli\.la/[A-Za-z0-9]+/?", affiliate_url):
            skipped.append(f"Link {link_id}: URL afiliada meli.la inválida ou ausente.")
            continue
        if inventory_url_counts.get(affiliate_url.rstrip("/"), 0) != 1:
            skipped.append(f"Link {link_id}: URL aparece mais de uma vez no inventário; resolver a duplicidade antes do PAP.")
            continue
        if affiliate_url.rstrip("/") in existing_urls:
            skipped.append(f"Link {link_id}: URL afiliada já existe no PAP.")
            continue
        if norm(title) in existing_titles:
            skipped.append(f"Link {link_id}: título já existe no PAP.")
            continue

        item_id = value(release, "ml_item_id").upper().replace("-", "")
        if not re.fullmatch(r"MLB\d{6,}", item_id):
            skipped.append(f"Link {link_id}: ml_item_id confirmado é obrigatório.")
            continue
        if item_id in BLOCKED_ITEM_IDS:
            skipped.append(f"Link {link_id}: anúncio bloqueado por histórico.")
            continue
        if item_id in seen_item_ids:
            skipped.append(f"Link {link_id}: anúncio {item_id} repetido na seleção.")
            continue
        seen_item_ids.add(item_id)

        commission = number(value(release, "comissao_confirmada_percentual"))
        price = number(value(release, "preco_confirmado_brl"))
        inventory_commission = number(value(inv, "comissao_percentual"))
        if commission is None or commission < 12:
            skipped.append(f"Link {link_id}: comissão confirmada deve ser >= 12%.")
            continue
        if inventory_commission is None or abs(inventory_commission - commission) > 0.001:
            skipped.append(f"Link {link_id}: comissão confirmada precisa estar sincronizada no inventário.")
            continue
        if price is None or price < 80:
            skipped.append(f"Link {link_id}: preço confirmado deve ser >= R$ 80.")
            continue
        if norm(value(audit, "preco_minimo_ok")) != "sim":
            skipped.append(f"Link {link_id}: auditoria não confirma o piso de preço.")
            continue
        if norm(value(audit, "comissao_minima_confirmada")) != "sim":
            skipped.append(f"Link {link_id}: auditoria não confirma a comissão mínima.")
            continue
        if norm(value(audit, "material_comprovado")) != "sim":
            skipped.append(f"Link {link_id}: material ainda não está marcado como comprovado na auditoria.")
            continue

        required_flags = [
            ("origem_nacional_confirmada", "origem nacional"),
            ("material_comprovado", "material"),
            ("reputacao_reclamacoes_verificadas", "reputação/reclamações"),
            ("link_afiliado_verificado", "link afiliado"),
            ("duplicidade_confirmada", "checagem de duplicidade"),
        ]
        missing = [label for field, label in required_flags if not yes(value(release, field))]
        if missing:
            skipped.append(f"Link {link_id}: confirmações obrigatórias ausentes: {', '.join(missing)}.")
            continue

        try:
            recent_date(value(release, "data_verificacao"), f"Link {link_id} / data_verificacao")
            recent_date(value(release, "export_pap_verificado_em"), f"Link {link_id} / export_pap_verificado_em")
        except ValueError as exc:
            skipped.append(f"Link {link_id}: {exc}")
            continue

        if affiliate_url.rstrip("/") in seen_urls or norm(title) in seen_titles:
            skipped.append(f"Link {link_id}: duplicidade dentro do lote selecionado.")
            continue
        seen_urls.add(affiliate_url.rstrip("/"))
        seen_titles.add(norm(title))

        category = category_by_url.get(affiliate_url)
        if not category:
            skipped.append(f"Link {link_id}: categoria não mapeada para uma categoria existente do PAP.")
            continue

        image_url = value(release, "imagem_verificada_url")
        if image_url and not image_url.startswith("https://"):
            skipped.append(f"Link {link_id}: imagem deve ser URL HTTPS verificada ou ficar vazia.")
            continue

        description = value(release, "descricao_aprovada")
        selected.append({
            "ID": "",
            "Titulo": title,
            "Descricao": description,
            "Preco": "",  # preço dinâmico: consultar no anúncio; não armazenar na vitrine
            "Link de Afiliado": affiliate_url,
            "URL da Imagem": image_url,
            "Categoria": category,
            "Tags": "masculino",
            "Rating": "",
            "Pros": "",
            "Cons": "",
            "Ranking Position": "",
            "Ranking Label": "",
        })

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    if skipped:
        with PENDENCIES.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle, delimiter=";", quoting=csv.QUOTE_ALL)
            writer.writerow(["Pendência / motivo para pular"])
            writer.writerows([[item] for item in skipped])
        print(f"Produtos pulados por pendências: {len(skipped)}. Relatório: {PENDENCIES.relative_to(ROOT)}")

    if not selected:
        print("Nenhum produto liberado passou em todos os critérios. Nenhuma importação foi gerada.")
        return 0

    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=PAP_HEADERS, delimiter=";", quoting=csv.QUOTE_ALL)
        writer.writeheader()
        writer.writerows(selected)

    print(f"Pré-validação concluída: {len(selected)} produto(s) preparado(s) para PAP.")
    print(f"Arquivo: {OUTPUT.relative_to(ROOT)}")
    print("A saída cria rascunhos via importação PAP; não publica produtos.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ValueError as exc:
        print(f"ERRO DE SEGURANÇA/VALIDAÇÃO: {exc}", file=sys.stderr)
        raise SystemExit(1)
