#!/usr/bin/env python3
"""UNIOMNI -> CRYPTIC CCPP policy bridge.

Reads a JSON request and a local input file, verifies the source digest, then
asks the canonical CRYPTIC CCPP module for a fail-closed admission decision.
It never executes request code or performs network access.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import sys


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate_json_key:" + key)
        result[key] = value
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, help="CCPP request JSON")
    parser.add_argument("--input", required=True, help="local source bytes to bind")
    parser.add_argument(
        "--cryptic-root",
        default=os.environ.get("CRYPTIC_ROOT"),
        help="path to a reviewed CRYPTIC checkout (or set CRYPTIC_ROOT)",
    )
    args = parser.parse_args()

    if not args.cryptic_root:
        parser.error("--cryptic-root or CRYPTIC_ROOT is required")
    root = pathlib.Path(args.cryptic_root).expanduser().resolve()
    if not (root / "src" / "cryptic_policy" / "ccpp.py").is_file():
        parser.error("cryptic_root_does_not_contain_src/cryptic_policy/ccpp.py")

    manifest_candidate = pathlib.Path(args.manifest).expanduser()
    input_candidate = pathlib.Path(args.input).expanduser()
    if manifest_candidate.is_symlink() or input_candidate.is_symlink():
        parser.error("symlink_input_forbidden")
    manifest_path = manifest_candidate.resolve()
    input_path = input_candidate.resolve()
    if not manifest_path.is_file() or not input_path.is_file():
        parser.error("manifest_and_input_must_be_regular_files")

    try:
        manifest = json.loads(
            manifest_path.read_text(encoding="utf-8"),
            object_pairs_hook=unique_object,
        )
        source = input_path.read_bytes()
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"status": "HELD", "error": str(exc)}))
        return 2

    if not isinstance(manifest, dict) or manifest.get("schema") != "UNIOMNI-CCPP-REQUEST/1":
        print(json.dumps({"status": "HELD", "error": "request_schema_invalid"}))
        return 2
    context_data = manifest.get("context")
    request = manifest.get("request")
    if not isinstance(context_data, dict) or not isinstance(request, dict):
        print(json.dumps({"status": "HELD", "error": "context_or_request_invalid"}))
        return 2

    actual_digest = hashlib.sha256(source).hexdigest()
    if context_data.get("source_digest") != actual_digest:
        print(json.dumps({
            "status": "HELD",
            "error": "source_digest_mismatch",
            "actual_sha256": actual_digest,
        }))
        return 3
    if request.get("input_size") != len(source):
        print(json.dumps({
            "status": "HELD",
            "error": "source_size_mismatch",
            "actual_size": len(source),
        }))
        return 3

    sys.path.insert(0, str(root))
    try:
        from src.cryptic_policy.ccpp import ComputationContext, evaluate_computation
        context = ComputationContext(
            actor_id=context_data.get("actor_id"),
            authenticated=context_data.get("authenticated"),
            capabilities=tuple(context_data.get("capabilities", [])),
            scope=context_data.get("scope"),
            source_id=context_data.get("source_id"),
            source_digest=actual_digest,
            classification=context_data.get("classification", "INTERNAL"),
            max_input_bytes=context_data.get("max_input_bytes", 64 * 1024 * 1024),
            max_steps=context_data.get("max_steps", 100_000_000),
            max_workers=context_data.get("max_workers", 64),
        )
        decision = evaluate_computation(
            context,
            operation=request.get("operation"),
            algorithm_id=request.get("algorithm_id"),
            input_size=len(source),
            requested_steps=request.get("requested_steps", 1),
            workers=request.get("workers", 1),
            output_classification=request.get("output_classification"),
            external_destination=request.get("external_destination", False),
        )
    except Exception as exc:
        print(json.dumps({"status": "HELD", "error": "ccpp_evaluation_failed:" + type(exc).__name__}))
        return 2

    print(json.dumps(decision.to_dict(), sort_keys=True, separators=(",", ":")))
    return 0 if decision.execution_authorized else 3


if __name__ == "__main__":
    raise SystemExit(main())
