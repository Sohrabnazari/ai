#!/usr/bin/env python3
"""Regression tests for account-entitlement preflight safety and policy."""
import json
import os
import tempfile
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.account_entitlement_preflight import (
    apply_claude_environment_overrides, build_report, normalize_claude_auth, resolve_capabilities, write_exclusive,
)


class ClaudeAuthTests(unittest.TestCase):
    def test_subscription_auth_is_whitelisted(self):
        method, status = normalize_claude_auth({
            "authMethod": "claude.ai",
            "email": "private@example.invalid",
            "configDirectory": "/private/home/.claude",
            "oauthToken": "must-not-be-kept",
        }, 0)
        self.assertEqual((method, status), ("claude.ai", "authenticated"))

    def test_api_key_auth_is_not_subscription_auth(self):
        self.assertEqual(normalize_claude_auth({"authMethod": "api_key"}, 0),
                         ("api_key", "authenticated"))

    def test_unknown_auth_method_is_not_promoted(self):
        self.assertEqual(normalize_claude_auth({"authMethod": "future_auth"}, 0),
                         ("unknown", "unknown"))

    def test_api_key_environment_override_takes_precedence_without_exposing_value(self):
        self.assertEqual(
            apply_claude_environment_overrides("claude.ai", "authenticated",
                                               {"ANTHROPIC_API_KEY": "never-print-this"}),
            ("api_key", "authenticated"),
        )

    def test_custom_endpoint_is_not_classified_as_subscription(self):
        self.assertEqual(
            apply_claude_environment_overrides("claude.ai", "authenticated",
                                               {"ANTHROPIC_BASE_URL": "https://private.invalid"}),
            ("third_party", "authenticated"),
        )

    def test_logged_out_status(self):
        self.assertEqual(normalize_claude_auth({"authMethod": "none"}, 1),
                         ("none", "unauthenticated"))


class CapabilityTests(unittest.TestCase):
    def test_claude_pro_subscription_enables_claude_code(self):
        result = resolve_capabilities("claude-code", "pro", True, "claude.ai", "authenticated")
        self.assertEqual(result["subscription_coding_cli"], "available")
        self.assertEqual(result["api_billing"], "unavailable")

    def test_claude_free_does_not_enable_claude_code(self):
        result = resolve_capabilities("claude-code", "free", True, "claude.ai", "authenticated")
        self.assertEqual(result["subscription_coding_cli"], "unavailable")

    def test_paid_plan_with_api_key_is_not_subscription_execution(self):
        result = resolve_capabilities("claude-code", "max", True, "api_key", "authenticated")
        self.assertEqual(result["subscription_coding_cli"], "unavailable")

    def test_paid_plan_without_auth_probe_remains_unverified(self):
        result = resolve_capabilities("claude-code", "max", True, "unknown", "not_probed")
        self.assertEqual(result["subscription_coding_cli"], "unverified")

    def test_enterprise_requires_seat_type_evidence(self):
        result = resolve_capabilities("claude-code", "enterprise", True, "claude.ai", "authenticated")
        self.assertEqual(result["subscription_coding_cli"], "unverified")

    def test_unknown_tier_never_enables_paid_capabilities(self):
        result = resolve_capabilities("claude-code", "unknown", False, "claude.ai", "authenticated")
        self.assertTrue(all(value == "unverified" for key, value in result.items()
                            if key != "api_billing"))
        self.assertEqual(result["api_billing"], "unavailable")

    def test_chatgpt_free_is_interactive_only_not_api_credit(self):
        result = resolve_capabilities("chatgpt", "free", True, "unknown", "not_probed")
        self.assertEqual(result["interactive_chat"], "available")
        self.assertEqual(result["api_billing"], "unavailable")
        self.assertEqual(result["subscription_coding_cli"], "unverified")


class ReportPrivacyTests(unittest.TestCase):
    def test_plan_requires_explicit_confirmation(self):
        with self.assertRaises(ValueError):
            build_report("chatgpt", "free", False, "provider-account-settings", "unknown", "not_probed")

    def test_api_billing_cannot_be_enabled_by_this_tool(self):
        with self.assertRaises(ValueError):
            build_report("claude-code", "unknown", False, "not-verified", "api_key", "authenticated", True)

    def test_output_is_private_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "private" / "account.json"
            report = build_report("claude-code", "unknown", False, "not-verified", "unknown", "not_probed")
            write_exclusive(path, report)
            self.assertEqual(os.stat(path).st_mode & 0o777, 0o600)
            content = path.read_text(encoding="utf-8")
            self.assertNotIn("email", content)
            self.assertNotIn("oauthToken", content)
            with self.assertRaises(FileExistsError):
                write_exclusive(path, report)


if __name__ == "__main__":
    unittest.main()
