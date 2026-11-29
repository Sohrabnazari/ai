#!/usr/bin/env python3
import copy
import importlib.util
import json
import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("claude_account", ROOT / "installer/account.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
CATALOG = MODULE.load_json(MODULE.CATALOG)
FIXTURE = ROOT / "tests/platform/fixtures/claude-account-entitlement-max.example.json"
NOW = datetime(2026, 11, 29, 10, 10, tzinfo=timezone.utc)


class ClaudeAccountRecommendationTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = MODULE.load_json(FIXTURE)

    def test_fresh_verified_subscription_is_eligible(self):
        result = MODULE.recommend(self.snapshot, CATALOG, NOW)
        self.assertEqual(result["status"], "eligible")
        self.assertEqual(result["recommended_default_model"], "sonnet")
        self.assertTrue(result["advanced_model_available"])
        self.assertIn("advanced", result["eligible_task_classes"])

    def test_missing_auth_evidence_fails_closed(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["auth_evidence"]["state"] = "unknown"
        result = MODULE.recommend(snapshot, CATALOG, NOW)
        self.assertEqual(result["status"], "needs_human")

    def test_unauthenticated_account_is_blocked(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["auth_evidence"]["state"] = "not_authenticated"
        result = MODULE.recommend(snapshot, CATALOG, NOW)
        self.assertEqual(result["status"], "blocked")

    def test_stale_authentication_requires_recheck(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["auth_evidence"]["observed_at"] = "2026-11-29T08:00:00Z"
        result = MODULE.recommend(snapshot, CATALOG, NOW)
        self.assertEqual(result["status"], "needs_human")
        self.assertIn("stale", result["reason"])

    def test_plan_evidence_expires_after_seven_days(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["plan_evidence"]["observed_at"] = "2026-11-20T10:00:00Z"
        result = MODULE.recommend(snapshot, CATALOG, NOW)
        self.assertEqual(result["status"], "needs_human")
        self.assertIn("stale", result["reason"])

    def test_model_capability_is_not_inferred_from_plan_tier(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["available_model_aliases"] = ["haiku", "sonnet"]
        result = MODULE.recommend(snapshot, CATALOG, NOW)
        self.assertFalse(result["advanced_model_available"])
        self.assertNotIn("advanced", result["eligible_task_classes"])

    def test_runtime_opus_alias_is_not_hidden_by_pro_tier(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["plan_tier"] = "pro"
        result = MODULE.recommend(snapshot, CATALOG, NOW)
        self.assertTrue(result["advanced_model_available"])
        self.assertIn("advanced", result["eligible_task_classes"])

    def test_api_key_environment_blocks_subscription_dispatch(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["api_key_env_present"] = True
        result = MODULE.recommend(snapshot, CATALOG, NOW)
        self.assertEqual(result["status"], "blocked")

    def test_camel_case_secret_fields_and_email_values_are_rejected(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["apiKey"] = "must-not-be-stored"
        with self.assertRaises(MODULE.AccountError):
            MODULE.validate_snapshot(snapshot, CATALOG)
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["notes"] = "owner is person@example.invalid"
        with self.assertRaises(MODULE.AccountError):
            MODULE.validate_snapshot(snapshot, CATALOG)

    def test_guided_capture_builds_redacted_snapshot(self):
        answers = iter([
            "local-max", "max", "claude_subscription", "authenticated",
            "claude_code_status", "verified", "claude_settings_billing",
            "available", "claude_code_status", "haiku,sonnet,opus"
        ])
        snapshot = MODULE.capture_snapshot(lambda _prompt: next(answers), NOW)
        MODULE.validate_snapshot(snapshot, CATALOG)
        self.assertEqual(snapshot["snapshot_id"], "local-max")
        self.assertNotIn("email", snapshot)
        self.assertEqual(snapshot["auth_evidence"]["state"], "authenticated")

    def test_private_writer_uses_0600_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "private" / "account.json"
            MODULE.write_private_json(target, {"safe": True})
            self.assertEqual(target.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                MODULE.write_private_json(target, {"safe": False})
            self.assertTrue(json.loads(target.read_text())["safe"])

    def test_capture_output_must_be_outside_repository(self):
        with self.assertRaises(MODULE.AccountError):
            MODULE.require_private_output_path(ROOT / "account.json")


if __name__ == "__main__":
    unittest.main()
