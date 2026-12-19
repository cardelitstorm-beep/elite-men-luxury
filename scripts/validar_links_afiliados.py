#!/usr/bin/env python3
"""Valida destinos dos links afiliados meli.la sem alterar o inventário original.

A validação de redirecionamento não confirma comissão, atribuição de afiliado,
estoque, preço ou elegibilidade comercial. Esses campos continuam separados.
"""
import csv
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

SOURCE = Path("auditoria.csv")
OUT = Path("relatorio-validacao-links.csv")
SUMMARY = Path("resumo-validacao-links.json")
URL_COLUMNS = ("url", "url_afiliado", "url_original", "url_destino_descoberto")
ML_HOSTS = ("mercadolivre.com.br", "mercadolivre.com", "mercadolibre.com", "mercadolibre.com.br")
ITEM_RE = re.compile(r"(MLB-?\d{6,})", re.I)
SHORT_RE = re.compile(r"^https://meli\.la/[A-Za-z0-9]+/?$", re.I)


def extract_url(row):
    for col in URL_COLUMNS:
        value = (row.get(col) or "").strip()
        if value:
            return value
    return ""


def check(url):
    result = {
        "url": url,
        "http_status": "",
        "final_url": "",
        "item_id": "",
        "status_validacao": "",
        "observacao": "",
    }
    if not SHORT_RE.match(url):
        result["status_validacao"] = "LINK_INVALIDO"
        result["observacao"] = "URL não segue o padrão https://meli.la/código"
        return result
    req = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; MODAVO-LinkAudit/1.1)",
            "Accept": "text/html,application/xhtml+xml,*/*",
        },
    )
    try:
        with urlopen(req, timeout=25) as response:
            final_url = response.geturl()
            status = response.status
        host = (urlparse(final_url).hostname or "").lower()
        result["http_status"] = status
        result["final_url"] = final_url
        match = ITEM_RE.search(final_url)
        if match:
            result["item_id"] = match.group(1).upper().replace("-", "")
        if any(host == h or host.endswith("." + h) for h in ML_HOSTS):
            if result["item_id"]:
                result["status_validacao"] = "DESTINO_MERCADO_LIVRE_OK"
                result["observacao"] = "Redirecionamento alcançou domínio do ML com MLB; comissão/atribuição não verificada."
            else:
                result["status_validacao"] = "DESTINO_ML_ID_PENDENTE"
                result["observacao"] = "Redirecionamento alcançou domínio do ML sem MLB identificável; não prova anúncio individual."
        else:
            result["status_validacao"] = "DESTINO_FORA_ML"
            result["observacao"] = "O redirecionamento terminou fora dos domínios reconhecidos do Mercado Livre."
    except HTTPError as exc:
        result["http_status"] = exc.code
        result["final_url"] = exc.geturl() or ""
        if exc.code in (404, 410):
            result["status_validacao"] = "LINK_INDISPONIVEL"
            result["observacao"] = "O destino respondeu como não encontrado/removido."
        else:
            result["status_validacao"] = "REVISAO_MANUAL"
            result["observacao"] = f"HTTP {exc.code}; bloqueio ou limitação não prova que o anúncio foi removido."
    except (URLError, TimeoutError, ValueError) as exc:
        result["status_validacao"] = "REVISAO_MANUAL"
        result["observacao"] = f"Falha de rede: {type(exc).__name__}: {exc}"
    return result


def main():
    if not SOURCE.exists():
        raise SystemExit("auditoria.csv não encontrado; inventário original preservado.")
    with SOURCE.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    url_rows = [(i + 2, extract_url(row)) for i, row in enumerate(rows)]
    missing_url_lines = [line_no for line_no, url in url_rows if not url]
    urls = sorted({url for _, url in url_rows if url})
    if not urls:
        raise SystemExit("Nenhum link encontrado; inventário original preservado.")

    checked = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(check, url): url for url in urls}
        for future in as_completed(futures):
            checked[futures[future]] = future.result()

    duplicates = {}
    for line_no, url in url_rows:
        if url:
            duplicates.setdefault(url, []).append(line_no)

    report = []
    for url in urls:
        item = dict(checked[url])
        item["linhas_origem"] = ";".join(map(str, duplicates[url]))
        item["ocorrencias_no_inventario"] = len(duplicates[url])
        report.append(item)

    fields = [
        "url",
        "linhas_origem",
        "ocorrencias_no_inventario",
        "http_status",
        "final_url",
        "item_id",
        "status_validacao",
        "observacao",
    ]
    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(report)

    counts = {}
    for item in report:
        counts[item["status_validacao"]] = counts.get(item["status_validacao"], 0) + 1

    summary = {
        "executado_em": datetime.now(timezone.utc).isoformat(),
        "linhas_origem": len(rows),
        "links_unicos_verificados": len(urls),
        "links_repetidos_no_arquivo": sum(1 for v in duplicates.values() if len(v) > 1),
        "linhas_sem_url": missing_url_lines,
        "total_linhas_sem_url": len(missing_url_lines),
        "resultados": counts,
        "limites": [
            "Não confirma comissão nem atribuição de afiliado.",
            "Não confirma preço, estoque, reputação, material ou garantia.",
            "HTTP 403/429/5xx fica como revisão manual, nunca como anúncio removido.",
            "O CSV de origem não é modificado.",
        ],
    }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Relatórios gerados: {OUT} e {SUMMARY}")


if __name__ == "__main__":
    main()
