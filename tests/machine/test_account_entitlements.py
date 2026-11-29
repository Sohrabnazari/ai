#!/usr/bin/env python3
import copy
import importlib.util
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("account_entitlements", ROOT / "tools/account_entitlements.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class AccountEntitlementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = MODULE.load("tests/platform/fixtures/account-entitlement-snapshot.example.json")
        cls.policy = MODULE.load("registry/account-entitlement-routing-policy.json")

    def eligible_snapshot(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["usage"] = {
            "state": "available", "source": "provider_account_api",
            "confidence": "authoritative", "remaining_units": 100,
            "verified_at": "2026-11-29T12:00:00Z"
        }
        return snapshot

    def test_exact_model_capability_and_authoritative_usage_are_required(self):
        snapshot = self.eligible_snapshot()
        now = datetime(2026, 11, 29, 12, 1, tzinfo=timezone.utc)
        self.assertEqual(MODULE.evaluate_subscription_eligibility(snapshot, "opus", now), "eligible")

    def test_premium_plan_alone_does_not_prove_model_access(self):
        snapshot = self.eligible_snapshot()
        snapshot["capabilities"] = []
        now = datetime(2026, 11, 29, 12, 1, tzinfo=timezone.utc)
        self.assertEqual(MODULE.evaluate_subscription_eligibility(snapshot, "opus", now),
                         "ineligible_model_not_verified")

    def test_unknown_usage_requires_human_review(self):
        snapshot = copy.deepcopy(self.snapshot)
        now = datetime(2026, 11, 29, 12, 1, tzinfo=timezone.utc)
        self.assertEqual(MODULE.evaluate_subscription_eligibility(snapshot, "opus", now),
                         "needs_human_usage_unknown")

    def test_subscription_limit_pauses_dispatch(self):
        snapshot = self.eligible_snapshot()
        snapshot["usage"]["state"] = "limit_reached"
        now = datetime(2026, 11, 29, 12, 1, tzinfo=timezone.utc)
        self.assertEqual(MODULE.evaluate_subscription_eligibility(snapshot, "opus", now),
                         "pause_usage_limit_reached")

    def test_plan_evidence_must_be_fresh_before_dispatch(self):
        snapshot = self.eligible_snapshot()
        snapshot["plan"]["verified_at"] = "2026-11-01T12:00:00Z"
        now = datetime(2026, 11, 29, 12, 1, tzinfo=timezone.utc)
        self.assertEqual(MODULE.evaluate_subscription_eligibility(snapshot, "opus", now),
                         "needs_human_plan_stale")

    def test_multiple_eligible_subscriptions_require_operator_selection(self):
        first = self.eligible_snapshot()
        second = copy.deepcopy(first)
        second["account_ref"] = "fixture-second-claude"
        now = datetime(2026, 11, 29, 12, 1, tzinfo=timezone.utc)
        result = MODULE.select_accounts([first, second], "opus", now)
        self.assertEqual(result["state"], "human_select_between_subscriptions")
        self.assertIsNone(result["selected_account_ref"])
        self.assertFalse(result["automatic_rotation"])

    def test_operator_assertion_cannot_be_marked_authoritative(self):
        snapshot = self.eligible_snapshot()
        snapshot["usage"]["source"] = "operator_assertion"
        with self.assertRaises(SystemExit):
            MODULE.validate_snapshot(snapshot)

    def test_api_candidate_is_reported_but_never_selected(self):
        snapshot = self.eligible_snapshot()
        snapshot["billing_mode"] = "api"
        snapshot["authentication"]["method"] = "provider_api"
        snapshot["usage"]["source"] = "provider_account_api"
        now = datetime(2026, 11, 29, 12, 1, tzinfo=timezone.utc)
        result = MODULE.select_accounts([snapshot], "opus", now)
        self.assertEqual(result["state"], "no_eligible_subscription")
        self.assertIsNone(result["selected_account_ref"])
        self.assertEqual(result["api_candidates_requiring_approval"], [snapshot["account_ref"]])
        self.assertFalse(result["api_fallback_authorized"])

    def test_api_authentication_cannot_authorize_subscription_dispatch(self):
        snapshot = self.eligible_snapshot()
        snapshot["authentication"]["method"] = "provider_api"
        MODULE.validate_snapshot(snapshot)
        now = datetime(2026, 11, 29, 12, 1, tzinfo=timezone.utc)
        self.assertEqual(
            MODULE.evaluate_subscription_eligibility(snapshot, "opus", now),
            "ineligible_authentication_method_mismatch",
        )

    def test_unknown_authentication_method_fails_closed(self):
        snapshot = self.eligible_snapshot()
        snapshot["authentication"]["method"] = "unknown"
        MODULE.validate_snapshot(snapshot)
        now = datetime(2026, 11, 29, 12, 1, tzinfo=timezone.utc)
        self.assertEqual(
            MODULE.evaluate_subscription_eligibility(snapshot, "opus", now),
            "ineligible_authentication_method_unknown",
        )

    def test_free_billing_mode_is_valid_metadata_but_not_subscription_eligible(self):
        snapshot = self.eligible_snapshot()
        snapshot["billing_mode"] = "free"
        MODULE.validate_snapshot(snapshot)
        now = datetime(2026, 11, 29, 12, 1, tzinfo=timezone.utc)
        self.assertEqual(
            MODULE.evaluate_subscription_eligibility(snapshot, "opus", now),
            "ineligible_billing_mode",
        )

    def test_subscription_auth_cannot_authorize_api_candidate(self):
        snapshot = self.eligible_snapshot()
        snapshot["billing_mode"] = "api"
        snapshot["authentication"]["method"] = "native_subscription"
        now = datetime(2026, 11, 29, 12, 1, tzinfo=timezone.utc)
        self.assertEqual(
            MODULE.evaluate_api_candidate(snapshot, "opus", now),
            "ineligible_api_authentication_method_mismatch",
        )

    def test_synthetic_snapshot_is_valid(self):
        MODULE.validate_snapshot(self.snapshot)

    def test_policy_is_fail_closed(self):
        MODULE.validate_policy(self.policy)

    def test_real_account_identifiers_are_rejected(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["email"] = "person@example.invalid"
        with self.assertRaises(SystemExit):
            MODULE.validate_snapshot(snapshot)

    def test_plan_tier_does_not_prove_model_access(self):
        policy = copy.deepcopy(self.policy)
        policy["account_discovery"]["plan_tier_alone_proves_model_access"] = True
        with self.assertRaises(SystemExit):
            MODULE.validate_policy(policy)

    def test_account_rotation_and_quota_pooling_are_disabled(self):
        for key in ("allow_automatic_account_rotation", "allow_quota_pooling",
                    "allow_subscription_identity_switching"):
            policy = copy.deepcopy(self.policy)
            policy["selection"][key] = True
            with self.subTest(key=key), self.assertRaises(SystemExit):
                MODULE.validate_policy(policy)

    def test_observed_usage_is_recorded_but_cannot_authorize_dispatch(self):
        snapshot = self.eligible_snapshot()
        snapshot["usage"]["confidence"] = "observed"
        snapshot["usage"]["source"] = "operator_assertion"
        now = datetime(2026, 11, 29, 12, 1, tzinfo=timezone.utc)
        MODULE.validate_snapshot(snapshot)
        self.assertEqual(MODULE.evaluate_subscription_eligibility(snapshot, "opus", now),
                         "needs_human_usage_unknown")


    def test_expired_subscription_is_not_eligible(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["plan"]["status"] = "expired"
        with self.assertRaises(SystemExit):
            MODULE.validate_snapshot(snapshot)


if __name__ == "__main__":
    unittest.main()
