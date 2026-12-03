# Multi-Agent Coordination Pipeline

## Branch model

- `main`: reviewed stable coordination baseline.
- `coordination/gaia-memory-nasmesh-intake-v1`: shared handoff, intake policy, and workflow proposal.
- `agent/<workstream>/<task-id>`: isolated contributor implementation branches.
- Pull requests target the relevant integration branch; no direct pushes to main.

## Pipeline

```text
DISCOVER
  → INVENTORY
  → TRIAGE
  → CONTRACT
  → ASSIGN
  → IMPLEMENT
  → EXECUTE TESTS
  → EVIDENCE REVIEW
  → INTEGRATE
  → BACKUP / RESTORE VERIFY
  → RELEASE
```

Every transition records commit, owner, artifact, timestamp, gate result, and reviewer. Failed or indeterminate gates return to TRIAGE with an explicit blocker.

## Agent handoff loop

1. Coordinator publishes current priorities and contract changes.
2. Each agent reads `docs/AGENT_HANDOFF_NOW.md`.
3. Agent submits an inventory and proposed task list before implementation.
4. Agent uploads documents with sidecars under `intake/raw/`.
5. Intake workflow checks metadata and hashes; it does not promote documents.
6. Human reviewer classifies, deduplicates, and approves content.
7. Approved content is transformed into source-linked GAIA Memory records.
8. NASMesh adapter replicates encrypted objects and collects signed receipts.
9. Backup job creates a manifest and runs a restore drill.
10. Coordinator updates the dependency graph and next handoff.

## Dynamic coordination board

The handoff document is version-controlled. Contributors update it through PRs, not by overwriting other teams' work. The next-task queue should be generated from accepted backlog tasks and dependency status. Random task generation is not permitted for security-critical work; tasks must have an owner, acceptance criteria, and dependency links.

## Evidence bundle

Every implementation PR includes:
- commit SHA and changed paths,
- exact command and raw test output,
- measured observations and units,
- source/provenance references,
- test-ledger artifact where relevant,
- security/privacy impact,
- backup/restore impact,
- rollback plan.

## Current integration status

This branch adds coordination and intake workflow definitions. It does not yet connect to external AI Studio workspaces, write GAIA Memory, connect NASMesh nodes, or create verified backups. Those integrations require authorized endpoints, credentials held outside Git, and end-to-end tests.
