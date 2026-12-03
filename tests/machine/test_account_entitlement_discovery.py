#!/usr/bin/env python3
"""Regression tests for local provider account discovery and plan capture."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import account_entitlement_discovery as discovery
import account_entitlement_inventory as inventory_tools


class AccountEntitlementDiscoveryTests(unittest.TestCase):
    def test_doctor_only_reports_allowlisted_executable_presence(self):
        installed = {"claude", "codex", "cursor-agent"}
        result = discovery.detect_local_tools(which=lambda name: f"/bin/{name}" if name in installed else None)
        by_provider = {row["provider"]: row for row in result["providers"]}
        self.assertTrue(by_provider["anthropic"]["cli_available"])
        self.assertTrue(by_provider["openai"]["cli_available"])
        self.assertTrue(by_provider["cursor"]["cli_available"])
        self.assertFalse(by_provider["google"]["cli_available"])
        self.assertEqual(by_provider["anthropic"]["plan_tier"], "not_inspected")
        self.assertEqual(result["safety"]["commands_executed"], False)
        self.assertEqual(result["safety"]["credential_stores_read"], False)
        self.assertEqual(result["safety"]["provider_apis_called"], False)

    def test_paid_plan_and_model_access_do_not_imply_quota(self):
        record = discovery.build_account_record(
            provider="openai", account_ref="openai-primary", plan_tier="paid_individual",
            plan_name="Plus", subscription_status="active", billing_mode="subscription",
            auth_method="browser_sso", auth_status="verified", models=["gpt-example"],
            captured_at="2026-11-29T17:00:00Z",
        )
        result = inventory_tools.evaluate_account(record, "gpt-example")
        self.assertTrue(result["account_eligible"])
        self.assertFalse(result["dispatch_eligible"])
        self.assertIn("authoritative_available_quota_missing", result["reasons"])
        self.assertEqual(record["quota"]["state"], "unknown")

    def test_free_plan_without_subscription_is_eligible_but_quota_stays_blocked(self):
        record = discovery.build_account_record(
            provider="openai", account_ref="openai-primary", plan_tier="free",
            plan_name="Free", subscription_status="not_applicable", billing_mode="included",
            auth_method="browser_sso", auth_status="verified", models=["gpt-example"],
            captured_at="2026-11-29T17:00:00Z",
        )
        result = inventory_tools.evaluate_account(record, "gpt-example")
        self.assertTrue(result["account_eligible"])
        self.assertFalse(result["dispatch_eligible"])
        self.assertIn("authoritative_available_quota_missing", result["reasons"])

    def test_api_key_authentication_cannot_claim_subscription_entitlement(self):
        record = discovery.build_account_record(
            provider="openai", account_ref="openai-primary", plan_tier="paid_individual",
            plan_name="API billing", subscription_status="active", billing_mode="api_metered",
            auth_method="api_key", auth_status="verified", models=["gpt-example"],
            captured_at="2026-11-29T17:00:00Z",
        )
        # Exercise the evaluator's defense-in-depth if a caller bypasses capture validation.
        record["billing_mode"] = "subscription"
        result = inventory_tools.evaluate_account(record, "gpt-example")
        self.assertFalse(result["account_eligible"])
        self.assertIn("api_key_is_not_subscription_auth", result["reasons"])

    def test_unknown_plan_never_becomes_eligible(self):
        record = discovery.build_account_record(
            provider="anthropic", account_ref="claude-primary", plan_tier="unknown",
            plan_name=None, subscription_status="unknown", billing_mode="unknown",
            auth_method="unknown", auth_status="unknown", models=[],
            captured_at="2026-11-29T17:00:00Z",
        )
        result = inventory_tools.evaluate_account(record, "(none)")
        self.assertFalse(result["account_eligible"])
        self.assertIn("plan_tier_unverified", result["reasons"])

    def test_capture_uses_provider_ui_evidence_and_non_identifying_alias(self):
        answers = iter(["", "paid_individual", "Plus", "active", "subscription",
                        "browser_sso", "verified", "gpt-example"])
        record = discovery.prompt_capture("openai", input_fn=lambda _prompt: next(answers))
        self.assertEqual(record["account_ref"], "openai-primary")
        self.assertEqual(record["tier_evidence"]["source"], "provider_account_ui")
        self.assertEqual(record["tier_evidence"]["confidence"], "observed")
        self.assertEqual(record["capabilities"][0]["evidence"]["source"], "provider_account_ui")
        self.assertNotIn("email", json.dumps(record).lower())
        self.assertNotIn("token", json.dumps(record).lower())

    def test_api_key_cannot_be_recorded_as_subscription_auth(self):
        with self.assertRaisesRegex(inventory_tools.InventoryError, "API-key authentication"):
            discovery.build_account_record(
                provider="openai", account_ref="openai-primary", plan_tier="paid_individual",
                plan_name="Plus", subscription_status="active", billing_mode="subscription",
                auth_method="api_key", auth_status="verified", models=["gpt-example"],
            )

    def test_email_like_plan_name_is_rejected(self):
        with self.assertRaisesRegex(inventory_tools.InventoryError, "no email/account identifier"):
            discovery.build_account_record(
                provider="openai", account_ref="openai-primary", plan_tier="paid_individual",
                plan_name="user@example.com", subscription_status="active", billing_mode="subscription",
                auth_method="browser_sso", auth_status="verified", models=[],
            )

    def test_private_inventory_write_is_0600_and_valid(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "private" / "accounts.json"
            data = discovery.empty_inventory()
            data["accounts"].append(discovery.build_account_record(
                provider="anthropic", account_ref="claude-primary", plan_tier="paid_individual",
                plan_name="Max", subscription_status="active", billing_mode="subscription",
                auth_method="provider_cli", auth_status="verified", models=["sonnet"],
            ))
            discovery.write_private_inventory(path, data)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            loaded = inventory_tools.load_json(path)
            self.assertEqual(inventory_tools.validate_inventory(loaded)["account_count"], 1)

    def test_inventory_inside_repository_is_rejected(self):
        with self.assertRaisesRegex(inventory_tools.InventoryError, "outside the Git repository"):
            discovery.write_private_inventory(ROOT / "account-entitlements.json", discovery.empty_inventory())

    def test_symlink_destination_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "real.json"
            target.write_text("{}", encoding="utf-8")
            link = root / "link.json"
            link.symlink_to(target)
            with self.assertRaisesRegex(inventory_tools.InventoryError, "symlink"):
                discovery.write_private_inventory(link, discovery.empty_inventory())

    def test_report_shows_plan_and_keeps_dispatch_blocked_without_quota(self):
        record = discovery.build_account_record(
            provider="cursor", account_ref="cursor-primary", plan_tier="paid_individual",
            plan_name="Pro", subscription_status="active", billing_mode="subscription",
            auth_method="provider_cli", auth_status="verified", models=["composer"],
        )
        result = discovery.report_inventory({**discovery.empty_inventory(), "accounts": [record]})
        row = result["accounts"][0]
        self.assertEqual(row["plan_name"], "Pro")
        self.assertEqual(row["plan_tier"], "paid_individual")
        self.assertTrue(row["account_eligible"])
        self.assertFalse(row["dispatch_eligible"])


if __name__ == "__main__":
    unittest.main()
