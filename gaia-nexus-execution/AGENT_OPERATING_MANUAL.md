# GAIA / NEXUS — Agent Operating Manual
**Continuity Engine under Fiscal Arbitrage 100%**  
**Host:** ideal-enigma (main)

## Hard Rules
- Work only on explicitly assigned or READY backlog IDs.
- Never commit directly to protected main. Always use a feature branch.
- Never mark a task DONE without:
  - Merged PR
  - Passing required CI checks
  - Independent reviewer
  - Linked evidence (tests, screenshots, logs)
- Never enable public deployment, payments, real location collection, contact access, background compute/mining, or permission changes without explicit human approval.
- Google Drive enhance/advance loops are FULL STOP. Do not touch them.
- Secrets (Tailscale, ADB, tokens, keys) must never be committed.

## Claim Protocol
1. Inspect current ledger status.
2. Select 5–15 dependency-ready items (prefer Foundation → Core path).
3. Create branch: `task/<ID>-short-description`
4. Record claim in the issue or LEDGER-STAMP.
5. Implement smallest vertical slice + tests.
6. Open PR linking the task ID(s).
7. Stop for human review at end of batch.

## Roles (swarm)
| Role              | Owns                                      | Output                          |
|-------------------|-------------------------------------------|---------------------------------|
| Orchestrator      | Task graph, claims, status                | Claims, handoffs, status        |
| Architect         | Boundaries, ADRs, schemas                 | ADRs, contracts                 |
| World-engine      | Schema, chunks, generation, renderer      | Code + deterministic fixtures   |
| Platform          | Identity, rooms, storage, APIs            | Services + integration tests    |
| Realtime          | Signaling, WebRTC, media UX               | RTC implementation + tests      |
| Node/Security     | Sandbox, quotas, threat model             | Reviewed node prototype         |
| QA/Release        | CI, gates, provenance, rollback           | Evidence reports                |
| Documentation     | Specs, public site, research register     | Versioned docs                  |

## Completion Annotation Format
```
[x] WLD-003 — title — completed by Agent-X — PR #N — commit SHA — CI run ID — reviewer @user — YYYY-MM-DD
```

An agent may propose completion; only the coordinator or independent reviewer updates the canonical ledger status.
