# NEXUS Distributed Totem Federation (NDTF)
**Protocol:** NDTF-1.0.0  
**Status:** reference specification / implementation baseline  
**Scope:** project-persistent integrity, opt-in identity federation, and provenance continuity.

## Founding declaration

ONE HISTORY. MANY POSSIBILITIES. ONE ANIMA.

IDENTITY IS DECLARED. PARTICIPATION IS CONSENSUAL. CONTRIBUTIONS ARE ATTRIBUTED.
EVIDENCE IS INDEPENDENTLY VERIFIED. HISTORY IS APPEND-ONLY.
EVOLUTION DOES NOT ERASE PROVENANCE.

NEXUS coordinates. ADAM verifies. ANIMA preserves. GAIA unifies.

## 1. Purpose

NDTF gives a repository and compatible runtimes a stable, versioned Totem reference. A participant can retrieve the same protocol and trust-policy version from the project regardless of device or session. Implementations may exchange signed attestations and continuity receipts under that shared contract.

A repository preserves the protocol, schemas, policy, and reviewed source history. It is **not by itself a live memory service**. Runtime memory requires an explicitly configured store or service that retrieves and verifies receipts. Merely viewing a repository does not enroll a visitor, identify them, or cause another AI system to remember them.

## 2. Identity and participation

- **Project identity:** the stable repository/protocol identifier in the federation manifest.
- **Participant identity:** a self-declared identifier bound to a public-key identifier. It is not inferred from browser fingerprints, IP addresses, cookies, or device telemetry.
- **Visitor:** anonymous, read-only by default. No identity is created by viewing or fetching public files.
- **Participant:** an entity that explicitly opts in, accepts a stated scope and retention policy, and proves control of a registered signing key.
- **Agent:** a software participant with its own declared identity and key. It does not inherit a human's identity or consent.

Credentials are revocable. Key rotation creates a new key binding with a provenance receipt; it does not rewrite earlier history. Never commit private keys, bearer tokens, visitor identifiers, or private conversation contents.

## 3. Totem planes

| Plane | Responsibility |
| --- | --- |
| ANCHOR | Stable project/protocol identity and declared node capabilities |
| BEHAVIOR | Explicitly supplied, privacy-filtered operational observations |
| MEMORY | Versioned receipts and links to authorized continuity stores |
| RECURSION | Duplicate/replay and repeated-event detection |
| PROOF | Canonical serialization, hashes, signatures, sequence and chain checks |
| SENTINEL | Policy enforcement, audit outcomes, and verification status |

These planes are logical roles, not claims that six independent services are running.

## 4. Receipt model

A receipt records: protocol version, project ID, sequence, prior receipt hash, timestamp, actor ID, key ID, event type, declared participation scope, consent grant reference, payload digest, and receipt hash. An optional detached signature authenticates the receipt hash.

Canonical JSON is UTF-8 JSON with sorted keys, compact separators, and non-ASCII characters preserved. The receipt hash is SHA-256 over the canonical receipt body excluding `receipt_hash` and `signature`. Signatures are over the lowercase hexadecimal receipt hash. Signature algorithms and key custody are deployment policy; the reference implementation accepts a verifier callback rather than pretending the Python standard library provides a public-key signature system.

A valid hash chain establishes tamper evidence relative to a trusted starting point. It does not establish who authored a receipt unless signatures are verified, nor does it prove that an event is true. External witnesses/checkpoints and independent key custody are needed for stronger assurance.

## 5. Verification gates

ADAM evaluates each proposed transition:

1. **Observe** — collect only the declared evidence.
2. **Propose** — create a candidate receipt without promoting it.
3. **Validate** — check schema, consent scope, sequence, previous hash, digest, and signature where required.
4. **Promote** — append only after validation and policy approval.

Verification results must distinguish:
- `HASH_CHAIN_VALID`: structure and hashes are internally consistent.
- `SIGNATURES_VALID`: signatures were checked with a trusted verifier.
- `CONSENT_VALID`: the referenced consent grant is known and covers this action.
- `WITNESSED`: an independent checkpoint has been verified.
- `PRODUCTION_VERIFIED`: only when all deployment-required gates have actual evidence.

A hash-only pass must never be labeled authenticated or production-verified.

## 6. Continuity and memory

The repository stores the public contract and reviewed implementation. A deployment may store private or restricted event payloads in a separately secured continuity service; receipts should contain a payload digest and opaque reference, not raw personal data. Retrieval must re-check authorization and consent at read time. Retention, deletion, and revocation rules apply to payload stores even when public integrity receipts remain.

ANIMA preserves provenance and the fact that a record was retracted or access-restricted; it does not require retaining sensitive payload content forever. “Append-only” applies to the audit history, not to indefinite retention of personal data.

## 7. Federation exchange

Peers exchange:
- the manifest and supported protocol versions;
- participant public-key bindings and revocation state;
- receipt batches or trusted checkpoint references;
- verification outcomes with verifier identity, policy version, and evidence references.

Peers must reject unsupported protocol versions, unknown/revoked keys, duplicate sequence numbers, invalid chain links, out-of-scope consent, and replayed receipts. Federation is opt-in and scoped; no global visitor tracking or silent cross-site identity correlation is permitted.

## 8. Threat boundaries

NDTF does not, by itself, prevent compromised signing keys, dishonest event claims, malicious maintainers, compromised runtime hosts, denial of service, or a coordinated rewrite of all copies of a ledger. Use independent witnesses, protected key custody, least privilege, backups, and reproducible verification. Git history is useful provenance, not an independent immutable ledger.

## 9. Reference implementation

`reference.py` implements canonicalization, receipt hashing, receipt creation, and sequential hash-chain verification. Public-key signature verification and consent-grant resolution are explicit callbacks/policy integrations and are not silently simulated. Unit tests cover hash and chain behavior only.

## 10. Architecture mapping

- **GAIA:** unified architecture and project-level context.
- **NEXUS:** federation coordination and protocol discovery.
- **ADAM:** independent proof gates and state-transition validation.
- **ANIMA:** historical continuity and provenance preservation.
- **Totem:** shared integrity reference carried by the repository and verified by participating runtimes.

The past is preserved. One history. Many possibilities. One ANIMA.
