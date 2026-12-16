import unittest

from federation.totem.reference import build_receipt, verify_chain


class TotemFederationTests(unittest.TestCase):
    def make_chain(self):
        first = build_receipt(
            project_id="github.com/machackabook/ideal-enigma",
            sequence=1, previous_hash=None, actor_id="agent:example",
            key_id="key:example", event_type="observation",
            participation_scope="project:read-write",
            consent_grant_id="consent:test", payload={"result": "ok"},
            timestamp="2026-12-16T00:00:00Z",
        )
        second = build_receipt(
            project_id="github.com/machackabook/ideal-enigma",
            sequence=2, previous_hash=first["receipt_hash"],
            actor_id="agent:example", key_id="key:example",
            event_type="proposal", participation_scope="project:read-write",
            consent_grant_id="consent:test", payload={"change": "candidate"},
            timestamp="2026-12-16T00:00:01Z",
        )
        return [first, second]

    def test_valid_hash_chain(self):
        result = verify_chain(self.make_chain())
        self.assertTrue(result["valid"])
        self.assertEqual(result["status"], "HASH_CHAIN_VALID")
        self.assertEqual(result["count"], 2)

    def test_tampered_payload_digest_is_detected(self):
        chain = self.make_chain()
        chain[1]["payload_digest"] = "0" * 64
        result = verify_chain(chain)
        self.assertFalse(result["valid"])
        self.assertEqual(result["status"], "HASH_MISMATCH")

    def test_broken_previous_hash_is_detected(self):
        chain = self.make_chain()
        chain[1]["previous_hash"] = "f" * 64
        chain[1]["receipt_hash"] = __import__(
            "federation.totem.reference", fromlist=["receipt_hash"]
        ).receipt_hash(chain[1])
        result = verify_chain(chain)
        self.assertFalse(result["valid"])
        self.assertEqual(result["status"], "BROKEN_CHAIN")

    def test_authenticated_mode_requires_signature_verifier(self):
        chain = self.make_chain()
        result = verify_chain(chain, require_signatures=True)
        self.assertFalse(result["valid"])
        self.assertEqual(result["status"], "MISSING_SIGNATURE")

    def test_receipt_requires_consent_reference(self):
        with self.assertRaises(ValueError):
            build_receipt(
                project_id="project", sequence=1, previous_hash=None,
                actor_id="actor", key_id="key", event_type="event",
                participation_scope="scope", consent_grant_id="",
                payload={},
            )


if __name__ == "__main__":
    unittest.main()
