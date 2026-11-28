# GAIA Living World — Architecture Blueprint

**Status:** architecture proposal; not a deployed game, map service, blockchain, or social network.  
**Coordination repository:** `machackabook/ideal-enigma`  
**Mining implementation authority:** the separately maintained CRYPTIC miner repository.  
**Future pool identity:** Oasis Mining Pool (organization-owned service, not created by this document).

## 1. Product vision

A persistent, user-authored, multiplayer world that joins the spatial legibility of a map, the creative construction of a voxel sandbox, the mission structure of an open-world game, and optional AR/VR presence.

The world is not a literal copy of a person's private life. It is a consent-driven creative layer over places and user-created spaces. Users can build, remix, stream, host events, create missions, and share selected scenes without exposing another person's precise location or private behavior.

### Experience pillars

1. **World builder:** deterministic voxel/mesh editing, procedural terrain, Sierpinski/Mandelbrot-inspired forms, reusable prefabs, versioned world snapshots.
2. **Place atlas:** map tiles and place metadata through licensed provider APIs; user-authored POIs and indoor maps only where the owner/provider permits publication.
3. **Multiplayer presence:** rooms, parties, co-op missions, spectator mode, voice/video rooms, moderation, and explicit invite/consent.
4. **Creator economy:** creator attribution, asset licenses, moderation, and transparent non-crypto points before any token or payment design.
5. **Optional compute contribution:** visible, opt-in compute tasks with a hard resource budget and a clear stop control. No hidden mining, no mining on behalf of a user without informed consent, and no use of precise location as proof-of-work.
6. **Accessible interfaces:** desktop, mobile, controller, WebXR-capable browsers, and non-VR alternatives.

## 2. Reference architecture

```text
                         IDENTITY / CONSENT
                                 |
          +----------------------+----------------------+
          |                      |                      |
      WORLD CLIENT          CREATOR STUDIO          MODERATION
    WebGL/WebGPU/WebXR       tools + assets          safety queue
          |                      |                      |
          +----------------------+----------------------+
                                 |
                         SESSION GATEWAY
                    rooms / parties / presence
                                 |
             +-------------------+-------------------+
             |                   |                   |
        WORLD SERVICE       PLACE ATLAS         MEDIA SERVICE
      snapshots / diffs     coarse POIs       voice / stream
             |                   |                   |
             +-------------------+-------------------+
                                 |
                         EVENT / AUDIT BUS
                                 |
          +----------------------+----------------------+
          |                      |                      |
     MEMORY FABRIC         GOVERNANCE GATE          ANALYTICS
    receipts / Merkle      policy / provenance     aggregate only
          |                      |
          +-----------+----------+
                      |
              OPTIONAL COMPUTE BROKER
                      |
             CRYPTIC MINER ADAPTER
                      |
           FUTURE OASIS POOL SERVICE
```

The diagram expresses boundaries, not existing live connections. Each arrow becomes implemented only after a contract, adapter, tests, and runtime evidence exist.

## 3. Spatial model: map-to-world without surveillance

Use a provider-neutral `PlaceRef` and a separate `WorldAnchor`. A place reference is not a person's live location.

- `PlaceRef`: provider, provider place ID or Plus Code, license/attribution metadata, public/private visibility, and optional coarse geometry.
- `WorldAnchor`: world ID, local coordinate frame, transform, precision tier, and owner consent.
- `IndoorMapRef`: building/venue ID, floor ID, source/license, revision, and access policy.
- `PresenceLease`: short-lived, opt-in room presence. It is not a persistent GPS trail.

Rules:
- Exact coordinates are private by default; public experiences use coarse, owner-approved anchors.
- Never infer relationships, health, intent, trustworthiness, or personality from location, movement, voice, images, or telemetry.
- No employer, co-parent, family member, or friend receives another person's live location without that person's explicit, revocable sharing choice.
- No covert tracking, employee scoring, dating-intent prediction, or behavioral-health diagnosis.
- Strip EXIF/GPS from uploaded images unless the uploader deliberately chooses to publish a place tag.
- Do not store raw continuous location trails. Use ephemeral presence leases and aggregate counts.
- Provider terms, attribution, caching restrictions, and indoor-map permissions must be checked before integration.

## 4. Game simulation and creative world

Use a deterministic simulation core separated from rendering:

- World state: versioned entities, components, chunks, and content-addressed assets.
- Simulation tick: fixed timestep; deterministic state transitions where practical.
- Physics: server-authoritative for competitive interactions; client prediction may improve responsiveness but cannot finalize outcomes.
- Rendering: independent quality tiers, streaming LOD, GPU budgets, and fallback renderer.
- Procedural generation: seeds and algorithm versions are recorded so generated terrain can be reproduced.
- Mandelbrot/Sierpinski forms are procedural art/geometry generators, not cryptographic security primitives.
- User worlds are forkable with lineage, attribution, moderation status, and rollback.

Minecraft-like chunking is a useful storage/streaming model: load only nearby chunks, keep immutable snapshots, and record compact diffs. It does not imply that Minecraft's implementation or proprietary assets are copied.

## 5. Social, voice, and events

- Room-scoped presence; explicit invitations and visibility controls.
- Voice/video is opt-in per session with clear microphone/camera indicators.
- Block, mute, report, age-appropriate defaults, moderation queues, and rate limits.
- Event hosts can publish a virtual venue and optional real-world venue reference.
- Users may attend virtually or in person; the two attendance modes remain distinct.
- Friends lists and relationship states are explicit user choices, never inferred from GPS co-occurrence.
- No public map of minors' real-time locations.

