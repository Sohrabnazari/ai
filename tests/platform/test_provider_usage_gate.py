#!/usr/bin/env python3
"""Regression tests for provider-neutral usage-gate evaluation."""
import copy
import importlib.util
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("provider_usage_gate", ROOT / "tools" / "provider_usage_gate.py")
GATE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = GATE
SPEC.loader.exec_module(GATE)


class ProviderUsageGateTests(unittest.TestCase):
    def setUp(self):
        self.record = GATE.load(ROOT / "tests/platform/fixtures/provider-usage-gate.synthetic.json")
        self.now = datetime(2026, 12, 2, 12, 15, tzinfo=timezone.utc)

    def test_authoritative_subscription_usage_can_continue(self):
        result = GATE.evaluate(self.record, now=self.now)
        self.assertEqual(result["decision"], "continue")
        self.assertEqual(result["reason"], "authoritative_allowance_available")

    def test_operator_attested_ui_observation_needs_human(self):
        record = copy.deepcopy(self.record)
        record["usage_signal"].update({"source": "official_account_ui", "confidence": "operator_attested"})
        result = GATE.evaluate(record, now=self.now)
        self.assertEqual(result["decision"], "needs_human")
        self.assertEqual(result["reason"], "measurement_not_authoritative")

    def test_cli_presence_is_not_usage_evidence(self):
        record = copy.deepcopy(self.record)
        record["usage_signal"].update({"source": "unknown", "confidence": "unknown", "state": "unknown", "availability": "not_reported"})
        self.assertEqual(GATE.evaluate(record, now=self.now)["decision"], "needs_human")

    def test_near_limit_pauses_even_when_observed_manually(self):
        record = copy.deepcopy(self.record)
        record["usage_signal"].update({"state": "near_limit", "source": "official_account_ui", "confidence": "observed"})
        self.assertEqual(GATE.evaluate(record, now=self.now)["decision"], "pause")

    def test_limit_reached_pauses(self):
        record = copy.deepcopy(self.record)
        record["usage_signal"].update({"state": "limit_reached", "remaining_ratio": 0})
        self.assertEqual(GATE.evaluate(record, now=self.now)["decision"], "pause")

    def test_stale_observation_needs_human(self):
        record = copy.deepcopy(self.record)
        record["usage_signal"]["observed_at"] = "2026-12-02T10:00:00Z"
        self.assertEqual(GATE.evaluate(record, now=self.now)["reason"], "usage_observation_stale")

    def test_future_observation_needs_human(self):
        record = copy.deepcopy(self.record)
        record["usage_signal"]["observed_at"] = "2026-12-02T13:00:00Z"
        self.assertEqual(GATE.evaluate(record, now=self.now)["decision"], "needs_human")

    def test_api_metered_is_not_subscription_allowance(self):
        record = copy.deepcopy(self.record)
        record["billing_mode"] = "api_metered"
        self.assertEqual(GATE.evaluate(record, now=self.now)["reason"], "billing_not_subscription")

    def test_paid_tier_is_not_an_input_to_usage_availability(self):
        record = copy.deepcopy(self.record)
        record["plan_tier"] = "ultra"
        record["usage_signal"].update({"state": "unknown", "source": "unknown", "confidence": "unknown", "availability": "not_reported"})
        self.assertEqual(GATE.evaluate(record, now=self.now)["decision"], "needs_human")

    def test_shared_x_pool_is_referenced_not_duplicated_or_summed(self):
        self.assertEqual(self.record["usage_signal"]["shared_pool_ref"], "x-subscription-weekly")
        self.assertEqual(GATE.evaluate(self.record, now=self.now)["usage_signal"]["shared_pool_ref"], "x-subscription-weekly")

    def test_provider_product_mismatch_rejected(self):
        record = copy.deepcopy(self.record)
        record["provider"] = "openai"
        with self.assertRaises(GATE.GateError):
            GATE.evaluate(record, now=self.now)

    def test_private_identity_fields_rejected(self):
        record = copy.deepcopy(self.record)
        record["email"] = "person@example.com"
        with self.assertRaises(GATE.GateError):
            GATE.evaluate(record, now=self.now)

    def test_automatic_rotation_and_quota_pooling_are_rejected(self):
        record = copy.deepcopy(self.record)
        record["policy_snapshot"]["automatic_identity_rotation_allowed"] = True
        with self.assertRaises(GATE.GateError):
            GATE.evaluate(record, now=self.now)

    def test_unknown_window_is_allowed_but_does_not_create_quota(self):
        record = copy.deepcopy(self.record)
        record["usage_signal"].update({"window": "unknown", "state": "unknown", "source": "unknown", "confidence": "unknown", "availability": "not_reported"})
        self.assertEqual(GATE.evaluate(record, now=self.now)["decision"], "needs_human")


if __name__ == "__main__":
    unittest.main(verbosity=2)
