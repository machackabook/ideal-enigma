# NASMesh Replication and Backup Protocol

**Status:** protocol specification; no live mesh connection is claimed.

## Object identity

Store immutable objects by SHA-256 content address. A logical document or memory record points to one or more immutable object versions.

Minimum manifest fields:
- schema version
- object ID and SHA-256
- byte length and media type
- source document/memory ID
- object version
- encryption envelope reference
- classification and retention class
- created-at timestamp
- authorized namespace
- replication policy

## Replication transaction

1. Validate sender identity and namespace authorization.
2. Validate manifest schema and content hash.
3. Encrypt transport; storage encryption is required at rest.
4. Write object to a temporary object key.
5. Read back and recompute hash.
6. Atomically publish object version and manifest.
7. Return signed node receipt.
8. Reconcile required replica acknowledgements.
9. Mark replicated only after quorum/policy success.

A partial replication is recorded as PARTIAL, never COMPLETE.

## Consistency and conflict policy

- Immutable object versions avoid silent overwrite.
- Logical pointers use compare-and-swap revision checks.
- Conflicting updates create sibling versions and a review event.
- Offline nodes queue signed replication intents; they cannot claim quorum.
- Replayed replication requests are idempotent by request ID and object hash.
- Node removal/revocation blocks future writes and triggers policy-driven re-replication.

## Backup tiers

| Tier | Purpose | Requirement |
|---|---|---|
| Primary | Active NASMesh object store | Verified object hash |
| Secondary | Independent backup target | Separate credentials and failure domain |
| Archive | Long-term recovery | Encrypted, immutable/versioned manifests |

## Backup verification

A backup job emits a manifest with object count, total bytes, per-object hashes, creation timestamp, software version, and target identity. Verification reads the stored objects and recomputes hashes. Restore drills restore into an isolated namespace and report:
- objects expected/restored/missing,
- bytes expected/restored,
- hash mismatches,
- elapsed time,
- restore tool/version,
- final status.

A backup is not called verified until the restore drill passes.

## Security boundaries

- No credentials or encryption keys in Git.
- No public replication of confidential/restricted objects.
- Namespace ACLs are checked at every node.
- Signed receipts bind node identity, object hash, object version, and timestamp.
- Revocation and deletion events propagate under the retention policy.
- Logs avoid document contents and personal data; they record IDs, hashes, and outcomes.

## Operational targets to decide before deployment

The operator must define:
- replica count/quorum,
- maximum replication lag,
- backup frequency,
- retention periods,
- recovery point objective (RPO),
- recovery time objective (RTO),
- node failure and revocation behavior.

These are deployment decisions, not assumed defaults.
