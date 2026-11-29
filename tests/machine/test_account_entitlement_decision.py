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

    def test_expired_subscription_blocks_dispatch(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["subscription_status"] = "expired"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["subscription_not_active"])

    def test_unverified_authentication_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["authentication_state"] = "unverified"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["authentication_state_not_verified"])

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

    def test_manual_usage_observation_never_authorizes_dispatch(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["usage_evidence"]["confidence"] = "observed"
        snapshot["usage_evidence"]["capture_mode"] = "manual_observation"
        self.assertEqual(self.evaluate(snapshot)["decision"], "needs_human")
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["usage_not_authoritative"])

    def test_authoritative_label_on_manual_usage_is_still_rejected(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["usage_evidence"]["capture_mode"] = "manual_observation"
        self.assertEqual(self.evaluate(snapshot)["decision"], "needs_human")
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["usage_not_provider_native"])

    def test_enterprise_seat_usage_billing_is_not_subscription_allowance(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = "enterprise_seat"
        self.assertEqual(self.evaluate(snapshot)["decision"], "blocked")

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

    def test_team_fable_without_published_entitlement_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = "team_premium"
        snapshot["available_model_aliases"].append("fable")
        self.assertEqual(self.evaluate(snapshot, "fable")["decision"], "needs_human")

    def fable_snapshot(self, tier="max"):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = tier
        snapshot["available_model_aliases"].append("claude-fable-5-2")
        snapshot["fable_usage"] = {
            "state": "available",
            "observed_at": "2026-11-29T10:05:00Z",
            "evidence": {
                "confidence": "authoritative",
                "source": "claude_settings_usage",
                "capture_mode": "provider_native"
            }
        }
        if tier in {"team_standard", "team_premium"}:
            snapshot["plan_evidence"]["source"] = "team_admin"
        return snapshot

    def test_fable_5_2_max_requires_and_accepts_separate_usage_evidence(self):
        snapshot = self.fable_snapshot("max")
        snapshot.pop("fable_usage")
        result = self.evaluate(snapshot, "claude-fable-5-2")
        self.assertEqual(result["decision"], "needs_human")
        self.assertEqual(result["reason_codes"], ["fable_usage_evidence_missing"])

        snapshot = self.fable_snapshot("max")
        result = self.evaluate(snapshot, "claude-fable-5-2")
        self.assertEqual(result["decision"], "eligible")
        self.assertEqual(result["workload_band"], "balanced")
        self.assertEqual(result["max_concurrent_sessions"], 2)

    def test_fable_5_2_pro_is_not_granted_by_expired_promotion_or_usage_credits(self):
        result = self.evaluate(self.fable_snapshot("pro"), "claude-fable-5-2")
        self.assertEqual(result["decision"], "needs_human")
        self.assertEqual(result["reason_codes"], ["separate_feature_entitlement_unverified"])

    def test_fable_5_2_team_standard_is_not_included(self):
        result = self.evaluate(self.fable_snapshot("team_standard"), "claude-fable-5-2")
        self.assertEqual(result["decision"], "blocked")
        self.assertEqual(result["reason_codes"], ["feature_not_included_in_plan"])

    def test_fable_5_2_team_premium_requires_admin_and_separate_usage(self):
        snapshot = self.fable_snapshot("team_premium")
        result = self.evaluate(snapshot, "claude-fable-5-2")
        self.assertEqual(result["decision"], "eligible")
        self.assertEqual(result["workload_band"], "organization_balanced")

        snapshot["plan_evidence"]["source"] = "manual_confirmation"
        result = self.evaluate(snapshot, "claude-fable-5-2")
        self.assertEqual(result["decision"], "needs_human")
        self.assertEqual(result["reason_codes"], ["team_plan_requires_admin_evidence"])

    def test_fable_5_2_limit_reached_pauses_only_with_fresh_authoritative_usage(self):
        snapshot = self.fable_snapshot("max")
        snapshot["fable_usage"]["state"] = "limit_reached"
        result = self.evaluate(snapshot, "claude-fable-5-2")
        self.assertEqual(result["decision"], "paused")
        self.assertEqual(result["reason_codes"], ["authoritative_fable_usage_limit_reached"])

        snapshot["fable_usage"]["evidence"]["confidence"] = "estimated"
        result = self.evaluate(snapshot, "claude-fable-5-2")
        self.assertEqual(result["decision"], "needs_human")
        self.assertEqual(result["reason_codes"], ["fable_usage_not_authoritative"])

    def test_malformed_fable_usage_requires_human_review(self):
        snapshot = self.fable_snapshot("max")
        del snapshot["fable_usage"]["evidence"]["capture_mode"]
        result = self.evaluate(snapshot, "claude-fable-5-2")
        self.assertEqual(result["decision"], "needs_human")
        self.assertEqual(result["reason_codes"], ["fable_usage_evidence_invalid"])

    def test_stale_fable_usage_requires_human_review(self):
        snapshot = self.fable_snapshot("max")
        snapshot["fable_usage"]["observed_at"] = "2026-11-29T09:00:00Z"
        result = self.evaluate(snapshot, "claude-fable-5-2")
        self.assertEqual(result["decision"], "needs_human")
        self.assertEqual(result["reason_codes"], ["fable_usage_stale_or_missing"])

    def test_decision_contains_no_account_identity_or_credentials(self):
        result = self.evaluate()
        serialized = json.dumps(result).lower()
        for forbidden in ("email", "account_id", "access_token", "api_key", "cookie"):
            self.assertNotIn(forbidden, serialized)


if __name__ == "__main__":
    unittest.main()
