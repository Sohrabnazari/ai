#!/usr/bin/env python3
"""Regression tests for the P9 request-level entitlement evaluator."""
import copy
import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import account_entitlement_decision as module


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

    def evaluate(self, snapshot=None, model="sonnet", policy=None, role=None):
        return module.evaluate(
            copy.deepcopy(snapshot if snapshot is not None else self.max_snapshot),
            model, NOW, self.catalog, copy.deepcopy(policy if policy is not None else self.policy), role=role,
        )

    def test_verified_max_subscription_and_model_is_eligible(self):
        result = self.evaluate()
        self.assertEqual(result["decision"], "eligible")
        self.assertEqual(result["workload_band"], "balanced")
        self.assertEqual(result["effective_usage_window"], "five_hour_and_weekly")
        self.assertFalse(result["dispatch_authorized"])
        self.assertTrue(result["capacity_check_required"])
        self.assertNotIn("max_concurrent_sessions", result)

    def test_free_plan_is_not_subscription_eligible(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = "free"
        snapshot["auth_method"] = "unknown"
        self.assertEqual(self.evaluate(snapshot)["decision"], "blocked")

    def test_unknown_plan_requires_human(self):
        self.assertEqual(self.evaluate(fixture("claude-account-entitlement-unknown.example.json"))["decision"], "needs_human")

    def test_plan_tier_does_not_grant_unobserved_model_access(self):
        self.assertEqual(self.evaluate(model="not-in-runtime")["decision"], "blocked")

    def test_api_key_environment_blocks_subscription_decision(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["api_key_env_present"] = True
        self.assertEqual(self.evaluate(snapshot)["decision"], "blocked")

    def test_api_billing_is_not_a_subscription_fallback(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["auth_method"] = "api_key"
        self.assertEqual(self.evaluate(snapshot)["decision"], "blocked")

    def test_expired_subscription_is_blocked(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["subscription_status"] = "expired"
        self.assertEqual(self.evaluate(snapshot)["decision"], "blocked")

    def test_stale_authentication_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["authentication_observed_at"] = "2026-11-29T08:00:00Z"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["authentication_evidence_stale_or_missing"])

    def test_unverified_plan_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_evidence"]["state"] = "unverified"
        self.assertEqual(self.evaluate(snapshot)["decision"], "needs_human")

    def test_plan_older_than_seven_days_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_evidence"]["observed_at"] = "2026-11-20T10:00:00Z"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["plan_evidence_stale_or_missing"])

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

    def test_unverified_limit_signal_requires_human(self):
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
        self.assertEqual(self.evaluate(snapshot, "opus")["effective_usage_window"], "five_hour_and_weekly")

    def test_fable_requires_separate_feature_usage_evidence(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["available_model_aliases"].append("fable")
        result = self.evaluate(snapshot, "fable")
        self.assertEqual(result["decision"], "needs_human")
        self.assertEqual(result["reason_codes"], ["feature_specific_usage_evidence_missing"])

    def test_team_plan_requires_admin_evidence(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = "team_premium"
        self.assertEqual(self.evaluate(snapshot)["decision"], "needs_human")
        snapshot["plan_evidence"]["source"] = "team_admin"
        self.assertEqual(self.evaluate(snapshot)["decision"], "eligible")

    def test_invalid_snapshot_fails_closed(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot.pop("authentication_observed_at")
        self.assertEqual(self.evaluate(snapshot)["decision"], "needs_human")

    def test_future_evidence_is_not_fresh(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["models_observed_at"] = "2026-11-30T10:00:00Z"
        self.assertEqual(self.evaluate(snapshot)["decision"], "needs_human")

    def test_non_dictionary_policy_fails_closed(self):
        result = module.evaluate(copy.deepcopy(self.max_snapshot), "sonnet", NOW, self.catalog, None)
        self.assertEqual(result["reason_codes"], ["policy_invalid"])

    def test_invalid_policy_fails_closed(self):
        policy = copy.deepcopy(self.policy)
        del policy["freshness"]["usage_max_age_minutes"]
        self.assertEqual(self.evaluate(policy=policy)["decision"], "needs_human")

    def test_advisor_role_requires_opus(self):
        result = self.evaluate(model="opus", role="advisor")
        self.assertEqual(result["decision"], "eligible")
        self.assertEqual(result["requested_role"], "advisor")

    def test_advisor_role_does_not_downgrade_to_sonnet(self):
        result = self.evaluate(model="sonnet", role="advisor")
        self.assertEqual(result["decision"], "blocked")
        self.assertEqual(result["reason_codes"], ["role_model_mismatch"])

    def test_worker_role_requires_haiku(self):
        result = self.evaluate(model="haiku", role="worker")
        self.assertEqual(result["decision"], "eligible")
        self.assertEqual(result["requested_role"], "worker")

    def test_worker_role_does_not_downgrade_to_sonnet(self):
        result = self.evaluate(model="sonnet", role="worker")
        self.assertEqual(result["decision"], "blocked")
        self.assertEqual(result["reason_codes"], ["role_model_mismatch"])

    def test_unknown_agent_role_is_blocked(self):
        result = self.evaluate(model="sonnet", role="reviewer")
        self.assertEqual(result["decision"], "blocked")
        self.assertEqual(result["reason_codes"], ["unsupported_agent_role"])
        self.assertIsNone(result["requested_role"])

    def test_role_policy_must_explicitly_forbid_downgrade(self):
        policy = copy.deepcopy(self.policy)
        policy["allow_role_model_downgrade"] = True
        result = self.evaluate(model="opus", policy=policy, role="advisor")
        self.assertEqual(result["decision"], "needs_human")
        self.assertEqual(result["reason_codes"], ["role_policy_invalid"])

    def test_generic_request_has_no_role_constraint(self):
        result = self.evaluate(model="sonnet")
        self.assertEqual(result["decision"], "eligible")
        self.assertIsNone(result["requested_role"])

    def test_decision_schema_declares_roles_without_concurrency(self):
        schema = load_repo_json("schemas/account-entitlement-decision.schema.json")
        self.assertIn("requested_role", schema["required"])
        self.assertEqual(schema["properties"]["requested_role"]["enum"], ["advisor", "worker", None])
        self.assertNotIn("max_concurrent_sessions", schema["properties"])

    def test_decision_has_no_identity_and_never_authorizes_dispatch(self):
        result = self.evaluate()
        serialized = json.dumps(result).lower()
        for forbidden in ("email", "account_id", "access_token", "api_key", "cookie"):
            self.assertNotIn(forbidden, serialized)
        self.assertFalse(result["dispatch_authorized"])
        self.assertTrue(result["capacity_check_required"])
        self.assertEqual(result["capacity_authority"], "phase13_subscription_account_capacity")


    def test_enterprise_seat_based_billing_is_not_subscription_allowance(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["plan_tier"] = "enterprise_seat"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["separately_billed_plan_not_allowed"])

    def test_unknown_authentication_method_requires_human(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["auth_method"] = "unknown"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["authentication_method_unknown"])

    def test_future_authentication_evidence_is_not_fresh_even_within_five_minutes(self):
        snapshot = copy.deepcopy(self.max_snapshot)
        snapshot["authentication_observed_at"] = "2026-11-29T10:11:00Z"
        self.assertEqual(self.evaluate(snapshot)["reason_codes"], ["authentication_evidence_stale_or_missing"])

    def test_synthetic_decision_matches_versioned_fixture(self):
        expected = load_repo_json("tests/platform/fixtures/account-entitlement-decision.example.json")
        self.assertEqual(self.evaluate(), expected)

    def test_decision_contract_never_contains_concurrency_or_authorizes_dispatch(self):
        result = self.evaluate()
        self.assertNotIn("max_concurrent_sessions", result)
        self.assertTrue(result["capacity_check_required"])
        self.assertFalse(result["dispatch_authorized"])
        self.assertEqual(result["capacity_authority"], "phase13_subscription_account_capacity")


if __name__ == "__main__":
    unittest.main()
