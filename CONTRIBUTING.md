# Contributing to GAIA / NEXUS

## Before changing code
1. Read `AGENTS.md`, `CONSTITUTION.md`, and the relevant package specification.
2. Inspect the current branch, files, tests, and backlog dependencies.
3. Work only on an assigned task or a READY task whose dependencies are DONE.
4. Create a focused feature branch. Never commit directly to `main`.

## Implementation rules
- Prefer the smallest end-to-end slice over broad untested scaffolding.
- Add tests for new behavior and regression cases for defects.
- Keep APIs typed, bounded, documented, and independent of vendor-specific storage where practical.
- Treat user content, imported files, remote API responses, and model output as untrusted data.
- Never add credentials, private memory, personal data, or private logs to the repository.
- Do not introduce destructive cleanup, self-replication, arbitrary code evaluation, or privilege escalation.
- Do not enable deferred capabilities listed in the constitution.

## Required local checks
From the repository root, run the checks relevant to the changed area. For the execution package:

```bash
python3 gaia-nexus-execution/tools/validate_backlog.py
python3 -m unittest discover -s gaia-nexus-execution/tests -v
```

For the UNIOMNI Stage 0 runtime, use the commands in the root README and its CI workflow. Record exact commands and outcomes in the pull request. If a check cannot run, state why; do not infer success.

## Pull request checklist
- [ ] Task ID and acceptance criteria are linked.
- [ ] Scope is narrow and unrelated files are untouched.
- [ ] Tests and documentation are updated.
- [ ] No secrets or private data are included.
- [ ] Security, accessibility, privacy, and licensing implications are addressed.
- [ ] CI status is linked and accurately reported.
- [ ] Rollback or migration considerations are documented.
- [ ] Independent review is requested.

## Completion policy
Do not mark a task DONE until the PR is merged, required CI checks pass, an independent reviewer approves, and evidence is linked in the task ledger. Merging is not a substitute for verification.

Google Drive enhance/advance loops are FULL STOP and must not be accessed or modified.

Copyright: The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul / SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274.
