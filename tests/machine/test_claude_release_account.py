#!/usr/bin/env python3
import importlib.util
import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("claude_release_account", ROOT / "tools/claude_release_account.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

NOW = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)
STAMP = "2026-11-29T11:55:00Z"


def snapshot(account_ref="claude-pro-a", tier="pro", label="Pro"):
    return {
        "schema_version": "1.0.0",
        "snapshot_id": "synthetic-claude-account",
        "account_ref": account_ref,
        "provider": "claude_code",
        "captured_at": STAMP,
        "account_state": "available",
        "authentication": {
            "state": "authenticated", "method": "native_subscription",
            "confidence": "authoritative", "verified_at": STAMP
        },
        "billing_mode": "subscription",
        "plan": {
            "tier": tier, "label": label, "status": "active",
            "evidence_source": "provider_cli", "confidence": "authoritative",
            "verified_at": STAMP
        },
        "capabilities": [
            {"key": "tool_access", "value": "cloud_environment_setup", "state": "available",
             "source": "runtime_probe", "confidence": "authoritative", "verified_at": STAMP},
            {"key": "model_access", "value": "claude-fable-5-2", "state": "available",
             "source": "provider_cli", "confidence": "authoritative", "verified_at": STAMP}
        ],
        "usage": {
            "state": "available", "source": "provider_cli", "confidence": "authoritative",
            "verified_at": STAMP
        },
        "source": "synthetic fixture; no real account"
    }


def verified_catalog():
    catalog = MODULE.load_json(MODULE.CATALOG_PATH)
    catalog["source"] = {"kind": "official_documentation", "reference": "synthetic test evidence", "verified": True}
    for item in catalog["capabilities"]:
        if item["evidence_state"] == "documented_unverified":
            item["evidence_state"] = "runtime_verified"
    return catalog


