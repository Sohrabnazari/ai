#!/usr/bin/env python3
"""Tests for tier-aware Claude account entitlement evidence and recommendations."""
import copy
import json
import io
import sys
import tempfile
import stat
import unittest
from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "installer"))
import account


def load_fixture(name):
    return json.loads((ROOT / "tests/platform/fixtures" / name).read_text(encoding="utf-8"))


def catalog():
    return account.load_json(ROOT / "registry/claude-plan-entitlements.json")


class AccountEntitlementTests(unittest.TestCase):
    NOW = datetime(2026, 11, 29, 10, 10, tzinfo=timezone.utc)

    def test_expired_subscription_is_blocked(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["subscription_status"] = "expired"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "blocked")

    def test_unknown_subscription_status_requires_human_review(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["subscription_status"] = "unknown"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "needs_human")

    def test_unverified_authentication_requires_human_review(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["authentication_state"] = "unverified"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "needs_human")

    def test_stale_authentication_requires_status_refresh(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["authentication_observed_at"] = "2026-11-29T08:00:00Z"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "needs_human")
        self.assertIn("Authentication evidence is stale", result["reason"])

    def test_pro_plan_opus_access_uses_runtime_model_evidence(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["plan_tier"] = "pro"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "eligible")
        self.assertTrue(result["advanced_model_available"])
        self.assertEqual(result["recommended_default_model"], "opus")

    def test_template_is_private_and_written_outside_repository(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = account.write_template(Path(temporary) / "accounts" / "claude.json")
            self.assertTrue(output.is_file())
            self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o600)
            self.assertFalse(output.is_relative_to(ROOT))

    def test_template_refuses_to_write_inside_public_repository(self):
        with self.assertRaisesRegex(account.AccountError, "outside the public repository"):
            account.write_template(ROOT / "account-snapshot.json")

    def test_template_does_not_overwrite_an_existing_snapshot(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "existing.json"
            output.write_text("keep", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                account.write_template(output)
            self.assertEqual(output.read_text(encoding="utf-8"), "keep")

    def test_template_cli_uses_private_writer_and_writes_valid_json(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "accounts" / "claude.json"
            with redirect_stdout(io.StringIO()):
                result = account.main(["template", "--output", str(output)])
            self.assertEqual(result, 0)
            self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o600)
            self.assertEqual(stat.S_IMODE(output.parent.stat().st_mode), 0o700)
            rendered = output.read_text(encoding="utf-8")
            self.assertTrue(rendered.endswith("\n"))
            self.assertEqual(json.loads(rendered)["plan_tier"], "unknown")

    def test_template_cli_refuses_repository_paths(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            output = Path(temporary) / "claude.json"
            with redirect_stderr(io.StringIO()):
                result = account.main(["template", "--output", str(output)])
            self.assertEqual(result, 2)
            self.assertFalse(output.exists())

    def test_template_refuses_symbolic_link_destinations(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "target.json"
            target.write_text("preserve", encoding="utf-8")
            link = Path(temporary) / "claude.json"
            link.symlink_to(target)
            with self.assertRaisesRegex(account.AccountError, "symbolic link"):
                account.write_template(link)
            self.assertEqual(target.read_text(encoding="utf-8"), "preserve")

    def test_template_cli_does_not_overwrite_existing_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "claude.json"
            output.write_text("preserve", encoding="utf-8")
            with redirect_stderr(io.StringIO()):
                result = account.main(["template", "--output", str(output)])
            self.assertEqual(result, 2)
            self.assertEqual(output.read_text(encoding="utf-8"), "preserve")


    def test_max_subscription_is_eligible_with_fresh_authoritative_evidence(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "eligible")
        self.assertEqual(result["workload_band"], "balanced")
        self.assertEqual(result["max_concurrent_sessions"], 2)
        self.assertFalse(result["concurrency_increased_by_tier"])
        self.assertTrue(result["advanced_model_available"])

    def test_verified_ultra_adds_long_running_class_but_not_more_concurrency(self):
        snapshot = load_fixture("claude-account-entitlement-ultra.example.json")
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "eligible")
        self.assertIn("long_running", result["eligible_task_classes"])
        self.assertTrue(result["ultra_no_five_hour_limit_applies"])
        self.assertEqual(result["max_concurrent_sessions"], 2)
        self.assertTrue(result["fable_available_by_plan_and_runtime"])

    def test_unverified_ultra_does_not_remove_five_hour_guard(self):
        snapshot = load_fixture("claude-account-entitlement-ultra.example.json")
        snapshot["ultra_verification"] = "unverified"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "eligible")
        self.assertNotIn("long_running", result["eligible_task_classes"])
        self.assertFalse(result["ultra_no_five_hour_limit_applies"])

    def test_unknown_account_fails_closed(self):
        result = account.recommend(load_fixture("claude-account-entitlement-unknown.example.json"), catalog(), self.NOW)
        self.assertEqual(result["status"], "needs_human")

    def test_free_plan_cannot_run_claude_code_subscription(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["plan_tier"] = "free"
        snapshot["auth_method"] = "unknown"
        snapshot["plan_evidence"]["source"] = "claude_settings_billing"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "blocked")

    def test_api_key_auth_is_not_subscription_execution(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["auth_method"] = "api_key"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "blocked")

    def test_api_key_environment_presence_blocks_subscription_dispatch(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["api_key_env_present"] = True
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "blocked")

    def test_manual_usage_observation_never_authorizes_dispatch(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["usage_evidence"]["confidence"] = "observed"
        snapshot["usage_evidence"]["capture_mode"] = "manual_observation"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "needs_human")

    def test_unknown_or_estimated_usage_never_allows_dispatch(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["usage_evidence"]["confidence"] = "estimated"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "needs_human")

    def test_limit_reached_pauses_dispatch(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["usage_state"] = "limit_reached"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "needs_human")

    def test_stale_usage_requires_refresh(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["usage_observed_at"] = "2026-11-29T09:00:00Z"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "needs_human")
        self.assertIn("stale", result["reason"])

    def test_stale_plan_evidence_requires_reverification(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["plan_evidence"]["observed_at"] = "2026-10-01T10:00:00Z"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "needs_human")

    def test_model_not_seen_in_model_command_cannot_be_recommended(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["available_model_aliases"] = ["haiku"]
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "eligible")
        self.assertEqual(result["recommended_default_model"], "haiku")
        self.assertFalse(result["advanced_model_available"])

    def test_team_plan_requires_admin_evidence(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["plan_tier"] = "team_premium"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "needs_human")
        snapshot["plan_evidence"]["source"] = "team_admin"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "eligible")

    def test_fable_requires_exact_runtime_alias_and_separate_usage_evidence(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["cli_version"] = "2.1.321"
        snapshot["available_model_aliases"].append("claude-fable-5-2")
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertFalse(result["fable_available_by_plan_and_runtime"])
        snapshot["feature_usage_evidence"] = load_fixture("claude-account-entitlement-ultra.example.json")["feature_usage_evidence"]
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertTrue(result["fable_usage_evidence_available"])
        self.assertTrue(result["fable_available_by_plan_and_runtime"])

    def test_pro_fable_requires_enabled_and_approved_usage_credits(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["plan_tier"] = "pro"
        snapshot["cli_version"] = "2.1.321"
        snapshot["available_model_aliases"].append("claude-fable-5-2")
        evidence = load_fixture("claude-account-entitlement-ultra.example.json")["feature_usage_evidence"]["fable"]
        evidence["billing_mode"] = "usage_credits"
        evidence["usage_credits_enabled"] = True
        evidence["usage_credits_approved"] = True
        snapshot["feature_usage_evidence"] = {"fable": evidence}
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertTrue(result["fable_available_by_plan_and_runtime"])
        self.assertEqual(result["fable_entitlement_mode"], "usage_credits")

    def test_team_standard_fable_requires_team_admin_and_usage_credit_approval(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["plan_tier"] = "team_standard"
        snapshot["plan_evidence"]["source"] = "team_admin"
        snapshot["cli_version"] = "2.1.321"
        snapshot["available_model_aliases"].append("claude-fable-5-2")
        evidence = load_fixture("claude-account-entitlement-ultra.example.json")["feature_usage_evidence"]["fable"]
        evidence["billing_mode"] = "usage_credits"
        evidence["usage_credits_enabled"] = True
        evidence["usage_credits_approved"] = True
        evidence["source"] = "team_admin"
        evidence["capture_mode"] = "admin_console"
        snapshot["feature_usage_evidence"] = {"fable": evidence}
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertTrue(result["fable_available_by_plan_and_runtime"])

    def test_fable_credits_without_approval_are_not_ready(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["plan_tier"] = "pro"
        snapshot["available_model_aliases"].append("claude-fable-5-2")
        evidence = load_fixture("claude-account-entitlement-ultra.example.json")["feature_usage_evidence"]["fable"]
        evidence["billing_mode"] = "usage_credits"
        evidence["usage_credits_enabled"] = True
        evidence["usage_credits_approved"] = False
        snapshot["feature_usage_evidence"] = {"fable": evidence}
        self.assertFalse(account.recommend(snapshot, catalog(), self.NOW)["fable_available_by_plan_and_runtime"])
    def test_manual_usage_capture_cannot_be_authoritative(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["usage_evidence"]["capture_mode"] = "manual_observation"
        with self.assertRaisesRegex(account.AccountError, "cannot be authoritative"):
            account.validate_snapshot(snapshot, catalog())

    def test_account_template_includes_separate_fable_usage_slot(self):
        template = account.make_template()
        self.assertEqual(template["feature_usage_evidence"], {})
        self.assertEqual(template["usage_evidence"]["capture_mode"], "unknown")

    def test_schema_requires_capture_mode_and_declares_feature_usage_evidence(self):
        schema = json.loads((ROOT / "schemas/claude-account-entitlement.schema.json").read_text(encoding="utf-8"))
        self.assertIn("capture_mode", schema["properties"]["usage_evidence"]["required"])
        self.assertIn("feature_usage_evidence", schema["properties"])
        self.assertIn("cli_version", schema["properties"])
    def test_tier_never_increases_p7_concurrency_cap(self):
        for name in ("claude-account-entitlement-max.example.json", "claude-account-entitlement-ultra.example.json"):
            result = account.recommend(load_fixture(name), catalog(), self.NOW)
            self.assertEqual(result["max_concurrent_sessions"], 2)
            self.assertFalse(result["concurrency_increased_by_tier"])

    def test_private_account_identifiers_and_credentials_are_rejected(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["email"] = "private@example.invalid"
        with self.assertRaisesRegex(account.AccountError, "Private or credential"):
            account.validate_snapshot(snapshot, catalog())

    def test_enterprise_seat_usage_billing_is_not_subscription_allowance(self):
        for tier in ("enterprise_seat", "enterprise_usage_based"):
            snapshot = load_fixture("claude-account-entitlement-max.example.json")
            snapshot["plan_tier"] = tier
            result = account.recommend(snapshot, catalog(), self.NOW)
            self.assertEqual(result["status"], "blocked")

    def test_api_payg_is_not_misrepresented_as_subscription(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["plan_tier"] = "api_payg"
        snapshot["auth_method"] = "api_key"
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(result["status"], "blocked")

    def test_schema_and_all_synthetic_fixtures_are_valid_json(self):
        schema = json.loads((ROOT / "schemas/claude-account-entitlement.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertFalse(schema["additionalProperties"])
        for name in (
            "claude-account-entitlement-max.example.json",
            "claude-account-entitlement-ultra.example.json",
            "claude-account-entitlement-unknown.example.json",
        ):
            snapshot = load_fixture(name)
            account.validate_snapshot(snapshot, catalog())

    def test_email_and_token_values_are_rejected_even_inside_notes(self):
        snapshot = load_fixture("claude-account-entitlement-max.example.json")
        snapshot["notes"] = "contact user@example.invalid"
        with self.assertRaisesRegex(account.AccountError, "Personal email"):
            account.validate_snapshot(snapshot, catalog())
        snapshot["notes"] = "token sk-ant-abcdefghijklmnopqrstuvwxyz"
        with self.assertRaisesRegex(account.AccountError, "Credential-like"):
            account.validate_snapshot(snapshot, catalog())

    def test_catalog_has_sources_and_does_not_claim_fixed_quota(self):
        data = catalog()
        self.assertGreaterEqual(len(data["source_urls"]), 3)
        self.assertFalse(data["capacity_policy"]["tier_may_raise_concurrency"])
        self.assertTrue(data["capacity_policy"]["actual_usage_gate_required_before_each_run"])


if __name__ == "__main__":
    unittest.main()
