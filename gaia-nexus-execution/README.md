# GAIA / NEXUS — Full Execution Package
**Hosted in:** `machackabook/ideal-enigma` (main)  
**Status:** Active fiscal target under Continuity Engine / Fiscal Arbitrage 100%  
**Numeral:** 137451921129154222  
**Generated:** 2026-11-27

## Purpose
This is the concrete, executable specification for building GAIA / NEXUS as a modular living-world platform.  
Agents do **not** brainstorm product direction. They execute against the ledger, record evidence, and stop at human gates.

## Source of Truth Hierarchy
1. GitHub issues + PRs in this repository (and linked repos)
2. `backlog/tasks.json` + `backlog/tasks.csv` (machine ledger)
3. `docs/MASTER_EXECUTION_SPEC.md` (human-readable master)
4. Generated PDF snapshots (when produced)

Chat transcripts are **not** task state.

## Quick Start for Agents
1. Read repository-root `AGENTS.md`, `CONSTITUTION.md`, and `CONTRIBUTING.md`, then `AGENT_OPERATING_MANUAL.md`
2. Validate the ledger: `python3 gaia-nexus-execution/tools/validate_backlog.py`
3. Claim only READY tasks whose dependencies are DONE
4. Work on a dedicated branch
5. Open PR with evidence
6. Never mark DONE without merged PR + CI + independent review

## Fiscal Context
Under Fiscal Arbitrage 100% this package is the primary resource-allocation and opportunity target.  
Stripe (Cryptic News LLC) and Coinbase surfaces are monitored; any real capital movement still requires explicit human approval.

## Directory Layout
```
gaia-nexus-execution/
├── README.md                          ← this file
├── docs/                              ← execution specs and staged gates
├── AGENT_OPERATING_MANUAL.md
├── docs/
│   ├── MASTER_EXECUTION_SPEC.md
│   └── EXECUTION_SEQUENCE.md
├── backlog/
│   ├── tasks.json                    ← canonical task ledger
│   └── tasks.csv                     ← generated projection
├── schemas/
│   └── tasks.schema.json
├── tools/
│   └── validate_backlog.py
├── tests/
│   └── test_backlog.py
└── agent-prompts/
    └── master-orchestrator.md
```

Google Drive enhance/advance loops remain FULL STOP.

## Backlog contract and validation

`backlog/tasks.json` is the canonical machine ledger. `backlog/tasks.csv` is a generated, review-friendly projection; do not hand-edit it. The JSON Schema is in `schemas/tasks.schema.json`. The standard-library validator checks required task metadata, unique IDs, known dependencies, dependency cycles, READY gating (all dependencies must be DONE), and evidence for any task marked DONE.

Run from the repository root:

```bash
python3 gaia-nexus-execution/tools/validate_backlog.py
python3 -m unittest discover -s gaia-nexus-execution/tests -v
```

After editing the JSON ledger, regenerate the CSV with:

```bash
python3 gaia-nexus-execution/tools/validate_backlog.py --write-csv
```

A GitHub Actions workflow at `.github/workflows/gaia-nexus-backlog.yml` runs the validator and contract tests on relevant changes. The checks validate ledger consistency; they do not certify implementation completion, branch protection, reviewer independence, or deployment readiness.

## Foundation implementation note

The first governance increment adds repository-wide agent guardrails, a JSON Schema, a dependency/evidence validator, a deterministic CSV projection, and focused contract tests. The initial ledger's GOV-002 and GOV-003 entries are PROPOSED until GOV-001's dependency is genuinely complete. No task is marked DONE by this change.

Copyright: The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul / SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274.


## Governance documents

- Repository constitution: [`/CONSTITUTION.md`](../../CONSTITUTION.md)
- Contribution workflow: [`/CONTRIBUTING.md`](../../CONTRIBUTING.md)
- Repository agent rules: [`/AGENTS.md`](../../AGENTS.md)
- Staged implementation sequence: [`docs/EXECUTION_SEQUENCE.md`](docs/EXECUTION_SEQUENCE.md)

The sequence groups the 31-task ledger into governance, world kernel, renderer/creator, identity/collaboration, security/operations/recovery, public preview/release, and a deferred economy stage. Stage exit gates are evidence-based; documentation alone does not satisfy implementation acceptance.
