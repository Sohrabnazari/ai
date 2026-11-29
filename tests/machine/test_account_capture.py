#!/usr/bin/env python3
"""Regression tests for private, guided account entitlement capture."""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "installer"))
import account
import capture_account


class CaptureAccountTests(unittest.TestCase):
    NOW = datetime(2026, 11, 29, 10, 10, tzinfo=timezone.utc)

    def max_answers(self):
        return iter([
            "max", "claude_subscription", "claude_settings_billing", "verified",
            "2026-11-29T10:00:00Z", "available", "claude_code_usage",
            "authoritative", "2026-11-29T10:05:00Z", "haiku,sonnet,opus",
            "2026-11-29T10:04:00Z",
        ])

    def test_capture_creates_eligible_max_snapshot_from_verified_inputs(self):
        answers = self.max_answers()
        snapshot = capture_account.capture_snapshot(
            input_fn=lambda _prompt: next(answers), now=self.NOW, environ={},
        )
        result = account.recommend(snapshot, account.load_json(account.CATALOG), self.NOW)
        self.assertEqual(result["status"], "eligible")
        self.assertEqual(result["plan_tier"], "max")
        self.assertEqual(result["recommended_default_model"], "sonnet")
        self.assertEqual(result["max_concurrent_sessions"], 2)
        self.assertFalse(result["concurrency_increased_by_tier"])

    def test_unknown_account_stays_needs_human(self):
        answers = iter(["", "", "", "", "", "", "", "", ""])
        snapshot = capture_account.capture_snapshot(
            input_fn=lambda _prompt: next(answers), now=self.NOW, environ={},
        )
        result = account.recommend(snapshot, account.load_json(account.CATALOG), self.NOW)
        self.assertEqual(result["status"], "needs_human")
        self.assertEqual(snapshot["plan_tier"], "unknown")
        self.assertEqual(snapshot["available_model_aliases"], [])

    def test_api_key_environment_is_recorded_only_as_boolean_and_blocks_subscription(self):
        answers = self.max_answers()
        snapshot = capture_account.capture_snapshot(
            input_fn=lambda _prompt: next(answers), now=self.NOW,
            environ={"ANTHROPIC_API_KEY": ""},
        )
        self.assertIs(snapshot["api_key_env_present"], True)
        self.assertNotIn("ANTHROPIC_API_KEY", json.dumps(snapshot))
        result = account.recommend(snapshot, account.load_json(account.CATALOG), self.NOW)
        self.assertEqual(result["status"], "blocked")

    def test_private_snapshot_file_and_directory_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "private" / "account.json"
            saved = capture_account.write_private_snapshot({"plan_tier": "max"}, output)
            self.assertEqual(saved.stat().st_mode & 0o777, 0o600)
            self.assertEqual(saved.parent.stat().st_mode & 0o777, 0o700)
            self.assertEqual(json.loads(saved.read_text())["plan_tier"], "max")

    def test_permissive_existing_parent_is_rejected_without_chmod(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory) / "shared"
            parent.mkdir()
            parent.chmod(0o755)
            output = parent / "account.json"
            with self.assertRaisesRegex(account.AccountError, "mode 0700"):
                capture_account.write_private_snapshot({"plan_tier": "max"}, output)
            self.assertEqual(parent.stat().st_mode & 0o777, 0o755)

    def test_existing_output_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "account.json"
            output.write_text("keep")
            with self.assertRaisesRegex(account.AccountError, "Refusing to overwrite"):
                capture_account.write_private_snapshot({"plan_tier": "max"}, output)
            self.assertEqual(output.read_text(), "keep")

    def test_repository_paths_are_rejected(self):
        output = ROOT / "tests" / "platform" / "should-not-be-written.json"
        with self.assertRaisesRegex(account.AccountError, "outside the repository"):
            capture_account.write_private_snapshot({"plan_tier": "max"}, output)

    def test_invalid_choice_is_reprompted_without_accepting_arbitrary_text(self):
        answers = iter(["not-a-tier", "unknown"])
        selected = capture_account.ask_choice(
            "Plan tier", capture_account.TIERS, "unknown",
            input_fn=lambda _prompt: next(answers),
        )
        self.assertEqual(selected, "unknown")


if __name__ == "__main__":
    unittest.main()
