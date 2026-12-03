#!/usr/bin/env python3
"""Regression tests for usage gates, checkpoints, and append-only recovery."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import claude_recovery_contracts as contracts


def fixtures():
    base = ROOT / "tests/platform/fixtures"
    return (
        json.loads((base / "claude-run-checkpoint.example.json").read_text()),
        json.loads((base / "claude-usage-gate.example.json").read_text()),
        json.loads((base / "claude-run-recovery-events.example.json").read_text()),
        json.loads((ROOT / "registry/claude-recovery-policy.json").read_text()),
    )


class RecoveryContractTests(unittest.TestCase):
    def test_json_schemas_are_valid_and_versioned(self):
        for name in ("claude-run-checkpoint.schema.json", "claude-usage-gate-decision.schema.json", "claude-run-recovery-event.schema.json"):
            schema = json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))
            self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
            self.assertFalse(schema["additionalProperties"])

    def test_synthetic_fixture_is_valid_but_not_runtime_evidence(self):
        checkpoint, usage, events, policy = fixtures()
        result = contracts.validate_all(checkpoint, usage, events, policy)
        self.assertTrue(result["valid"])
        self.assertEqual(result["final_state"], "paused")
        self.assertEqual(result["usage_decision"], "needs_human")

    def test_unknown_usage_cannot_continue(self):
        _, usage, _, _ = fixtures()
        usage["decision"] = "continue"
        with self.assertRaisesRegex(contracts.ContractError, "Unknown/unavailable"):
            contracts.validate_usage_decision(usage)

    def test_estimated_limit_is_not_authoritative(self):
        _, usage, _, _ = fixtures()
        usage["usage_signal"].update({"state": "limit_reached", "source": "claude_code_session", "confidence": "estimated", "availability": "available"})
        usage["decision"] = "pause"
        usage["reason"] = "authoritative_limit_reached"
        with self.assertRaisesRegex(contracts.ContractError, "authoritative account usage"):
            contracts.validate_usage_decision(usage)

    def test_continue_requires_authoritative_available_subscription_signal(self):
        _, usage, _, _ = fixtures()
        usage["usage_signal"].update({"state": "available", "source": "claude_code_session", "confidence": "observed", "availability": "available"})
        usage["decision"] = "continue"
        usage["reason"] = "authoritative_allowance_available"
        with self.assertRaisesRegex(contracts.ContractError, "Continue requires authoritative"):
            contracts.validate_usage_decision(usage)

    def test_api_or_external_provider_fallback_cannot_be_enabled(self):
        checkpoint, usage, events, policy = fixtures()
        usage["policy_snapshot"]["api_fallback_allowed"] = True
        with self.assertRaisesRegex(contracts.ContractError, "safety boundary"):
            contracts.validate_usage_decision(usage)

    def test_same_session_resume_requires_p6_pass_and_private_reference_digest(self):
        checkpoint, _, _, _ = fixtures()
        checkpoint["resume"].update({"strategy": "same_session", "session_resume_capability": "not_verified", "session_reference_sha256": "f" * 64})
        with self.assertRaisesRegex(contracts.ContractError, "P6-passed evidence"):
            contracts.validate_checkpoint(checkpoint)

    def test_dirty_workspace_requires_a_patch_digest(self):
        checkpoint, _, _, _ = fixtures()
        checkpoint["workspace"]["dirty"] = True
        with self.assertRaisesRegex(contracts.ContractError, "Dirty workspaces"):
            contracts.validate_checkpoint(checkpoint)

    def test_raw_session_or_prompt_fields_are_rejected(self):
        checkpoint, _, _, _ = fixtures()
        checkpoint["resume"]["session_id"] = "must-not-be-stored"
        with self.assertRaisesRegex(contracts.ContractError, "Forbidden sensitive field"):
            contracts.validate_checkpoint(checkpoint)

    def test_retry_and_concurrency_limits_are_fixed(self):
        checkpoint, _, _, _ = fixtures()
        checkpoint["execution"]["retry_count"] = 3
        with self.assertRaisesRegex(contracts.ContractError, "Retry count"):
            contracts.validate_checkpoint(checkpoint)
        checkpoint, usage, _, _ = fixtures()
        usage["policy_snapshot"]["max_concurrent_sessions"] = 3
        with self.assertRaisesRegex(contracts.ContractError, "safety boundary"):
            contracts.validate_usage_decision(usage)

    def test_paused_run_cannot_jump_directly_to_running(self):
        checkpoint, usage, events, policy = fixtures()
        events[-1]["from_state"] = "paused"
        events[-1]["to_state"] = "running"
        with self.assertRaisesRegex(contracts.ContractError, "Invalid recovery transition"):
            contracts.validate_events(events, checkpoint["run_id"], checkpoint["task_id"])

    def test_resume_pending_requires_human_approval_reference(self):
        checkpoint, usage, events, policy = fixtures()
        events.append({
            "schema_version": "1.0.0", "event_id": "event-resume", "sequence": 4, "run_id": checkpoint["run_id"], "task_id": checkpoint["task_id"],
            "occurred_at": "2026-11-29T14:01:00Z", "event_type": "resume_requested", "from_state": "paused",
            "to_state": "resume_pending", "actor": "system", "reason": "human_approved_resume",
            "idempotency_key": "resume-1", "payload_sha256": "f" * 64,
            "privacy": {"raw_prompts_saved": False, "raw_outputs_saved": False, "credentials_saved": False, "raw_session_ids_saved": False}
        })
        with self.assertRaisesRegex(contracts.ContractError, "human approval"):
            contracts.validate_events(events, checkpoint["run_id"], checkpoint["task_id"])

    def test_duplicate_event_identity_is_rejected(self):
        checkpoint, usage, events, policy = fixtures()
        duplicate = copy.deepcopy(events[-1])
        duplicate["sequence"] = 4
        events.append(duplicate)
        with self.assertRaisesRegex(contracts.ContractError, "Duplicate event"):
            contracts.validate_events(events, checkpoint["run_id"], checkpoint["task_id"])


if __name__ == "__main__":
    unittest.main()
