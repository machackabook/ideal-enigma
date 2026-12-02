# CCPP → GAIA / NEXUS / UNIOMNI handoff v1.1

## Canonical authority

The policy implementation and encrypted ingestion gateway live in
[Azazeleous/CRYPTIC](https://github.com/Azazeleous/CRYPTIC), under
`src/cryptic_policy/`. The bounded ingestion runtime accepts a
`CCPPIngestionGateway` in encrypted-only mode. UNIOMNI is a consumer of
verified CCPP receipts; it must not fork cryptographic primitives or grant
itself authority.

## Required data lifecycle

`DISCOVER → IDENTIFY → CLASSIFY → AUTHORIZE → BOUND → SEGMENT → ENCRYPT
→ VERIFY → RECEIPT → ADMIT → INDEX`

No import is allowed to bypass source identity, purpose, classification,
consent, authorization, size/time bounds, encryption, and receipt verification.
Unknown evidence is HOLD. Legacy plaintext stores remain explicitly labelled
legacy until migrated; they are not silently considered CCPP-compliant.

## Receipt verification

From the UNIOMNI repository root:

    python3 tools/ccpp_verify.py /path/to/ccpp-ledger.jsonl
    python3 tools/ccpp_verify.py /path/to/ccpp-ledger.jsonl --vault /path/to/encrypted-vault

The verifier is read-only. It checks canonical JSONL shape, sequence,
previous-hash links, SHA-256 record hashes, mining/pool admission evidence,
and—when a vault path is supplied—the referenced encrypted envelope files.

Exit code 0 means the selected checks pass. Exit code 2 means verification
failed. A missing ledger is not a valid empty receipt chain.

## Data-handling boundaries

- Preserve original source timestamps, source IDs, conversation IDs, and
  content hashes as metadata.
- Deduplicate by content hash without discarding source provenance.
- Never infer completeness from a partial export or an incomplete source list.
- Never write restricted plaintext into a CCPP vault, receipt, telemetry, or
  Git history.
- Keep key material outside the repository and outside receipts. Receipts may
  carry a non-secret key reference/version only.
- Import only user-authorized exports or explicitly connected sources. No
  bypass of platform permissions, authentication, or export controls.

## ADAM and Sentinel handoff

ADAM's Observe → Propose → Validate → Promote lifecycle consumes CCPP evidence
at Validate. Sentinel audits missing receipts, chain breaks, stale grants,
unexpected plaintext files, and scope violations. Neither can convert HOLD
into PASS without fresh evidence and the required authority.

## Integration status

This repository contains a read-only verifier and handoff contract. It does
not yet encrypt UNIOMNI's existing conversation notes, rewrite its legacy
plaintext ingestion path, or change the Stage 0 release bundle. The canonical
CRYPTIC bounded ingestion runtime has an encrypted-only mode on its feature
branch; release integration requires CI, independent review, and an explicit
migration plan for existing plaintext data.


## ADAM / SOS integration contract

The canonical CRYPTIC feature branch also includes opt-in downstream gates:

- ADAM's `AdamCommitStore` accepts commits only when configured with
  `require_ccpp=True`, a `CCPPReceiptVerifier`, and a fresh
  `CRYPTIC-CCPP-ADAM-STATE-ADMISSION/1` receipt bound to
  `adam-state-commit`.
- SOS's `VirtualComputer` can require fresh
  `CRYPTIC-CCPP-SOS-OPERATION-ADMISSION/1` receipts for extension install,
  capability grant, revocation, and command execution. The receipt must match
  the exact action and resource; the existing signed SOS capability grant is
  still required independently.
- CCPP receipt references bind a ledger ID, sequence, and record hash. The
  verifier audits the complete chain and enforces a short validity window.

These integrations remain opt-in until each runtime is configured with its
own ledger verifier, key custody, explicit source/operation grants, and
independent tests. A verifier callback must never be replaced by a permissive
stub in production.


## Cross-system CCPP action gates

The canonical CRYPTIC package now provides action-specific adapters for
orchestrator job scheduling, memory promotion, Atlas indexing, TDOC artifact
promotion, and GOD stage admission. Each requires a fresh receipt reference
whose verified event matches the exact action, purpose, and resource ID.

These are reusable gate contracts. A downstream component is not considered
integrated until its own execution path invokes the appropriate gate with a
real ledger verifier. Documentation alone does not authorize a bypass or
establish production enforcement.