## 6. Local recreation and sports missions

A basketball mission can be a venue-hosted event with:
- a public venue listing or owner-authorized PlaceRef,
- schedule and capacity,
- opt-in team roster,
- scorekeeping with dispute/review,
- accessibility and weather/safety notices,
- virtual spectator room.

The system must not assume a user's location or expose participant location. Nearby recommendations should be user-initiated and coarse until a user chooses a venue.

## 7. Mining and compute contribution boundary

Mining is a separate service from gameplay. It must never be represented as a game animation or decorative counter.

- Canonical proof rules live in CRYPTIC, not in the renderer.
- The client may display a real server-issued job and verified share result.
- A compute worker must show algorithm, job provenance, resource budget, active state, and stop control.
- Default state is OFF. No background mining after the session ends.
- Respect battery, thermal, CPU/GPU, data, and operating-system limits.
- No mining on devices that have not explicitly opted in.
- A gameplay score, location, photo, or social action cannot alter proof-of-work validity.
- Pool acceptance, block finality, internal credits, and external payouts are separate states.
- Future Oasis service must use signed jobs, independently verified shares, replay protection, rate limits, and auditable settlement.

## 8. Data and trust boundaries

| Data class | Default | Retention principle |
|---|---|---|
| World chunks and public assets | Public only when creator publishes | Versioned; retain attribution |
| Private drafts | Private to creator | User-controlled deletion/export |
| Room presence | Private, ephemeral | Short lease; expire automatically |
| Precise device location | Off / local only | Do not retain by default |
| Uploaded images | Private until published | Remove EXIF by default |
| Voice/video | Session-only by default | No recording unless explicit consent |
| Mining job/proof receipts | Auditable | Append-only, minimal metadata |
| Aggregate analytics | De-identified | Purpose-limited and bounded |

Identity provider authentication must not be conflated with authorization. A Google/GitHub/Gemini sign-in does not grant access to Meta, Apple, Google Maps, Drive, or another provider's private data. Each integration requires its own OAuth scopes, consent, token handling, and provider terms.

## 9. Interoperability contracts

Create versioned contracts before connecting implementations:

- `IdentitySubject`
- `ConsentGrant`
- `PlaceRef`
- `WorldAnchor`
- `WorldChunkManifest`
- `WorldSnapshot`
- `WorldDelta`
- `SessionRoom`
- `PresenceLease`
- `MediaAssetRef`
- `MiningJobEnvelope`
- `RegistryRecordRef`
- `ProofSubmission`
- `VerifiedShareReceipt`
- `InternalCreditEntry`

Every contract needs a schema version, canonical serialization, compatibility policy, and negative tests. Do not let one AI-generated client implementation become the authority for a shared protocol.

## 10. Delivery sequence

| Stage | Deliverable | Exit evidence |
|---|---|---|
| 0 | Repository inventory and product boundaries | source inventory, owners, current tests |
| 1 | Shared contract package | schema validation and compatibility tests |
| 2 | Deterministic world core | fixed-seed replay and state-hash equality |
| 3 | Chunk storage and streaming | measured load latency, memory and bandwidth |
| 4 | Creator tools | create/edit/save/reopen round-trip |
| 5 | Multiplayer rooms | two independent clients exchange verified state |
| 6 | Moderation and consent | denial, revoke, block, report tests |
| 7 | Place atlas | licensed source, attribution, precision/privacy tests |
| 8 | Voice/video and events | explicit permission and session teardown proof |
| 9 | Optional compute broker | opt-in, resource ceilings, stop and audit proof |
| 10 | CRYPTIC adapter | real registry job and independent share verification |
| 11 | Oasis pool service | separate service deployment and settlement audit |
| 12 | AR/VR expansion | device compatibility, safety and accessibility evidence |

## 11. Seven-day agent sprint

This is a one-week **foundation sprint**, not a promise to build the complete world in seven days.

| Day | Muse/implementation focus | Required artifact |
|---|---|---|
| 1 | Inventory repo, contracts, owners, dependencies | verified inventory and gap ledger |
| 2 | World/Place/Consent schemas | schema files and invalid-input tests |
| 3 | Deterministic chunk model | executable chunk encode/decode and replay tests |
| 4 | Room/presence protocol | two-client contract test and expiry test |
| 5 | Media/privacy boundary | metadata stripping tests and consent flow |
| 6 | Compute broker interface | opt-in/off, budget, stop, provenance tests |
| 7 | Integration review | diff, executed proof, test ledger, unresolved risks |

Daily agent output must be a reviewable PR or evidence bundle. Agents may not merge their own changes, publish deployments, request broad OAuth scopes, activate mining, or ingest private user data without separate human approval.

## 12. Workstream decomposition policy

Do not invent 10,000 pseudo-tasks. Expand only from validated deliverables. Each task must have:
- stable ID,
- one accountable owner,
- exact files/interfaces,
- dependencies,
- implementation scope,
- acceptance tests,
- evidence artifacts,
- risk/permission class,
- rollback plan.

A task cannot be marked DONE based on generated prose, screenshots alone, or a green decorative badge. Use the repository's evidence gate and task validator.

## 13. Explicit non-claims

This blueprint does not claim:
- a deployed multiplayer world,
- live Google Maps/Earth/Street View or Apple indoor-map integration,
- Meta account or Muse/Codex authentication,
- real-time family/friend tracking,
- behavioral-health or relationship-intent inference,
- live Oasis pool service,
- production blockchain consensus or payouts,
- actual H/s or time-to-solution benchmark results.

## 14. Immutable project footer

The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul / SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274
