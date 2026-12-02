#!/usr/bin/env python3
"""Regression tests for tier-aware subscription account capacity."""
from __future__ import annotations
import copy
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from tools.subscription_account_capacity import ContractError, aggregate_effective_capacity, build_report, evaluate_account, validate_decision, validate_policy, validate_report, validate_snapshot, write_private_json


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

    def test_plan_tier_selects_workload_band_but_not_concurrency(self):
        result = self.evaluate()
        self.assertEqual(result["account_summary"]["workload_band"], "balanced")
        self.assertFalse(result["account_summary"]["tier_may_raise_concurrency"])
        self.assertEqual(result["capacity"]["provider_concurrency_cap"], 2)
        self.assertIn("provider_concurrency_limit_not_published_policy_cap_used", result["reason_codes"])

    def test_explicit_provider_concurrency_evidence_can_only_reduce_policy_cap(self):
        account = self.snapshot["accounts"][0]
        account["limits"]["provider_tier_max_sessions"] = 1
        account["limits"]["provider_tier_cap_verified"] = True
        account["limits"]["provider_tier_cap_source"] = "official_provider_documentation"
        result = self.evaluate()
        self.assertEqual(result["capacity"]["provider_concurrency_cap"], 1)
        self.assertEqual(result["capacity"]["effective_cap"], 1)

    def test_legacy_provider_cap_without_provenance_uses_policy_ceiling(self):
        limits = self.snapshot["accounts"][0]["limits"]
        limits.pop("provider_tier_cap_verified", None)
        limits.pop("provider_tier_cap_source", None)
        limits["provider_tier_max_sessions"] = 2
        result = self.evaluate()
        self.assertEqual(result["capacity"]["provider_concurrency_cap"], 2)
        self.assertEqual(result["account_summary"]["provider_concurrency_cap_source"], "policy_ceiling")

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

    def test_future_dated_authentication_is_rejected(self):
        self.snapshot["accounts"][0]["authentication"]["observed_at"] = "2026-11-29T12:31:00Z"
        result = self.evaluate()
        self.assertFalse(result["eligible"])
        self.assertEqual(result["capacity"]["effective_cap"], 0)
        self.assertIn("authentication_unverified", result["reason_codes"])
        validate_decision(result)

    def test_future_dated_subscription_is_rejected(self):
        self.snapshot["accounts"][0]["subscription"]["observed_at"] = "2026-11-29T12:31:00Z"
        result = self.evaluate()
        self.assertFalse(result["eligible"])
        self.assertEqual(result["capacity"]["effective_cap"], 0)
        self.assertIn("subscription_inactive", result["reason_codes"])
        validate_decision(result)

    def test_future_dated_plan_is_rejected(self):
        self.snapshot["accounts"][0]["plan"]["observed_at"] = "2026-11-29T12:31:00Z"
        result = self.evaluate()
        self.assertFalse(result["eligible"])
        self.assertEqual(result["capacity"]["effective_cap"], 0)
        self.assertIn("plan_unverified", result["reason_codes"])
        validate_decision(result)

    def test_future_dated_usage_is_rejected(self):
        self.snapshot["accounts"][0]["usage"]["observed_at"] = "2026-11-29T12:31:00Z"
        result = self.evaluate()
        self.assertFalse(result["eligible"])
        self.assertEqual(result["capacity"]["effective_cap"], 0)
        self.assertIn("usage_not_authoritative", result["reason_codes"])
        validate_decision(result)

    def test_stale_runtime_evidence_blocks_capacity(self):
        self.snapshot["accounts"][0]["runtime"]["observed_at"] = "2026-11-29T10:00:00Z"
        result = self.evaluate()
        self.assertFalse(result["eligible"])
        self.assertEqual(result["capacity"]["runtime_tested_cap"], 0)
        self.assertEqual(result["capacity"]["effective_cap"], 0)
        self.assertIn("runtime_not_verified", result["reason_codes"])
        validate_decision(result)

    def test_future_dated_runtime_evidence_blocks_capacity(self):
        self.snapshot["accounts"][0]["runtime"]["observed_at"] = "2026-11-29T12:31:00Z"
        result = self.evaluate()
        self.assertFalse(result["eligible"])
        self.assertEqual(result["capacity"]["runtime_tested_cap"], 0)
        self.assertIn("runtime_not_verified", result["reason_codes"])
        validate_decision(result)

    def test_stale_root_snapshot_blocks_capacity(self):
        self.snapshot["observed_at"] = "2026-11-29T11:00:00Z"
        result = self.evaluate()
        self.assertFalse(result["eligible"])
        self.assertEqual(result["capacity"]["account_state_cap"], 0)
        self.assertIn("snapshot_stale", result["reason_codes"])
        validate_decision(result)

    def test_report_exposes_verified_plan_and_effective_capacity(self):
        report = build_report(self.snapshot, self.policy, now=self.now)
        self.assertEqual(len(report["accounts"]), 2)
        claude = next(item for item in report["accounts"] if item["account_ref"] == "claude-slot-a")
        grok = next(item for item in report["accounts"] if item["account_ref"] == "grok-slot-a")
        self.assertEqual(claude["account_summary"]["plan"]["tier_label"], "Synthetic Max tier")
        self.assertEqual(claude["account_summary"]["plan"]["verification"], "verified")
        self.assertEqual(grok["account_summary"]["plan"]["verification"], "unknown")
        self.assertEqual(report["global_capacity"]["effective_cap"], 1)
        self.assertFalse(report["global_capacity"]["scale_up_ready"])
        self.assertEqual(report["global_capacity"]["growth_status"], "hold_at_current_cap")
        self.assertTrue(validate_report(report, self.policy))

    def test_report_cannot_self_authorize_scale_up(self):
        report = build_report(self.snapshot, self.policy, now=self.now)
        report["global_capacity"]["scale_up_ready"] = True
        with self.assertRaises(ContractError):
            validate_report(report, self.policy)

    def test_report_global_capacity_must_match_account_decisions(self):
        report = build_report(self.snapshot, self.policy, now=self.now)
        report["global_capacity"]["effective_cap"] = 2
        with self.assertRaises(ContractError):
            validate_report(report, self.policy)

    def test_private_report_writer_uses_private_permissions_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = write_private_json(Path(temporary) / "reports" / "capacity.json", {"ok": True})
            self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o600)
            self.assertFalse(output.is_relative_to(ROOT))
            with self.assertRaises(FileExistsError):
                write_private_json(output, {"ok": False})

    def test_private_report_writer_rejects_repository_paths(self):
        with self.assertRaisesRegex(ContractError, "outside this repository"):
            write_private_json(ROOT / "capacity-report.json", {"ok": True})

    def test_decision_cannot_exceed_effective_capacity(self):
        result = self.evaluate()
        result["scaling"]["next_cap"] = 2
        with self.assertRaises(ContractError):
            validate_decision(result)


if __name__ == "__main__":
    unittest.main()
