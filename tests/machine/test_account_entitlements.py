#!/usr/bin/env python3
"""Regression tests for provider account entitlement inventory and routing gates."""
import copy
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import account_entitlements as entitlements


def fixture():
    return json.loads((ROOT / "tests/platform/fixtures/account-entitlements.synthetic.json").read_text(encoding="utf-8"))


class AccountEntitlementTests(unittest.TestCase):
    def test_schema_and_empty_template_are_versioned_and_private(self):
        schema = json.loads((ROOT / "schemas/account-entitlement-inventory.schema.json").read_text(encoding="utf-8"))
        template = json.loads((ROOT / "registry/account-entitlements.example.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(entitlements.validate_inventory(template)["account_count"], 0)
        self.assertEqual(template["storage_scope"], "local_private")

    def test_synthetic_account_inventory_validates(self):
        result = entitlements.validate_inventory(fixture())
        self.assertTrue(result["valid"])
        self.assertEqual(result["account_count"], 1)
        self.assertEqual(result["providers"], ["openai"])

    def test_report_exposes_plan_capability_and_quota_provenance(self):
        account = fixture()["accounts"][0]
        report = entitlements.build_account_report(
            account, "example-model",
            now=datetime(2026, 11, 29, 17, 5, tzinfo=timezone.utc),
        )
        self.assertEqual(report["plan_tier"], "paid_individual")
        self.assertEqual(report["plan_name"], "Synthetic paid plan")
        self.assertEqual(report["billing_mode"], "subscription")
        self.assertEqual(report["authentication_status"], "verified")
        self.assertEqual(report["model_capability"]["status"], "enabled")
        self.assertEqual(report["quota"]["state"], "unknown")
        self.assertTrue(report["account_eligible"])
        self.assertFalse(report["dispatch_eligible"])
        self.assertNotIn("email", report)
        self.assertNotIn("account_id", report)
        self.assertNotIn("api_key", report)

    def test_free_tier_without_subscription_can_be_account_eligible(self):
        account = fixture()["accounts"][0]
        account["plan_tier"] = "free"
        account["plan_name"] = "Synthetic Free"
        account["subscription_status"] = "not_applicable"
        account["billing_mode"] = "included"
        result = entitlements.evaluate_account(
            account, "example-model",
            now=datetime(2026, 11, 29, 17, 5, tzinfo=timezone.utc),
        )
        self.assertTrue(result["account_eligible"])
        self.assertFalse(result["dispatch_eligible"])
        self.assertIn("authoritative_available_quota_missing", result["reasons"])

    def test_unknown_plan_tier_is_never_account_eligible(self):
        data = fixture()["accounts"][0]
        data["plan_tier"] = "unknown"
        data["tier_evidence"] = {"source": "unknown", "confidence": "unknown", "observed_at": "2026-11-29T17:00:00Z"}
        result = entitlements.evaluate_account(data, "example-model")
        self.assertFalse(result["account_eligible"])
        self.assertIn("plan_tier_unverified", result["reasons"])

    def test_verified_plan_and_model_do_not_imply_quota(self):
        data = fixture()["accounts"][0]
        result = entitlements.evaluate_account(data, "example-model", now=datetime(2026, 11, 29, 17, 5, tzinfo=timezone.utc))
        self.assertTrue(result["account_eligible"])
        self.assertFalse(result["dispatch_eligible"])
        self.assertIn("authoritative_available_quota_missing", result["reasons"])

    def test_authoritative_fresh_available_quota_allows_dispatch(self):
        data = fixture()["accounts"][0]
        data["quota"] = {"state": "available", "source": "official_account_api", "confidence": "authoritative", "observed_at": "2026-11-29T17:00:00Z", "remaining_units": 100, "unit": "provider-reported-units"}
        result = entitlements.evaluate_account(data, "example-model", now=datetime(2026, 11, 29, 17, 5, tzinfo=timezone.utc))
        self.assertTrue(result["account_eligible"])
        self.assertTrue(result["dispatch_eligible"])

    def test_estimated_quota_cannot_allow_dispatch(self):
        data = fixture()["accounts"][0]
        data["quota"] = {"state": "available", "source": "provider_cli", "confidence": "estimated", "observed_at": "2026-11-29T17:00:00Z"}
        result = entitlements.evaluate_account(data, "example-model", now=datetime(2026, 11, 29, 17, 5, tzinfo=timezone.utc))
        self.assertFalse(result["dispatch_eligible"])

    def test_stale_quota_cannot_allow_dispatch(self):
        data = fixture()["accounts"][0]
        data["quota"] = {"state": "available", "source": "official_account_api", "confidence": "authoritative", "observed_at": "2026-11-27T17:00:00Z"}
        result = entitlements.evaluate_account(data, "example-model", now=datetime(2026, 11, 29, 17, 5, tzinfo=timezone.utc))
        self.assertFalse(result["dispatch_eligible"])
        self.assertIn("quota_signal_stale_or_future_dated", result["reasons"])

    def test_api_metered_account_is_not_subscription_eligible(self):
        data = fixture()["accounts"][0]
        data["billing_mode"] = "api_metered"
        result = entitlements.evaluate_account(data, "example-model")
        self.assertFalse(result["account_eligible"])
        self.assertIn("billing_mode_not_allowed", result["reasons"])

    def test_disabled_or_unknown_model_is_not_eligible(self):
        data = fixture()["accounts"][0]
        data["capabilities"][0]["status"] = "unknown"
        result = entitlements.evaluate_account(data, "example-model")
        self.assertFalse(result["account_eligible"])
        self.assertIn("model_access_not_verified", result["reasons"])

    def test_api_key_authentication_is_not_subscription_entitlement(self):
        data = fixture()["accounts"][0]
        data["authentication"]["method"] = "api_key"
        result = entitlements.evaluate_account(data, "example-model")
        self.assertFalse(result["account_eligible"])
        self.assertIn("api_key_is_not_subscription_auth", result["reasons"])

    def test_expired_authentication_is_not_eligible(self):
        data = fixture()["accounts"][0]
        data["authentication"]["status"] = "expired"
        result = entitlements.evaluate_account(data, "example-model")
        self.assertFalse(result["account_eligible"])
        self.assertIn("authentication_unverified", result["reasons"])

    def test_duplicate_account_refs_are_rejected(self):
        data = fixture()
        data["accounts"].append(copy.deepcopy(data["accounts"][0]))
        with self.assertRaisesRegex(entitlements.InventoryError, "Duplicate account_ref"):
            entitlements.validate_inventory(data)

    def test_sensitive_account_fields_are_rejected(self):
        data = fixture()
        data["accounts"][0]["authentication"]["api_key"] = "secret"
        with self.assertRaisesRegex(entitlements.InventoryError, "Sensitive field"):
            entitlements.validate_inventory(data)

    def test_template_creation_refuses_overwrite_and_sets_private_mode(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "private" / "inventory.json"
            entitlements.write_template(path)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            with self.assertRaisesRegex(entitlements.InventoryError, "Refusing to overwrite"):
                entitlements.write_template(path)


if __name__ == "__main__":
    unittest.main()
