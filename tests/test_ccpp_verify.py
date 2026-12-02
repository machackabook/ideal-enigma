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
            path.write_text("\n".join(map(json.dumps, (first, second))) + "\n")
            self.assertTrue(verify(path)["valid"])
            self.assertEqual(verify(path)["records"], 2)

    def test_detects_tampered_event(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ccpp.jsonl"
            row = self.make_record(0, "0" * 64, {"action": "ingest"})
            row["event"]["action"] = "rewrite"
            path.write_text(json.dumps(row) + "\n")
            self.assertFalse(verify(path)["valid"])

    def test_rejects_mining_receipt_without_authorization(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ccpp.jsonl"
            row = self.make_record(0, "0" * 64, {
                "schema": "CRYPTIC-CCPP-MINING-ADMISSION/1",
                "consent_granted": True, "authorized": False,
                "receipt_verified": True,
            })
            path.write_text(json.dumps(row) + "\n")
            self.assertFalse(verify(path)["valid"])


if __name__ == "__main__":
    unittest.main()
