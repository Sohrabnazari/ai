#!/usr/bin/env python3
"""Regression tests for the P8 + provider-neutral usage + P13 capacity join."""
import copy
import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from provider_usage_capacity_adapter import evaluate_provider_capacity
from subscription_account_capacity import ContractError, load

NOW = "2026-12-02T12:15:00Z"


class ProviderUsageCapacityAdapterTests(unittest.TestCase):
    def setUp(self):
        self.p8 = load(ROOT / "tests/platform/fixtures/provider-capacity-p8.synthetic.json")
        self.capacity = load(ROOT / "tests/platform/fixtures/provider-capacity-p13.synthetic.json")
        self.usage = load(ROOT / "tests/platform/fixtures/provider-capacity-usage.synthetic.json")
        self.policy = load(ROOT / "registry/subscription-account-capacity-policy.example.json")
        self.source_matrix = load(ROOT / "registry/account-entitlement-source-matrix.json")
        # Test-only promotion proves the adapter path after a source has passed its
        # separate documentation/terms review. The checked-in matrix remains manual-only.
        self.source_matrix["providers"] = [
            dict(item, adapter_status="provider_cli_verified",
                 usage_capture=dict(item["usage_capture"], method="provider_cli", confidence="authoritative"))
            if item["id"] == "anthropic_claude" else item
            for item in self.source_matrix["providers"]
        ]

    def evaluate(self, p8=None, capacity=None, usage=None, **kwargs):
        return evaluate_provider_capacity(
            p8 or self.p8, capacity or self.capacity, usage or self.usage,
            self.policy, now=NOW, source_matrix=self.source_matrix, **kwargs,
        )

    def test_verified_plan_parallel_entitlement_and_usage_join(self):
        result = self.evaluate()
        decision = result["capacity_decision"]
        self.assertTrue(result["provider_usage_source_verified"])
        self.assertTrue(decision["eligible"])
        self.assertEqual(decision["capacity"]["effective_cap"], 2)
        self.assertEqual(decision["p8_snapshot_id"], self.p8["snapshot_id"])
        self.assertEqual(decision["p13_capacity_evidence_id"], self.capacity["capacity_evidence_id"])
        self.assertEqual(decision["usage_gate_decision_id"], result["usage_gate"]["decision_id"])
        self.assertEqual(decision["run_id"], self.usage["run_id"])
        self.assertFalse(decision["dispatch_authorized"])

    def test_checked_in_manual_only_source_matrix_blocks_claimed_cli_authority(self):
        result = evaluate_provider_capacity(self.p8, self.capacity, self.usage, self.policy, now=NOW)
        decision = result["capacity_decision"]
        self.assertFalse(result["provider_usage_source_verified"])
        self.assertFalse(decision["eligible"])
        self.assertEqual(decision["capacity"]["effective_cap"], 0)
        self.assertIn("provider_usage_adapter_not_verified", decision["reason_codes"])

    def test_manual_ui_usage_requires_human_and_cannot_scale(self):
        usage = copy.deepcopy(self.usage)
        usage["usage_signal"].update({"source": "official_account_ui", "confidence": "operator_attested"})
        result = self.evaluate(usage=usage)
        self.assertEqual(result["usage_gate"]["decision"], "needs_human")
        self.assertEqual(result["capacity_decision"]["capacity"]["effective_cap"], 0)

    def test_free_plan_does_not_gain_capacity_from_usage_or_runtime(self):
        p8 = copy.deepcopy(self.p8)
        p8["plan"]["tier"] = "free"
        result = self.evaluate(p8=p8)
        self.assertFalse(result["capacity_decision"]["eligible"])
        self.assertEqual(result["capacity_decision"]["capacity"]["effective_cap"], 0)

    def test_plan_tier_alone_does_not_change_capacity(self):
        max_result = self.evaluate()
        pro = copy.deepcopy(self.p8)
        pro["plan"]["tier"] = "pro"
        pro_result = self.evaluate(p8=pro)
        self.assertEqual(
            max_result["capacity_decision"]["capacity"]["effective_cap"],
            pro_result["capacity_decision"]["capacity"]["effective_cap"],
        )
        self.assertFalse(pro_result["capacity_decision"]["account_summary"]["tier_may_raise_concurrency"])

    def test_missing_parallel_sessions_entitlement_blocks_capacity(self):
        p8 = copy.deepcopy(self.p8)
        p8["capabilities"] = [item for item in p8["capabilities"] if item["key"] != "parallel_sessions"]
        result = self.evaluate(p8=p8)
        self.assertFalse(result["capacity_decision"]["eligible"])
        self.assertEqual(result["capacity_decision"]["capacity"]["effective_cap"], 0)
        self.assertIn("parallel_sessions_entitlement_unverified", result["capacity_decision"]["reason_codes"])

    def test_provider_documented_cap_can_only_reduce_entitled_cap(self):
        evidence = copy.deepcopy(self.capacity)
        evidence["provider_concurrency"] = {
            "state": "verified", "max_sessions": 1,
            "source": "official_provider_documentation", "observed_at": NOW,
        }
        result = self.evaluate(capacity=evidence)
        self.assertEqual(result["capacity_decision"]["capacity"]["provider_concurrency_cap"], 1)
        self.assertEqual(result["capacity_decision"]["capacity"]["effective_cap"], 1)

    def test_api_metered_usage_cannot_enter_subscription_capacity(self):
        usage = copy.deepcopy(self.usage)
        usage["billing_mode"] = "api_metered"
        result = self.evaluate(usage=usage)
        self.assertEqual(result["usage_gate"]["decision"], "stop")
        self.assertEqual(result["capacity_decision"]["capacity"]["effective_cap"], 0)

    def test_future_or_stale_usage_cannot_scale(self):
        usage = copy.deepcopy(self.usage)
        usage["usage_signal"]["observed_at"] = "2026-12-02T13:00:00Z"
        result = self.evaluate(usage=usage)
        self.assertEqual(result["usage_gate"]["decision"], "needs_human")
        self.assertEqual(result["capacity_decision"]["capacity"]["effective_cap"], 0)

    def test_account_alias_mismatch_is_rejected(self):
        usage = copy.deepcopy(self.usage)
        usage["account_ref"] = "another-account"
        with self.assertRaises(ContractError):
            self.evaluate(usage=usage)

    def test_provider_product_mismatch_is_rejected(self):
        usage = copy.deepcopy(self.usage)
        usage["product"] = "grok"
        with self.assertRaises(ContractError):
            self.evaluate(usage=usage)

    def test_non_subscription_p8_billing_is_rejected(self):
        p8 = copy.deepcopy(self.p8)
        p8["billing_mode"] = "api"
        with self.assertRaises(SystemExit):
            self.evaluate(p8=p8)

    def test_scale_up_still_requires_observations_canaries_and_approval(self):
        result = self.evaluate(previous_cap=1)
        scaling = result["capacity_decision"]["scaling"]
        self.assertEqual(scaling["action"], "hold")
        self.assertTrue(scaling["requires_operator_approval"])
        self.assertEqual(scaling["next_cap"], 1)

    def test_authorized_capacity_evaluation_never_authorizes_dispatch(self):
        result = self.evaluate(
            previous_cap=1,
            consecutive_authoritative_observations=2,
            canary_successes=3,
            operator_approved=True,
        )
        self.assertTrue(result["capacity_decision"]["eligible"])
        self.assertFalse(result["capacity_decision"]["dispatch_authorized"])
        self.assertEqual(result["capacity_decision"]["dispatch_gate_owner"], "phase12-p9-entitlement-dispatch")


if __name__ == "__main__":
    unittest.main(verbosity=2)
