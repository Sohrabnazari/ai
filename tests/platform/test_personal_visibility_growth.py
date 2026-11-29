from __future__ import annotations

import json
import sys
from datetime import datetime
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.personal_visibility_growth import evaluate_inventory, score_account


class PersonalVisibilityGrowthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = json.loads((ROOT / "tests/platform/fixtures/social-account-inventory.synthetic.json").read_text())
        cls.now = datetime.fromisoformat(cls.inventory["captured_at"].replace("Z", "+00:00"))

    def test_verified_existing_access_ranks_first_without_upgrade_bias(self):
        result = evaluate_inventory(
            self.inventory,
            required_capabilities=["profile_read", "analytics_read"],
            required_entitlements=["advanced_audience_insights"],
            now=self.now,
        )
        self.assertEqual(result["account_rankings"][0]["account_ref"], "acct_demo-linkedin")
        self.assertEqual(result["account_rankings"][0]["eligibility"], "eligible")
        self.assertEqual(result["account_rankings"][0]["plan_tier"]["tier_class"], "paid")
        self.assertEqual(result["account_rankings"][0]["plan_tier"]["verification_state"], "verified")
        self.assertEqual(result["account_rankings"][0]["verified_entitlements"][0]["state"], "available")
        self.assertFalse(result["scoring_model"]["tier_is_direct_score_factor"])
        self.assertTrue(result["safety"]["no_upgrade_assumption"])

    def test_unconnected_account_is_blocked_even_with_fit_score(self):
        account = next(item for item in self.inventory["accounts"] if item["platform"] == "x")
        result = score_account(account, now=self.now)
        self.assertEqual(result["eligibility"], "blocked")

    def test_unverified_premium_feature_is_never_treated_as_available(self):
        account = dict(self.inventory["accounts"][0])
        account["entitlements"] = [{"feature_id": "premium_feature", "state": "available", "verification_state": "unverified"}]
        result = score_account(account, required_entitlements=["premium_feature"], now=self.now)
        self.assertEqual(result["eligibility"], "conditional")
        self.assertEqual(result["premium_dependency"], "unknown")

    def test_tier_label_does_not_change_fit_score(self):
        account = dict(self.inventory["accounts"][0])
        baseline = score_account(account, now=self.now)["score"]
        account["plan"] = {"tier_label": "Free", "tier_class": "free", "verification_state": "verified"}
        self.assertEqual(score_account(account, now=self.now)["score"], baseline)

    def test_unknown_capability_is_conditional_not_granted(self):
        account = dict(self.inventory["accounts"][0])
        account["access"] = dict(account["access"])
        account["access"]["analytics_read"] = "unknown"
        self.assertEqual(score_account(account, now=self.now)["eligibility"], "conditional")


if __name__ == "__main__":
    unittest.main()
