#!/usr/bin/env python3
"""Regression tests for privacy-safe subscription entitlement discovery."""
import copy
import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import account_entitlements as contracts


def load_fixture(name):
    return json.loads((ROOT / "tests/platform/fixtures" / name).read_text(encoding="utf-8"))


def observed_fixture(name="account-entitlement-premium.example.json"):
    snapshot = load_fixture(name)
    # Unit tests exercise the observed-snapshot path with synthetic values only.
    snapshot["snapshot_kind"] = "observed"
    return snapshot


def policy():
    return json.loads((ROOT / "registry/account-entitlement-policy.json").read_text(encoding="utf-8"))


def provider_policy():
    return json.loads((ROOT / "registry/provider-routing.json").read_text(encoding="utf-8"))


NOW = datetime(2026, 11, 29, 13, 0, tzinfo=timezone.utc)


class AccountEntitlementTests(unittest.TestCase):
    def test_synthetic_verified_snapshot_is_valid(self):
        self.assertTrue(contracts.validate_snapshot(load_fixture("account-entitlement-premium.example.json")))

    def test_synthetic_fixture_never_counts_as_live_account_evidence(self):
        snapshot = load_fixture("account-entitlement-premium.example.json")
        self.assertEqual(contracts.eligible_capabilities(snapshot, policy(), provider_policy(), NOW), [])

    def test_verified_entitlements_are_eligible_for_enabled_selected_account(self):
        snapshot = observed_fixture()
        eligible = contracts.eligible_capabilities(snapshot, policy(), provider_policy(), NOW)
        self.assertEqual(eligible, ["model:haiku", "model:opus", "model:sonnet"])
        self.assertNotIn("parallel_sessions:2", eligible)

    def test_premium_tier_alone_does_not_grant_capabilities(self):
        snapshot = observed_fixture("account-entitlement-unknown.example.json")
        snapshot["selected_for_execution"] = True
        snapshot["plan"].update({
            "status": "unverified", "tier_class": "premium",
            "display_name": "User-reported premium", "evidence_source": "operator_confirmed"
        })
        snapshot["runtime_compatibility"].update({
            "evidence_state": "passed", "adapter_version": "test",
            "tested_at": "2026-11-29T12:00:00Z", "evidence_ref": "synthetic-runtime"
        })
        self.assertEqual(contracts.eligible_capabilities(snapshot, policy(), provider_policy(), NOW), [])

    def test_operator_confirmation_cannot_verify_plan(self):
        snapshot = observed_fixture()
        snapshot["plan"]["evidence_source"] = "operator_confirmed"
        with self.assertRaisesRegex(contracts.ContractError, "Only provider-documented"):
            contracts.validate_snapshot(snapshot)

    def test_operator_confirmation_cannot_unlock_capability(self):
        snapshot = observed_fixture()
        snapshot["entitlements"][0].update({
            "evidence_source": "operator_confirmed", "evidence_state": "verified"
        })
        with self.assertRaisesRegex(contracts.ContractError, "Operator confirmation"):
            contracts.validate_snapshot(snapshot)

    def test_unselected_account_is_not_eligible(self):
        snapshot = observed_fixture()
        snapshot["selected_for_execution"] = False
        self.assertEqual(contracts.eligible_capabilities(snapshot, policy(), provider_policy(), NOW), [])

    def test_disconnected_account_is_not_eligible(self):
        snapshot = observed_fixture()
        snapshot["account_state"] = "disconnected"
        snapshot["selected_for_execution"] = False
        self.assertEqual(contracts.eligible_capabilities(snapshot, policy(), provider_policy(), NOW), [])

    def test_api_billing_cannot_replace_claude_subscription(self):
        snapshot = observed_fixture()
        snapshot["auth_mode"] = "api_key"
        snapshot["billing_mode"] = "api_metered"
        self.assertEqual(contracts.eligible_capabilities(snapshot, policy(), provider_policy(), NOW), [])

    def test_future_snapshot_is_not_eligible(self):
        snapshot = observed_fixture()
        snapshot["observed_at"] = "2026-11-30T00:00:00Z"
        snapshot["expires_at"] = "2026-12-01T00:00:00Z"
        self.assertEqual(contracts.eligible_capabilities(snapshot, policy(), provider_policy(), NOW), [])

    def test_unknown_account_and_plan_fail_closed(self):
        snapshot = load_fixture("account-entitlement-unknown.example.json")
        self.assertEqual(contracts.eligible_capabilities(snapshot, policy(), provider_policy(), NOW), [])

    def test_stale_or_expired_snapshot_is_not_eligible(self):
        snapshot = observed_fixture()
        self.assertEqual(
            contracts.eligible_capabilities(
                snapshot, policy(), provider_policy(), datetime(2026, 12, 2, tzinfo=timezone.utc)
            ),
            []
        )

    def test_disabled_provider_is_not_eligible_even_with_premium_entitlements(self):
        snapshot = observed_fixture()
        snapshot["provider_id"] = "grok-build"
        self.assertEqual(contracts.eligible_capabilities(snapshot, policy(), provider_policy(), NOW), [])

    def test_model_not_enabled_by_claude_policy_is_not_eligible(self):\n        snapshot = observed_fixture()\n        claude_policy = provider_policy()\n        claude_policy["models"] = [m for m in claude_policy["models"] if m["alias"] != "opus"]\n        self.assertNotIn("model:opus", contracts.eligible_capabilities(snapshot, policy(), claude_policy, NOW))\n\n    def test_credentials_and_raw_account_identifiers_are_rejected(self):
        snapshot = observed_fixture()
        snapshot["access_token"] = "never-store"
        with self.assertRaisesRegex(contracts.ContractError, "Sensitive field"):
            contracts.validate_snapshot(snapshot)

    def test_email_like_account_identifier_is_rejected(self):
        snapshot = observed_fixture()
        snapshot["plan"]["display_name"] = "sohrab@example.com"
        with self.assertRaisesRegex(contracts.ContractError, "Email-like"):
            contracts.validate_snapshot(snapshot)

    def test_duplicate_capability_ids_are_rejected(self):
        snapshot = observed_fixture()
        snapshot["entitlements"].append(copy.deepcopy(snapshot["entitlements"][0]))
        with self.assertRaisesRegex(contracts.ContractError, "Duplicate capability"):
            contracts.validate_snapshot(snapshot)


if __name__ == "__main__":
    unittest.main()
