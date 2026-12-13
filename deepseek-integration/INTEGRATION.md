# Integration — ideal-enigma into scriptures systems
<!-- Copyright: The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul / SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274 / © 2026 The Architect / Cryptic News LLC. All Rights Reserved. -->

How this package wires into the existing scriptures environment (automator-hundreds, nexus-integration, nexus-studio-extension, audio-system, self-verify) without duplicating it.

| ideal-enigma part | scriptures system | Wiring |
|---|---|---|
| `bridge/websocket_bridge.py` | device gate (`nexus-integration/gate/nexus_gate.py`), snippets `device-gate` | Bridge token is enrolled per-device behind the fingerprint gate; only allowlisted commands cross. Gated automators refuse without `--apply --confirm`, same posture here. |
| `sparse/sparse_bundle_integration.js` | self-verify (Merkle manifest), snippets `ledger-anchor` | Bundle manifest hashes feed the Merkle root; verify-before-activate, completion-triggered linking only after verification passes. |
| `config/bootloader_config.json` | automators (MacBook/headless categories), bus/hub registry | Metadata slot beside device registry entries; no bootloader action is automated. |
| `ios/detect_ios.sh` | automators (headless/hub/iPhone category) | Detection step in the hub chain; simulation fallback keeps the chain green when no Mac/simulator is present. |
| `java/*` | Studio extension / satellite nodes | Allowlisted dispatch mirrors the Python bridge command set; HAL simulated fallback matches satellite-node offline behavior. |
| `blockchain/contracts/*.sol` | governance/, snippets `ledger-anchor` | Contract sources are hash-anchored in the ledger like other modules; deployment is out of scope and gated separately. |
| asset dirs (`research/` … `backup/`) | scriptures tree | Each README declares expected contents + status so missing originals stay visible instead of being fabricated. |
| `deepseek-share/*` | governance audit | Guest claims quarantined in AUDIT-CLAIMS.md; audit script classifies repos, this file classifies claims. |

## Dependency wiring
- Python: standard library only — nothing to install.
- JS: Node built-ins only (`fs`, `path`, `crypto`) — no npm dependencies.
- Java: `java.util` only.
- Solidity: no imports; compile standalone with solc ^0.8.20.
- Snippet consumption follows `audio-system/snippets/DEPENDENCY-WIRING.md`: declare → pull from scriptures → Merkle-verify → activate on previous-step completion, never output parsing.

## Activation order (completion-triggered)
1. `validate.py` passes → 2. self-verify Merkle root recorded → 3. bridge token enrolled behind device gate → 4. sparse bundles verified → 5. contracts compiled/audited (separate gate) → 6. asset originals restored if/when supplied.
