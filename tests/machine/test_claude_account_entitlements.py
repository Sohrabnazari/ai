#!/usr/bin/env python3
"""Tests for tier-aware Claude account entitlement evidence and recommendations."""
import copy
import json
import sys
import tempfile
import unittest
from unittest.mock import Mock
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



    def test_native_auth_probe_reads_only_sanitized_json_fields(self):
        payload = {
            "loggedIn": True,
            "authMethod": "claude.ai",
            "email": "private@example.invalid",
            "accountId": "private-account-id",
            "configDirectory": "/home/private/.claude",
        }
        runner = Mock(return_value=type("Completed", (), {
            "returncode": 0,
            "stdout": json.dumps(payload),
            "stderr": "private diagnostic output",
        })())
        result = account.probe_claude_auth(
            runner=runner,
            which=lambda name: "/usr/bin/claude",
            environ={},
            now=self.NOW,
        )
        self.assertEqual(result["probe_status"], "authenticated")
        self.assertEqual(result["auth_kind"], "claude_account")
        self.assertEqual(result["authentication_state"], "verified")
        self.assertNotIn("email", json.dumps(result))
        self.assertNotIn("accountId", json.dumps(result))
        runner.assert_called_once_with(
            ["/usr/bin/claude", "auth", "status"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )

    def test_native_auth_probe_uses_documented_exit_code_without_login_flag(self):
        runner = Mock(return_value=type("Completed", (), {
            "returncode": 0,
            "stdout": json.dumps({"authMethod": "claude.ai"}),
            "stderr": "",
        })())
        result = account.probe_claude_auth(
            runner=runner,
            which=lambda name: "/usr/bin/claude",
            environ={},
            now=self.NOW,
        )
        self.assertTrue(result["logged_in"])
        self.assertEqual(result["auth_kind"], "claude_account")
        self.assertEqual(result["authentication_state"], "verified")

    def test_api_key_environment_presence_overrides_subscription_auth_kind(self):
        runner = Mock(return_value=type("Completed", (), {
            "returncode": 0,
            "stdout": json.dumps({"loggedIn": True, "authMethod": "claude.ai"}),
            "stderr": "",
        })())
        result = account.probe_claude_auth(
            runner=runner,
            which=lambda name: "/usr/bin/claude",
            environ={"ANTHROPIC_API_KEY": "must-never-be-returned"},
            now=self.NOW,
        )
        self.assertTrue(result["api_key_env_present"])
        self.assertEqual(result["auth_kind"], "api_key")
        self.assertNotIn("must-never-be-returned", json.dumps(result))

    def test_oauth_token_is_ambiguous_between_subscription_and_console_billing(self):
        runner = Mock(return_value=type("Completed", (), {
            "returncode": 0,
            "stdout": json.dumps({"loggedIn": True, "authMethod": "oauth_token"}),
            "stderr": "",
        })())
        result = account.probe_claude_auth(
            runner=runner,
            which=lambda name: "/usr/bin/claude",
            environ={},
            now=self.NOW,
        )
        self.assertTrue(result["logged_in"])
        self.assertEqual(result["auth_kind"], "unknown")

    def test_auth_token_environment_presence_also_blocks_subscription_auth(self):
        runner = Mock(return_value=type("Completed", (), {
            "returncode": 0,
            "stdout": json.dumps({"loggedIn": True, "authMethod": "claude.ai"}),
            "stderr": "",
        })())
        result = account.probe_claude_auth(
            runner=runner,
            which=lambda name: "/usr/bin/claude",
            environ={"ANTHROPIC_AUTH_TOKEN": "must-never-be-returned"},
            now=self.NOW,
        )
        self.assertTrue(result["api_key_env_present"])
        self.assertEqual(result["auth_kind"], "api_key")
        self.assertNotIn("must-never-be-returned", json.dumps(result))

    def test_native_auth_probe_handles_missing_cli_and_invalid_json(self):
        missing = account.probe_claude_auth(which=lambda name: None, environ={}, now=self.NOW)
        self.assertEqual(missing["probe_status"], "cli_missing")
        self.assertEqual(missing["authentication_state"], "unknown")
        runner = Mock(return_value=type("Completed", (), {
            "returncode": 0, "stdout": "not-json", "stderr": "private output"
        })())
        invalid = account.probe_claude_auth(
            runner=runner, which=lambda name: "/usr/bin/claude", environ={}, now=self.NOW
        )
        self.assertEqual(invalid["probe_status"], "invalid_response")
        self.assertNotIn("private output", json.dumps(invalid))

    def test_ultra_capture_requires_explicit_settings_and_usage_confirmation(self):
        probe = {
            "probe_status": "authenticated",
            "cli_available": True,
            "logged_in": True,
            "auth_kind": "claude_account",
            "api_key_env_present": False,
            "authentication_state": "verified",
            "authentication_observed_at": self.NOW.isoformat(),
        }
        answers = iter(["ultra", "yes", "active", "yes", "yes", "available", "yes", "haiku, sonnet, opus"])
        snapshot = account.capture_account_snapshot(
            probe, "claude-primary", input_fn=lambda prompt: next(answers), now=self.NOW
        )
        self.assertEqual(snapshot["plan_tier"], "ultra")
        self.assertEqual(snapshot["auth_method"], "claude_subscription")
        self.assertEqual(snapshot["plan_evidence"]["source"], "claude_settings_billing")
        self.assertEqual(snapshot["subscription_status"], "active")
        self.assertEqual(snapshot["ultra_verification"], "verified")
        self.assertEqual(snapshot["usage_evidence"]["confidence"], "observed")
        self.assertEqual(snapshot["usage_evidence"]["capture_mode"], "manual_observation")
        self.assertEqual(snapshot["models_source"], "claude_code_model")
        self.assertEqual(snapshot["available_model_aliases"], ["haiku", "opus", "sonnet"])
        account.validate_snapshot(snapshot, catalog())

    def test_manual_usage_observation_never_authorizes_automated_dispatch(self):
        probe = {
            "probe_status": "authenticated", "cli_available": True, "logged_in": True,
            "auth_kind": "claude_account", "api_key_env_present": False,
            "authentication_state": "verified", "authentication_observed_at": self.NOW.isoformat(),
        }
        answers = iter(["max", "yes", "active", "yes", "available", "yes", "haiku, sonnet"])
        snapshot = account.capture_account_snapshot(
            probe, "claude-primary", input_fn=lambda prompt: next(answers), now=self.NOW
        )
        result = account.recommend(snapshot, catalog(), self.NOW)
        self.assertEqual(snapshot["usage_evidence"]["confidence"], "observed")
        self.assertEqual(result["status"], "needs_human")
        self.assertIn("not authoritatively available", result["reason"])

    def test_enterprise_usage_billing_is_not_subscription_allowance(self):
        for tier in ("enterprise_seat", "enterprise_usage_based"):
            snapshot = load_fixture("claude-account-entitlement-max.example.json")
            snapshot["plan_tier"] = tier
            result = account.recommend(snapshot, catalog(), self.NOW)
            self.assertEqual(result["status"], "blocked")

    def test_unverified_plan_never_becomes_subscription_auth(self):
        probe = {
            "probe_status": "authenticated",
            "cli_available": True,
            "logged_in": True,
            "auth_kind": "claude_account",
            "api_key_env_present": False,
            "authentication_state": "verified",
            "authentication_observed_at": self.NOW.isoformat(),
        }
        answers = iter(["ultra", "no", "no", "no", "no"])
        snapshot = account.capture_account_snapshot(
            probe, "claude-primary", input_fn=lambda prompt: next(answers), now=self.NOW
        )
        self.assertEqual(snapshot["plan_evidence"]["state"], "unverified")
        self.assertEqual(snapshot["auth_method"], "unknown")
        self.assertEqual(snapshot["subscription_status"], "unknown")

    def test_private_snapshot_is_mode_600_and_never_overwrites(self):
        snapshot = account.make_template()
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "claude-account.json"
            saved = account.write_private_snapshot(output, snapshot)
            self.assertEqual(saved.stat().st_mode & 0o777, 0o600)
            with self.assertRaisesRegex(account.AccountError, "Refusing to overwrite"):
                account.write_private_snapshot(output, snapshot)

    def test_private_snapshot_rejects_symlink_destination(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "target.json"
            link = Path(directory) / "account.json"
            link.symlink_to(target)
            with self.assertRaisesRegex(account.AccountError, "symlink"):
                account.write_private_snapshot(link, account.make_template())
            self.assertFalse(target.exists())

    def test_private_snapshot_refuses_public_repository_paths(self):
        output = account.ROOT / ".account-snapshot-test.json"
        with self.assertRaisesRegex(account.AccountError, "inside the public repository"):
            account.write_private_snapshot(output, account.make_template())
        self.assertFalse(output.exists())

if __name__ == "__main__":
    unittest.main()
