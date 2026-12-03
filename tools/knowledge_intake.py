#!/usr/bin/env python3
"""Inventory raw intake files and verify sidecar metadata without executing uploads."""
from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "intake" / "raw"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def inspect(path: Path) -> dict:
    sidecar = Path(str(path) + ".intake.json")
    result = {
        "path": path.relative_to(ROOT).as_posix(),
        "bytes": path.stat().st_size,
        "sha256": digest(path),
        "sidecar": sidecar.exists(),
        "status": "QUARANTINED",
        "errors": [],
    }
    if not sidecar.exists():
        result["errors"].append("missing_sidecar")
        return result
    try:
        meta = json.loads(sidecar.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        result["errors"].append("invalid_sidecar_json")
        return result
    required = {
        "schema_version", "document_id", "source_system", "original_filename",
        "media_type", "sha256", "byte_length", "submitted_at", "submitted_by",
        "classification", "license_or_rights", "contains_personal_data",
        "contains_secrets", "proposed_topics", "promotion_status",
    }
    missing = sorted(required - set(meta))
    if missing:
        result["errors"].append("missing_fields:" + ",".join(missing))
    try:
        uuid.UUID(meta.get("document_id", ""))
    except (ValueError, AttributeError, TypeError):
        result["errors"].append("invalid_document_id")
    if meta.get("sha256") != result["sha256"]:
        result["errors"].append("sha256_mismatch")
    if meta.get("byte_length") != result["bytes"]:
        result["errors"].append("byte_length_mismatch")
    if meta.get("original_filename") != path.name:
        result["errors"].append("filename_mismatch")
    if meta.get("contains_secrets") is True:
        result["errors"].append("contains_secrets_remove_from_git")
    if meta.get("classification") in {"confidential", "restricted"}:
        result["errors"].append("sensitive_classification_use_private_store")
    if meta.get("promotion_status") == "approved":
        result["errors"].append("raw_intake_cannot_self_approve")
    if not result["errors"]:
        result["status"] = "QUARANTINED_METADATA_VALID"
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    raw = args.root / "intake" / "raw"
    if not raw.exists():
        print(json.dumps({"files": [], "status": "EMPTY_INTAKE"}))
        return 0
    records = []
    for path in sorted(p for p in raw.rglob("*") if p.is_file() and not p.name.endswith(".intake.json")):
        records.append(inspect(path))
    print(json.dumps({"count": len(records), "records": records}, indent=2, sort_keys=True))
    return 1 if any(item["errors"] for item in records) else 0


if __name__ == "__main__":
    raise SystemExit(main())
