#!/usr/bin/env python3
"""Tests for Claude Code 2.1.321 release readiness policy."""
import json
import stat
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import claude_code_release_readiness as readiness


class ReleaseReadinessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = json.loads((ROOT / "tests/platform/fixtures/claude-code-runtime-evidence.example.json").read_text())
        cls.now = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)

    def account(self, tier="pro", account_ref="claude-primary"):
        return {
            "schema_version": "1.0.0", "snapshot_id": "synthetic-claude", "account_ref": account_ref,
            "provider": "claude_code", "captured_at": "2026-11-29T11:50:00Z", "account_state": "available",
            "authentication": {"state": "authenticated", "method": "native_subscription",
                               "confidence": "authoritative", "verified_at": "2026-11-29T11:50:00Z"},
            "billing_mode": "subscription",
            "plan": {"tier": tier, "label": tier.title(), "status": "active",
                     "evidence_source": "provider_cli", "confidence": "observed",
                     "verified_at": "2026-11-29T11:50:00Z"},
            "capabilities": [], "source": "synthetic test fixture"
        }

    def test_pro_account_with_current_cloud_evidence_and_usage_is_ready(self):
        result = readiness.evaluate(self.account("pro"), self.evidence, self.now)
        self.assertTrue(result["features"]["cloud_environment_setup"]["dispatch_ready"])

    def test_unknown_plan_does_not_inherit_pro_cloud_entitlement(self):
        result = readiness.evaluate(self.account("unknown"), self.evidence, self.now)
        self.assertFalse(result["features"]["cloud_environment_setup"]["dispatch_ready"])
        self.assertIn("published_cloud_setup_tiers_are_pro_max_ultra",
                      result["features"]["cloud_environment_setup"]["reasons"])

    def test_free_plan_does_not_get_cloud_environment_setup(self):
        result = readiness.evaluate(self.account("free"), self.evidence, self.now)
        self.assertFalse(result["features"]["cloud_environment_setup"]["dispatch_ready"])

    def test_team_tier_not_assumed_to_be_pro_max_or_ultra(self):
        result = readiness.evaluate(self.account("team"), self.evidence, self.now)
        self.assertFalse(result["features"]["cloud_environment_setup"]["dispatch_ready"])

    def test_cloud_setup_requires_fresh_authoritative_usage(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["usage"]["state"] = "unknown"
        result = readiness.evaluate(self.account("max"), evidence, self.now)
        self.assertFalse(result["features"]["cloud_environment_setup"]["dispatch_ready"])

    def test_fable_requires_exact_model_alias(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["model_aliases"] = []
        result = readiness.evaluate(self.account("max"), evidence, self.now)
        self.assertFalse(result["features"]["fable_5_2"]["dispatch_ready"])

    def test_pro_requires_usage_credit_opt_in_after_promotion(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["billing"]["fable_reset_eligibility"] = "eligible"
        result = readiness.evaluate(self.account("pro"), evidence, self.now)
        self.assertFalse(result["features"]["fable_5_2"]["dispatch_ready"])

    def test_pro_cannot_use_legacy_max_ultra_team_premium_reset(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["billing"]["fable_reset_eligibility"] = "eligible"
        result = readiness.evaluate(self.account("pro"), evidence, self.now)
        self.assertFalse(result["features"]["fable_5_2"]["dispatch_ready"])

    def test_max_included_fable_allowance_does_not_require_reset(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["billing"]["fable_reset_eligibility"] = "unknown"
        evidence["billing"]["source"] = "unknown"
        evidence["billing"]["confidence"] = "unknown"
        result = readiness.evaluate(self.account("max"), evidence, self.now)
        self.assertTrue(result["features"]["fable_5_2"]["dispatch_ready"])
        self.assertEqual(result["features"]["fable_reset"]["state"], "unknown")

    def test_fable_opted_in_usage_credits_allow_billing_gate(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["billing"]["usage_credits"] = "enabled"
        evidence["billing"]["fable_reset_eligibility"] = "unknown"
        result = readiness.evaluate(self.account("pro"), evidence, self.now)
        self.assertTrue(result["features"]["fable_5_2"]["dispatch_ready"])

    def test_old_runtime_blocks_release_feature(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["runtime"]["version"] = "2.1.314"
        result = readiness.evaluate(self.account("ultra"), evidence, self.now)
        self.assertFalse(result["features"]["cloud_environment_setup"]["dispatch_ready"])

    def test_storage_requires_desktop_and_storage_command(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["surfaces"] = ["terminal"]
        evidence["commands"] = ["/usage"]
        result = readiness.evaluate(self.account("pro"), evidence, self.now)
        self.assertEqual(result["features"]["storage_dialog"]["state"], "unknown")

    def test_ultrathink_requires_xhigh_effort(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["effort_levels"] = ["low", "medium", "high"]
        result = readiness.evaluate(self.account("pro"), evidence, self.now)
        self.assertEqual(result["features"]["ultrathink"]["state"], "unknown")

    def test_auto_mode_setup_requires_runtime_observation(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["features"]["auto_mode_setup"]["state"] = "unknown"
        result = readiness.evaluate(self.account("pro"), evidence, self.now)
        self.assertEqual(result["features"]["auto_mode_setup"]["state"], "unknown")

    def test_team_premium_reset_requires_exact_verified_plan_label(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["billing"]["fable_reset_eligibility"] = "eligible"
        evidence["billing"]["fable_reset_expires_at"] = "2027-03-08T23:59:00-08:00"
        account = self.account("team")
        account["plan"]["label"] = "Team Premium"
        result = readiness.evaluate(account, evidence, self.now)
        self.assertTrue(result["features"]["fable_5_2"]["dispatch_ready"])
        self.assertEqual(result["features"]["fable_reset"]["state"], "available")

    def test_team_standard_does_not_inherit_team_premium_reset(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["billing"]["fable_reset_eligibility"] = "eligible"
        account = self.account("team")
        account["plan"]["label"] = "Team Standard"
        result = readiness.evaluate(account, evidence, self.now)
        self.assertFalse(result["features"]["fable_5_2"]["dispatch_ready"])
        self.assertEqual(result["features"]["fable_reset"]["state"], "not_eligible")

    def test_team_standard_requires_usage_credits_after_promotion(self):
        account = self.account("team")
        account["plan"]["label"] = "Team Standard"
        evidence = json.loads(json.dumps(self.evidence))
        evidence["billing"]["usage_credits"] = "enabled"
        result = readiness.evaluate(account, evidence, self.now)
        self.assertTrue(result["features"]["fable_5_2"]["dispatch_ready"])

    def test_max_and_team_premium_included_allowance_does_not_need_reset(self):
        for tier, label in [("max", "Max"), ("ultra", "Ultra"), ("team", "Team Premium")]:
            account = self.account(tier)
            account["plan"]["label"] = label
            evidence = json.loads(json.dumps(self.evidence))
            evidence["billing"]["fable_reset_eligibility"] = "unknown"
            evidence["billing"]["source"] = "unknown"
            evidence["billing"]["confidence"] = "unknown"
            result = readiness.evaluate(account, evidence, self.now)
            self.assertTrue(result["features"]["fable_5_2"]["dispatch_ready"])

    def test_fable_reset_expiry_is_enforced(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["billing"]["fable_reset_eligibility"] = "eligible"
        evidence["billing"]["fable_reset_expires_at"] = "2026-11-16T23:59:00-08:00"
        result = readiness.evaluate(self.account("max"), evidence, self.now)
        self.assertEqual(result["features"]["fable_reset"]["state"], "expired")
        self.assertTrue(result["features"]["fable_5_2"]["dispatch_ready"])

    def test_operator_asserted_billing_cannot_authorize_fable(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["billing"]["source"] = "operator_assertion"
        evidence["billing"]["confidence"] = "operator_asserted"
        evidence["billing"]["usage_credits"] = "enabled"
        result = readiness.evaluate(self.account("pro"), evidence, self.now)
        self.assertFalse(result["features"]["fable_5_2"]["dispatch_ready"])

    def test_additional_release_features_require_fresh_runtime_observations(self):
        result = readiness.evaluate(self.account("pro"), self.evidence, self.now)
        self.assertEqual(result["features"]["cloud_session_no_repository"]["state"], "available")
        evidence = json.loads(json.dumps(self.evidence))
        evidence["features"]["cloud_session_no_repository"]["state"] = "unknown"
        result = readiness.evaluate(self.account("pro"), evidence, self.now)
        self.assertEqual(result["features"]["cloud_session_no_repository"]["state"], "unknown")

    def test_evaluator_never_enables_usage_credits(self):
        result = readiness.evaluate(self.account("pro"), self.evidence, self.now)
        self.assertFalse(result["safety"]["usage_credits_enabled"])

    def test_stale_authentication_blocks_cloud_setup(self):
        account = self.account("pro")
        account["authentication"]["verified_at"] = "2026-11-29T10:00:00Z"
        result = readiness.evaluate(account, self.evidence, self.now)
        self.assertFalse(result["features"]["cloud_environment_setup"]["dispatch_ready"])

    def test_runtime_evidence_rejects_unknown_fields(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["api_key"] = "must-not-be-present"
        with self.assertRaisesRegex(ValueError, "fields do not match"):
            readiness.validate_runtime_evidence(evidence)



    def test_runtime_template_is_private_unknown_and_valid(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "private" / "runtime.json"
            with patch.object(readiness, "probe_cli_version", return_value=("2.1.321", "claude_cli_version")):
                created = readiness.write_runtime_evidence_template(output)
            self.assertEqual(stat.S_IMODE(created.stat().st_mode), 0o600)
            self.assertEqual(stat.S_IMODE(created.parent.stat().st_mode), 0o700)
            data = json.loads(created.read_text(encoding="utf-8"))
            readiness.validate_runtime_evidence(data)
            self.assertEqual(data["runtime"], {"version": "2.1.321", "source": "claude_cli_version"})
            self.assertEqual(data["usage"]["state"], "unknown")
            self.assertIsNone(data["usage"]["verified_at"])
            self.assertEqual(data["billing"]["usage_credits"], "unknown")
            self.assertEqual(data["billing"]["source"], "unknown")
            self.assertEqual(data["billing"]["confidence"], "unknown")
            self.assertIsNone(data["billing"]["verified_at"])
            self.assertEqual(data["features"], {})
            self.assertEqual(data["model_aliases"], [])

    def test_runtime_template_uses_unknown_version_when_cli_is_missing(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "private" / "runtime.json"
            with patch.object(readiness, "probe_cli_version", return_value=("0.0.0", "unknown")):
                created = readiness.write_runtime_evidence_template(output)
            data = json.loads(created.read_text(encoding="utf-8"))
            self.assertEqual(data["runtime"]["version"], "0.0.0")
            self.assertEqual(data["runtime"]["source"], "unknown")
            readiness.validate_runtime_evidence(data)

    def test_cli_version_probe_uses_only_version_command_and_sanitized_environment(self):
        completed = CompletedProcess(args=["claude", "--version"], returncode=0, stdout="Claude Code 2.1.321", stderr="")
        with patch.object(readiness.shutil, "which", return_value="/usr/bin/claude"), \\
             patch.object(readiness.subprocess, "run", return_value=completed) as run:
            self.assertEqual(readiness.probe_cli_version(), ("2.1.321", "claude_cli_version"))
        self.assertEqual(run.call_args.args[0], ["/usr/bin/claude", "--version"])
        self.assertNotIn("ANTHROPIC_API_KEY", run.call_args.kwargs["env"])
        self.assertNotIn("HOME", run.call_args.kwargs["env"])
        self.assertNotIn("USERPROFILE", run.call_args.kwargs["env"])

    def test_runtime_template_refuses_repository_paths(self):
        with self.assertRaisesRegex(ValueError, "outside this repository"):
            readiness.write_runtime_evidence_template(ROOT / "runtime-evidence.json")

    def test_runtime_template_refuses_shared_parent_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary) / "shared"
            parent.mkdir(mode=0o755)
            parent.chmod(0o755)
            with self.assertRaisesRegex(ValueError, "directory must be private"):
                readiness.write_runtime_evidence_template(parent / "runtime.json")
            self.assertFalse((parent / "runtime.json").exists())

    def test_runtime_template_refuses_overwrite_and_symlink_destinations(self):
        with tempfile.TemporaryDirectory() as temporary:
            existing = Path(temporary) / "existing.json"
            existing.write_text("keep", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                readiness.write_runtime_evidence_template(existing)
            self.assertEqual(existing.read_text(encoding="utf-8"), "keep")

            target = Path(temporary) / "target.json"
            target.write_text("keep", encoding="utf-8")
            link = Path(temporary) / "link.json"
            link.symlink_to(target)
            with self.assertRaises(FileExistsError):
                readiness.write_runtime_evidence_template(link)
            self.assertEqual(target.read_text(encoding="utf-8"), "keep")

    def test_unknown_usage_and_billing_may_have_null_verification_times(self):
        with patch.object(readiness, "probe_cli_version", return_value=("0.0.0", "unknown")):
            data = readiness.runtime_evidence_template()
        readiness.validate_runtime_evidence(data)
        data["usage"].update(state="available", source="claude_usage_command", confidence="authoritative")
        with self.assertRaisesRegex(ValueError, "usage.verified_at may be null"):
            readiness.validate_runtime_evidence(data)

        with patch.object(readiness, "probe_cli_version", return_value=("0.0.0", "unknown")):
            data = readiness.runtime_evidence_template()
        data["billing"].update(usage_credits="disabled")
        with self.assertRaisesRegex(ValueError, "billing.verified_at may be null"):
            readiness.validate_runtime_evidence(data)

        with patch.object(readiness, "probe_cli_version", return_value=("0.0.0", "unknown")):
            data = readiness.runtime_evidence_template()
        data["billing"]["source"] = "provider_usage_ui"
        with self.assertRaisesRegex(ValueError, "billing.verified_at may be null"):
            readiness.validate_runtime_evidence(data)

    def test_team_premium_plus_label_does_not_inherit_premium_reset(self):
        account = self.account("team")
        account["plan"]["label"] = "Team Premium Plus"
        evidence = json.loads(json.dumps(self.evidence))
        evidence["billing"]["usage_credits"] = "disabled"
        evidence["billing"]["fable_reset_eligibility"] = "eligible"
        result = readiness.evaluate(account, evidence, self.now)
        self.assertFalse(result["features"]["fable_5_2"]["dispatch_ready"])


    def test_operator_asserted_runtime_source_cannot_authorize_dispatch(self):
        evidence = json.loads(json.dumps(self.evidence))
        evidence["runtime"]["source"] = "operator_assertion"
        result = readiness.evaluate(self.account("max"), evidence, self.now)
        self.assertFalse(result["features"]["cloud_environment_setup"]["dispatch_ready"])
        self.assertFalse(result["features"]["fable_5_2"]["dispatch_ready"])

    def test_operator_asserted_plan_confidence_cannot_authorize_dispatch(self):
        account = self.account("pro")
        account["plan"]["confidence"] = "operator_asserted"
        result = readiness.evaluate(account, self.evidence, self.now)
        self.assertFalse(result["features"]["cloud_environment_setup"]["dispatch_ready"])

    def test_operator_asserted_authentication_cannot_authorize_dispatch(self):
        account = self.account("pro")
        account["authentication"]["confidence"] = "operator_asserted"
        result = readiness.evaluate(account, self.evidence, self.now)
        self.assertFalse(result["features"]["cloud_environment_setup"]["dispatch_ready"])


    def test_multiple_eligible_accounts_require_operator_choice(self):
        report = readiness.evaluate_many(
            [self.account("pro", "claude-primary"), self.account("max", "claude-secondary")],
            [self.evidence, self.evidence],
            self.now,
        )
        self.assertEqual(report["state"], "evaluated")
        self.assertEqual(report["eligible_account_refs_by_feature"]["cloud_environment_setup"],
                         ["claude-primary", "claude-secondary"])
        self.assertIsNone(report["recommended_account_ref_by_feature"]["cloud_environment_setup"])
        self.assertTrue(report["operator_choice_required_by_feature"]["cloud_environment_setup"])
        self.assertFalse(report["automatic_account_selection"])
        self.assertFalse(report["automatic_rotation"])

    def test_one_eligible_account_is_reported_without_starting_dispatch(self):
        report = readiness.evaluate_many(
            [self.account("pro", "claude-primary"), self.account("free", "claude-free")],
            [self.evidence, self.evidence],
            self.now,
        )
        self.assertEqual(report["state"], "evaluated")
        self.assertEqual(report["recommended_account_ref_by_feature"]["cloud_environment_setup"], "claude-primary")
        self.assertFalse(report["operator_choice_required_by_feature"]["cloud_environment_setup"])
        self.assertFalse(report["automatic_account_selection"])

    def test_account_and_runtime_evidence_files_must_be_paired(self):
        with self.assertRaisesRegex(ValueError, "one matching runtime-evidence file"):
            readiness.evaluate_many([self.account()], [], self.now)

if __name__ == "__main__":
    unittest.main()
