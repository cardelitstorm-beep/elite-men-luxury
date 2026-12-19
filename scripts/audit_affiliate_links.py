#!/usr/bin/env python3
"""Audita redirecionamentos de links curtos da MODAVO sem presumir atribuição afiliada."""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "affiliate-links-inbox.csv"
DEFAULT_OUTPUT = ROOT / "reports"
URL_RE = re.compile(r"^https://meli\.la/[A-Za-z0-9]+$", re.I)
ITEM_RE = re.compile(r"MLB[-_/]?(\d{8,})", re.I)
MAX_BYTES = 400_000


class PageMetadata(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.title = False
        self.title_parts: list[str] = []
        self.canonical = ""
        self.og_title = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): value or "" for key, value in attrs}
        if tag.lower() == "title":
            self.title = True
        if tag.lower() == "link" and values.get("rel", "").lower() == "canonical":
            self.canonical = values.get("href", "")
        if tag.lower() == "meta" and values.get("property", "").lower() == "og:title":
            self.og_title = values.get("content", "")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self.title = False

    def handle_data(self, data: str) -> None:
        if self.title:
            self.title_parts.append(data)


class RedirectRecorder(HTTPRedirectHandler):
    def __init__(self) -> None:
        super().__init__()
        self.chain: list[str] = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.chain.append(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


@dataclass
class AuditResult:
    ref: str
    source_batch: str
    affiliate_url: str
    http_status: str
    final_url: str
    redirect_count: int
    redirect_chain: str
    item_id_found: str
    expected_item_id: str
    item_id_match: str
    page_title: str
    canonical_url: str
    destination_status: str
    user_confirmed_destination: str
    user_confirmed_product: str
    reference_product_url: str
    evidence_notes: str
    affiliate_attribution_status: str
    error: str


def extract_item_id(*values: str) -> str:
    for value in values:
        match = ITEM_RE.search(value or "")
        if match:
            return "MLB" + match.group(1)
    return ""


def audit_one(row: dict[str, str], timeout: float = 15.0) -> AuditResult:
    url = (row.get("affiliate_url") or "").strip()
    base = dict(
        ref=(row.get("ref") or "").strip(),
        source_batch=(row.get("source_batch") or "").strip(),
        affiliate_url=url,
        expected_item_id=(row.get("expected_item_id") or "").strip().upper(),
        user_confirmed_destination=(row.get("user_confirmed_destination") or "false").strip().lower(),
        user_confirmed_product=(row.get("user_confirmed_product") or "").strip(),
        reference_product_url=(row.get("reference_product_url") or "").strip(),
        evidence_notes=(row.get("notes") or "").strip(),
    )
    if not URL_RE.fullmatch(url):
        return AuditResult(**base, http_status="", final_url="", redirect_count=0,
            redirect_chain="", item_id_found="", item_id_match="",
            page_title="", canonical_url="", destination_status="URL_CURTA_INVALIDA",
            affiliate_attribution_status="NAO_COMPROVADA", error="Formato meli.la inválido.")

    recorder = RedirectRecorder()
    opener = build_opener(recorder)
    request = Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; MODAVO-Link-Audit/1.0; +https://github.com/cardelitstorm-beep/elite-men-luxury)",
        "Accept": "text/html,application/xhtml+xml",
    })
    status, final_url, title, canonical, error = "", "", "", "", ""
    try:
        with opener.open(request, timeout=timeout) as response:
            status = str(response.status)
            final_url = response.geturl()
            body = response.read(MAX_BYTES).decode("utf-8", errors="replace")
            metadata = PageMetadata()
            metadata.feed(body)
            title = " ".join(" ".join(metadata.title_parts).split())[:300] or metadata.og_title[:300]
            canonical = metadata.canonical
    except HTTPError as exc:
        status = str(exc.code)
        final_url = exc.geturl() or ""
        error = f"HTTP {exc.code}: {exc.reason}"
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        error = f"{type(exc).__name__}: {exc}"

    item_id = extract_item_id(final_url, canonical, body if "body" in locals() else "")
    expected = base["expected_item_id"]
    if expected and item_id:
        match_status = "SIM" if expected == item_id else "NAO"
    elif expected:
        match_status = "NAO_VERIFICAVEL"
    else:
        match_status = "NAO_INFORMADO"

    if error and status in {"403", "429"}:
        destination_status = "BLOQUEADO_PELA_ORIGEM"
    elif error:
        destination_status = "FALHA_DE_ACESSO"
    elif status and status.startswith("2") and item_id and match_status in {"SIM", "NAO_INFORMADO"}:
        destination_status = "DESTINO_MLB_IDENTIFICADO"
    elif status and status.startswith("2") and item_id and match_status == "NAO":
        destination_status = "ID_MLB_DIVERGENTE"
    elif status and status.startswith("2"):
        destination_status = "PAGINA_ABERTA_MLB_NAO_IDENTIFICADO"
    else:
        destination_status = "RESPOSTA_HTTP_NAO_CONFIRMADA"

    return AuditResult(
        **base, http_status=status, final_url=final_url,
        redirect_count=len(recorder.chain), redirect_chain=" -> ".join(recorder.chain),
        item_id_found=item_id, item_id_match=match_status, page_title=title,
        canonical_url=canonical, destination_status=destination_status,
        affiliate_attribution_status="NAO_COMPROVADA_PELO_REDIRECIONAMENTO",
        error=error,
    )


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    seen: set[str] = set()
    unique: list[dict[str, str]] = []
    for row in rows:
        url = (row.get("affiliate_url") or "").strip()
        if url in seen:
            continue
        seen.add(url)
        unique.append(row)
    return unique


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--timeout", type=float, default=15.0)
    parser.add_argument("--delay", type=float, default=1.0)
    args = parser.parse_args()

    rows = load_rows(args.input)
    results: list[AuditResult] = []
    for index, row in enumerate(rows):
        results.append(audit_one(row, timeout=args.timeout))
        if index < len(rows) - 1 and args.delay > 0:
            time.sleep(args.delay)

    args.output.mkdir(parents=True, exist_ok=True)
    csv_path = args.output / "affiliate-link-audit.csv"
    json_path = args.output / "affiliate-link-audit.json"
    records = [asdict(result) for result in results]
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(AuditResult.__dataclass_fields__))
        writer.writeheader()
        writer.writerows(records)
    json_path.write_text(json.dumps({
        "generated_by": "scripts/audit_affiliate_links.py",
        "unique_links_audited": len(records),
        "affiliate_attribution_note": "Redirecionamento ao anúncio não comprova atribuição de comissão à conta afiliada.",
        "results": records,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    counts: dict[str, int] = {}
    for result in results:
        counts[result.destination_status] = counts.get(result.destination_status, 0) + 1
    print(f"Links únicos auditados: {len(records)}")
    for label, count in sorted(counts.items()):
        print(f"{label}: {count}")
    print(f"Relatórios: {csv_path} | {json_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
