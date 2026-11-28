import copy
import importlib.util
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("validate_backlog", ROOT / "tools" / "validate_backlog.py")
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class BacklogContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "backlog" / "tasks.json").read_text(encoding="utf-8"))

    def test_current_ledger_is_valid(self):
        self.assertEqual(validator.validate(self.data), [])
        self.assertEqual(validator.csv_text(self.data["tasks"]), (ROOT / "backlog" / "tasks.csv").read_text(encoding="utf-8"))

    def test_duplicate_ids_are_rejected(self):
        data = copy.deepcopy(self.data)
        data["tasks"].append(copy.deepcopy(data["tasks"][0]))
        self.assertTrue(any("duplicate task id" in e for e in validator.validate(data)))

    def test_unknown_dependencies_are_rejected(self):
        data = copy.deepcopy(self.data)
        data["tasks"][0]["dependencies"] = ["NOPE-999"]
        self.assertTrue(any("unknown dependency" in e for e in validator.validate(data)))

    def test_ready_task_requires_done_dependencies(self):
        data = copy.deepcopy(self.data)
        data["tasks"][1]["status"] = "READY"
        self.assertTrue(any("READY dependency" in e for e in validator.validate(data)))

    def test_malformed_task_ids_are_rejected(self):
        data = copy.deepcopy(self.data)
        data["tasks"][0]["id"] = "bad-id"
        self.assertTrue(any("WORKSTREAM-NNN" in e for e in validator.validate(data)))

    def test_verified_tasks_require_evidence(self):
        data = copy.deepcopy(self.data)
        data["tasks"][0]["status"] = "VERIFIED"
        self.assertTrue(any("VERIFIED requires linked evidence" in e for e in validator.validate(data)))

    def test_cycles_are_rejected(self):
        data = copy.deepcopy(self.data)
        data["tasks"][0]["dependencies"] = ["GOV-002"]
        self.assertTrue(any("dependency cycle" in e for e in validator.validate(data)))

    def test_done_requires_evidence(self):
        data = copy.deepcopy(self.data)
        data["tasks"][0]["status"] = "DONE"
        self.assertTrue(any("DONE requires linked evidence" in e for e in validator.validate(data)))


if __name__ == "__main__":
    unittest.main()
