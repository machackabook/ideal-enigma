import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from tools.ccpp_verify import canonical, verify


class CCPPVerifyTests(unittest.TestCase):
    def make_record(self, sequence, previous, event):
        body = {"schema": "CRYPTIC-CCPP-LEDGER/1", "sequence": sequence,
                "previous_hash": previous, "event": event}
        return {**body, "record_hash": hashlib.sha256(canonical(body)).hexdigest()}

    def test_verifies_canonical_ccpp_chain(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ccpp.jsonl"
            first = self.make_record(0, "0" * 64, {"action": "ingest"})
            second = self.make_record(1, first["record_hash"], {"action": "verify"})
            path.write_bytes(b"\n".join(canonical(row) for row in (first, second)) + b"\n")
            self.assertTrue(verify(path)["valid"])
            self.assertEqual(verify(path)["records"], 2)

    def test_detects_tampered_event(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ccpp.jsonl"
            row = self.make_record(0, "0" * 64, {"action": "ingest"})
            row["event"]["action"] = "rewrite"
            path.write_bytes(canonical(row) + b"\n")
            self.assertFalse(verify(path)["valid"])

    def test_rejects_mining_receipt_without_authorization(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ccpp.jsonl"
            row = self.make_record(0, "0" * 64, {
                "schema": "CRYPTIC-CCPP-MINING-ADMISSION/1",
                "consent_granted": True, "authorized": False,
                "receipt_verified": True,
            })
            path.write_bytes(canonical(row) + b"\n")
            self.assertFalse(verify(path)["valid"])


    def test_missing_ledger_is_not_a_valid_empty_receipt(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertFalse(verify(Path(temp) / "missing.jsonl")["valid"])

    def test_vault_receipt_requires_matching_ciphertext_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            vault = root / "vault"
            vault.mkdir()
            envelope = {"schema": "CRYPTIC-CCPP-ENVELOPE/1",
                        "object_id": "object-1", "segments": [{"index": 0}]}
            raw_object = canonical(envelope)
            (vault / "object-1.ccpp.json").write_bytes(raw_object)
            event = {
                "schema": "CRYPTIC-CCPP-INGESTION-OBJECT/1",
                "consent_granted": True, "authorized": True,
                "object_id": "object-1", "object_path": "object-1.ccpp.json",
                "object_sha256": hashlib.sha256(raw_object).hexdigest(),
            }
            row = self.make_record(0, "0" * 64, event)
            ledger = root / "ccpp.jsonl"
            ledger.write_bytes(canonical(row) + b"\n")
            self.assertTrue(verify(ledger, vault)["valid"])
            (vault / "object-1.ccpp.json").write_bytes(b"tampered")
            self.assertFalse(verify(ledger, vault)["valid"])



if __name__ == "__main__":
    unittest.main()
