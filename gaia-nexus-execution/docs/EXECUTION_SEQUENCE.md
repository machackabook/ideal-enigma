# GAIA / NEXUS — Execution Sequence

**Version:** 1.0.0-proposed  
**Ledger:** `backlog/tasks.json` (canonical)  
**Status:** Foundation plan; implementation and verification remain task-gated.

## Operating rule

Execute in dependency order. A stage is not complete because its document exists. Each task must satisfy its acceptance criteria and produce evidence. Only a merged, CI-passing, independently reviewed PR can support DONE.

## Stage 0 — Governance and project controls

Tasks: `GOV-001`, `GOV-002`, `GOV-003`, `GOV-004`, `LIC-001`.

Deliver:
- Canonical repository layout, protected-main policy, constitution, agent rules, and contribution process.
- Machine-readable task schema, validator, and generated CSV projection.
- ADR format, license inventory, and review requirements.

Exit gate:
- Branch protection is confirmed through repository settings.
- Ledger and CSV validate.
- Agent instructions are discoverable from repository root.
- Every dependency and task state is consistent.

## Stage 1 — World kernel and deterministic data

Tasks: `WLD-001` → `WLD-002` / `WLD-003` → `WLD-004`, `GEN-001`, `DAT-001` → `DAT-002`.

Deliver:
- Coordinate reference, units, bounds, precision, and transforms.
- Versioned world/region/chunk/entity/overlay schemas.
- Deterministic chunk addressing and seeded synthetic fixtures.
- Storage-agnostic persistence contract with create/save/reload validation.

Exit gate:
- Boundary cases, negative coordinates, schema migrations, and deterministic seed tests pass.
- A synthetic world survives save/reload with stable IDs and validated data.

## Stage 2 — Renderer and creator experience

Tasks: `REN-001` → `REN-002`, `UX-001`, `CRE-001`.

Deliver:
- Renderer decision record with browser support and license review.
- Bounded chunk render/unload lifecycle.
- Accessible first-session, keyboard, mobile, focus, empty/error, and reduced-motion behavior.
- Creator edits with preview, version diff, save, and revert.

Exit gate:
- A synthetic world can be created, edited, rendered, saved, reloaded, and reverted.
- Imported content remains inert data; no dynamic execution is required.

## Stage 3 — Identity and collaboration

Tasks: `IDN-001` → `MUL-001` → `RTC-001`.

Deliver:
- Pseudonymous identity and explicit consent boundaries.
- Private-by-default rooms with membership, expiry, quotas, and owner controls.
- WebRTC signaling contract with authenticated signaling and TURN planning.

Exit gate:
- No public discovery or media capture is enabled by default.
- Session expiry, membership checks, and permission revocation are tested.
- Voice/video remains opt-in and outside the first public demo.

## Stage 4 — Security, operations, and recovery

Tasks: `SEC-001` → `SEC-002` → `SEC-003` / `SEC-004`, `PQC-001`, `OPS-001`, `REC-001`, and (only after approval) `NOD-001`.

Deliver:
- Threat model, untrusted-content controls, scoped agent tools, quotas, and abuse response.
- Cryptographic agility plan based on maintained standard implementations.
- Redacted health/logging contracts and verified backup/restore.
- A disposable, bounded node-workload prototype only after explicit human authorization.

Exit gate:
- Security tests cover injection, unsafe URLs, over-limit payloads, authorization, and recovery.
- Logs contain no secrets or user content.
- Node hosting remains disabled unless separately approved.

## Stage 5 — Public preview and release

Tasks: `PUB-001`, `QA-001`, `REL-001`.

Deliver:
- Synthetic-data public preview with read-only boundaries and accurate limitations.
- Clean-checkout CI, deterministic fixtures, contract tests, and provenance.
- Versioned release notes, rollback rehearsal, and independent release approval.

Exit gate:
- Required CI checks pass on the exact release commit.
- Public preview contains no private memory, credentials, personal data, or unlicensed assets.
- Rollback is rehearsed and evidence is linked.

## Stage 6 — Deferred economy

Task: `ECO-001`.

This is planning-only until separate legal, privacy, fraud, tax, security, and human approval gates are documented. Payments, trading, transfers, token issuance, and production financial accounts remain disabled. No agent may activate them as part of ordinary backlog execution.

## Current ledger interpretation

The initial governance task `GOV-001` is the only READY item because it has no dependencies. The other 30 tasks remain PROPOSED until their dependencies are completed and verified. The presence of this execution sequence does not change task status.

Copyright: The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul / SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274.
