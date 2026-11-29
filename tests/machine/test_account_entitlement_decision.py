#!/usr/bin/env python3
import copy
import importlib.util
import json
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "account_entitlement_decision", ROOT / "tools/account_entitlement_decision.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

NOW = datetime(2026, 11, 29, 10, 10, tzinfo=timezone.utc)


def load_repo_json(path):
    with (ROOT / path).open(encoding="utf-8") as handle:
        return json.load(handle)


def fixture(name):
    return load_repo_json("tests/platform/fixtures/" + name)


class AccountEntitlementDecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_repo_json("registry/claude-plan-entitlements.json")
        cls.policy = load_repo_json("registry/account-entitlement-routing-policy.json")
        cls.max_snapshot = fixture("claude-account-entitlement-max.example.json")
        cls.ultra_snapshot = fixture("claude-account-entitlement-ultra.example.json")

    def evaluate(self, snapshot=None, model="sonnet"):
        return MODULE.evaluate(
            copy.deepcopy(snapshot or self.max_snapshot), model, NOW, self.catalog, self.policy
        )

    def test_synthetic_decision_matches_versioned_fixture(self):
        expected = load_repo_json("tests/platform/fixtures/account-entitlement-decision.example.json")
        self.assertEqual(self.evaluate(), expected)

    def test_decision_schema_keeps_dispatch_concurrency_at_one(self):
        schema = load_repo_json("schemas/account-entitlement-decision.schema.json")
        self.assertEqual(schema["properties"]["max_concurrent_sessions"]["maximum"], 1)
        self.assertIn("capacity_owner", schema["required"])

    def test_verified_max_subscription_and_model_is_eligible(self):
        result = self.evaluate()
        self.assertEqual(result["decision"], "eligible")
        self.assertEqual(result["workload_band"], "balanced")
        self.assertFalse(result["api_fallback_allowed"])

    def test_free_plan_is_not_subscription_eligible(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = "free"
        self.assertEqual(self.evaluate(snapshot)["decision"], "blocked")

    def test_unknown_plan_requires_human(self):
        snapshot = fixture("claude-account-entitlement-unknown.example.json")
        self.assertEqual(self.evaluate(snapshot)["decision"], "needs_human")

    def test_plan_tier_does_not_grant_unobserved_model_access(self):
        result = self.evaluate(model="opus")
        self.assertEqual(result["decision"], "eligible")
        self.assertEqual(self.evaluate(model="not-in-runtime")["decision"], "blocked")

    def test_api_key_environment_blocks_subscription_dispatch(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["api_key_env_present"] = True
        self.assertEqual(self.evaluate(snapshot)["decision"], "blocked")

    def test_api_billing_is_not_a_subscription_fallback(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["auth_method"] = "api_key"
        self.assertEqual(self.evaluate(snapshot)["decision"], "blocked")

    def test_stale_authentication_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["authentication_observed_at"] = "2026-11-29T08:00:00Z"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["authentication_evidence_stale_or_missing"])

    def test_unverified_plan_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_evidence"]["state"] = "unverified"
        self.assertEqual(self.evaluate(snapshot)["decision"], "needs_human")

    def test_stale_plan_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_evidence"]["observed_at"] = "2026-11-20T10:00:00Z"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["plan_evidence_stale"])

    def test_stale_model_observation_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["models_observed_at"] = "2026-11-28T00:00:00Z"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["model_evidence_stale_or_missing"])

    def test_unknown_or_estimated_usage_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["usage_evidence"]["confidence"] = "estimated"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["usage_not_authoritative"])

    def test_stale_usage_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["usage_observed_at"] = "2026-11-29T09:00:00Z"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["usage_evidence_stale_or_missing"])

    def test_near_limit_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["usage_state"] = "near_limit"
        self.assertEqual(self.evaluate(snapshot)["decision"], "needs_human")

    def test_limit_reached_pauses_only_with_fresh_authoritative_usage(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["usage_state"] = "limit_reached"
        self.assertEqual(self.evaluate(snapshot)["decision"], "paused")

    def test_unverified_limit_signal_requires_human_instead_of_pausing_as_fact(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["usage_state"] = "limit_reached"
        snapshot["usage_evidence"]["confidence"] = "estimated"
        self.assertEqual(self.evaluate(snapshot)["decision"], "needs_human")

    def test_separately_billed_plan_is_not_subscription_eligible(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = "enterprise_usage_based"
        self.assertEqual(self.evaluate(snapshot)["decision"], "blocked")

    def test_verified_ultra_uses_weekly_window(self):
        result = self.evaluate(self.ultra_snapshot, "opus")
        self.assertEqual(result["decision"], "eligible")
        self.assertEqual(result["effective_usage_window"], "weekly_only")

    def test_unverified_ultra_keeps_conservative_session_window(self):
        snapshot = copy.deepcopy(self.ultra_snapshot)
        snapshot["ultra_verification"] = "unverified"
        result = self.evaluate(snapshot, "opus")
        self.assertEqual(result["effective_usage_window"], "five_hour_and_weekly")

    def test_fable_is_not_assumed_included_for_pro(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = "pro"
        snapshot["available_model_aliases"].append("fable")
        self.assertEqual(self.evaluate(snapshot, "fable")["decision"], "needs_human")

    def test_decision_contains_no_account_identity_or_credentials(self):
        result = self.evaluate()
        serialized = json.dumps(result).lower()
        for forbidden in ("email", "account_id", "access_token", "api_key", "cookie"):
            self.assertNotIn(forbidden, serialized)


    def test_unverified_authentication_state_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["authentication_state"] = "unverified"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["authentication_not_verified"])

    def test_expired_authentication_blocks_dispatch(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["authentication_state"] = "expired"
        self.assertEqual(self.evaluate(snapshot)["decision"], "blocked")

    def test_expired_subscription_blocks_dispatch(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["subscription_status"] = "expired"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["subscription_not_active"])

    def test_unknown_subscription_status_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["subscription_status"] = "unknown"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["subscription_status_unknown"])

    def test_manual_plan_confirmation_does_not_authorize_automatic_dispatch(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_evidence"]["source"] = "manual_confirmation"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["plan_evidence_source_not_authoritative"])

    def test_team_tier_requires_team_admin_plan_evidence(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = "team_premium"
        snapshot["plan_evidence"]["source"] = "claude_settings_billing"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["team_admin_evidence_required"])

    def test_enterprise_seat_is_not_subscription_allowance(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = "enterprise_seat"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["separately_billed_plan_not_allowed"])

    def test_premium_tier_never_increases_dispatch_concurrency(self):
        for snapshot in (self.max_snapshot, self.ultra_snapshot):
            with self.subTest(tier=snapshot["plan_tier"]):
                self.assertEqual(self.evaluate(snapshot)["max_concurrent_sessions"], 1)

    def test_fable_requires_separate_usage_evidence(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["available_model_aliases"].append("fable")
        result = self.evaluate(snapshot, "fable")
        self.assertEqual(result["reason_codes"], ["separate_fable_usage_evidence_required"])

    def test_decision_declares_capacity_policy_owner(self):
        result = self.evaluate()
        self.assertEqual(result["capacity_owner"], "phase-13-account-capacity")


if __name__ == "__main__":
    unittest.main()
