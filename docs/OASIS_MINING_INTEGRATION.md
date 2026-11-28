# CRYPTIC Miner → Future Oasis Pool Integration

**Status:** interface contract and delivery requirements; no live pool is deployed by this document.

## Responsibility split

- **CRYPTIC** owns consensus algorithms, job validation, proof verification, worker behavior, and pool protocol compatibility.
- **ideal-enigma** coordinates project governance, evidence, shared schemas, and integration tracking.
- **GAIA/Sierpinski** may visualize authenticated job and receipt telemetry. It is not a consensus authority.
- **Cryptic-Nexus-Axis** may provide a governed client/worker surface. It must not override canonical verification.
- **Oasis Mining Pool** is reserved for a future organization-owned service. This repository does not create or impersonate that organization.

## Mining flow

```text
Authenticated registry
       |
       v
Signed job envelope
       |
       v
Opt-in worker + visible resource budget
       |
       v
Algorithm-specific solver
       |
       v
Proof submission
       |
       v
Independent server verifier
       |
       v
Idempotent admission transaction
       |
       +---- receipt
       +---- internal credit
       |
       v
Append-only audit / settlement state
```

## Non-negotiable invariants

1. No job is mined unless it resolves to a real registry record with verified signature, version, hash, freshness, and revocation state.
2. No mock, fixture, local constant, generated fallback, or simulator may enter the production mining dependency graph.
3. Test fixtures are permitted only in isolated test namespaces and must be labelled synthetic.
4. Algorithm identity is explicit. SHA-256d/80, four-lane SHA-256, and HCCGN-WORK/1 are not interchangeable proof profiles.
5. The receiving verifier recomputes proof validity from the canonical job; it does not trust a client `valid=true` field.
6. A share accepted by a pool is not automatically a finalized block.
7. Internal credit is not an external payout. Payout implementation and legal/accounting review are separate future gates.
8. Mining is visible, opt-in, resource-limited, and stopped when the user ends the session or revokes consent.
9. Location, media uploads, gameplay outcomes, social graph, and personal telemetry never affect consensus or proof validity.

## Versioned envelope fields

A production `MiningJobEnvelope` must bind:
- `schemaVersion`
- `algorithmId`
- `jobId`
- `registry.provider`, `registry.recordId`, `registry.recordVersion`
- `registry.contentSha256`
- `registry.issuedAt`, `registry.expiresAt`
- `registry.keyId`, `registry.signature`
- `networkId`, `challenge`, `target`
- `nonceStart`, `nonceCount`
- `verifierVersion`
- canonical serialization identifier

Unknown algorithms, schemas, keys, expired jobs, revoked records, and out-of-range windows fail closed.

## Atomic admission

The target operation is a single transaction:

`find → verify → receipt → internal credit → commit`

All persisted records share one canonical admission timestamp and one idempotency key. A transaction rollback must leave no partial receipt or credit. If event publication is asynchronous, use a transactional outbox so the committed state and published event reconcile.

## Phase 5 evidence bundle

- Git commit and exact diff.
- Registry record ID/version/hash and signature-verification result.
- Job envelope bytes and canonical hash.
- Solver version, hardware, candidate count, elapsed time, and measured H/s.
- Independent verifier result.
- Receipt and internal-credit records with identical admission timestamp and idempotency key.
- Duplicate submission test proving no duplicate credit.
- Expired/revoked/invalid-signature/missing-registry denial tests.
- A segregated synthetic test ledger, never consumed by production worker code.
- Fixed-fixture benchmark report with raw trials and explicit NO_SOLUTION outcomes.

## Benchmark equations

`hashes_per_second = actual_candidate_hashes / elapsed_seconds`

`mean_time_to_solution = sum(successful_trial_seconds) / successful_trial_count`

Report no-solution trials separately. Do not substitute configured capacity, GPU utilization, rendering frame rate, or simulated work for measured candidate hashes.

## Rollout gates

1. Contract tests pass across TypeScript, Kotlin, and Python.
2. Real registry adapter proves provenance and freshness.
3. Worker is opt-in and resource bounded.
4. Independent verifier accepts valid proof and rejects tampered proof.
5. Atomic admission and idempotency tests pass.
6. Fixed-fixture before/after benchmark is reproducible.
7. Pool deployment is isolated from the game client and reviewed separately.

## Not implemented by this contract

No production registry connector, mining job issuer, Oasis deployment, wallet, payout, or production benchmark is created here.
