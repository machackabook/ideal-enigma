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
