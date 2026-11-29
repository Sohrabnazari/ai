#!/usr/bin/env python3
"""Regression tests for the opt-in, local Claude auth-status probe."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import account_entitlement_discovery as discovery
import account_entitlements as inventory_tools


class ClaudeAuthProbeTests(unittest.TestCase):
    def test_authenticated_cli_status_is_reduced_to_allowlisted_fields(self):
        calls = []

        def run(args, **kwargs):
            calls.append((args, kwargs))
            return SimpleNamespace(
                returncode=0,
                stdout=json.dumps({
                    "authMethod": "claude.ai",
                    "configDirectory": "/home/private-user/.claude",
                    "loginExpiresAt": "2026-12-01T12:00:00Z",
                    "unexpected": "must-not-be-retained",
                }),
                stderr="private stderr must not be returned",
            )

        result = discovery.probe_claude_auth(
            which=lambda name: "/usr/bin/claude",
            run=run,
            environ={"PATH": "/usr/bin", "HOME": "/home/private-user", "ANTHROPIC_API_KEY": "do-not-forward"},
            now=discovery.datetime(2026, 11, 29, 0, 0, tzinfo=discovery.timezone.utc),
        )
        self.assertEqual(result["status"], "authenticated")
        self.assertTrue(result["command_executed"])
        self.assertEqual(result["auth_method"], "claude.ai")
        self.assertEqual(result["login_expires_at"], "2026-12-01T12:00:00Z")
        self.assertFalse(result["config_directory_retained"])
        self.assertFalse(result["raw_output_retained"])
        self.assertNotIn("configDirectory", json.dumps(result))
        self.assertNotIn("private-user", json.dumps(result))
        self.assertNotIn("unexpected", json.dumps(result))
        self.assertNotIn("private stderr", json.dumps(result))
        args, kwargs = calls[0]
        self.assertEqual(args, ["/usr/bin/claude", "auth", "status"])
        self.assertEqual(kwargs["timeout"], 8)
        self.assertNotIn("ANTHROPIC_API_KEY", kwargs["env"])
        self.assertEqual(set(kwargs["env"]), {"PATH", "HOME"})

    def test_api_key_auth_is_reported_without_inferring_subscription(self):
        result = discovery.probe_claude_auth(
            which=lambda _name: "/usr/bin/claude",
            run=lambda *_args, **_kwargs: SimpleNamespace(
                returncode=0, stdout='{"authMethod":"api_key"}', stderr=""
            ),
            environ={},
        )
        self.assertEqual(result["status"], "authenticated")
        self.assertEqual(result["auth_method"], "api_key")
        self.assertEqual(result["plan_tier"], "not_inspected")
        self.assertEqual(result["quota"], "not_inspected")

    def test_exit_code_one_and_none_method_means_unauthenticated(self):
        result = discovery.probe_claude_auth(
            which=lambda _name: "/usr/bin/claude",
            run=lambda *_args, **_kwargs: SimpleNamespace(
                returncode=1, stdout='{"authMethod":"none"}', stderr=""
            ),
            environ={},
        )
        self.assertEqual(result["status"], "unauthenticated")
        self.assertEqual(result["auth_method"], "none")

    def test_exit_status_mismatch_fails_closed(self):
        result = discovery.probe_claude_auth(
            which=lambda _name: "/usr/bin/claude",
            run=lambda *_args, **_kwargs: SimpleNamespace(
                returncode=1, stdout='{"authMethod":"claude.ai"}', stderr="secret"
            ),
            environ={},
        )
        self.assertEqual(result["status"], "unknown")
        self.assertEqual(result["reason_code"], "exit_status_inconsistent")

    def test_missing_cli_does_not_execute_a_command(self):
        def unexpected_run(*_args, **_kwargs):
            self.fail("The CLI must not run when it is not installed.")

        result = discovery.probe_claude_auth(which=lambda _name: None, run=unexpected_run, environ={})
        self.assertEqual(result["reason_code"], "cli_not_installed")
        self.assertFalse(result["command_executed"])
        self.assertEqual(result["status"], "unknown")

    def test_timeout_returns_unknown_without_exposing_output(self):
        def timeout(*_args, **_kwargs):
            raise subprocess.TimeoutExpired("claude auth status", 8, output="private")

        result = discovery.probe_claude_auth(
            which=lambda _name: "/usr/bin/claude", run=timeout, environ={}
        )
        self.assertEqual(result["reason_code"], "timeout")
        self.assertTrue(result["command_executed"])
        self.assertEqual(result["status"], "unknown")
        self.assertNotIn("private", json.dumps(result))

    def test_elapsed_login_expiry_is_reported_as_expired(self):
        result = discovery.probe_claude_auth(
            which=lambda _name: "/usr/bin/claude",
            run=lambda *_args, **_kwargs: SimpleNamespace(
                returncode=0,
                stdout='{"authMethod":"claude.ai","loginExpiresAt":"2020-01-01T00:00:00Z"}',
                stderr="",
            ),
            environ={},
            now=discovery.datetime(2026, 11, 29, 0, 0, tzinfo=discovery.timezone.utc),
        )
        self.assertEqual(result["status"], "expired")
        self.assertEqual(result["reason_code"], "login_expiry_elapsed")

    def test_invalid_json_and_unknown_methods_fail_closed(self):
        invalid = discovery.probe_claude_auth(
            which=lambda _name: "/usr/bin/claude",
            run=lambda *_args, **_kwargs: SimpleNamespace(returncode=0, stdout="not-json", stderr="secret"),
            environ={},
        )
        unsupported = discovery.probe_claude_auth(
            which=lambda _name: "/usr/bin/claude",
            run=lambda *_args, **_kwargs: SimpleNamespace(
                returncode=0, stdout='{"authMethod":"future-provider-mode"}', stderr=""
            ),
            environ={},
        )
        self.assertEqual(invalid["reason_code"], "invalid_output")
        self.assertEqual(unsupported["reason_code"], "unsupported_auth_method")
        self.assertEqual(invalid["status"], "unknown")
        self.assertEqual(unsupported["status"], "unknown")

    def test_probe_integration_captures_plan_separately_and_keeps_quota_unknown(self):
        answers = iter(["claude-primary", "paid_individual", "Max", "active", "subscription", "sonnet"])
        probe = {
            "status": "authenticated",
            "auth_method": "claude.ai",
            "login_expires_at": "2026-12-01T12:00:00Z",
        }
        record = discovery.prompt_capture("anthropic", input_fn=lambda _prompt: next(answers), auth_probe=probe)
        self.assertEqual(record["plan_tier"], "paid_individual")
        self.assertEqual(record["authentication"]["status"], "verified")
        self.assertEqual(record["authentication"]["method"], "provider_cli")
        self.assertEqual(record["authentication"]["source"], "claude_auth_status")
        self.assertEqual(record["authentication"]["auth_method_detail"], "claude.ai")
        self.assertEqual(record["authentication"]["login_expires_at"], "2026-12-01T12:00:00Z")
        self.assertEqual(record["quota"]["state"], "unknown")
        self.assertEqual(inventory_tools.validate_inventory({
            **discovery.empty_inventory(), "accounts": [record]
        })["account_count"], 1)

    def test_api_key_probe_cannot_be_saved_as_subscription_billing(self):
        answers = iter(["claude-primary", "paid_individual", "Max", "active", "subscription", "sonnet"])
        probe = {"status": "authenticated", "auth_method": "api_key", "login_expires_at": None}
        with self.assertRaisesRegex(inventory_tools.InventoryError, "API-key authentication"):
            discovery.prompt_capture("anthropic", input_fn=lambda _prompt: next(answers), auth_probe=probe)

    def test_unknown_auth_method_blocks_account_eligibility(self):
        record = discovery.build_account_record(
            provider="anthropic",
            account_ref="claude-primary",
            plan_tier="paid_individual",
            plan_name="Max",
            subscription_status="active",
            billing_mode="subscription",
            auth_method="unknown",
            auth_status="verified",
            models=["sonnet"],
            auth_source="claude_auth_status",
            auth_method_detail="third_party",
        )
        result = inventory_tools.evaluate_account(record, "sonnet")
        self.assertFalse(result["account_eligible"])
        self.assertIn("authentication_method_unknown", result["reasons"])

    def test_probe_fixture_is_synthetic_and_schema_aligned(self):
        fixture = json.loads((ROOT / "tests/platform/fixtures/claude-auth-status-probe.example.json").read_text(encoding="utf-8"))
        schema = json.loads((ROOT / "schemas" / "claude-auth-status-probe.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(set(fixture), set(schema["required"]))
        self.assertEqual(fixture["provider"], "anthropic")
        self.assertTrue(fixture["command_executed"])
        self.assertEqual(fixture["plan_tier"], "not_inspected")
        self.assertEqual(fixture["quota"], "not_inspected")
        self.assertFalse(fixture["credential_values_retained"])


if __name__ == "__main__":
    unittest.main()
