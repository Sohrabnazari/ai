#!/usr/bin/env python3
"""Regression tests for offline-first policy and plan-evidence boundaries."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import offline_readiness as offline


def sample():
    return json.loads((ROOT / "profiles" / "offline-first-claude.json").read_text(encoding="utf-8"))


class OfflineReadinessTests(unittest.TestCase):
    def test_policy_registry_is_validated(self):
        policy = offline.load_policy()
        self.assertEqual(policy["policy_id"], "offline-first-claude-subscription-v1")
        self.assertIn("git_status", policy["offline_allowed_operations"])

    def test_example_profile_validates(self):
        self.assertEqual(offline.validate_profile(sample())["profile_id"], "offline-first-claude")

    def test_declared_max_plan_does_not_imply_entitlements(self):
        report = offline.build_report(sample(), home=Path("/nonexistent/offline-test"), path="")
        self.assertEqual(report["account_plan"]["tier"], "max")
        self.assertEqual(report["account_plan"]["evidence_status"], "operator_declared")
        self.assertFalse(report["account_plan"]["entitlements_inferred"])
        self.assertFalse(report["local_inference"]["ready_for_fallback"])

    def test_authoritative_plan_requires_timestamp_and_digest(self):
        profile = sample()
        profile["account"].update({"evidence_status": "authoritative", "observed_at": "2026-11-29T10:00:00Z", "evidence_sha256": "a" * 64})
        self.assertTrue(offline.validate_profile(profile))

    def test_authoritative_plan_without_digest_is_rejected(self):
        profile = sample()
        profile["account"].update({"evidence_status": "authoritative", "observed_at": "2026-11-29T10:00:00Z"})
        with self.assertRaises(offline.OfflineError):
            offline.validate_profile(profile)

    def test_credentials_are_rejected(self):
        profile = sample()
        profile["account"]["access_token"] = "never-store"
        with self.assertRaises(offline.OfflineError):
            offline.validate_profile(profile)

    def test_api_and_external_provider_fallback_are_rejected(self):
        profile = sample()
        profile["offline_policy"]["api_billing_fallback"] = True
        with self.assertRaises(offline.OfflineError):
            offline.validate_profile(profile)

    def test_local_operations_are_allowed_without_network(self):
        for operation in ("git_status", "git_diff", "run_local_tests", "plan_from_local_registry"):
            result = offline.classify_operation(operation, "offline_only")
            self.assertTrue(result["allowed_now"])
            self.assertTrue(result["allowed_without_network"])

    def test_remote_operations_are_blocked_in_offline_only_mode(self):
        for operation in ("claude_subscription_inference", "git_fetch", "git_push", "remote_mcp_call"):
            result = offline.classify_operation(operation, "offline_only")
            self.assertFalse(result["allowed_now"])
            self.assertFalse(result["allowed_without_network"])

    def test_offline_preferred_remote_operation_requires_confirmed_connectivity(self):
        blocked = offline.classify_operation("claude_subscription_inference", "offline_preferred")
        allowed = offline.classify_operation("claude_subscription_inference", "offline_preferred", network_available=True)
        self.assertFalse(blocked["allowed_now"])
        self.assertTrue(allowed["allowed_now"])

    def test_disabled_local_fallback_never_becomes_ready(self):
        profile = sample()
        profile["offline_policy"]["local_fallback"] = "disabled"
        profile["local_inference"] = {
            "runtime": "ollama", "model_id": "local-model:tag",
            "smoke_test_status": "passed", "smoke_tested_at": "2026-11-29T10:00:00Z",
            "evidence_sha256": "b" * 64,
        }
        with patch.object(offline, "detect_local_runtimes", return_value={
            "ollama": {"executable_present": True, "model_store_present": True, "inference_verified": False}
        }):
            report = offline.build_report(profile)
        self.assertFalse(report["local_inference"]["ready_for_fallback"])

    def test_unknown_operation_fails_closed(self):
        with self.assertRaises(offline.OfflineError):
            offline.classify_operation("shell_anything", "offline_only")

    def test_local_fallback_requires_runtime_model_and_smoke_evidence(self):
        profile = sample()
        profile["local_inference"] = {
            "runtime": "ollama", "model_id": "local-model:tag",
            "smoke_test_status": "passed", "smoke_tested_at": "2026-11-29T10:00:00Z",
            "evidence_sha256": "b" * 64,
        }
        with patch.object(offline, "detect_local_runtimes", return_value={
            "ollama": {"executable_present": True, "model_store_present": True, "inference_verified": False}
        }):
            report = offline.build_report(profile)
        self.assertTrue(report["local_inference"]["ready_for_fallback"])

    def test_runtime_without_model_or_smoke_evidence_is_not_ready(self):
        profile = sample()
        profile["local_inference"]["runtime"] = "ollama"
        with patch.object(offline, "detect_local_runtimes", return_value={
            "ollama": {"executable_present": True, "model_store_present": True, "inference_verified": False}
        }):
            report = offline.build_report(profile)
        self.assertFalse(report["local_inference"]["ready_for_fallback"])

    def test_detection_only_checks_known_local_paths_and_binaries(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(offline.shutil, "which", return_value=None):
            result = offline.detect_local_runtimes(home=Path(directory), path="")
        self.assertFalse(result["ollama"]["executable_present"])
        self.assertFalse(result["llama.cpp"]["model_artifact_present"])


if __name__ == "__main__":
    unittest.main()