class ClaudeReleaseAccountTests(unittest.TestCase):
    def setUp(self):
        self.catalog = verified_catalog()

    def evaluate(self, data, capability="cloud_environment_setup", catalog=None, version="2.1.321"):
        return MODULE.evaluate(data, capability, catalog or self.catalog, NOW, version)

    def test_operator_supplied_release_notes_never_authorize_feature(self):
        catalog = MODULE.load_json(MODULE.CATALOG_PATH)
        result = self.evaluate(snapshot(), catalog=catalog)
        self.assertEqual(result["reason"], "feature_source_not_verified")

    def test_paid_tier_does_not_prove_cloud_feature(self):
        data = snapshot()
        data["capabilities"] = [item for item in data["capabilities"] if item["key"] != "tool_access"]
        self.assertEqual(self.evaluate(data)["reason"], "exact_feature_entitlement_missing")

    def test_verified_feature_and_fresh_usage_are_eligible(self):
        result = self.evaluate(snapshot())
        self.assertEqual(result["status"], "eligible")

    def test_operator_asserted_feature_evidence_cannot_authorize(self):
        data = snapshot()
        data["capabilities"][0]["source"] = "operator_assertion"
        self.assertEqual(self.evaluate(data)["reason"], "exact_feature_entitlement_not_available")

    def test_stale_feature_evidence_is_conditional(self):
        data = snapshot()
        data["capabilities"][0]["verified_at"] = "2026-11-27T11:00:00Z"
        self.assertEqual(self.evaluate(data)["reason"], "feature_entitlement_stale")

    def test_unknown_or_non_authoritative_usage_is_not_available(self):
        data = snapshot()
        data["usage"]["confidence"] = "observed"
        self.assertEqual(self.evaluate(data)["reason"], "authoritative_usage_not_available")

    def test_fable_pro_requires_usage_credit_opt_in_after_expired_promotion(self):
        data = snapshot()
        self.assertEqual(self.evaluate(data, "fable_5_2_model")["reason"], "fable_usage_credit_opt_in_not_verified")
        data["capabilities"].append({
            "key": "tool_access", "value": "fable_usage_credits_opted_in", "state": "available",
            "source": "provider_cli", "confidence": "authoritative", "verified_at": STAMP
        })
        self.assertEqual(self.evaluate(data, "fable_5_2_model")["status"], "eligible")

    def test_fable_team_premium_uses_included_plan_allowance_without_credit_opt_in(self):
        data = snapshot(tier="team", label="Team Premium")
        result = self.evaluate(data, "fable_5_2_model")
        self.assertEqual(result["status"], "eligible")

    def test_documented_feature_can_be_evaluated_while_catalog_has_unverified_claims(self):
        data = snapshot(tier="max", label="Max")
        result = self.evaluate(data, "fable_5_2_model")
        self.assertEqual(result["status"], "eligible")
        self.assertFalse(MODULE.load_json(MODULE.CATALOG_PATH)["source"]["verified"])

    def test_fable_reset_requires_fresh_explicit_settings_evidence(self):
        data = snapshot(tier="max", label="Max")
        missing = self.evaluate(data, "fable_reset_for_eligible_legacy_subscribers")
        self.assertEqual(missing["reason"], "fable_reset_not_verified")
        data["capabilities"].append({
            "key": "usage_window", "value": "fable_limit_reset", "state": "available",
            "source": "provider_cli", "confidence": "authoritative", "verified_at": STAMP,
            "reset_at": "2027-03-08T23:59:00-08:00"
        })
        self.assertEqual(self.evaluate(data, "fable_reset_for_eligible_legacy_subscribers")["status"], "eligible")

    def test_fable_reset_after_expiry_is_blocked(self):
        data = snapshot(tier="max", label="Max")
        data["capabilities"].append({
            "key": "usage_window", "value": "fable_limit_reset", "state": "available",
            "source": "provider_cli", "confidence": "authoritative", "verified_at": STAMP,
            "reset_at": "2026-11-16T23:59:00-08:00"
        })
        self.assertEqual(self.evaluate(data, "fable_reset_for_eligible_legacy_subscribers")["reason"], "fable_reset_expired_or_outside_offer_window")

    def test_operator_asserted_fable_credit_opt_in_cannot_authorize(self):
        data = snapshot()
        data["capabilities"].append({
            "key": "tool_access", "value": "fable_usage_credits_opted_in", "state": "available",
            "source": "operator_assertion", "confidence": "authoritative", "verified_at": STAMP
        })
        self.assertEqual(self.evaluate(data, "fable_5_2_model")["reason"], "fable_usage_credit_opt_in_not_verified")

    def test_fable_requires_exact_model_alias(self):
        data = snapshot()
        data["capabilities"] = [item for item in data["capabilities"] if item.get("value") != "claude-fable-5-2"]
        self.assertEqual(self.evaluate(data, "fable_5_2_model")["reason"], "exact_feature_entitlement_missing")

    def test_expired_promotion_is_blocked_even_before_source_verification(self):
        catalog = MODULE.load_json(MODULE.CATALOG_PATH)
        result = self.evaluate(snapshot(), "fable_pro_team_standard_promotion", catalog=catalog)
        self.assertEqual(result["reason"], "promotion_expired")

    def test_team_tier_requires_exact_standard_or_premium_label(self):
        data = snapshot(tier="team", label="Team")
        self.assertEqual(self.evaluate(data)["reason"], "exact_plan_tier_unknown")
        data["plan"]["label"] = "Team Standard"
        data["capabilities"].append({
            "key": "tool_access", "value": "fable_usage_credits_opted_in", "state": "available",
            "source": "provider_cli", "confidence": "authoritative", "verified_at": STAMP
        })
        self.assertEqual(self.evaluate(data, "fable_5_2_model")["status"], "eligible")

    def test_multiple_eligible_accounts_require_operator_choice(self):
        report = MODULE.evaluate_many(
            [snapshot("claude-pro-a"), snapshot("claude-pro-b")],
            "cloud_environment_setup", self.catalog, NOW, "2.1.321"
        )
        self.assertEqual(report["state"], "operator_must_choose")
        self.assertIsNone(report["selected_account_ref"])
        self.assertFalse(report["automatic_rotation"])

    def test_api_account_cannot_be_selected_as_subscription(self):
        data = snapshot()
        data["billing_mode"] = "api"
        data["authentication"]["method"] = "provider_api"
        self.assertEqual(self.evaluate(data)["reason"], "subscription_billing_required")

    def test_minimum_cli_version_is_enforced(self):
        self.assertEqual(self.evaluate(snapshot(), version="2.1.300")["reason"], "cli_version_below_minimum")

    def test_private_template_is_created_with_owner_only_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            output = MODULE.write_template(Path(directory) / "claude.json", "claude-primary")
            self.assertEqual(os.stat(output).st_mode & 0o777, 0o600)
            data = MODULE.load_json(output)
            MODULE.p8.validate_snapshot(data)
            self.assertEqual(data["account_state"], "unknown")

    def test_template_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "claude.json"
            output.write_text("keep", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                MODULE.write_template(output, "claude-primary")

    def test_template_refuses_repository_storage(self):
        with self.assertRaises(ValueError):
            MODULE.write_template(ROOT / "private-account.json", "claude-primary")


if __name__ == "__main__":
    unittest.main()
