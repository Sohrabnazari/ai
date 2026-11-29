#!/usr/bin/env python3
"""Regression tests for offline-first account entitlement discovery."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "installer"))
from entitlements import evaluate_snapshot, validate_snapshot  # noqa: E402

FIXTURES = ROOT / "tests" / "platform" / "fixtures"


def fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class EntitlementTests(unittest.TestCase):
    def setUp(self) -> None:
        self.now = datetime(2026, 11, 29, 16, 0, tzinfo=timezone.utc)
        self.verified = fixture("account-entitlement-authoritative-synthetic.json")

    def test_unknown_account_fails_closed(self) -> None:
        result = evaluate_snapshot(fixture("account-entitlement-unknown.json"), now=self.now)
        self.assertEqual(result["decision"], "needs_human")
        self.assertFalse(result["dispatch_performed"])

    def test_authoritative_plan_model_and_usage_are_eligible(self) -> None:
        result = evaluate_snapshot(self.verified, now=self.now)
        self.assertEqual(result["decision"], "eligible")
        self.assertEqual(result["reported_plan_tier"], "premium")

    def test_manual_tier_cannot_unlock_premium_route(self) -> None:
        snapshot = copy.deepcopy(self.verified)
        snapshot["plan"]["tier_confidence"] = "manual"
        snapshot["plan"]["source"] = "manual_operator"
        result = evaluate_snapshot(snapshot, now=self.now)
        self.assertEqual(result["decision"], "needs_human")

    def test_estimated_usage_cannot_authorize_continuation(self) -> None:
        snapshot = copy.deepcopy(self.verified)
        snapshot["usage_windows"][0]["authority"] = "estimated"
        with self.assertRaises(ValueError):
            validate_snapshot(snapshot)

    def test_limit_reached_blocks_eligibility(self) -> None:
        snapshot = copy.deepcopy(self.verified)
        window = snapshot["usage_windows"][0]
        window.update({"state": "limit_reached", "used_units": 100, "remaining_units": 0})
        result = evaluate_snapshot(snapshot, now=self.now)
        self.assertEqual(result["decision"], "ineligible")

    def test_stale_snapshot_requires_review(self) -> None:
        snapshot = copy.deepcopy(self.verified)
        snapshot["captured_at"] = "2026-11-27T00:00:00Z"
        result = evaluate_snapshot(snapshot, now=self.now)
        self.assertEqual(result["decision"], "needs_human")

    def test_operator_cannot_relax_policy_snapshot_freshness(self) -> None:
        snapshot = copy.deepcopy(self.verified)
        snapshot["captured_at"] = "2026-11-27T00:00:00Z"
        result = evaluate_snapshot(snapshot, max_age_hours=168, now=self.now)
        self.assertEqual(result["decision"], "needs_human")

    def test_api_billing_is_disabled_by_default(self) -> None:
        snapshot = copy.deepcopy(self.verified)
        snapshot["plan"]["billing_mode"] = "api_billing"
        result = evaluate_snapshot(snapshot, now=self.now)
        self.assertEqual(result["decision"], "ineligible")
        self.assertIn("api_billing_disabled_by_policy", result["reason_codes"])

    def test_disabled_grok_profile_cannot_become_eligible(self) -> None:
        snapshot = copy.deepcopy(self.verified)
        snapshot["provider_id"] = "grok-build"
        result = evaluate_snapshot(snapshot, now=self.now)
        self.assertEqual(result["decision"], "ineligible")
        self.assertIn("provider_disabled_by_policy", result["reason_codes"])

    def test_schema_rejects_account_identifiers_and_secret_fields(self) -> None:
        snapshot = copy.deepcopy(self.verified)
        snapshot["account_email"] = "not-allowed@example.invalid"
        with self.assertRaises(ValueError):
            validate_snapshot(snapshot)

    def test_plan_tier_alone_does_not_prove_model_or_usage_access(self) -> None:
        snapshot = copy.deepcopy(self.verified)
        snapshot["model_access"] = []
        snapshot["usage_windows"] = []
        result = evaluate_snapshot(snapshot, now=self.now)
        self.assertEqual(result["decision"], "needs_human")

    def test_account_switching_is_never_part_of_preflight(self) -> None:
        result = evaluate_snapshot(self.verified, now=self.now)
        self.assertFalse(result["account_switch_performed"])


if __name__ == "__main__":
    unittest.main()
