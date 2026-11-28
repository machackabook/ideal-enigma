# Phase Evidence Gate

The gate is a review contract for implementation phases. It distinguishes a development test from production evidence and prevents mock data from being presented as a live integration.

## Required manifest

A phase evidence manifest is JSON with:
- phase identifier and source commit,
- diff file list,
- executed proof command and zero exit code,
- at least one measured observation,
- isolated test-ledger declaration,
- registry provenance declaration for any mining phase.

The executable validator is `tools/phase_gate.py`.

## Gate predicate

`PASS = DIFF ∧ EXECUTED_PROOF ∧ TEST_LEDGER ∧ REGISTRY_PROVENANCE`

For a non-mining phase, registry provenance is explicitly `not_applicable`. For a mining phase, it must be `live_verified`.

## Test ledger isolation

A mock ledger is allowed only as a test artifact. It must identify:
- namespace `test-only`,
- `synthetic: true`,
- a test fixture source,
- no production consumer.

The validator rejects a mining manifest that declares mock/simulated registry inputs, synthetic jobs, local constants as job sources, or fallback behavior.

## Production source boundary

The validator is a manifest gate, not a registry connector and not a cryptographic signature verifier. The actual runtime must independently validate registry signatures, key status, expiry, revocation, canonical bytes, and proof. A manifest cannot make those facts true by assertion.

## Review procedure

1. Pin the exact commit SHA.
2. Attach the full diff or compare URL.
3. Execute tests in a clean environment and preserve raw output.
4. Record actual numeric observations and units.
5. Reconcile test ledger entries.
6. For mining, attach registry-origin evidence from the actual adapter and independent verification evidence.
7. Run `python3 tools/phase_gate.py path/to/phase-evidence.json`.
8. Human reviewer checks the artifacts and approves or rejects the phase.

A green validator result is necessary, not sufficient, for a release.
