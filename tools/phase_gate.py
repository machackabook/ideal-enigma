#!/usr/bin/env python3
"""Validate evidence manifests; this does not execute or authenticate the system."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
COMMIT_RE = re.compile(r"^[0-9a-f]{40,64}$")


class GateError(ValueError):
    pass


def _need(condition: bool, message: str) -> None:
    if not condition:
        raise GateError(message)


def _parse_time(value: Any, field: str) -> dt.datetime:
    _need(isinstance(value, str) and value, f"{field}: timestamp required")
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise GateError(f"{field}: invalid ISO-8601 timestamp") from exc
    _need(parsed.tzinfo is not None, f"{field}: timezone offset required")
    return parsed.astimezone(dt.timezone.utc)


def validate_manifest(data: dict[str, Any], now: dt.datetime | None = None) -> dict[str, Any]:
    _need(isinstance(data, dict), "manifest must be an object")
    _need(data.get("schema_version") == "1.0", "unsupported schema_version")
    _need(isinstance(data.get("phase_id"), str) and data["phase_id"].strip(), "phase_id required")
    commit = data.get("commit_sha")
    _need(isinstance(commit, str) and COMMIT_RE.fullmatch(commit), "commit_sha must be a full hex commit SHA")

    diff = data.get("diff")
    _need(isinstance(diff, dict), "diff evidence required")
    files = diff.get("files")
    _need(isinstance(files, list) and files and all(isinstance(p, str) and p.strip() for p in files),
          "diff.files must list changed paths")
    _need(len(set(files)) == len(files), "diff.files contains duplicates")
    _need(diff.get("reviewed") is True, "diff.reviewed must be true")

    proof = data.get("proof")
    _need(isinstance(proof, dict), "executed proof required")
    _need(isinstance(proof.get("command"), str) and proof["command"].strip(), "proof.command required")
    _need(proof.get("exit_code") == 0 and type(proof.get("exit_code")) is int, "proof.exit_code must be integer zero")
    observations = proof.get("observations")
    _need(isinstance(observations, list) and observations, "proof.observations must contain measured evidence")
    for item in observations:
        _need(isinstance(item, dict), "each observation must be an object")
        _need(isinstance(item.get("name"), str) and item["name"].strip(), "observation.name required")
        _need(type(item.get("value")) in (int, float), "observation.value must be numeric")
        _need(isinstance(item.get("unit"), str) and item["unit"].strip(), "observation.unit required")
        _need(item.get("source"), "observation.source required")

    ledger = data.get("test_ledger")
    _need(isinstance(ledger, dict), "test_ledger declaration required")
    _need(ledger.get("namespace") == "test-only", "test ledger must use test-only namespace")
    _need(ledger.get("synthetic") is True, "test ledger must be explicitly synthetic")
    _need(ledger.get("production_consumers") == [], "test ledger must have zero production consumers")
    _need(isinstance(ledger.get("artifact"), str) and ledger["artifact"].strip(), "test ledger artifact required")

    mining = data.get("mining")
    _need(isinstance(mining, dict), "mining declaration required")
    if mining.get("required") is True:
        _need(mining.get("input_mode") == "live_registry", "mining input_mode must be live_registry")
        _need(mining.get("fallback_enabled") is False, "mining fallback must be disabled")
        _need(mining.get("simulation_enabled") is False, "mining simulation must be disabled")
        _need(mining.get("mock_input_enabled") is False, "mining mock inputs must be disabled")
        registry = mining.get("registry")
        _need(isinstance(registry, dict), "live registry provenance required")
        for field in ("provider", "record_id", "record_version", "key_id", "signature"):
            _need(isinstance(registry.get(field), str) and registry[field].strip(),
                  f"registry.{field} required")
        digest = registry.get("content_sha256")
        _need(isinstance(digest, str) and SHA256_RE.fullmatch(digest), "registry.content_sha256 must be SHA-256 hex")
        issued = _parse_time(registry.get("issued_at"), "registry.issued_at")
        expires = _parse_time(registry.get("expires_at"), "registry.expires_at")
        current = now or dt.datetime.now(dt.timezone.utc)
        _need(issued <= current, "registry record is not yet valid")
        _need(expires > current, "registry record is expired")
        _need(expires > issued, "registry expiry must follow issue time")
        _need(registry.get("signature_verified") is True, "registry signature must be independently verified")
        _need(registry.get("revocation_checked") is True, "registry revocation state must be checked")
        _need(registry.get("source_evidence"), "registry source evidence reference required")
    else:
        _need(mining.get("required") is False, "mining.required must be explicit true or false")
        _need(mining.get("input_mode") == "not_applicable", "non-mining phase must declare not_applicable")

    return {
        "phase_id": data["phase_id"],
        "commit_sha": commit,
        "changed_files": len(files),
        "observations": len(observations),
        "mining_required": mining["required"],
        "gate": "MANIFEST_VALID",
        "warning": "Manifest assertions are not a substitute for independently reviewing source evidence."
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.manifest.read_text(encoding="utf-8"))
        result = validate_manifest(data)
    except (OSError, json.JSONDecodeError, GateError) as exc:
        print(f"PHASE_GATE: DENY: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
