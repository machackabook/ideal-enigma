# Contributor Intake

Upload raw documents into a dedicated batch folder under `intake/raw/<source-system>/<batch-id>/`.

For every raw file, add a same-name sidecar ending in `.intake.json`. Follow [the intake and GAIA Memory workflow](../docs/KNOWLEDGE_INTAKE_AND_MEMORY.md) and the schema at [schemas/intake-document.schema.json](../schemas/intake-document.schema.json).

Examples:
- `intake/raw/ai-studio/sierpinski-2026-11-28/phase-report.pdf`
- `intake/raw/ai-studio/sierpinski-2026-11-28/phase-report.pdf.intake.json`

Do not upload secrets, private keys, tokens, private personal records, precise location histories, or files you do not have rights to redistribute. Use an approved private storage system for restricted content and submit a redacted reference.

Uploads remain quarantined and untrusted until triaged and approved. This repository does not automatically ingest uploaded content into GAIA Memory or NASMesh.
