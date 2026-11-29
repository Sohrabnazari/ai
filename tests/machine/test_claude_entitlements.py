import json
import subprocess
import sys
import unittest
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import claude_entitlements as ent

FIXTURE = json.loads((ROOT / "registry/claude-account-entitlement.example.json").read_text())

class ClaudeEntitlementTests(unittest.TestCase):
    def test_synthetic_fixture_validates(self):
        ent.validate(FIXTURE)

    def test_verified_plan_is_reported_without_inventing_quota(self):
        result = ent.evaluate(FIXTURE, datetime(2026, 11, 30, tzinfo=timezone.utc))
        self.assertEqual(result["plan"], "max_20x")
        self.assertEqual(result["routing_profile"], "plan_aware")
        self.assertEqual(result["usage_quota"], "not_inferred_from_plan")
        self.assertFalse(result["account_switching"])

    def test_unknown_plan_falls_back_to_baseline(self):
        item = deepcopy(FIXTURE)
        item["plan"] = "unknown"
        item["plan_source"] = "unknown"
        item["plan_confidence"] = "unknown"
        result = ent.evaluate(item, datetime(2026, 11, 30, tzinfo=timezone.utc))
        self.assertEqual(result["routing_profile"], "baseline_only")

    def test_expired_snapshot_falls_back_to_baseline(self):
        result = ent.evaluate(FIXTURE, datetime(2026, 12, 7, tzinfo=timezone.utc))
        self.assertTrue(result["snapshot_stale"])
        self.assertEqual(result["plan"], "unknown")

    def test_model_capability_requires_p6_evidence(self):
        item = deepcopy(FIXTURE)
        item["capabilities"][1]["evidence_source"] = "operator_confirmed_account_settings"
        with self.assertRaises(ent.EntitlementError):
            ent.validate(item)

    def test_plan_does_not_imply_agent_teams_or_model_access(self):
        result = ent.evaluate(FIXTURE, datetime(2026, 11, 30, tzinfo=timezone.utc))
        self.assertEqual(result["capabilities"]["agent-teams"], "disabled_or_unverified")
        self.assertEqual(result["capabilities"]["model:opus"], "enabled")

    def test_account_identifiers_and_secrets_are_rejected(self):
        item = deepcopy(FIXTURE)
        item["account_email"] = "person@example.invalid"
        with self.assertRaises(ent.EntitlementError):
            ent.validate(item)

    def test_unknown_evidence_cannot_enable_capability(self):
        item = deepcopy(FIXTURE)
        item["capabilities"][0]["evidence_source"] = "unknown"
        with self.assertRaises(ent.EntitlementError):
            ent.validate(item)

    def test_duplicate_capability_is_rejected(self):
        item = deepcopy(FIXTURE)
        item["capabilities"].append(deepcopy(item["capabilities"][0]))
        with self.assertRaises(ent.EntitlementError):
            ent.validate(item)

    def test_cli_validate(self):
        proc = subprocess.run([sys.executable, str(ROOT / "tools/claude_entitlements.py"), "validate", str(ROOT / "registry/claude-account-entitlement.example.json")], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)

if __name__ == "__main__":
    unittest.main()
