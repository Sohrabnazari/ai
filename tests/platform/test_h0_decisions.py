#!/usr/bin/env python3
"""Regression tests for H0 decision provenance and fail-closed defaults."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "validate_h0_decisions", ROOT / "tests/platform/validate_h0_decisions.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)
RECORD = json.loads((ROOT / "registry/h0-deployment-decisions.json").read_text())
SCHEMA = json.loads((ROOT / "schemas/h0-deployment-decisions.schema.json").read_text())


class H0DecisionTests(unittest.TestCase):
    def test_checked_in_decisions_are_valid(self):
        self.assertEqual(MODULE.validate(RECORD, SCHEMA), [])

    def test_approved_user_constraints_cannot_drift(self):
        value = json.loads(json.dumps(RECORD))
        value["approved_user_constraints"]["deployment_model"] = "public_saas"
        self.assertIn(
            "approved_user_constraints must preserve the four approved architecture decisions",
            MODULE.validate(value, SCHEMA),
        )

    def test_host_inventory_cannot_be_guessed(self):
        value = json.loads(json.dumps(RECORD))
        value["host_inventory"]["state"] = "verified"
        self.assertIn(
            "host inventory must remain unknown until collected and manually verified",
            MODULE.validate(value, SCHEMA),
        )

    def test_unresolved_identity_and_secret_choices_remain_explicit(self):
        value = json.loads(json.dumps(RECORD))
        value["unresolved_decisions"].remove("identity_provider_and_api_cli_authentication")
        self.assertIn(
            "required host, identity, secrets, provider, retention, recovery, and budget unknowns must remain explicit",
            MODULE.validate(value, SCHEMA),
        )

    def test_h1_cannot_be_authorized_by_documentation_only(self):
        value = json.loads(json.dumps(RECORD))
        value["h1_authorized"] = True
        self.assertIn(
            "H1 must remain blocked until H0 runtime evidence and owner approval",
            MODULE.validate(value, SCHEMA),
        )

    def test_unresolved_list_must_not_duplicate_entries(self):
        value = json.loads(json.dumps(RECORD))
        value["unresolved_decisions"].append(value["unresolved_decisions"][0])
        self.assertIn(
            "unresolved_decisions must be a unique list",
            MODULE.validate(value, SCHEMA),
        )


if __name__ == "__main__":
    unittest.main()
