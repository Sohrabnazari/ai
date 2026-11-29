#!/usr/bin/env python3
"""Regression tests for the P9 tier-aware dispatch decision evaluator."""
import copy
import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import account_entitlement_decision as evaluator


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def fixture(name):
    return load_json("tests/platform/fixtures/" + name)


class AccountEntitlementDecisionTests(unittest.TestCase):
    NOW = datetime(2026, 11, 29, 10, 10, tzinfo=timezone.utc)

    @classmethod
    def setUpClass(cls):
        cls.catalog = load_json("registry/claude-plan-entitlements.json")
        cls.policy = load_json("registry/account-entitlement-routing-policy.json")
        cls.max_snapshot = fixture("claude-account-entitlement-max.example.json")
        cls.ultra_snapshot = fixture("claude-account-entitlement-ultra.example.json")

    def evaluate(self, snapshot=None, model="sonnet", policy=None):
        return evaluator.evaluate(
            copy.deepcopy(snapshot if snapshot is not None else self.max_snapshot),
            model,
            self.NOW,
            self.catalog,
            copy.deepcopy(policy if policy is not None else self.policy),
        )

    def test_verified_max_subscription_and_model_is_eligible(self):
        result = self.evaluate()
        self.assertEqual(result["decision"], "eligible")
        self.assertEqual(result["workload_band"], "balanced")
        self.assertIn("advanced", result["task_classes"])
        self.assertFalse(result["long_running_tasks_allowed"])
        self.assertEqual(result["effective_usage_window"], "five_hour_and_weekly")
        self.assertEqual(result["max_concurrent_sessions"], 2)
        self.assertFalse(result["api_fallback_allowed"])
        self.assertFalse(result["external_provider_fallback_allowed"])

    def test_free_plan_is_blocked(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = "free"
        snapshot["auth_method"] = "unknown"
        self.assertEqual(self.evaluate(snapshot)["decision"], "blocked")

    def test_unknown_plan_requires_human(self):
        snapshot = fixture("claude-account-entitlement-unknown.example.json")
        self.assertEqual(self.evaluate(snapshot)["decision"], "needs_human")

    def test_expired_subscription_is_blocked(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["subscription_status"] = "expired"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["subscription_inactive"])

    def test_suspended_subscription_is_blocked(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["subscription_status"] = "suspended"
        self.assertEqual(self.evaluate(snapshot)["decision"], "blocked")

    def test_unverified_authentication_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["authentication_state"] = "unverified"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["authentication_not_verified"])

    def test_expired_authentication_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["authentication_state"] = "expired"
        self.assertEqual(self.evaluate(snapshot)["decision"], "needs_human")

    def test_api_key_environment_blocks_subscription_dispatch(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["api_key_env_present"] = True
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["api_key_environment_present"])

    def test_api_key_authentication_is_not_subscription_execution(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["auth_method"] = "api_key"
        self.assertEqual(self.evaluate(snapshot)["decision"], "blocked")

    def test_stale_authentication_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["authentication_observed_at"] = "2026-11-29T08:00:00Z"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["authentication_evidence_stale"])

    def test_unverified_plan_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_evidence"]["state"] = "unverified"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["plan_evidence_unverified"])

    def test_stale_plan_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_evidence"]["observed_at"] = "2026-11-20T10:00:00Z"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["plan_evidence_stale"])

    def test_stale_model_observation_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["models_observed_at"] = "2026-11-28T00:00:00Z"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["model_evidence_stale"])

    def test_estimated_usage_is_not_authoritative(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["usage_evidence"]["confidence"] = "estimated"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["usage_not_authoritative"])

    def test_stale_usage_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["usage_observed_at"] = "2026-11-29T09:00:00Z"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["usage_evidence_stale"])

    def test_near_limit_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["usage_state"] = "near_limit"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["usage_near_limit"])

    def test_authoritative_limit_reached_pauses_dispatch(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["usage_state"] = "limit_reached"
        result = self.evaluate(snapshot)
        self.assertEqual(result["decision"], "paused")
        self.assertEqual(result["reason_codes"], ["authoritative_usage_limit_reached"])
        self.assertEqual(result["max_concurrent_sessions"], 0)

    def test_unverified_limit_signal_does_not_pause_as_fact(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["usage_state"] = "limit_reached"
        snapshot["usage_evidence"]["confidence"] = "estimated"
        self.assertEqual(self.evaluate(snapshot)["decision"], "needs_human")

    def test_requested_model_must_be_observed_by_runtime(self):
        self.assertEqual(self.evaluate(model="not-in-runtime")["reason_codes"], ["requested_model_not_available"])

    def test_verified_ultra_uses_weekly_window_and_sustained_band(self):
        result = self.evaluate(self.ultra_snapshot, model="opus")
        self.assertEqual(result["decision"], "eligible")
        self.assertEqual(result["effective_usage_window"], "weekly_only")
        self.assertEqual(result["workload_band"], "sustained")
        self.assertTrue(result["long_running_tasks_allowed"])
        self.assertIn("long_running", result["task_classes"])

    def test_unverified_ultra_keeps_five_hour_guard(self):
        snapshot = copy.deepcopy(self.ultra_snapshot)
        snapshot["ultra_verification"] = "unverified"
        result = self.evaluate(snapshot, model="opus")
        self.assertEqual(result["decision"], "eligible")
        self.assertEqual(result["effective_usage_window"], "five_hour_and_weekly")
        self.assertEqual(result["workload_band"], "sustained")
        self.assertFalse(result["long_running_tasks_allowed"])
        self.assertNotIn("long_running", result["task_classes"])

    def test_fable_requires_separate_feature_usage_evidence(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["available_model_aliases"].append("fable")
        self.assertEqual(self.evaluate(snapshot, model="fable")["reason_codes"], ["separate_feature_usage_unverified"])

    def test_pro_fable_requires_separate_paid_usage_evidence(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = "pro"
        snapshot["available_model_aliases"].append("fable")
        self.assertEqual(self.evaluate(snapshot, model="fable")["decision"], "needs_human")

    def test_team_tier_requires_admin_plan_evidence(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = "team_premium"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["organization_admin_evidence_required"])
        snapshot["plan_evidence"]["source"] = "team_admin"
        self.assertEqual(self.evaluate(snapshot)["decision"], "eligible")

    def test_enterprise_seat_is_not_included_subscription_allowance(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = "enterprise_seat"
        snapshot["plan_evidence"]["source"] = "team_admin"
        self.assertEqual(self.evaluate(snapshot)["decision"], "blocked")

    def test_tier_never_increases_concurrency_ceiling(self):
        for snapshot in (self.max_snapshot, self.ultra_snapshot):
            model = "sonnet" if snapshot["plan_tier"] == "max" else "opus"
            result = self.evaluate(snapshot, model=model)
            self.assertEqual(result["max_concurrent_sessions"], 2)

    def test_unsafe_policy_fails_closed(self):
        policy = copy.deepcopy(self.policy)
        policy["selection"]["allow_quota_pooling"] = True
        self.assertEqual(self.evaluate(policy=policy)["reason_codes"], ["unsafe_policy_configuration"])

    def test_private_identity_fields_are_rejected(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["email"] = "private@example.invalid"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["snapshot_invalid"])

    def test_invalid_model_alias_requires_human(self):
        self.assertEqual(self.evaluate(model="")["decision"], "needs_human")

    def test_decision_does_not_contain_account_identity_or_credentials(self):
        serialized = json.dumps(self.evaluate()).lower()
        for forbidden in ("email", "account_id", "access_token", "api_key", "cookie"):
            self.assertNotIn(forbidden, serialized)

    def test_schema_is_strict_and_caps_concurrency_at_two(self):
        schema = load_json("schemas/account-entitlement-decision.schema.json")
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(schema["properties"]["max_concurrent_sessions"]["maximum"], 2)
        self.assertIn("task_classes", schema["required"])
        self.assertIn("long_running_tasks_allowed", schema["required"])


if __name__ == "__main__":
    unittest.main()
