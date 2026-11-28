import datetime as dt
import unittest

from tools.phase_gate import GateError, validate_manifest


NOW = dt.datetime(2026, 11, 27, 12, 0, tzinfo=dt.timezone.utc)


def base_manifest():
    return {
        "schema_version": "1.0",
        "phase_id": "PHASE-TEST-001",
        "commit_sha": "a" * 40,
        "diff": {"files": ["src/example.py"], "reviewed": True},
        "proof": {
            "command": "python -m unittest",
            "exit_code": 0,
            "observations": [{"name": "tests_passed", "value": 7, "unit": "tests", "source": "captured-test-output"}],
        },
        "test_ledger": {
            "namespace": "test-only",
            "synthetic": True,
            "production_consumers": [],
            "artifact": "artifacts/test-ledger.json",
        },
        "mining": {"required": False, "input_mode": "not_applicable"},
    }


def live_registry():
    return {
        "provider": "approved-registry",
        "record_id": "registry-record-001",
        "record_version": "7",
        "key_id": "registry-key-2026",
        "signature": "detached-signature-evidence",
        "content_sha256": "b" * 64,
        "issued_at": "2026-11-27T10:00:00Z",
        "expires_at": "2026-11-27T13:00:00Z",
        "signature_verified": True,
        "revocation_checked": True,
        "source_evidence": "artifacts/registry-response.json",
    }


class PhaseGateTests(unittest.TestCase):
    def test_non_mining_phase_requires_explicit_not_applicable(self):
        result = validate_manifest(base_manifest(), NOW)
        self.assertEqual(result["gate"], "MANIFEST_VALID")
        self.assertFalse(result["mining_required"])

    def test_live_registry_phase_validates_provenance_claims(self):
        data = base_manifest()
        data["mining"] = {
            "required": True,
            "input_mode": "live_registry",
            "fallback_enabled": False,
            "simulation_enabled": False,
            "mock_input_enabled": False,
            "registry": live_registry(),
        }
        result = validate_manifest(data, NOW)
        self.assertTrue(result["mining_required"])

    def test_mock_mining_input_is_denied(self):
        data = base_manifest()
        data["mining"] = {
            "required": True,
            "input_mode": "mock",
            "fallback_enabled": False,
            "simulation_enabled": True,
            "mock_input_enabled": True,
            "registry": live_registry(),
        }
        with self.assertRaises(GateError):
            validate_manifest(data, NOW)

    def test_expired_registry_record_is_denied(self):
        data = base_manifest()
        registry = live_registry()
        registry["expires_at"] = "2026-11-27T11:59:59Z"
        data["mining"] = {
            "required": True,
            "input_mode": "live_registry",
            "fallback_enabled": False,
            "simulation_enabled": False,
            "mock_input_enabled": False,
            "registry": registry,
        }
        with self.assertRaisesRegex(GateError, "expired"):
            validate_manifest(data, NOW)

    def test_unverified_signature_is_denied(self):
        data = base_manifest()
        registry = live_registry()
        registry["signature_verified"] = False
        data["mining"] = {
            "required": True,
            "input_mode": "live_registry",
            "fallback_enabled": False,
            "simulation_enabled": False,
            "mock_input_enabled": False,
            "registry": registry,
        }
        with self.assertRaisesRegex(GateError, "signature"):
            validate_manifest(data, NOW)

    def test_missing_observations_is_denied(self):
        data = base_manifest()
        data["proof"]["observations"] = []
        with self.assertRaisesRegex(GateError, "observations"):
            validate_manifest(data, NOW)

    def test_test_ledger_cannot_have_production_consumers(self):
        data = base_manifest()
        data["test_ledger"]["production_consumers"] = ["miner"]
        with self.assertRaisesRegex(GateError, "zero production consumers"):
            validate_manifest(data, NOW)


if __name__ == "__main__":
    unittest.main()
