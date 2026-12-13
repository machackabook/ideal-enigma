# Contracts — .sol brought forth
<!-- Copyright: The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul / SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274 / © 2026 The Architect / Cryptic News LLC. All Rights Reserved. -->

Fresh-written Solidity, SPDX MIT, `pragma solidity ^0.8.20`, no external imports:

- `ConsciousnessToken.sol` — minimal ERC20-shaped token (transfer/approve/transferFrom/mint/ownership).
- `QuantumGovernance.sol` — weighted proposals/votes/quorum; execution records pass/fail, no external calls.
- `GaiaDAO.sol` — membership DAO, spend proposals, pull-pattern claims.

Status: **not deployed**. No keys, addresses, or deployment scripts. `solc` was not available in the staging environment (2026-12-13), so compilation is **unverified** — run `solc --bin contracts/*.sol` (or Foundry/Hardhat) before any use, and audit before any mainnet consideration.
