#!/usr/bin/env python3
"""Regression tests for tier-aware subscription account capacity."""
from __future__ import annotations
import copy
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from tools.subscription_account_capacity import ContractError, aggregate_effective_capacity, evaluate_account, validate_decision, validate_policy, validate_snapshot


def load(name):
    return json.loads((ROOT / "tests/platform/fixtures" / name).read_text(encoding="utf-8"))


class SubscriptionCapacityTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = load("subscription-account-snapshot.example.json")
        self.policy = json.loads((ROOT / "registry/subscription-account-capacity-policy.example.json").read_text(encoding="utf-8"))
        self.now = self.snapshot["observed_at"]

    def evaluate(self, ref="claude-slot-a", **kwargs):
        return evaluate_account(self.snapshot, ref, self.policy, now=self.now, **kwargs)

    def test_verified_account_capacity_is_minimum_of_all_caps(self):
        result = self.evaluate()
        self.assertTrue(result["eligible"])
        self.assertEqual(result["capacity"]["effective_cap"], 1)
        self.assertEqual(result["scaling"]["next_cap"], 1)
        self.assertEqual(result["scaling"]["action"], "hold")
        validate_decision(result)

    def test_unknown_tier_cannot_scale(self):
        result = self.evaluate("grok-slot-a", previous_cap=1)
        self.assertFalse(result["eligible"])
        self.assertEqual(result["capacity"]["effective_cap"], 0)
        self.assertIn("plan_unverified", result["reason_codes"])
        self.assertEqual(result["scaling"]["action"], "pause")
        validate_decision(result)

    def test_operator_attestation_is_not_verified_entitlement(self):
        account = self.snapshot["accounts"][0]
        account["plan"]["verification"] = "operator_attested"
        account["plan"]["source"] = "operator_attestation"
        result = self.evaluate()
        self.assertFalse(result["eligible"])
        self.assertEqual(result["capacity"]["effective_cap"], 0)

    def test_estimated_usage_never_enables_dispatch(self):
        account = self.snapshot["accounts"][0]
        account["usage"]["confidence"] = "estimated"
        result = self.evaluate()
        self.assertFalse(result["eligible"])
        self.assertEqual(result["capacity"]["usage_cap"], 0)

    def test_low_authoritative_remaining_ratio_throttles_to_one(self):
        account = self.snapshot["accounts"][0]
        account["usage"]["remaining_ratio"] = 0.10
        result = self.evaluate(previous_cap=2)
        self.assertEqual(result["capacity"]["usage_cap"], 1)
        self.assertEqual(result["scaling"]["action"], "scale_down")

    def test_operator_attested_authentication_is_not_enough(self):
        account = self.snapshot["accounts"][0]
        account["authentication"]["source"] = "operator_attestation"
        result = self.evaluate()
        self.assertFalse(result["eligible"])
        self.assertIn("authentication_unverified", result["reason_codes"])

    def test_near_limit_throttles_to_one(self):
        account = self.snapshot["accounts"][0]
        account["usage"]["state"] = "near_limit"
        account["usage"]["remaining_ratio"] = 0.05
        result = self.evaluate()
        self.assertEqual(result["capacity"]["usage_cap"], 1)
        self.assertEqual(result["capacity"]["effective_cap"], 1)

    def test_limit_reached_pauses(self):
        account = self.snapshot["accounts"][0]
        account["usage"]["state"] = "limit_reached"
        result = self.evaluate(previous_cap=1)
        self.assertFalse(result["eligible"])
        self.assertEqual(result["capacity"]["effective_cap"], 0)
        self.assertEqual(result["scaling"]["action"], "pause")

    def test_stale_usage_does_not_allow_capacity(self):
        account = self.snapshot["accounts"][0]
        account["usage"]["observed_at"] = "2026-11-29T10:00:00Z"
        result = self.evaluate()
        self.assertFalse(result["eligible"])
        self.assertEqual(result["capacity"]["effective_cap"], 0)

    def test_scale_up_needs_two_observations_three_canaries_and_approval(self):
        account = self.snapshot["accounts"][0]
        account["runtime"]["tested_max_concurrent_sessions"] = 2
        account["limits"]["operator_max_sessions"] = 2
        baseline = self.evaluate(previous_cap=1, consecutive_authoritative_observations=2, canary_successes=3)
        self.assertEqual(baseline["scaling"]["action"], "hold")
        approved = self.evaluate(previous_cap=1, consecutive_authoritative_observations=2, canary_successes=3, operator_approved=True)
        self.assertEqual(approved["scaling"]["action"], "scale_up")
        self.assertEqual(approved["scaling"]["next_cap"], 2)
        validate_decision(approved)

    def test_aggregate_capacity_is_capped_across_independent_accounts(self):
        second = copy.deepcopy(self.snapshot["accounts"][0])
        second["account_ref"] = "claude-slot-b"
        self.snapshot["accounts"].append(second)
        first_decision = self.evaluate("claude-slot-a", previous_cap=1, consecutive_authoritative_observations=2, canary_successes=3, operator_approved=True)
        second_decision = self.evaluate("claude-slot-b", previous_cap=1, consecutive_authoritative_observations=2, canary_successes=3, operator_approved=True)
        self.assertEqual(aggregate_effective_capacity([first_decision, second_decision], self.policy), 2)

    def test_account_rotation_and_quota_failover_remain_disabled(self):
        self.assertFalse(self.policy["account_selection"]["automatic_identity_rotation_allowed"])
        self.assertFalse(self.policy["account_selection"]["automatic_quota_failover_allowed"])
        self.assertFalse(self.policy["account_selection"]["same_task_account_switch_allowed"])

    def test_policy_invariants_reject_rotation_and_api_fallback(self):
        self.assertTrue(validate_policy(self.policy))
        unsafe = copy.deepcopy(self.policy)
        unsafe["account_selection"]["automatic_identity_rotation_allowed"] = True
        with self.assertRaises(ContractError):
            validate_policy(unsafe)
        unsafe = copy.deepcopy(self.policy)
        unsafe["billing"]["api_fallback_allowed"] = True
        with self.assertRaises(ContractError):
            validate_policy(unsafe)

    def test_policy_ceiling_stays_at_two(self):
        result = self.evaluate()
        self.assertLessEqual(result["capacity"]["policy_cap"], 2)

    def test_duplicate_account_refs_are_rejected(self):
        duplicate = copy.deepcopy(self.snapshot)
        duplicate["accounts"][1]["account_ref"] = duplicate["accounts"][0]["account_ref"]
        with self.assertRaises(ContractError):
            validate_snapshot(duplicate)

    def test_private_account_identifiers_are_rejected(self):
        private = copy.deepcopy(self.snapshot)
        private["accounts"][0]["account_email"] = "private@example.invalid"
        with self.assertRaises(ContractError):
            validate_snapshot(private)

    def test_unverified_runtime_blocks_growth(self):
        account = self.snapshot["accounts"][0]
        account["runtime"]["probe_state"] = "not_run"
        account["runtime"]["tested_max_concurrent_sessions"] = 0
        result = self.evaluate()
        self.assertEqual(result["capacity"]["effective_cap"], 0)
        self.assertIn("runtime_not_verified", result["reason_codes"])

    def test_decision_cannot_exceed_effective_capacity(self):
        result = self.evaluate()
        result["scaling"]["next_cap"] = 2
        with self.assertRaises(ContractError):
            validate_decision(result)


if __name__ == "__main__":
    unittest.main()
