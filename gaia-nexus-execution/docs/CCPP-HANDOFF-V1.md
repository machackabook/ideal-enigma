# CCPP → GAIA / NEXUS / UNIOMNI handoff v1

The canonical policy implementation lives in
[Azazeleous/CRYPTIC](https://github.com/Azazeleous/CRYPTIC), under
`src/cryptic_policy/`. UNIOMNI consumes its receipts; it does not fork
cryptographic primitives or claim to be an authority issuer.

## Local receipt audit

From the UNIOMNI repository root:

```bash
python3 tools/ccpp_verify.py /path/to/ccpp-ledger.jsonl
```

Exit code 0 means the local hash chain and supported CCPP admission fields
verify. Exit code 2 means verification failed. The verifier is read-only and
does not repair, truncate, rewrite, decrypt, or promote any record.

## Data flow

```text
authorized source
      │
      ▼
CRYPTIC CCPP policy + bounded segmented AEAD
      │
      ├── ciphertext envelope
      └── append-only CCPP receipt ledger
                    │
                    ▼
           UNIOMNI ccpp_verify.py
                    │
             verified / HOLD
                    │
                    ▼
       GAIA / NEXUS authorized ingestion
```

The verifier checks the ledger structure and CCPP mining-admission flags. It
does not establish issuer identity, external anchoring, trusted time, or
truthfulness of event claims. Those require separately configured signatures,
trust roots, and source-specific validation.

Do not point the verifier at raw chat exports or plaintext archives. Keep
ledger files and encrypted envelopes in private local storage; publish only
explicitly approved metadata. The existing UNIOMNI installer/package manifest
is not modified by this handoff, so this feature is not yet part of a released
Stage 0 bundle.
