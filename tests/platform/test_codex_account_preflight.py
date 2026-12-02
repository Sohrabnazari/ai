from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import codex_account_preflight as preflight
from provider_account_inventory import account_report, validate_inventory

FIXTURE = json.loads((ROOT / "registry/provider-account-inventory.example.json").read_text(encoding="utf-8"))


class FakeResult:
    def __init__(self, returncode: int, stdout: str = "", stderr: str = ""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


class CodexAccountPreflightTests(unittest.TestCase):
    def fake_runner(self, responses):
        def run(argv, **kwargs):
            if argv[-1] == "--version":
                return responses["version"]
            if argv[-2:] == ["login", "status"]:
                return responses["status"]
            raise AssertionError(f"Unexpected command: {argv}")
        return run

    def test_chatgpt_login_is_observed_without_exposing_identity(self):
        runner = self.fake_runner({
            "version": FakeResult(0, "codex-cli 0.50.1\n"),
            "status": FakeResult(0, "Logged in using ChatGPT account: private@example.invalid\n"),
        })
        result = preflight.probe_codex(
            which=lambda _: "/usr/bin/codex",
            runner=runner,
            observed_at="2026-11-29T17:00:00Z",
        )
        account = result["account"]
        self.assertEqual(result["cli_version"], "0.50.1")
        self.assertEqual(account["auth_state"], "connected")
        self.assertEqual(account["auth_evidence"]["level"], "observed")
        self.assertEqual(account["auth_evidence"]["source"], "provider_cli")
        self.assertEqual(account["plan"]["tier_id"], "unknown")
        self.assertEqual(account["usage"]["state"], "unknown")
        self.assertNotIn("private@example.invalid", json.dumps(result))

    def test_api_key_auth_is_observed_but_not_mislabeled_as_subscription(self):
        runner = self.fake_runner({
            "version": FakeResult(0, "codex 1.2.3"),
            "status": FakeResult(0, "Logged in using API key"),
        })
        result = preflight.probe_codex(which=lambda _: "/usr/bin/codex", runner=runner)
        self.assertEqual(result["account"]["auth_state"], "connected")
        self.assertIn("api_key", result["account"]["notes"])
        self.assertEqual(result["account"]["plan"]["billing_mode"], "unknown")
        self.assertEqual(result["account"]["plan"]["tier_id"], "unknown")

    def test_not_logged_in_is_disconnected(self):
        runner = self.fake_runner({
            "version": FakeResult(0, "codex-cli 1.2.3"),
            "status": FakeResult(1, "Not logged in. Run codex login."),
        })
        result = preflight.probe_codex(which=lambda _: "/usr/bin/codex", runner=runner)
        self.assertEqual(result["account"]["auth_state"], "disconnected")
        self.assertEqual(result["account"]["auth_evidence"]["level"], "observed")

    def test_unrecognized_output_fails_closed(self):
        runner = self.fake_runner({
            "version": FakeResult(0, "codex-cli 1.2.3"),
            "status": FakeResult(0, "Status check completed."),
        })
        result = preflight.probe_codex(which=lambda _: "/usr/bin/codex", runner=runner)
        self.assertEqual(result["account"]["auth_state"], "unknown")
        self.assertEqual(result["account"]["auth_evidence"]["level"], "unknown")

    def test_missing_cli_is_unknown_not_disconnected(self):
        result = preflight.probe_codex(which=lambda _: None)
        self.assertFalse(result["cli_installed"])
        self.assertEqual(result["account"]["auth_state"], "unknown")

    def test_timeout_is_unknown_and_raw_output_is_never_returned(self):
        def runner(argv, **kwargs):
            if argv[-1] == "--version":
                return FakeResult(0, "codex-cli 1.2.3")
            raise subprocess.TimeoutExpired(argv, kwargs["timeout"], output="private@example.invalid")
        result = preflight.probe_codex(which=lambda _: "/usr/bin/codex", runner=runner)
        self.assertEqual(result["account"]["auth_state"], "unknown")
        self.assertNotIn("private@example.invalid", json.dumps(result))

    def test_preflight_record_passes_inventory_but_never_becomes_routing_ready(self):
        result = preflight.probe_codex(
            which=lambda _: "/usr/bin/codex",
            runner=self.fake_runner({
                "version": FakeResult(0, "codex-cli 1.2.3"),
                "status": FakeResult(0, "Logged in using ChatGPT"),
            }),
            observed_at="2026-11-29T17:00:00Z",
        )
        inventory = copy.deepcopy(FIXTURE)
        inventory["accounts"].append(result["account"])
        validate_inventory(inventory)
        codex = next(item for item in account_report(inventory)["accounts"] if item["client_id"] == "codex")
        self.assertFalse(codex["routing_ready"])
        self.assertEqual(codex["tier_id"], "unknown")

    def test_invalid_account_alias_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-identifying"):
            preflight.probe_codex(account_ref="sohrab@example.com", which=lambda _: None)

    def test_output_inside_repository_is_rejected(self):
        path = ROOT / "tests" / "platform" / "codex-account-private.json"
        with self.assertRaisesRegex(ValueError, "inside the public repository"):
            preflight.write_private_json(path, preflight.probe_codex(which=lambda _: None))

    def test_private_output_is_mode_600_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "private" / "codex-probe.json"
            payload = preflight.probe_codex(which=lambda _: None)
            preflight.write_private_json(path, payload)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            original = path.read_text(encoding="utf-8")
            with self.assertRaisesRegex(FileExistsError, "Refusing to overwrite"):
                preflight.write_private_json(path, payload)
            self.assertEqual(path.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
