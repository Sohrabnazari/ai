#!/usr/bin/env python3
"""Regression tests for offline-first provider account entitlements."""
import importlib.util, json, unittest
from datetime import datetime
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("account_entitlements", ROOT / "tools/account_entitlements.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
NOW = datetime.fromisoformat("2026-11-29T17:05:00+00:00")
def fixture(name):
    return json.loads((ROOT / "tests/platform/fixtures" / name).read_text(encoding="utf-8"))

class AccountEntitlementTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = fixture("account-entitlements.example.json")
        self.task = fixture("account-routing-request.example.json")
        self.live = fixture("account-live-preflight.example.json")
    def test_lowest_sufficient_selects_lowest_tier_with_required_capability(self):
        result = MODULE.evaluate(self.snapshot, self.task, now=NOW)
        self.assertEqual(result["selected_account_alias"], "claude-premium")
        self.assertEqual(result["tier_rank"], 2)
        self.assertFalse(result["execution_allowed"])
    def test_highest_available_strategy_selects_highest_plan_tier(self):
        task = fixture("account-routing-request-highest.example.json")
        result = MODULE.evaluate(self.snapshot, task, now=NOW)
        self.assertEqual(result["selected_account_alias"], "claude-max")
        self.assertEqual(result["tier_rank"], 3)
    def test_plan_tier_does_not_grant_missing_capability(self):
        task = {"task_id":"premium-feature","provider_order":["claude-code"],"required_capabilities":["feature:not-in-snapshot"],"tier_strategy":"highest_available"}
        result = MODULE.evaluate(self.snapshot, task, now=NOW)
        self.assertEqual(result["decision"], "no_eligible_account")
    def test_offline_snapshot_never_authorizes_execution(self):
        result = MODULE.evaluate(self.snapshot, self.task, mode="execution", now=NOW)
        self.assertEqual(result["decision"], "needs_live_preflight")
        self.assertFalse(result["execution_allowed"])
    def test_fresh_authoritative_preflight_allows_dispatch_eligibility(self):
        result = MODULE.evaluate(self.snapshot, self.task, mode="execution", live_preflight=self.live, now=NOW)
        self.assertEqual(result["decision"], "eligible_for_dispatch")
        self.assertTrue(result["execution_allowed"])
        self.assertEqual(result["selected_account_alias"], "claude-premium")
    def test_unknown_usage_cannot_authorize_execution(self):
        live = json.loads(json.dumps(self.live))
        live["usage"] = {"state":"unknown","source":"unknown","confidence":"unknown","observed_at":"2026-11-29T17:04:00Z"}
        result = MODULE.evaluate(self.snapshot, self.task, mode="execution", live_preflight=live, now=NOW)
        self.assertEqual(result["decision"], "needs_human")
        self.assertFalse(result["execution_allowed"])
    def test_authoritative_usage_limit_pauses_run(self):
        live = json.loads(json.dumps(self.live))
        live["usage"] = {"state":"limit_reached","source":"official_account_api","confidence":"authoritative","observed_at":"2026-11-29T17:04:00Z"}
        result = MODULE.evaluate(self.snapshot, self.task, mode="execution", live_preflight=live, now=NOW)
        self.assertEqual(result["decision"], "pause")
        self.assertFalse(result["execution_allowed"])
    def test_stale_live_preflight_is_rejected(self):
        live = json.loads(json.dumps(self.live))
        live["checked_at"] = "2026-11-29T16:00:00Z"
        result = MODULE.evaluate(self.snapshot, self.task, mode="execution", live_preflight=live, now=NOW)
        self.assertEqual(result["decision"], "needs_human")
        self.assertIn("stale", result["reason"])
    def test_provider_preference_precedes_cross_provider_tier_rank(self):
        snapshot = json.loads(json.dumps(self.snapshot))
        second = json.loads(json.dumps(snapshot["accounts"][2]))
        second["account_alias"], second["provider"] = "grok-example-max", "grok"
        snapshot["accounts"].append(second)
        task = {"task_id":"provider-order","provider_order":["claude-code","grok"],"required_capabilities":["feature:advanced"],"tier_strategy":"highest_available"}
        result = MODULE.evaluate(snapshot, task, now=NOW)
        self.assertEqual(result["provider"], "claude-code")
    def test_sensitive_account_identifiers_are_rejected(self):
        snapshot = json.loads(json.dumps(self.snapshot))
        snapshot["accounts"][0]["email"] = "person@example.invalid"
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_snapshot(snapshot)
    def test_stale_snapshot_is_rejected_for_planning(self):
        snapshot = json.loads(json.dumps(self.snapshot))
        snapshot["generated_at"] = "2026-11-20T17:00:00Z"
        with self.assertRaises(MODULE.ContractError):
            MODULE.evaluate(snapshot, self.task, now=NOW)
    def test_subscription_api_transport_mismatch_is_rejected(self):
        snapshot = json.loads(json.dumps(self.snapshot))
        snapshot["accounts"][0]["transport"] = "api"
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_snapshot(snapshot)
if __name__ == "__main__":
    unittest.main()
