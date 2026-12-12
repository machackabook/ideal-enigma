# FED-001 — Federated Runtime, Vascular Transport & Lymphatic Health Fabric

**Status:** PROPOSED — not implementation-authorized until GOV-002 and GOV-003 are independently completed.
**Task:** [FED-001 issue #13](https://github.com/machackabook/ideal-enigma/issues/13)
**Repository:** `machackabook/ideal-enigma`
**Design version:** 1.0.0-proposed
**Date:** 2026-12-12

## 1. Purpose and non-goals

Define a federated integration plane that connects independently versioned GAIA/NEXUS repositories through versioned contracts, authenticated transport, durable receipts and explicit policy gates.

This is not a repository merger. Each component retains its source repository, maintainers, release lifecycle, tests and provenance. Integration uses pinned commits/releases and adapters.

This proposal does not authorize production deployment, Cloudflare mutation, secret provisioning, device enrollment, network reconfiguration, driver installation, unrestricted remote execution, background compute or mining activation.

## 2. System model

```text
                  GAIA / NEXUS CONTROL PLANE
                             |
                 NEURAL / IDENTITY / POLICY
             Golden Atlas • Registry • ADAM
                             |
                    Signed event contracts
                             |
       +---------------------+---------------------+
       |                                           |
 VASCULAR / DELIVERY                       LYMPHATIC / INTEGRITY
 CRYPTIC mTLS peer transport                Sentinel probes
 NEXUS device adapters                      Health & anomaly signals
 Bounded event routing                      Quarantine proposals
 Durable ACK receipts                       Remedy & rollback proposals
       |                                           |
       +---------------------+---------------------+
                             |
                   EVIDENCE / PROVENANCE
             Local append-only journal + hashes
                Golden Atlas / Sentinel ledger
                 Archive read-back receipts
                             |
                  ADAM decision gates
          OBSERVE → PROPOSE → VALIDATE → PROMOTE
```

### Responsibilities

- **Neural:** identity, repository/node/service registry, capabilities, dependency graph, policy decisions and orchestration metadata.
- **Vascular:** authenticated movement of bounded messages and authorized work requests; delivery acknowledgement and retry.
- **Lymphatic:** service health, integrity observations, anomaly classification, quarantine proposals, recovery and rollback evidence.
- **Evidence plane:** immutable-by-policy event history, content digests, receipt chains, independent verification and archive read-back.
- **ADAM:** gate transitions; no component self-promotes its own unverified output.

## 3. Existing assets and adapter ownership

The following are integration targets discovered in source trees. A listed source path is a candidate adapter boundary, not a claim that the component is deployed or production-ready.

| Owner / repository | Source asset | Integration responsibility |
|---|---|---|
| Azazeleous/CRYPTIC | `src/consensus/peer_transport.py` | Authenticated bounded peer transport adapter |
| Azazeleous/CRYPTIC | `src/device/enrollment.py` | Signed enrollment, identity, scoped grants and revocation |
| Azazeleous/CRYPTIC | `src/mining/provenance_federation.py` | Content/provenance index federation |
| Azazeleous/CRYPTIC | `storage/sparsebundle.py` | Content-addressed local archive adapter |
| Azazeleous/The-Golden-Atlas-Forge | `GOLDEN_ATLAS_FORGE/src/project_federation.py` | Typed project registry and event normalization |
| Azazeleous/The-Golden-Atlas-Forge | `GOLDEN_ATLAS_FORGE/src/provenance_ledger.py` | Append-only provenance integration |
| machackabook/NEXUS-SENTINEL-LEDGER | `sentinel_prime/remedy_engine.sh` | Health/remedy proposal adapter; hardening required |
| machackabook/Nexus_Core | `gaia/nexus/bridge.py` | Device-facing NEXUS provider boundary |
| machackabook/Nexus_Core | `gaia/nexus/drive_federation_v2.py` | Attributed, redacted knowledge ingestion |
| machackabook/nexus-repo-sync | `scripts/mesh-sync-check.sh` | Fast-forward-only sync and divergence detection |
| machackabook/ideal-enigma | `runtime/uniomni.py` | Local control-plane/bootstrap integration |

## 4. Canonical contracts

The first implementation phase should define versioned schemas before writing adapters.

### 4.1 Registry record

Required fields:
- `schema`: immutable schema identifier and version.
- `record_id`: stable UUID or URI.
- `kind`: repository, node, service, device, capability or archive.
- `owner`: accountable repository/account identity.
- `source`: canonical repository URL and pinned commit/release where applicable.
- `capabilities`: declared, versioned capability identifiers.
- `trust_state`: DISCOVERED, UNVERIFIED, ENROLLED, REVOKED or QUARANTINED.
- `observed_at`, `expires_at`: UTC timestamps.
- `evidence_refs`: content digests and receipt identifiers.

Discovery never upgrades trust state. Enrollment requires a separate authenticated and authorized process.

### 4.2 Event envelope

Required fields:
- `schema`, `event_id`, `event_type`, `issuer`, `subject`.
- `issued_at`, `expires_at`, `nonce`.
- `correlation_id`, `causation_id`.
- `scope`, `audience`, `payload_digest`.
- `signature` metadata referencing a maintained cryptographic implementation and key identifier.

Payloads are bounded, typed data. Secrets, private keys, bearer tokens and unrestricted shell strings are forbidden.

### 4.3 Delivery receipt

A receipt binds:
- event ID and payload digest;
- receiver identity and receiving service;
- received/accepted/rejected state;
- timestamp, idempotency key and policy decision reference;
- receiver signature or authenticated channel evidence;
- durable journal location and chain predecessor digest.

An ACK means the named receiver accepted the event at the stated layer. It does not imply that downstream work completed.

### 4.4 Evidence state distinctions

`DISCOVERED` ≠ `AUTHENTICATED` ≠ `AUTHORIZED` ≠ `DELIVERED` ≠ `EXECUTED` ≠ `VERIFIED`.

For mining integrations, preserve the separate states `WORK_VERIFIED`, `POOL_ACCEPTED`, `NETWORK_ACCEPTED` and `CHAIN_CONFIRMED`.

## 5. Vascular transport requirements

1. Use the existing CRYPTIC mTLS peer transport as a candidate adapter; review its protocol and tests before adoption.
2. Require mutual identity verification, explicit audience and scopes, expiry and bounded message sizes.
3. Enforce nonce/replay storage, idempotency, per-peer quotas, connection limits and rate limits.
4. Separate notification channels from command channels. Existing GitHub `repository_dispatch` receipt notifications are not a general-purpose command bus.
5. Persist local receipts before acknowledging durable acceptance.
6. Retries must be idempotent; duplicate event IDs cannot cause duplicate side effects.
7. No public unauthenticated control endpoint and no direct exposure of USB, Stratum credentials or device private keys.

## 5A. Audio mesh interoperability profile

Audio is a first-class media plane, deliberately separated from the control/event plane. The federation coordinates audio sessions; it does not proxy raw media through the append-only ledger or ordinary JSON event bus.

### Provider boundary
- Treat Muse.ai as an external provider adapter, not as the federation's identity authority, event broker, or source of truth.
- Integrate only through an officially documented, account-authorized API, SDK, connector, embed, or signaling interface that the provider actually supports.
- Do not depend on undocumented browser endpoints, copied session cookies, reverse-engineered private protocols, or credential scraping.
- Keep the adapter provider-neutral so another provider or self-hosted WebRTC service can be substituted without changing core contracts.
- The adapter declares supported capabilities at runtime: session create/join/leave, signaling, media transport, codec negotiation, recording, transcription, webhooks, and health telemetry. Unsupported capabilities remain unavailable; never infer them.

### Audio session contract
Control-plane audio events carry bounded metadata only: schema/version, event and correlation IDs, issuer and enrolled node/service identity, room/session reference, authorized audience, lifecycle state, issue/expiry times, idempotency key, consent/purpose reference, policy decision reference, provider adapter version, capability-negotiation result, and optional media-quality summary/evidence digest.

Never place raw audio, bearer tokens, provider cookies, private keys, or full transcripts in the federation event journal. Media payloads travel only over the provider's supported media path. Recording or transcription requires explicit purpose-bound consent plus retention, access, export and deletion policy.

### Transport and quality
- Prefer provider-supported WebRTC for interactive sessions when available; require DTLS-SRTP, explicit room membership, signaling authorization and a documented TURN fallback policy.
- If the provider uses another documented transport, isolate it behind the adapter and record its security properties before enabling it.
- Keep media and control traffic separate. Vascular transport carries lifecycle, routing intent, health summaries and receipts—not continuous audio frames.
- Measure operational metadata by default: setup time, RTT, jitter, packet loss, bitrate, codec, sample rate, reconnects, queue depth and stream state. Never capture audio content for telemetry.
- Apply bounded buffering, backpressure, per-session quotas, reconnect limits and graceful degradation. Media failure must not block the core event mesh.
- Feed degradation into lymphatic health. Quarantine an adapter or route only through an auditable policy decision, preserving original evidence.

### Transcription and derived artifacts
Speech-to-text, diarization, captions, summaries and searchable transcripts are separate opt-in capabilities, not implicit side effects of joining an audio session. Treat speaker labels and transcripts as potentially sensitive. Store derived artifacts by content digest with source/session provenance, access controls and explicit retention. A transcript receipt proves processing of a named artifact; it does not prove transcript accuracy.

### Audio acceptance evidence
- Muse.ai's official integration surface and account permissions are documented and pinned.
- Capability negotiation rejects unsupported operations and fails closed on missing authorization.
- Session create/join/leave and reconnect lifecycle events are correlated and idempotent.
- Unauthorized room access, replayed events, expired grants and malformed metadata are rejected.
- Quality telemetry is bounded and contains no raw audio or secrets.
- Live interoperability is verified against an authorized provider account and an independent endpoint before any production claim.
- Recording/transcription demonstrates consent, retention, deletion and provenance controls.
- Audio-plane failure does not impair core event delivery or evidence journaling.

## 6. Lymphatic integrity and recovery requirements

- Collect bounded heartbeat and health observations from enrolled services.
- Normalize observations with timestamps, source identity, freshness and evidence references.
- Classify stale, malformed, replayed, inconsistent or unauthorized events.
- Quarantine untrusted identities and payloads without deleting original evidence.
- Produce remedy proposals, not autonomous destructive actions.
- Require policy approval and independent verification before repair promotion.
- Preserve a known-good fallback and append every transition to the evidence journal.
- Recovery must be atomic, path-safe and resistant to concurrent writers.

## 7. Neural registry and policy requirements

- Discover repository metadata, branch/commit identity, declared interfaces and CI evidence.
- Discover devices passively first; do not install drivers or change network configuration.
- Maintain capability declarations separately from granted capabilities.
- Use explicit policy evaluation with fail-closed defaults.
- Pin source adapters to reviewed commits/releases and record license/security review.
- Detect divergent embedded snapshots; never overwrite a canonical source with a stale copy.
- Cross-repository synchronization is fast-forward-only; divergence requires human review.

## 8. Delivery phases

| Phase | Deliverable | Promotion gate |
|---|---|---|
| 0 | Governance, inventory and source ownership map | GOV-002 and GOV-003 independently DONE |
| 1 | JSON schemas and deterministic fixtures | Schema validation and contract tests |
| 2 | Read-only registry and passive discovery adapters | No mutation side effects; source pins recorded |
| 3 | Signed event envelope and local receipt journal | Signature, replay, expiry and idempotency tests |
| 4 | CRYPTIC transport adapter and explicit ACK protocol | Interoperability and adversarial tests |
| 5 | Sentinel health/quarantine/remedy adapter | Recovery and rollback tests |
| 6 | Golden Atlas provenance + ADAM gate integration | Independent receipt recomputation |
| 7 | Optional archive adapters | Upload/read-back digest match and replication receipt |
| 8 | Controlled production proposal | Explicit human authorization and deployment evidence |

## 9. Threat model baseline

| Threat | Required control |
|---|---|
| Spoofed node | Mutual authentication, enrollment and key revocation |
| Replay | Nonce, expiry, replay cache and idempotency |
| Privilege escalation | Capability grants separate from discovered capabilities |
| Malicious payload | Schema validation, size bounds, data-only parsing |
| Receipt forgery | Signature verification and independent digest recomputation |
| Ledger rollback | Append-only chain checks and externally anchored checkpoints |
| Archive corruption | Content-addressed storage and read-back verification |
| Stale repository snapshot | Pinned commit and divergence detection |
| Compromised peer | Quarantine, scoped revocation and evidence preservation |
| Unsafe repair | Proposal/approval/validation/promotion separation |

## 10. Acceptance evidence

FED-001 cannot advance to VERIFIED/DONE until:
- registry, event and receipt schemas validate deterministic fixtures;
- signature, expiry, replay, idempotency and bounded-size tests pass;
- independent verifier recomputes payload and receipt-chain digests;
- read-only discovery proves it cannot mutate nodes or repositories;
- unauthorized mutations fail closed and are auditable;
- quarantine/recovery tests preserve original evidence and demonstrate rollback;
- adapter interoperability tests pass across at least two independently maintained repositories;
- CI passes and an independent reviewer approves;
- linked evidence is attached to the issue and task ledger.

## 11. Governance state

FED-001 is PROPOSED and depends on GOV-002 and GOV-003, both currently REVIEW. This branch records the proposal and its task-ledger entry only. No runtime code, deployment, secret, cloud resource, device enrollment or mining state is changed.

**Next eligible action:** independent review and completion of GOV-002 and GOV-003. Only after those dependencies are DONE may the coordinator move FED-001 to READY and authorize implementation work.
