#!/usr/bin/env python3
"""Registra histórico verificável de uma execução de auditoria PAP.

Recebe o snapshot bruto e o JSON produzido por auditar_snapshot_pap.py.
Não acessa o PAP, não autentica e não altera registros comerciais.
Acrescenta um evento JSONL com timestamp UTC, hashes SHA-256 e contagens.
"""
import argparse
import hashlib
import json
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_record(snapshot_path, audit_path):
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    results = audit.get("results")
    if not isinstance(results, list):
        raise ValueError("auditoria deve conter uma lista 'results'")
    total = len(results)
    pending = sum(row.get("decision") == "pendente" for row in results)
    return {
        "run_id": str(uuid.uuid4()),
        "executed_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": "pap_authenticated_snapshot",
        "snapshot_sha256": sha256_file(snapshot_path),
        "audit_sha256": sha256_file(audit_path),
        "snapshot_items": len(snapshot.get("items", [])),
        "audited_items": total,
        "pending_items": pending,
        "reviewable_items": sum(
            row.get("decision") == "elegivel_para_revisao_humana" for row in results
        ),
        "audit_source": audit.get("source", "unknown"),
        "read_only": True,
        "does_not_approve_or_publish": True,
    }


def append_record(history_path, record):
    history_path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")
    fd = os.open(str(history_path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    try:
        os.write(fd, payload)
        os.fsync(fd)
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("audit", type=Path)
    parser.add_argument("--history", type=Path, default=Path("history/execucoes-pap.jsonl"))
    args = parser.parse_args()
    try:
        record = build_record(args.snapshot, args.audit)
        append_record(args.history, record)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(record, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
