#!/usr/bin/env python3
"""Read-only verifier for CCPP hash-chained JSONL receipts.

This is a consumer/bridge for the canonical CRYPTIC CCPP ledger format.
It does not decrypt payloads, grant authority, or modify source records.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

GENESIS = "0" * 64
SCHEMA = "CRYPTIC-CCPP-LEDGER/1"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def verify(path):
    path = Path(path).expanduser()
    previous = GENESIS
    records = 0
    mining_events = 0
    with path.open("rb") as stream:
        for line_number, raw in enumerate(stream, 1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
                supplied = record.pop("record_hash")
                if record.get("schema") != SCHEMA:
                    raise ValueError("schema")
                if record.get("sequence") != records:
                    raise ValueError("sequence")
                if record.get("previous_hash") != previous:
                    raise ValueError("previous_hash")
                expected = hashlib.sha256(canonical(record)).hexdigest()
                if supplied != expected:
                    raise ValueError("record_hash")
                event = record.get("event")
                if not isinstance(event, dict):
                    raise ValueError("event")
                if event.get("schema") in {
                    "CRYPTIC-CCPP-MINING-ADMISSION/1",
                    "CRYPTIC-CCPP-POOL-ADMISSION/1",
                }:
                    mining_events += 1
                    if (event.get("consent_granted") is not True
                            or event.get("authorized") is not True
                            or event.get("receipt_verified", True) is not True):
                        raise ValueError("mining_admission_policy")
                previous = supplied
                records += 1
            except Exception as exc:
                return {"valid": False, "records": records,
                        "invalid_line": line_number,
                        "reason": type(exc).__name__ + ":" + str(exc),
                        "tail_hash": previous}
    return {"valid": True, "records": records, "mining_events": mining_events,
            "invalid_line": None, "tail_hash": previous}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    if not args.ledger.is_file():
        parser.error("ledger file does not exist")
    report = verify(args.ledger)
    print(json.dumps(report, sort_keys=True, indent=2))
    raise SystemExit(0 if report["valid"] else 2)


if __name__ == "__main__":
    main()
