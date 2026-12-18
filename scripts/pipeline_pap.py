#!/usr/bin/env python3
"""Pipeline local: snapshot PAP autenticado -> auditor -> conciliação inventário -> histórico.

Não autentica nem busca dados no PAP. O snapshot precisa ser obtido por uma
sessão/conector autenticado. Nenhum arquivo de origem ou registro PAP é alterado.
"""
import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from scripts.auditar_snapshot_pap import audit_snapshot
from scripts.registrar_execucao_pap import append_record, build_record


def load_inventory(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"id_link", "url_original", "produto_identificado", "status"}
        missing = sorted(required - set(reader.fieldnames or []))
        if missing:
            raise ValueError("inventario sem colunas: " + ", ".join(missing))
        return list(reader)


def reconcile(audit, inventory):
    by_url = {}
    for row in inventory:
        url = (row.get("url_original") or "").strip().rstrip("/")
        if url:
            by_url.setdefault(url, []).append(row)

    matched = []
    unmatched_pap = []
    matched_inventory_ids = set()
    duplicate_urls = []
    for row in audit["results"]:
        url = (row.get("affiliate_url") or "").strip().rstrip("/")
        candidates = by_url.get(url, []) if url else []
        if len(candidates) == 1:
            inv = candidates[0]
            matched_inventory_ids.add((inv.get("id_link") or "").strip())
            matched.append({
                "pap_id": row.get("id"),
                "inventory_id": inv.get("id_link"),
                "match_method": "exact_affiliate_url",
                "pap_url": row.get("affiliate_url"),
                "inventory_url": inv.get("url_original"),
                "pap_decision": row.get("decision"),
                "inventory_status": inv.get("status"),
                "commercial_fields_are_independently_verified": False,
            })
        elif len(candidates) > 1:
            duplicate_urls.append({
                "pap_id": row.get("id"),
                "url": row.get("affiliate_url"),
                "inventory_ids": [x.get("id_link") for x in candidates],
            })
        else:
            unmatched_pap.append({"pap_id": row.get("id"), "url": row.get("affiliate_url")})

    unmatched_inventory = [
        {"inventory_id": row.get("id_link"), "url": row.get("url_original")}
        for row in inventory
        if (row.get("id_link") or "").strip() not in matched_inventory_ids
    ]
    return {
        "method": "exact_affiliate_url_only",
        "matched": matched,
        "unmatched_pap": unmatched_pap,
        "unmatched_inventory": unmatched_inventory,
        "ambiguous_duplicate_urls": duplicate_urls,
        "safety": {
            "read_only": True,
            "does_not_merge_or_overwrite_sources": True,
            "does_not_approve_or_publish": True,
            "does_not_infer_commercial_confirmation": True,
        },
    }


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run_pipeline(snapshot_path, inventory_path, output_dir, history_path):
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    audit = audit_snapshot(snapshot)
    inventory = load_inventory(inventory_path)
    reconciliation = reconcile(audit, inventory)
    audit_path = output_dir / "auditoria-pap.json"
    reconciliation_path = output_dir / "conciliacao-pap-inventario.json"
    write_json(audit_path, audit)
    write_json(reconciliation_path, reconciliation)
    record = build_record(snapshot_path, audit_path)
    record["inventory_rows"] = len(inventory)
    record["matched_rows"] = len(reconciliation["matched"])
    record["unmatched_pap_rows"] = len(reconciliation["unmatched_pap"])
    record["unmatched_inventory_rows"] = len(reconciliation["unmatched_inventory"])
    record["ambiguous_url_rows"] = len(reconciliation["ambiguous_duplicate_urls"])
    append_record(history_path, record)
    return {
        "audit_path": str(audit_path),
        "reconciliation_path": str(reconciliation_path),
        "history_path": str(history_path),
        "audit_items": audit["items_read"],
        "matched": len(reconciliation["matched"]),
        "unmatched_pap": len(reconciliation["unmatched_pap"]),
        "unmatched_inventory": len(reconciliation["unmatched_inventory"]),
        "ambiguous_urls": len(reconciliation["ambiguous_duplicate_urls"]),
        "run_id": record["run_id"],
        "read_only": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--inventory", type=Path, default=Path("inventario.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("build/pap-pipeline"))
    parser.add_argument("--history", type=Path, default=Path("history/execucoes-pap.jsonl"))
    args = parser.parse_args()
    try:
        result = run_pipeline(args.snapshot, args.inventory, args.output_dir, args.history)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
