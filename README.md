

## NEXUS Distributed Totem Federation (NDTF)

The project now carries a versioned, repository-level Totem integrity protocol. It defines opt-in participant identity, consent-scoped participation, portable continuity receipts, independent ADAM verification gates, and ANIMA provenance continuity. Visitors remain anonymous and read-only unless they explicitly enroll; repository visibility does not silently create identity or cross-site memory.

- [NDTF specification](./federation/totem/SPECIFICATION.md)
- [Federation manifest](./federation/totem/manifest.json)
- [Participant identity schema](./federation/totem/identity.schema.json)
- [Continuity receipt schema](./federation/totem/receipt.schema.json)
- [Python reference verifier](./federation/totem/reference.py)
- [Reference tests](./tests/test_totem_federation.py)

The reference implementation verifies canonical SHA-256 receipt chains. Public-key signature verification, consent-grant resolution, external witnessing, and a durable runtime memory service remain explicit deployment integrations; a hash-chain pass alone is not authentication or production verification.
