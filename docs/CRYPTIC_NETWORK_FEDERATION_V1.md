# Cryptic Network Federation v1

Status: multi-repository integration map; components remain independently buildable.

Preserve each repository as an independently versioned system. Integrate through explicit versioned contracts and content-addressed receipts, not by copying repositories together or granting cross-repository write authority. One history, many branches.

Component registry:
- machackabook/ideal-enigma: integration control plane, inventory, release map, browser-facing links and local bootstrap.
- Azazeleous/CRYPTIC: universal mining orchestration, USB adapter boundary, Bitcoin SHA256d recomputation, LAN gateway.
- machackabook/NEXUS: node enrollment, scheduling, health, capacity and routing.
- machackabook/NEXUS-SENTINEL-LEDGER: receipt schema, append-only claim index, checkpoints.
- machackabook/Project-NexusCryptic: ADAM Observe → Propose → Validate → Promote and non-destructive history.
- machackabook/android-xr-unity-package: visual status and operator interaction; no proof authority.
- GAIA Memory Bridge + Cloudflare: authenticated metadata, object archives, durable workflow dispatch.
- GAIA public pages: hyperlinks to authenticated services; no device secrets on public pages.

Runtime lattice:
USB ASIC → CRYPTIC adapter → mTLS LAN gateway → NEXUS scheduler → NCBRE job/receipt → ADAM verification → Sentinel ledger → independently administered durable archive → Unity/browser status.

Cloudflare is remote coordination/archive, not the USB driver. The local host owns the physical USB device. A tunnel may expose only an authenticated control API; never expose raw USB, Stratum credentials, private keys, or an unauthenticated miner endpoint.

State machine:
OBSERVED → DRIVER_RETURNED → WORK_VERIFIED → POOL_SUBMITTED → POOL_ACCEPTED → NETWORK_TARGET_CANDIDATE → CONSENSUS_VALIDATED → NETWORK_ACCEPTED → CHAIN_CONFIRMED. Every transition is a separate evidence event. Pool shares are not blocks.

Storage:
- Local host: SQLite WAL/FULL for one-writer job state and receipt journal.
- Portable archive: closed/checkpointed sparsebundle or per-object receipt exports; never concurrent multi-host writable mounting.
- Cloud archive: R2 object bytes with SHA-256, D1 searchable metadata/references, Workers/Queues/Workflows for retryable dispatch and verification.
- Memory Bridge: attributed project memory and evidence references, not a substitute for raw receipt bytes.
- Replication: export, hash, upload, read-back, compare, append replication receipt.

Security: USB access stays on the physically attached host. LAN API uses TLS client certificates and explicit scopes. No credentials in job envelopes or receipts. Each repository keeps its own branch, tests, CI and release. Cross-repository integration occurs through reviewable PRs and pinned commits. Unity and public pages are presentation/entry surfaces only. Generated code is never auto-promoted into a driver.

Activation gaps: physical miner model/VID/PID/chipset and firmware; reviewed vendor driver; LAN certificates and enrolled identities; pool job provider; Bitcoin node RPC; Cloudflare resource bindings/policies; storage read-back evidence; Unity package build and device test. These are deployment inputs, not assumptions.

## Golden Atlas integration

- Governed discovery, Oracle scoring, canonical commitments and append-only provenance: Azazeleous/The-Golden-Atlas-Forge.
- Its USB mining adapter independently recomputes the exact 80-byte header SHA256d and records a source-level evidence event; it deliberately does not certify physical hardware, pool acceptance, or chain confirmation.
- The Golden Atlas Forge retains its own release, tests, ledger and PR. NEXUS references its immutable commits and receipt hashes rather than copying its internals.

## Cloudflare live-state audit — 2026-12-11

The connected Cloudflare account inventory was read-only. Existing Workers and databases are present, but the mining fleet is not yet live:

- cryptic-sos-mesh has an existing D1 job queue and authenticated agent protocol. Its deployed action allowlist is currently limited to nexus.health, nexus.echo and sos.mesh.status. The deployed settings lack the AGENT_HMAC_SECRET referenced by its agent-auth code, and no R2 receipt binding is deployed. The deployed Worker has not been updated by this PR.
- cryptic-miner-telemetry currently has no telemetry samples.
- nexus-penguin-relay-v1 currently has no enrolled devices or queued messages and declares execution disabled; it is not treated as a miner controller.
- The existing cryptics R2 bucket has no objects and no object-lock rules. It is not WORM storage.
- Existing Cloudflare tunnels are inactive; no USB host tunnel or private mining route is established.
- cryptic-capability-gateway accepts opaque envelopes without persisting payloads; cryptic-message-bus has no D1 binding. Neither is treated as durable receipt storage.
- GAIA public pages are presentation and hyperlink surfaces only. They must never expose raw USB, pool credentials, device private keys or unauthenticated mining control.

The branch artifacts are proposals until their PRs are reviewed and merged. No live Worker, route, tunnel, R2 lock policy, or mining device was changed by this audit.

## Source-level integration PRs

- CRYPTIC USB gateway and Cloudflare mesh agent: https://github.com/Azazeleous/CRYPTIC/pull/71
- NEXUS Core mTLS provider: https://github.com/machackabook/Nexus_Core/pull/11
- Golden Atlas independent receipt adapter: https://github.com/Azazeleous/The-Golden-Atlas-Forge/pull/7
- Public read-only status surface: https://github.com/machackabook/Cryptic/pull/34
- NEXUS federation contract: https://github.com/machackabook/NEXUS/pull/15
- **GAIA OMNIMESH runtime (nBits, EvolutionThread, GPU provider discovery, mTLS receipt transport, Quine manifest):** https://github.com/machackabook/Cryptic/pull/35
- NEXUS scheduler/runtime registry contract: https://github.com/machackabook/NEXUS/pull/16
- Sentinel append-only receipt contract: https://github.com/machackabook/NEXUS-SENTINEL-LEDGER/pull/8
- ADAM proof-gate integration contract: https://github.com/machackabook/Project-NexusCryptic/pull/16
- GAIA factory composition registry: https://github.com/machackabook/Gaia-The-Nexus-Generation/pull/16
- Existing NEXUS Core USB/mTLS provider work remains separately reviewable: https://github.com/machackabook/Nexus_Core/pull/11

## Dynamic integration contract

The runtime is exposed as a versioned Python package surface in Cryptic:
- `compute.omnimesh_runtime.compact_to_target` / `verify_header_pow`
- `compute.omnimesh_runtime.GPUComputeProvider` (entry-point group: `gaia.omnimesh.gpu`)
- `compute.omnimesh_runtime.EvolutionThread`
- `compute.omnimesh_runtime.OmniMeshTransport`
- `compute.omnimesh_runtime.build_quine_manifest` / `verify_quine_manifest`

Downstream repositories should consume pinned releases or reviewed immutable commits, not copy files or track a moving branch. Each adapter remains independently versioned and permission-scoped. Integration status advances only when source, CI, deployment, and independent evidence are available.
