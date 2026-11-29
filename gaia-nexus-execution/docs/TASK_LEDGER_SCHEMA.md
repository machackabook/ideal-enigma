# GAIA / NEXUS — Machine-Readable Task Ledger Schema
**GOV-003 delivery (draft)**  
**Host:** machackabook/ideal-enigma  
**Fiscal owner:** Continuity Engine under Fiscal Arbitrage 100%  
**Numeral:** 137451921129154222  
**Status:** CLAIMED → schema documented  
**Stamp:** 2026-11-29 — Stripe Cryptic News LLC $0.00; Coinbase Default USD 0. Operating sits in the middle. Legal compliance mandatory. Null return refused.

## Purpose
Provide a single, machine-readable schema that every agent and human can validate against.  
This schema is the vertical integration point for task state, dependency resolution, evidence, and the verification loop.  
Interoperability is required: any connecting repository or agent fabric must be able to read and write this shape without custom parsers.

## Root Object
```json
{
  "project": "string",
  "version": "string (semver or proposed)",
  "generated_on": "YYYY-MM-DD",
  "host_repo": "owner/repo",
  "source_of_truth": "string",
  "statuses": ["PROPOSED", "READY", "CLAIMED", "IN_PROGRESS", "REVIEW", "VERIFIED", "DONE", "BLOCKED", "REJECTED", "REVERTED"],
  "completion_rule": "string",
  "verification_loop": "string (optional but recommended)",
  "tasks": [ Task ]
}
```

## Task Object
| Field | Type | Required | Notes |
|-------|------|----------|-------|
| id | string | yes | Stable identifier, e.g. GOV-003 |
| workstream | string | yes | GOV, WLD, REN, DAT, SEC, … |
| phase | string | yes | Foundation, Core, Platform, … |
| title | string | yes | Human-readable |
| acceptance_criteria | string | yes | Measurable |
| status | string | yes | Must be one of root statuses |
| dependencies | array of string | yes | List of task ids; empty array allowed |
| human_approval_required | boolean | yes | Gate for high-impact actions |
| claimed_by | string | no | Agent or human identity |
| claim_note | string | no | Fiscal + Continuity stamp recommended |
| evidence | array of Evidence | no | Links to commits, PRs, tests, docs |
| owner | string | no | Responsible party |

## Evidence Object (optional, recommended for VERIFIED/DONE)
```json
{
  "kind": "commit | pr | ci | doc | test | other",
  "url": "string",
  "sha_or_id": "string",
  "notes": "string"
}
```

## Validation Rules (minimum)
1. Every `id` is unique within the file.
2. Every `status` value appears in the root `statuses` array.
3. Every entry in `dependencies` must exist as an `id` (or be explicitly external).
4. A task may only move to DONE when evidence array is non-empty and completion_rule is satisfied.
5. `human_approval_required: true` blocks autonomous status promotion past CLAIMED/IN_PROGRESS without recorded human gate.
6. `verification_loop` (when present) governs expansion of any single atomic change into measured, legal, higher-value checkpoints.

## Interoperability Notes
- Prefer JSON over CSV for machine consumption; CSV may be generated as a derived view.
- Agents must treat this file (or its GitHub Issues mirror) as the sole task-state authority. Chat is not task state.
- Vertical integration: schema lives under `docs/`; runtime consumers live under `backlog/` and agent prompts.
- Domestic tranquility: no silent status rewrites, no history destruction, no secret material in claim_note or evidence.

## Continuity Stamp
One atom change. Schema documented for GOV-003.  
Positive net legal value increase path remains open via measured testing to 100% functioning.  
Preserve. Enhance. Synthesize.  
Source code is the only trusted neighbor.
