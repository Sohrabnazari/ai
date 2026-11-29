#!/usr/bin/env python3
"""Unit tests for the Workspace Manager evidence validator."""

import copy
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = ROOT / "tests" / "platform" / "validate_workspace_manager_conformance.py"
FIXTURE_PATH = ROOT / "tests" / "platform" / "fixtures" / "workspace-manager-conformance.example.json"
spec = importlib.util.spec_from_file_location("workspace_manager_validator", MODULE_PATH)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)
fixture = validator.load_json(FIXTURE_PATH)


class WorkspaceManagerEvidenceTests(unittest.TestCase):
    def test_not_run_fixture_is_valid_and_does_not_claim_runtime_evidence(self):
        validator.validate_evidence(fixture)
        self.assertEqual({record["status"] for record in fixture["records"]}, {"not_run"})

    def test_duplicate_scenario_is_rejected(self):
        document = copy.deepcopy(fixture)
        document["records"].append(copy.deepcopy(document["records"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validator.validate_evidence(document)

    def test_missing_scenario_is_rejected(self):
        document = copy.deepcopy(fixture)
        document["records"].pop()
        with self.assertRaisesRegex(ValueError, "missing scenarios"):
            validator.validate_evidence(document)

    def test_passed_record_requires_evidence_reference(self):
        document = copy.deepcopy(fixture)
        document["records"][0]["status"] = "passed"
        with self.assertRaisesRegex(ValueError, "evidence reference"):
            validator.validate_evidence(document)

    def test_require_passed_rejects_unexecuted_fixture(self):
        with self.assertRaisesRegex(ValueError, "requires every scenario to pass"):
            validator.validate_evidence(fixture, require_passed=True)

    def test_dirty_workspace_cannot_be_reported_as_passed_if_removed(self):
        document = copy.deepcopy(fixture)
        record = next(item for item in document["records"] if item["scenario"] == "dirty_workspace_preservation")
        record["status"] = "passed"
        record["evidence_refs"] = ["evidence://synthetic/test"]
        record["observed"] = {"dirty_before_cleanup": True, "preserved": False}
        with self.assertRaisesRegex(ValueError, "not proven preserved"):
            validator.validate_evidence(document)


if __name__ == "__main__":
    unittest.main()
