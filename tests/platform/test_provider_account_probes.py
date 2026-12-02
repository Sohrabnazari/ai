from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import provider_account_probes as probes
from provider_account_inventory import account_report, validate_inventory


def fixture():
    return json.loads((ROOT / "registry/provider-account-inventory.example.json").read_text(encoding="utf-8"))


def fake_runner(stdout: str, returncode: int = 0):
    def run(command, **kwargs):
        assert kwargs.get("shell") is False
        assert kwargs.get("timeout") == 15
        return SimpleNamespace(returncode=returncode, stdout=stdout, stderr="sensitive stderr must not be saved")
    return run


class ProviderAccountProbeTests(unittest.TestCase):
    def test_claude_probe_keeps_only_allowlisted_auth_method(self):
        data = fixture()
        with patch.object(probes.shutil, "which", return_value="/usr/bin/claude"):
            summary = probes.probe_auth(
                data, "acct_claude-primary", "claude-code",
                now="2026-11-29T18:00:00Z",
                runner=fake_runner('{"authMethod":"claude.ai","configDirectory":"/private/home/.claude","email":"private@example.invalid","accessToken":"secret"}'),
            )
        account = data["accounts"][0]
        rendered = json.dumps(data)
        self.assertEqual(account["auth_state"], "connected")
        self.assertEqual(account["auth_method"], "claude_subscription")
        self.assertEqual(account["auth_evidence"]["level"], "observed")
        self.assertFalse(summary["raw_cli_output_saved"])
        self.assertNotIn("private@example.invalid", rendered)
        self.assertNotIn("/private/home", rendered)
        self.assertNotIn("accessToken", rendered)
        self.assertNotIn("secret", rendered)
        self.assertEqual(account["plan"]["tier_id"], "max")

    def test_codex_probe_distinguishes_chatgpt_subscription_login(self):
        data = fixture()
        with patch.object(probes.shutil, "which", return_value="/usr/bin/codex"):
            summary = probes.probe_auth(
                data, "acct_codex-primary", "codex-cli",
                now="2026-11-29T18:00:00Z",
                runner=fake_runner("Logged in using ChatGPT\nSigned in as private@example.invalid"),
            )
        account = data["accounts"][3]
        self.assertEqual(account["auth_state"], "connected")
        self.assertEqual(account["auth_method"], "chatgpt_subscription")
        self.assertEqual(summary["plan_tier_changed"], False)
        self.assertNotIn("private@example.invalid", json.dumps(data))

    def test_codex_api_key_is_not_misclassified_as_subscription(self):
        data = fixture()
        with patch.object(probes.shutil, "which", return_value="/usr/bin/codex"):
            probes.probe_auth(
                data, "acct_codex-primary", "codex-cli",
                runner=fake_runner("Logged in using API key"),
            )
        account = data["accounts"][3]
        self.assertEqual(account["auth_state"], "connected")
        self.assertEqual(account["auth_method"], "api_key")

    def test_codex_workload_identity_is_reported_without_token_data(self):
        data = fixture()
        with patch.object(probes.shutil, "which", return_value="/usr/bin/codex"):
            probes.probe_auth(
                data, "acct_codex-primary", "codex-cli",
                runner=fake_runner("Logged in using workload identity"),
            )
        self.assertEqual(data["accounts"][3]["auth_method"], "workload_identity")

    def test_unknown_cli_method_stays_unknown(self):
        data = fixture()
        with patch.object(probes.shutil, "which", return_value="/usr/bin/codex"):
            probes.probe_auth(
                data, "acct_codex-primary", "codex-cli",
                runner=fake_runner("Logged in with an unrecognized method"),
            )
        self.assertEqual(data["accounts"][3]["auth_state"], "connected")
        self.assertEqual(data["accounts"][3]["auth_method"], "unknown")

    def test_nonzero_status_marks_account_disconnected(self):
        data = fixture()
        with patch.object(probes.shutil, "which", return_value="/usr/bin/codex"):
            probes.probe_auth(
                data, "acct_codex-primary", "codex-cli",
                runner=fake_runner("Not logged in", returncode=1),
            )
        self.assertEqual(data["accounts"][3]["auth_state"], "disconnected")
        self.assertEqual(data["accounts"][3]["auth_method"], "none")

    def test_probe_rejects_wrong_provider_client_pair(self):
        with self.assertRaisesRegex(probes.ProbeError, "Anthropic"):
            probes.probe_auth(fixture(), "acct_codex-primary", "claude-code", runner=fake_runner("{}"))

    def test_missing_cli_does_not_change_inventory(self):
        data = fixture()
        before = copy.deepcopy(data)
        with patch.object(probes.shutil, "which", return_value=None):
            with self.assertRaisesRegex(probes.ProbeError, "not found"):
                probes.probe_auth(data, "acct_codex-primary", "codex-cli")
        self.assertEqual(data, before)

    def test_plan_attestation_records_exact_operator_verified_tier_only(self):
        data = fixture()
        before_usage = copy.deepcopy(data["accounts"][0]["usage"])
        before_caps = copy.deepcopy(data["accounts"][0]["capabilities"])
        summary = probes.attest_plan(
            data, "acct_claude-primary", "subscription", "max_20x", "Claude Max 20x",
            now="2026-11-29T18:00:00Z",
        )
        plan = data["accounts"][0]["plan"]
        self.assertEqual(plan["tier_id"], "max_20x")
        self.assertEqual(plan["tier_label"], "Claude Max 20x")
        self.assertEqual(plan["evidence"]["level"], "operator_verified")
        self.assertEqual(plan["evidence"]["source"], "official_account_portal")
        self.assertEqual(data["accounts"][0]["usage"], before_usage)
        self.assertEqual(data["accounts"][0]["capabilities"], before_caps)
        self.assertEqual(summary["usage_changed"], False)

    def test_free_tier_can_be_recorded_without_inventing_paid_entitlements(self):
        data = fixture()
        probes.attest_plan(data, "acct_codex-primary", "free", "free", "ChatGPT Free")
        account = data["accounts"][3]
        self.assertEqual(account["plan"]["billing_mode"], "free")
        self.assertEqual(account["plan"]["tier_id"], "free")
        self.assertEqual(account["plan"]["evidence"]["level"], "operator_verified")
        self.assertEqual(account["usage"]["state"], "unknown")

    def test_plan_attestation_rejects_unknown_or_identity_like_labels(self):
        data = fixture()
        with self.assertRaisesRegex(probes.ProbeError, "Unknown plans"):
            probes.attest_plan(data, "acct_codex-primary", "subscription", "unknown", "Not verified")
        with self.assertRaisesRegex(probes.ProbeError, "not an account identity"):
            probes.attest_plan(data, "acct_codex-primary", "subscription", "pro", "person@example.invalid")

    def test_account_alias_confirmation_requires_explicit_operator_action(self):
        data = fixture()
        with patch.object(probes.shutil, "which", return_value="/usr/bin/codex"):
            probes.probe_auth(data, "acct_codex-primary", "codex-cli", runner=fake_runner("Logged in using ChatGPT"))
        with self.assertRaisesRegex(probes.ProbeError, "Explicit confirmation"):
            probes.confirm_account(data, "acct_codex-primary", False)
        result = probes.confirm_account(data, "acct_codex-primary", True, now="2026-11-29T18:00:00Z")
        self.assertEqual(result["auth_evidence"], "operator_verified")
        self.assertEqual(data["accounts"][3]["auth_evidence"]["source"], "manual_entry")

    def test_observed_login_means_available_but_not_routing_ready(self):
        data = fixture()
        account = data["accounts"][0]
        account["auth_state"] = "connected"
        account["auth_method"] = "claude_subscription"
        account["auth_evidence"] = {
            "level": "observed", "source": "provider_cli", "verified_at": "2026-11-29T17:00:00Z"
        }
        account["usage"] = {
            "state": "available", "confidence": "authoritative",
            "source": "official_account_portal", "observed_at": "2026-11-29T17:00:00Z",
            "remaining_percent": 75
        }
        validate_inventory(data)
        row = account_report(data)["accounts"][0]
        self.assertTrue(row["account_available"])
        self.assertFalse(row["routing_ready"])

    def test_api_key_login_cannot_use_subscription_entitlement(self):
        data = fixture()
        account = data["accounts"][0]
        account["auth_state"] = "connected"
        account["auth_method"] = "api_key"
        account["auth_evidence"] = {
            "level": "operator_verified", "source": "manual_entry", "verified_at": "2026-11-29T17:00:00Z"
        }
        account["usage"] = {
            "state": "available", "confidence": "authoritative",
            "source": "official_account_portal", "observed_at": "2026-11-29T17:00:00Z",
            "remaining_percent": 75
        }
        row = account_report(data)["accounts"][0]
        self.assertFalse(row["billing_auth_compatible"])
        self.assertFalse(row["routing_ready"])

    def test_routing_requires_verified_plan_tier(self):
        data = fixture()
        account = data["accounts"][0]
        account["plan"] = {
            "billing_mode": "unknown", "tier_id": "unknown", "tier_label": "Not verified",
            "evidence": {"level": "unknown", "source": "unknown", "verified_at": None}
        }
        account["usage"] = {
            "state": "available", "confidence": "authoritative",
            "source": "official_account_portal", "observed_at": "2026-11-29T17:00:00Z",
            "remaining_percent": 75
        }
        row = account_report(data)["accounts"][0]
        self.assertFalse(row["routing_ready"])
        self.assertEqual(row["plan_evidence"], "unknown")

    def test_private_inventory_writer_refuses_repository_paths(self):
        with self.assertRaisesRegex(probes.ProbeError, "outside the repository"):
            probes.save_inventory(ROOT / "inventory.json", fixture())

    def test_private_inventory_writer_sets_owner_only_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "inventory.json"
            target.write_text(json.dumps(fixture()), encoding="utf-8")
            probes.save_inventory(target, fixture())
            self.assertEqual(target.stat().st_mode & 0o777, 0o600)
            validate_inventory(json.loads(target.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
