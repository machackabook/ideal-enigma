"""NDTF-1 reference primitives; standard library only.

Hash-chain verification is not identity authentication. Supply a trusted
signature_verifier callback and set require_signatures=True when authenticating.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Callable, Iterable, Mapping, Any


def canonical_json(value: Mapping[str, Any]) -> bytes:
    """Return deterministic UTF-8 JSON bytes."""
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def payload_digest(payload: Any) -> str:
    return sha256_hex(canonical_json({"payload": payload}))


def receipt_hash(receipt: Mapping[str, Any]) -> str:
    """Hash the receipt body; detached signature and hash are excluded."""
    body = {k: v for k, v in receipt.items()
            if k not in ("receipt_hash", "signature")}
    return sha256_hex(canonical_json(body))


def build_receipt(
    *,
    project_id: str,
    sequence: int,
    previous_hash: str | None,
    actor_id: str,
    key_id: str,
    event_type: str,
    participation_scope: str,
    consent_grant_id: str,
    payload: Any,
    timestamp: str | None = None,
    signature: str | None = None,
) -> dict[str, Any]:
    """Build a receipt after the caller has obtained explicit consent."""
    if sequence < 1:
        raise ValueError("sequence must be >= 1")
    if sequence == 1 and previous_hash is not None:
        raise ValueError("first receipt must have previous_hash=None")
    if sequence > 1 and not previous_hash:
        raise ValueError("subsequent receipts require previous_hash")
    required = {
        "project_id": project_id, "actor_id": actor_id, "key_id": key_id,
        "event_type": event_type, "participation_scope": participation_scope,
        "consent_grant_id": consent_grant_id,
    }
    if any(not isinstance(v, str) or not v.strip() for v in required.values()):
        raise ValueError("identity, scope, consent and event fields are required")
    receipt: dict[str, Any] = {
        "protocol": "NDTF",
        "protocol_version": "1.0.0",
        "project_id": project_id,
        "sequence": sequence,
        "previous_hash": previous_hash,
        "timestamp": timestamp or datetime.now(timezone.utc).isoformat(),
        "actor_id": actor_id,
        "key_id": key_id,
        "event_type": event_type,
        "participation_scope": participation_scope,
        "consent_grant_id": consent_grant_id,
        "payload_digest": payload_digest(payload),
    }
    receipt["receipt_hash"] = receipt_hash(receipt)
    if signature is not None:
        receipt["signature"] = signature
    return receipt


def verify_chain(
    receipts: Iterable[Mapping[str, Any]],
    *,
    signature_verifier: Callable[[str, str, str, str], bool] | None = None,
    require_signatures: bool = False,
) -> dict[str, Any]:
    """Verify order, links, hashes and optionally detached signatures.

    Callback arguments: actor_id, key_id, receipt_hash_hex, signature.
    Consent-grant resolution is a separate deployment policy check.
    """
    expected_sequence = 1
    previous_hash = None
    count = 0
    for item in receipts:
        receipt = dict(item)
        count += 1
        if receipt.get("protocol") != "NDTF":
            return {"valid": False, "status": "INVALID_PROTOCOL", "index": count - 1}
        if receipt.get("sequence") != expected_sequence:
            return {"valid": False, "status": "INVALID_SEQUENCE", "index": count - 1}
        if receipt.get("previous_hash") != previous_hash:
            return {"valid": False, "status": "BROKEN_CHAIN", "index": count - 1}
        calculated = receipt_hash(receipt)
        if receipt.get("receipt_hash") != calculated:
            return {"valid": False, "status": "HASH_MISMATCH", "index": count - 1}
        signature = receipt.get("signature")
        if require_signatures and not signature:
            return {"valid": False, "status": "MISSING_SIGNATURE", "index": count - 1}
        if signature:
            if signature_verifier is None:
                if require_signatures:
                    return {"valid": False, "status": "NO_TRUSTED_SIGNATURE_VERIFIER", "index": count - 1}
            elif not signature_verifier(
                str(receipt.get("actor_id", "")),
                str(receipt.get("key_id", "")),
                calculated,
                str(signature),
            ):
                return {"valid": False, "status": "INVALID_SIGNATURE", "index": count - 1}
        previous_hash = calculated
        expected_sequence += 1
    return {
        "valid": True,
        "status": "SIGNATURES_VALID" if require_signatures else "HASH_CHAIN_VALID",
        "count": count,
        "head_hash": previous_hash,
    }
