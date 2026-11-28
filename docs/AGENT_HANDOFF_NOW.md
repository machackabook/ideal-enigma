# Immediate Agent Handoff — GAIA / NEXUS

**Branch:** `coordination/gaia-memory-nasmesh-intake-v1`  
**Purpose:** one coordination surface for Sierpinski, Cryptic-Nexus-Axis, CRYPTIC, Memory Fabric, and NASMesh contributors.

This is the immediate work order. Read this file before starting another feature branch. Submit findings and raw source material through the intake procedure in [KNOWLEDGE_INTAKE_AND_MEMORY.md](KNOWLEDGE_INTAKE_AND_MEMORY.md).

## Priority 0 — Stabilize the evidence pipeline

All teams:
1. Identify the exact repository, branch, commit, build command, and current CI state.
2. Report what is implemented, what is executed, and what remains design-only.
3. Attach the actual diff and raw test output. Screenshots and generated summaries are supplementary.
4. Never mark work complete without reproducible evidence and a reviewer.
5. Do not overwrite another team's branch or merge your own PR.

## Priority 1 — Sierpinski / GAIA-NEXUS-4D (TypeScript)

Immediate:
- Finish Corrections A+B before Phase 3.
- Reconcile the error registry into one authoritative count and severity mapping.
- Ensure admission decisions have one canonical owner; downstream engines consume the decision rather than independently inventing authorization.
- Test denial cases: missing provenance, expired/revoked records, invalid signatures, insufficient capacity, invalid temporal boundaries, and verifier failure.
- Keep render telemetry (FPS, node count, draw calls) separate from consensus/mining evidence.

Next:
- Publish versioned schemas for job envelopes, registry references, proof submissions, receipts, and memory events.
- Add compatibility tests against Kotlin and Python contract implementations.
- Phase 5 must use real registry-connected jobs only, independently verify proofs, and atomically commit receipt plus internal credit.

## Priority 2 — Cryptic-Nexus-Axis (Kotlin)

Immediate:
- Complete Phase 2 wiring of `AdmittanceGovernanceEngine` to every engine entry point.
- Inventory UI, service, worker, scheduler, and inter-engine invocation paths.
- Route production execution through a governed dispatcher; fail closed on unavailable/indeterminate governance.
- Publish an entry-point coverage matrix and positive/negative tests.
- Resolve the YELLOW tamper-gate result with named checks and evidence; do not relabel it green based on compilation.

Next:
- Consume the shared versioned contracts.
- Verify job provenance locally; never trust client-supplied `authorized=true`.
- Add production dependency checks that exclude mock registries, fixture providers, and simulation adapters.

## Priority 3 — CRYPTIC miner

Immediate:
- Keep SHA-256d/80, four-lane SHA-256, and HCCGN-WORK/1 as distinct proof profiles.
- Review the open four-lane input-hardening PR and verify CI before merge.
- Review HCCGN worker schedule policy and ensure signed job semantics commit to the applicable schedule/version.
- Test the full job → candidate → independent verifier → share acceptance path.

Next:
- Add a real registry adapter with signature, key status, expiry, revocation, content hash, and canonical serialization checks.
- Implement idempotent atomic admission: verified find, receipt, internal credit, one UTC timestamp, one transaction.
- Benchmark fixed registry-derived fixtures with raw trial data, measured hashes/s, and mean time-to-solution. Report no-solution trials honestly.

## Priority 4 — Memory Fabric / NASMesh

Immediate:
- Inventory existing memory stores, schemas, storage locations, encryption status, replication topology, and restore procedures.
- Propose a content-addressed document object format and metadata sidecar.
- Implement an intake quarantine; no raw upload is auto-promoted into trusted memory.
- Define NASMesh node identity, replication acknowledgement, retention, conflict handling, and offline recovery.

Next:
- Build a reviewed ingestion adapter: raw document → hash → metadata → classification → extraction → human approval → GAIA Memory record → NASMesh replication receipt.
- Provide backup manifests and restore drills. A backup is not verified until a restore has been tested.

## Priority 5 — Integration coordinator

- Maintain the dependency graph and owner map.
- Identify contract mismatches across TypeScript, Kotlin, and Python.
- Publish one daily evidence digest with blockers and next actions.
- Break work into reviewable PRs; no mega-PR combining unrelated subsystems.
- Request permissions only for the exact integration being built.

## Required contribution report

Each contributor posts:
- Repository / branch / commit SHA.
- Exact scope and changed paths.
- Existing knowledge/documents used (with source paths and hashes where possible).
- What is implemented versus proposed.
- Commands executed and raw output.
- Numeric observations with units.
- Known failures, blockers, and unresolved questions.
- Proposed next 1–3 tasks with dependencies.
- Whether any data is personal, confidential, licensed, or secret.

## Phase gates

`DISCOVERED → TRIAGED → ACCEPTED → IMPLEMENTED → VERIFIED → INTEGRATED`

A document is not integrated merely because it was uploaded. A code change is not verified merely because it compiles. A task cannot skip a state.

## Agent permissions

Agents may inspect, classify, propose, create feature branches, and open PRs. They may not:
- merge their own PRs,
- deploy production services,
- enable background mining,
- copy private user data into public Git,
- publish raw secrets, API keys, tokens, private location trails, or unredacted personal records,
- change retention or access controls without review.

## Definition of immediate success

Within the first coordination cycle, each team should return an inventory, current evidence, blockers, and a small PR-ready task list. Do not claim the full ecosystem is built.
