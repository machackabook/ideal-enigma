# Raw Knowledge Intake → GAIA Memory

## Purpose

Provide one safe, auditable route for contributors to submit existing documents, code notes, architecture records, test output, and research so the team can sort them, deduplicate them, and selectively promote useful knowledge into GAIA Memory.

## Intake lifecycle

```text
Contributor upload
      |
      v
intake/raw/<source>/<batch>/
      |
      v
Quarantine + inventory
      |
      v
SHA-256 + metadata sidecar
      |
      v
Classification / deduplication
      |
      v
Extraction + source-linked summary
      |
      v
Human review and sensitivity/license check
      |
      v
Approved GAIA Memory entry
      |
      v
NASMesh replication + acknowledgement
      |
      v
Backup manifest + restore verification
```

No automatic trust promotion. Raw documents remain immutable in quarantine until reviewed.

## What contributors may upload

- Architecture specifications and design notes.
- Source code and build instructions.
- Test reports, benchmark raw data, and CI logs.
- API schemas and protocol descriptions.
- Public research with source URLs and license information.
- Diagrams and project maps.
- Prior AI-generated plans, clearly labelled as AI-generated and unverified.

## What must not be uploaded to public Git

- API keys, passwords, OAuth refresh/access tokens, private certificates, signing keys, seed phrases.
- Personal health records, private family communications, identity documents, or precise location histories.
- Customer/user datasets or private account exports without explicit authorization and approved storage.
- Proprietary or copyrighted material without permission to store and redistribute.
- Unredacted security incident evidence that exposes exploitable details.

Use a private, access-controlled storage destination for sensitive material. Record only a redacted reference and classification in the public intake manifest.

## Directory convention

```text
intake/
  README.md
  raw/
    <source-system>/
      <batch-id>/
        document.ext
        document.ext.intake.json
  manifests/
    <batch-id>.json
  quarantine/
  extracted/
  triage/
  approved/
```

Keep original files unchanged. Derived text, OCR, embeddings, summaries, and classifications belong in separate derived artifacts and must retain a pointer to the original hash.

## Required sidecar metadata

Each raw file has a matching `.intake.json` sidecar:
- `schema_version`
- `document_id` (stable UUID)
- `source_system`
- `source_uri` (optional; do not put secret URLs or access tokens here)
- `original_filename`
- `media_type`
- `sha256`
- `byte_length`
- `submitted_at` (UTC)
- `submitted_by` (public handle or pseudonymous contributor ID)
- `classification`: public, internal, confidential, restricted
- `license_or_rights`
- `contains_personal_data`
- `contains_secrets`
- `proposed_topics`
- `promotion_status`: pending, rejected, approved
- `reviewer` and `reviewed_at` when reviewed

The manifest schema is in `schemas/intake-document.schema.json`.

## Triage rules

1. Verify file type and size before parsing.
2. Calculate SHA-256 over the exact original bytes.
3. Reject hash mismatch, malformed sidecar, duplicate document ID, and unapproved executable content.
4. Detect likely duplicates by hash first; semantic similarity is advisory only.
5. Preserve provenance: source path, source author if known, capture date, version, license, and extraction tool/version.
6. Extract text in a sandbox; never execute uploaded documents or embedded scripts.
7. Classify claims as source fact, contributor interpretation, AI-generated proposal, or independently verified result.
8. Keep contradictory source records; record the conflict instead of silently reconciling them.
9. Require human approval before promotion into trusted GAIA Memory.
10. Promotion creates a new versioned memory record; it does not mutate the original raw file.

## GAIA Memory record contract

An approved record should contain:
- stable memory ID and version,
- concise title and topic tags,
- source document IDs and SHA-256 hashes,
- extracted facts with source spans/page references,
- uncertainty and contradiction notes,
- sensitivity classification and access policy,
- retention and deletion policy,
- reviewer identity and approval timestamp,
- links to derived artifacts,
- NASMesh replication status and receipt references.

Memory should store source-linked knowledge, not unsupported conclusions about people. Do not infer health, personality, trustworthiness, romantic intent, or family relationships from location, voice, images, or behavioral telemetry.

## NASMesh handoff

The memory promotion service emits a replication package containing:
- memory record ID/version,
- content hash and manifest hash,
- encryption envelope reference (never the key),
- target mesh namespace and node policy,
- retention class,
- replication request ID.

NASMesh nodes verify hashes and authorization before storing. Each node returns a signed receipt with node ID, object hash, stored version, and timestamp. Replication is not complete until the required acknowledgement policy is met.

## Backup policy

- Encrypt backups at rest and in transit.
- Keep at least one logically separate backup target.
- Version manifests and retain content hashes.
- Do not put encryption keys in the same backup set as ciphertext.
- Verify backup integrity after creation.
- Run periodic restore drills into an isolated target.
- Record restore time, object count, hash mismatches, and missing objects.
- Treat deletion requests and retention schedules as first-class metadata; replicated data must respect approved deletion policy.

## Current implementation status

This document defines the workflow. It does not claim a live NASMesh connector, automated OCR pipeline, embedding index, GAIA Memory writer, encryption key manager, or restore service exists yet. Those require implementation and executed integration evidence.
