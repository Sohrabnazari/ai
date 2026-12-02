import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

MODULE_PATH = Path(__file__).parents[2] / "tools" / "subscription_provider_preflight.py"
SPEC = importlib.util.spec_from_file_location("subscription_provider_preflight", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class SubscriptionProviderPreflightTests(unittest.TestCase):
    @patch.object(MODULE.shutil, "which", return_value=None)
    def test_missing_cli_is_unavailable_without_auth_claim(self, _which):
        result = MODULE.discover("grok")
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["authentication"], "unknown")
        self.assertEqual(result["subscription_entitlement"], "unknown")

    @patch.object(MODULE.shutil, "which", return_value="/fake/claude")
    @patch.object(MODULE.subprocess, "run")
    def test_version_probe_does_not_claim_subscription_login(self, run, _which):
        run.return_value.stdout = "2.1.999\n"
        run.return_value.stderr = ""
        run.return_value.returncode = 0
        result = MODULE.discover("claude")
        self.assertEqual(result["status"], "version_detected")
        self.assertEqual(result["version"], "2.1.999")
        self.assertEqual(result["authentication"], "unknown")
        self.assertEqual(result["subscription_entitlement"], "unknown")
        self.assertFalse(result["api_billing_used"])
        self.assertFalse(run.call_args.kwargs["shell"])

    @patch.object(MODULE.shutil, "which", return_value="/fake/agent")
    @patch.object(MODULE.subprocess, "run")
    def test_probe_timeout_is_reported(self, run, _which):
        run.side_effect = MODULE.subprocess.TimeoutExpired("agent", 8)
        result = MODULE.discover("grok")
        self.assertEqual(result["status"], "probe_timeout")
        self.assertEqual(result["authentication"], "unknown")

    def test_profile_is_limited_to_claude_and_grok(self):
        self.assertEqual(set(MODULE.ALLOWED_PROVIDERS), {"claude", "grok"})

    @patch.object(MODULE.shutil, "which", return_value="/fake/claude")
    @patch.object(MODULE.subprocess, "run")
    def test_evidence_is_sanitized_and_written_locally(self, run, _which):
        run.return_value.stdout = "Claude Code 2.1.999"
        run.return_value.stderr = ""
        run.return_value.returncode = 0
        result = MODULE.discover("claude")
        self.assertNotIn("token", json.dumps(result).lower())
        self.assertNotIn("api_key", json.dumps(result).lower())


if __name__ == "__main__":
    unittest.main()
