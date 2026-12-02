#!/usr/bin/env python3
"""Read-only verifier for canonical CCPP JSONL receipts and optional vault objects."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

GENESIS = "0" * 64
SCHEMA = "CRYPTIC-CCPP-LEDGER/1"
RECORD_KEYS = {"schema", "sequence", "previous_hash", "event", "record_hash"}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def verify(path, vault=None):
    path = Path(path).expanduser()
    if path.is_symlink() or not path.is_file():
        return {"valid": False, "records": 0, "invalid_line": None,
                "reason": "ledger_missing_or_unsafe", "tail_hash": GENESIS,
                "checked_objects": 0}
    vault = Path(vault).expanduser() if vault is not None else None
    if vault is not None and (vault.is_symlink() or not vault.is_dir()):
        return {"valid": False, "records": 0, "invalid_line": None,
                "reason": "vault_missing_or_unsafe", "tail_hash": GENESIS,
                "checked_objects": 0}
    previous = GENESIS
    records = 0
    mining_events = 0
    checked_objects = 0
    try:
        with path.open("rb") as stream:
            for line_number, raw in enumerate(stream, 1):
                if len(raw) > 16 * 1024 * 1024:
                    raise ValueError("record_too_large")
                if not raw.endswith(b"\\n"):
                    raise ValueError("missing_newline")
                row = json.loads(raw[:-1].decode("utf-8"))
                if not isinstance(row, dict) or set(row) != RECORD_KEYS:
                    raise ValueError("record_shape")
                if raw[:-1] != canonical(row):
                    raise ValueError("noncanonical_record")
                supplied = row["record_hash"]
                body = {k: v for k, v in row.items() if k != "record_hash"}
                if body.get("schema") != SCHEMA:
                    raise ValueError("schema")
                sequence = body.get("sequence")
                if isinstance(sequence, bool) or not isinstance(sequence, int) or sequence != records:
                    raise ValueError("sequence")
                if body.get("previous_hash") != previous:
                    raise ValueError("previous_hash")
                if (not isinstance(supplied, str) or len(supplied) != 64
                        or any(c not in "0123456789abcdef" for c in supplied)):
                    raise ValueError("record_hash_format")
                if hashlib.sha256(canonical(body)).hexdigest() != supplied:
                    raise ValueError("record_hash")
                event = body.get("event")
                if not isinstance(event, dict):
                    raise ValueError("event")
                kind = event.get("schema")
                if kind in {"CRYPTIC-CCPP-MINING-ADMISSION/1",
                            "CRYPTIC-CCPP-POOL-ADMISSION/1"}:
                    mining_events += 1
                    if event.get("consent_granted") is not True or event.get("authorized") is not True:
                        raise ValueError("mining_admission_policy")
                    if kind == "CRYPTIC-CCPP-MINING-ADMISSION/1":
                        if event.get("receipt_verified") is not True:
                            raise ValueError("mining_receipt_unverified")
                    elif (not isinstance(event.get("share_id"), str)
                          or not isinstance(event.get("proof_hash"), str)
                          or len(event["proof_hash"]) != 64):
                        raise ValueError("pool_admission_evidence")
                if kind == "CRYPTIC-CCPP-INGESTION-OBJECT/1":
                    if event.get("consent_granted") is not True or event.get("authorized") is not True:
                        raise ValueError("ingestion_admission_policy")
                    if (not isinstance(event.get("object_id"), str)
                            or not isinstance(event.get("object_sha256"), str)
                            or len(event["object_sha256"]) != 64
                            or not isinstance(event.get("object_path"), str)):
                        raise ValueError("ingestion_object_evidence")
                    if vault is not None:
                        name = event["object_path"]
                        if Path(name).name != name or not name.endswith(".ccpp.json"):
                            raise ValueError("vault_object_path")
                        obj = vault / name
                        if obj.is_symlink() or not obj.is_file():
                            raise ValueError("vault_object_missing_or_unsafe")
                        raw_object = obj.read_bytes()
                        if hashlib.sha256(raw_object).hexdigest() != event["object_sha256"]:
                            raise ValueError("vault_object_hash")
                        envelope = json.loads(raw_object.decode("utf-8"))
                        if (envelope.get("schema") != "CRYPTIC-CCPP-ENVELOPE/1"
                                or envelope.get("object_id") != event["object_id"]
                                or not isinstance(envelope.get("segments"), list)
                                or not envelope["segments"]):
                            raise ValueError("vault_envelope")
                        checked_objects += 1
                previous = supplied
                records += 1
    except Exception as exc:
        return {"valid": False, "records": records, "invalid_line": records + 1,
                "reason": type(exc).__name__ + ":" + str(exc),
                "tail_hash": previous, "checked_objects": checked_objects}
    return {"valid": True, "records": records, "mining_events": mining_events,
            "invalid_line": None, "reason": None, "tail_hash": previous,
            "checked_objects": checked_objects}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--vault", type=Path,
                        help="optional CCPP encrypted-object directory to verify")
    args = parser.parse_args()
    report = verify(args.ledger, args.vault)
    print(json.dumps(report, sort_keys=True, indent=2))
    raise SystemExit(0 if report["valid"] else 2)


if __name__ == "__main__":
    main()
