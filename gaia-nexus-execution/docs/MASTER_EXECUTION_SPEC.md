# GAIA / NEXUS — Master Execution Specification
**Version:** 1.0.0-proposed  
**Date:** 2026-11-27  
**Host repository:** machackabook/ideal-enigma (main)  
**Status:** Concept → Foundation ready for execution  
**Fiscal owner:** Continuity Engine under Fiscal Arbitrage 100%

## Mission
Build a user-shaped, persistent, spatial digital-world platform with block-based creation, interoperable world data, multiplayer experiences, and an opt-in node-hosting ecosystem.

## Non-negotiable principles
1. One canonical world data model; multiple clients and renderers.
2. GitHub is the engineering source of truth. Chat is not task state.
3. No task is complete without merged code, passing checks, independent review, and evidence.
4. Privacy permissions are granular, purpose-bound, off by default, visible, and revocable.
5. Real-world map/imagery sources require documented licensing and attribution.
6. Untrusted world content and node workloads are data, not trusted executable code.
7. Community compute is optional, transparent, metered, bounded, and disabled by default.
8. No custom cryptography. Use maintained implementations of standardized algorithms.
9. Public demos use synthetic data and disclose prototype limitations.
10. High-impact actions require human approval.

## Product boundary (first product)
Browser-first world editor + small multiplayer demo.  
It is **not** a global map replacement, unrestricted compute marketplace, cryptocurrency system, or general-purpose OS.

## Six-layer architecture (summary)
1. Spatial World Engine — coordinates, chunks, entities, procedural environments
2. Identity, Safety and Trust — accounts, permissions, consent, moderation, export/delete
3. AI Agent Fabric — assistive only; scoped memory; human escalation
4. Social and Communication — presence, messaging, voice/video (opt-in)
5. Creator and Experience Platform — editor, templates, publishing, versioning
6. Economy and Distributed Infrastructure — deferred; conventional hosting first

## Spatial model
- Place (provider-attributed)
- World (logical namespace)
- Region (partition)
- Chunk (bounded load unit)
- Entity (typed, owned, versioned)
- Overlay (user content on place)
- Session (time-bounded multiplayer presence)

## Workstreams (20) and phases
Foundation → Core → Platform → Cross-cutting → Advanced → Delivery → Deferred

Key streams: GOV, UX, WLD, GEN, REN, DAT, IDN, MUL, RTC, CRE, NOD, SEC, PQC, OPS, REC, PUB, LIC, ECO (deferred), QA, REL

## Completion rule
DONE requires merged PR + passing required checks + independent review + linked evidence.  
The PDF (when generated) is a snapshot; the GitHub ledger is authoritative.

## Half-day vertical-slice target (realistic)
- Repository buildable from clean checkout
- Task ledger + agent instructions in place
- Synthetic world can be created, saved, reloaded, rendered
- At least one automated smoke test in CI
- Public/preview docs page that accurately labels the prototype
- All work linked to issues/PRs/commits/CI
- No mining, public nodes, real location, public voice/video, or production accounts activated

## Full staged roadmap (exit gates)
0 Foundation → 1 World kernel → 2 Renderer → 3 Creator → 4 Identity + multiplayer → 5 Public preview → 6 Durable data → 7 RTC → 8 Node prototype → 9 Security + PQC → 10 Recovery client → 11 Beta operations → 12 Optional economy (legal/security review required)

## Technology context (selected 2024–2026)
- NIST FIPS 203/204/205 (ML-KEM, ML-DSA, SLH-DSA) — use standardized PQC via maintained libraries; design for crypto agility
- GitHub Agentic Workflows GA (Oct 2026) — useful for triage/docs/CI analysis with explicit permissions
- WebRTC still requires signaling + possible TURN; static GitHub Pages is not a backend

## Start command for the orchestrator
Read the entire package. Audit the repository. Convert the ledger into GitHub Issues. Build in dependency order. Do not ask for routine product ideas. Make conservative implementation choices inside the approved boundaries and record material choices as ADRs. Start with GOV tasks, then the smallest end-to-end world slice. Every task must leave evidence. Do not enable deferred systems merely because they appear in the vision. Stop only for a real blocker, missing permission, or a mandatory human approval gate.


## Cross-cutting data governance — CCPP v1.1

CRYPTIC Computation Procedures & Policy (CCPP) is the shared policy boundary
for protected data ingestion and governed computation across CRYPTIC, GAIA,
NEXUS, ADAM, GOD, Sentinel, SOS, Atlas, and mining services.

The canonical lifecycle is:
`DISCOVER → IDENTIFY → CLASSIFY → AUTHORIZE → BOUND → SEGMENT → ENCRYPT
→ VERIFY → RECEIPT → ADMIT → CONSUME → AUDIT`.

CCPP uses maintained authenticated-encryption implementations and
cryptographic receipts. It does not introduce custom cryptographic primitives,
make cryptographic hashes reversible, or replace consensus proof algorithms.
Unknown authorization, missing provenance, invalid receipts, and incomplete
inverse proofs result in HOLD.

ADAM retains Observe → Propose → Validate → Promote. CCPP evidence is required
at Validate; no agent or subsystem may bypass capability scopes or source
permissions. Sentinel audits policy bypasses, missing receipts, chain breaks,
stale grants, and unencrypted restricted data. SOS and orchestrator actions
must use capability-scoped adapters. TDOC artifacts must link their source
receipt, schema, version, and provenance.

History reconstruction is limited to user-authorized exports and explicitly
connected sources. Preserve source IDs, timestamps, conversation IDs, hashes,
and known ordering gaps. Do not claim complete history until the source
inventory and reconciliation evidence support that claim.

Implementation status is tracked in SEC-CCPP-001. CCPP's canonical encrypted
ingestion gateway is being integrated in Azazeleous/CRYPTIC; UNIOMNI currently
has a read-only receipt/vault verifier and handoff specification. Existing
plaintext paths remain legacy until migrated and independently verified.


## Cross-system CCPP action gates

The canonical CRYPTIC package now provides action-specific adapters for
orchestrator job scheduling, memory promotion, Atlas indexing, TDOC artifact
promotion, and GOD stage admission. Each requires a fresh receipt reference
whose verified event matches the exact action, purpose, and resource ID.

These are reusable gate contracts. A downstream component is not considered
integrated until its own execution path invokes the appropriate gate with a
real ledger verifier. Documentation alone does not authorize a bypass or
establish production enforcement.
