#!/usr/bin/env python3
"""Contract tests for the canonical PR98 -> PR93/PR97 P8 projection."""
import copy
import importlib.util
import json
import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys_path = str(ROOT / "tools")
import sys
if sys_path not in sys.path:
    sys.path.insert(0, sys_path)

import account_entitlements
import p8_entitlement_projection as projection

INVENTORY = json.loads((ROOT / "registry/provider-account-inventory.example.json").read_text(encoding="utf-8"))
CLAUDE_EVIDENCE = json.loads(
    (ROOT / "tests/platform/fixtures/claude-account-entitlement-projection.example.json").read_text(encoding="utf-8")
)
NOW = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)


class P8EntitlementProjectionTests(unittest.TestCase):
    def test_claude_inventory_and_feature_evidence_project_to_p8_contract(self):
        snapshot = projection.project_snapshot(
            copy.deepcopy(INVENTORY), "acct_claude-primary", copy.deepcopy(CLAUDE_EVIDENCE), now=NOW
        )
        account_entitlements.validate_snapshot(snapshot)
        self.assertEqual(snapshot["provider"], "claude_code")
        self.assertEqual(snapshot["plan"]["tier"], "max")
        self.assertEqual(snapshot["plan"]["status"], "unknown")
        self.assertEqual(snapshot["billing_mode"], "subscription")
        self.assertEqual(snapshot["authentication"]["method"], "native_subscription")
        self.assertEqual(snapshot["authentication"]["state"], "authenticated")
        self.assertEqual(snapshot["usage"], {"state": "unknown", "source": "unknown", "confidence": "unknown"})
        model = next(x for x in snapshot["capabilities"] if x["key"] == "model_access")
        self.assertEqual(model["value"], "model-family-a")
        self.assertEqual(model["state"], "available")
        cloud = next(x for x in snapshot["capabilities"] if x.get("value") == "cloud_sessions")
        self.assertEqual(cloud["state"], "available")
        teams = next(x for x in snapshot["capabilities"] if x.get("value") == "agent_teams")
        self.assertEqual(teams["state"], "unavailable")
        encoded = json.dumps(snapshot)
        self.assertNotIn("Synthetic Claude Max account", encoded)
        self.assertNotIn("account_ref_sha256", encoded)
        self.assertNotIn("remaining_percent", encoded)

    def test_inventory_usage_is_never_copied_into_p8_snapshot(self):
        inventory = copy.deepcopy(INVENTORY)
        inventory["accounts"][0]["usage"] = {
            "state": "available",
            "confidence": "authoritative",
            "source": "official_account_portal",
            "observed_at": "2026-11-29T11:00:00Z",
            "remaining_percent": 97,
        }
        snapshot = projection.project_snapshot(inventory, "acct_claude-primary", now=NOW)
        self.assertEqual(snapshot["usage"]["state"], "unknown")
        self.assertNotIn("remaining_percent", snapshot["usage"])

    def test_free_provider_account_is_preserved_as_free_not_paid_subscription(self):
        snapshot = projection.project_snapshot(copy.deepcopy(INVENTORY), "acct_chatgpt-personal", now=NOW)
        account_entitlements.validate_snapshot(snapshot)
        self.assertEqual(snapshot["provider"], "openai")
        self.assertEqual(snapshot["billing_mode"], "free")
        self.assertEqual(snapshot["plan"]["tier"], "free")
        self.assertEqual(snapshot["authentication"]["method"], "unknown")
        self.assertEqual(snapshot["usage"]["state"], "unknown")

    def test_missing_or_mismatched_account_digest_blocks_join(self):
        evidence = copy.deepcopy(CLAUDE_EVIDENCE)
        evidence["account_ref_sha256"] = None
        with self.assertRaises(projection.ProjectionError):
            projection.project_snapshot(copy.deepcopy(INVENTORY), "acct_claude-primary", evidence, now=NOW)
        evidence["account_ref_sha256"] = "0" * 64
        with self.assertRaises(projection.ProjectionError):
            projection.project_snapshot(copy.deepcopy(INVENTORY), "acct_claude-primary", evidence, now=NOW)

    def test_plan_tier_conflict_blocks_join(self):
        evidence = copy.deepcopy(CLAUDE_EVIDENCE)
        evidence["plan_tier"] = "pro"
        with self.assertRaisesRegex(projection.ProjectionError, "plan evidence conflicts"):
            projection.project_snapshot(copy.deepcopy(INVENTORY), "acct_claude-primary", evidence, now=NOW)

    def test_account_mode_billing_conflict_blocks_join(self):
        evidence = copy.deepcopy(CLAUDE_EVIDENCE)
        evidence["account_mode"] = "api_key"
        with self.assertRaisesRegex(projection.ProjectionError, "billing mode"):
            projection.project_snapshot(copy.deepcopy(INVENTORY), "acct_claude-primary", evidence, now=NOW)

    def test_expired_claude_feature_evidence_is_not_projected_as_available(self):
        evidence = copy.deepcopy(CLAUDE_EVIDENCE)
        cloud = next(x for x in evidence["capabilities"] if x["name"] == "cloud_sessions")
        cloud["observed_at"] = "2020-01-01T00:00:00Z"
        cloud["expires_at"] = "2020-01-02T00:00:00Z"
        snapshot = projection.project_snapshot(copy.deepcopy(INVENTORY), "acct_claude-primary", evidence, now=NOW)
        capability = next(x for x in snapshot["capabilities"] if x.get("value") == "cloud_sessions")
        self.assertEqual(capability["state"], "unknown")
        self.assertEqual(capability["confidence"], "unknown")

    def test_unmapped_future_claude_features_are_ignored(self):
        evidence = copy.deepcopy(CLAUDE_EVIDENCE)
        evidence["capabilities"].append({
            "name": "future_feature",
            "state": "eligible",
            "evidence_source": "claude_code_status",
            "observed_at": "2026-11-29T11:10:00Z",
            "expires_at": None,
            "verified": True,
        })
        snapshot = projection.project_snapshot(copy.deepcopy(INVENTORY), "acct_claude-primary", evidence, now=NOW)
        self.assertFalse(any(x.get("value") == "future_feature" for x in snapshot["capabilities"]))

    def test_unknown_auth_method_cannot_become_subscription_eligible(self):
        snapshot = projection.project_snapshot(copy.deepcopy(INVENTORY), "acct_claude-primary", now=NOW)
        self.assertEqual(snapshot["authentication"]["method"], "unknown")
        self.assertEqual(
            account_entitlements.evaluate_subscription_eligibility(snapshot, "model-family-a", NOW),
            "ineligible_authentication_method_unknown",
        )

    def test_alias_digest_is_deterministic_and_opaque(self):
        self.assertEqual(
            projection.account_ref_digest("acct_claude-primary"),
            "8bc52b344688f92d1bb06124c0ea46b6341173c98acbe9b14b698ae76eb4683a",
        )
        self.assertNotIn("claude-primary", projection.account_ref_digest("acct_claude-primary"))

    def test_private_output_permissions_and_no_overwrite(self):
        snapshot = projection.project_snapshot(copy.deepcopy(INVENTORY), "acct_claude-primary", CLAUDE_EVIDENCE, now=NOW)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "private" / "snapshot.json"
            projection.write_private_snapshot(output, snapshot)
            self.assertTrue(output.exists())
            if os.name == "posix":
                self.assertEqual(output.parent.stat().st_mode & 0o777, 0o700)
                self.assertEqual(output.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(projection.ProjectionError):
                projection.write_private_snapshot(output, snapshot)

    def test_repository_output_path_is_refused(self):
        with self.assertRaises(projection.ProjectionError):
            projection.ensure_private_output(ROOT / ".private-p8-snapshot.json")

    def test_unknown_account_alias_is_rejected(self):
        with self.assertRaises(projection.ProjectionError):
            projection.project_snapshot(copy.deepcopy(INVENTORY), "acct_not-present", now=NOW)


if __name__ == "__main__":
    unittest.main()
