# GAIA / NEXUS Project Constitution

**Version:** 1.0.0-proposed  
**Scope:** All software, documentation, agents, services, and integrations in this repository.

## 1. Mission
Build a modular, browser-first spatial creation platform with a persistent world model, accessible creator tools, and carefully scoped collaboration. The first product is a synthetic-data world editor and small multiplayer prototype—not a global map replacement, general-purpose operating system, cryptocurrency system, or unrestricted compute marketplace.

## 2. Source of truth
1. Reviewed GitHub issues and pull requests.
2. The machine-readable execution ledger in `gaia-nexus-execution/backlog/tasks.json`.
3. Versioned specifications and architecture decisions.
4. Generated documents and snapshots.

Chat transcripts, model outputs, and unreviewed proposals are not task state or proof of completion.

## 3. Engineering invariants
- One canonical, versioned world data model; multiple clients and renderers.
- Stable identifiers and deterministic fixtures wherever reproducibility matters.
- Storage and renderer implementations remain behind documented interfaces.
- Imported content, remote responses, and agent output are untrusted data.
- No custom cryptography. Use maintained, reviewed implementations of published standards.
- Preserve user data; destructive changes require explicit scope, backups, and approval.
- Every meaningful change is reviewable, testable, and reversible.

## 4. Privacy, consent, and safety
- Collect the minimum data needed for a stated purpose.
- Permissions are granular, visible, revocable, and off by default.
- Real-world location, camera, microphone, contacts, and device discovery are not collected by default.
- Public demonstrations use synthetic data and disclose prototype limitations.
- Private memory, credentials, and local vault content never enter public indexes.
- Moderation, reporting, export, and deletion are designed before public social release.

## 5. Security and trust
- Least privilege is the default; deny unless a specific allow is documented.
- Agents may propose changes but may not silently grant themselves authority.
- Untrusted workloads require isolation, quotas, monitoring, and an operator kill switch.
- Secrets never belong in source control, logs, fixtures, or generated documentation.
- No production deployment or external account mutation without an explicit human gate.

## 6. Governance and completion
- Work occurs on feature branches through pull requests.
- READY means all dependencies are DONE and the task is unclaimed.
- DONE requires a merged PR, passing required checks, independent review, and linked evidence.
- A contributor may propose completion; the coordinator or independent reviewer confirms it.
- Failed or unavailable infrastructure is reported honestly; it is never represented as a passing check.

## 7. Deferred capabilities
Payments, trading, transfers, public node hosting, background compute/mining, real-world location overlays, and public voice/video remain disabled until separate legal, privacy, security, and human approval gates are satisfied.

## 8. Change process
Material changes to these invariants require an architecture decision record, a documented impact analysis, review by an independent maintainer, and an explicit migration plan.

Copyright: The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul / SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274.
