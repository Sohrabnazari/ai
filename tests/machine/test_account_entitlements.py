#!/usr/bin/env python3
import copy
import importlib.util
import unittest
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

    def test_estimated_usage_cannot_be_authoritative_quota(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["usage"] = {"state": "available", "source": "runtime_signal",
                             "confidence": "observed"}
        with self.assertRaises(SystemExit):
            MODULE.validate_snapshot(snapshot)

    def test_expired_subscription_is_not_eligible(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["plan"]["status"] = "expired"
        with self.assertRaises(SystemExit):
            MODULE.validate_snapshot(snapshot)


if __name__ == "__main__":
    unittest.main()
