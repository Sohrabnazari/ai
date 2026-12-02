#!/usr/bin/env python3
"""Validate Claude subscription checkpoint, usage-gate, and recovery contracts."""
from __future__ import annotations
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHA256 = re.compile(r"^[a-f0-9]{64}$")
SHA1 = re.compile(r"^[a-f0-9]{40}$")
FORBIDDEN_KEYS = {"session_id", "raw_session_id", "prompt", "raw_prompt", "raw_output", "api_key", "access_token", "refresh_token", "oauth_token", "credentials", "private_path"}
TRANSITIONS = {
    ("queued", "running"), ("running", "paused"), ("running", "needs_review"),
    ("running", "completed"), ("running", "failed"), ("running", "cancelled"),
    ("paused", "resume_pending"), ("paused", "needs_review"), ("paused", "cancelled"),
    ("needs_review", "resume_pending"), ("needs_review", "paused"),
    ("needs_review", "failed"), ("needs_review", "cancelled"),
    ("resume_pending", "running"), ("resume_pending", "needs_review"),
}


class ContractError(ValueError):
    pass


def _require(condition, message):
    if not condition:
        raise ContractError(message)


def _timestamp(value):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None
    except (AttributeError, TypeError, ValueError):
        return False


def _reject_sensitive_keys(value, path="$"):
    if isinstance(value, dict):
        for key, child in value.items():
            _require(key.lower() not in FORBIDDEN_KEYS, f"Forbidden sensitive field at {path}.{key}")
            _reject_sensitive_keys(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_sensitive_keys(child, f"{path}[{index}]")


def validate_checkpoint(data):
    required = {"schema_version", "checkpoint_id", "created_at", "run_id", "task_id", "project_id", "attempt", "state", "pause_reason", "runtime", "execution", "workspace", "resume", "artifacts", "privacy"}
    _require(isinstance(data, dict) and set(data) == required, "Checkpoint top-level fields do not match the contract.")
    _require(data["schema_version"] == "1.0.0", "Unsupported checkpoint schema version.")
    _require(_timestamp(data["created_at"]), "Checkpoint created_at must include a timezone.")
    _require(data["attempt"] in (1, 2, 3), "Attempt must be bounded to three total attempts.")
    _require(data["state"] in {"paused", "needs_review", "resume_pending"}, "Invalid checkpoint state.")
    runtime = data["runtime"]
    _require(runtime == {**runtime, "provider": "claude-code", "billing_mode": "subscription"} and set(runtime) == {"provider", "billing_mode", "cli_version", "capability_snapshot_id"}, "Checkpoint runtime must be Claude Code subscription only.")
    execution = data["execution"]
    _require(execution.get("requested_model_alias") in {"haiku", "sonnet", "opus"}, "Invalid requested model alias.")
    _require(execution.get("retry_count") in (0, 1, 2), "Retry count exceeds the policy maximum.")
    _require(execution.get("max_concurrent_sessions") == 2, "Concurrent session limit must remain two.")
    _require(set(execution) <= {"requested_model_alias", "resolved_model", "retry_count", "max_concurrent_sessions"}, "Unexpected execution fields.")
    workspace = data["workspace"]
    _require(SHA1.fullmatch(workspace.get("base_commit_sha", "")) is not None and SHA1.fullmatch(workspace.get("head_commit_sha", "")) is not None, "Workspace commit references must be full SHA-1 values.")
    _require(SHA256.fullmatch(workspace.get("owner_files_sha256", "")) is not None, "owner_files_sha256 must be SHA-256.")
    _require(workspace.get("dirty") is False or SHA256.fullmatch(workspace.get("patch_sha256", "")) is not None, "Dirty workspaces require a captured patch digest.")
    resume = data["resume"]
    _require(resume.get("strategy") in {"same_session", "fresh_session_with_checkpoint", "manual_only"}, "Invalid resume strategy.")
    _require(resume.get("reference_storage") == "local_private" and resume.get("requires_human_approval") is True, "Resume references must remain local/private and require human approval.")
    _require(resume.get("session_resume_capability") in {"passed", "not_verified", "failed"}, "Invalid P6 session capability status.")
    if resume["strategy"] == "same_session":
        _require(resume.get("session_resume_capability") == "passed" and SHA256.fullmatch(resume.get("session_reference_sha256", "")) is not None, "Same-session resume requires P6-passed evidence and a private session-reference digest.")
    if resume["strategy"] != "same_session":
        _require("session_reference_sha256" not in resume, "Do not retain session references for non-session resume strategies.")
    _require(isinstance(data["artifacts"], list), "Checkpoint artifacts must be a list.")
    for artifact in data["artifacts"]:
        _require(set(artifact) == {"kind", "sha256", "size_bytes", "storage_scope"}, "Unexpected checkpoint artifact fields.")
        _require(SHA256.fullmatch(artifact.get("sha256", "")) is not None and artifact.get("storage_scope") == "local_private", "Artifacts must be hashed and local/private.")
    privacy = data["privacy"]
    expected_privacy = {"raw_prompts_saved", "raw_outputs_saved", "credentials_saved", "raw_session_ids_saved", "private_paths_saved"}
    _require(set(privacy) == expected_privacy and all(privacy[k] is False for k in expected_privacy), "All checkpoint privacy flags must be false.")
    _reject_sensitive_keys(data)
    return True


def validate_usage_decision(data):
    required = {"schema_version", "decision_id", "evaluated_at", "run_id", "task_id", "attempt", "usage_signal", "decision", "reason", "policy_snapshot"}
    _require(isinstance(data, dict) and set(data) == required, "Usage decision top-level fields do not match the contract.")
    _require(data["schema_version"] == "1.0.0" and _timestamp(data["evaluated_at"]), "Invalid usage decision version or timestamp.")
    signal = data["usage_signal"]
    _require(set(signal) <= {"state", "source", "confidence", "availability", "observed_remaining_units", "source_event_id", "observed_at"} and {"state", "source", "confidence", "availability", "observed_at"} <= set(signal), "Usage signal fields do not match the contract.")
    _require(_timestamp(signal.get("observed_at")), "Usage observation timestamp must include a timezone.")
    state, source, confidence, availability = signal.get("state"), signal.get("source"), signal.get("confidence"), signal.get("availability")
    _require(state in {"available", "near_limit", "limit_reached", "unknown", "unavailable"}, "Invalid usage state.")
    _require(source in {"account_usage_source", "claude_code_session", "claude_code_hook", "manual_import", "unknown"}, "Invalid usage source.")
    _require(confidence in {"authoritative", "observed", "estimated", "unknown"}, "Invalid usage confidence.")
    _require(availability in {"available", "unavailable", "not_reported"}, "Invalid usage availability.")
    if state in {"limit_reached", "near_limit"}:
        _require(source == "account_usage_source" and confidence == "authoritative" and availability == "available", "A subscription limit signal must be authoritative account usage data.")
    if state in {"unknown", "unavailable"}:
        _require(data["decision"] == "needs_human", "Unknown/unavailable usage must pause for human review; it cannot continue automatically.")
    if data["decision"] == "continue":
        _require(state == "available" and source == "account_usage_source" and confidence == "authoritative" and availability == "available", "Continue requires authoritative, available subscription usage.")
    if state == "limit_reached":
        _require(data["decision"] in {"pause", "needs_human", "stop"}, "A reached limit cannot continue.")
    policy = data["policy_snapshot"]
    _require(policy == {
        "max_concurrent_sessions": 2, "max_retries_per_run": 2,
        "api_fallback_allowed": False, "external_provider_fallback_allowed": False,
        "automatic_resume_after_limit": False, "human_approval_after_limit": True
    }, "Usage decision weakens a required subscription/recovery safety boundary.")
    _reject_sensitive_keys(data)
    return True


def validate_events(events, run_id, task_id):
    _require(isinstance(events, list) and events, "Recovery journal must contain at least one event.")
    seen_ids, seen_keys = set(), set()
    previous_state = "queued"
    required_event_fields = {"schema_version", "event_id", "sequence", "occurred_at", "run_id", "task_id", "event_type", "from_state", "to_state", "actor", "reason", "idempotency_key", "payload_sha256", "privacy"}
    allowed_event_types = {"run_started", "usage_evaluated", "checkpoint_created", "paused", "resume_requested", "resumed", "retry_scheduled", "review_required", "completed", "failed", "cancelled"}
    allowed_states = {"queued", "running", "paused", "resume_pending", "needs_review", "completed", "failed", "cancelled"}
    for index, event in enumerate(events, start=1):
        _require(set(event) <= required_event_fields | {"approval_ref", "checkpoint_id", "usage_decision_id"} and required_event_fields <= set(event), "Recovery event fields do not match the contract.")
        _require(event.get("schema_version") == "1.0.0" and event.get("event_type") in allowed_event_types and event.get("actor") in {"system", "operator", "human"} and event.get("from_state") in allowed_states and event.get("to_state") in allowed_states, "Invalid recovery event schema, type, actor, or state.")
        _require(event.get("sequence") == index, "Recovery event sequence must be contiguous and append-only.")
        _require(event.get("run_id") == run_id and event.get("task_id") == task_id, "Recovery event belongs to a different run/task.")
        _require(_timestamp(event.get("occurred_at")), "Recovery event timestamp must include a timezone.")
        _require(event.get("event_id") not in seen_ids and event.get("idempotency_key") not in seen_keys, "Duplicate event ID or idempotency key.")
        seen_ids.add(event["event_id"]); seen_keys.add(event["idempotency_key"])
        transition = (event.get("from_state"), event.get("to_state"))
        _require(event.get("from_state") == previous_state and transition in TRANSITIONS, f"Invalid recovery transition: {transition}")
        if event["to_state"] == "resume_pending":
            _require(event.get("actor") == "human" and bool(event.get("approval_ref")), "Resume requires an explicit human approval reference.")
        _require(SHA256.fullmatch(event.get("payload_sha256", "")) is not None, "Recovery event payload must be represented by a SHA-256 digest.")
        privacy = event.get("privacy", {})
        _require(set(privacy) == {"raw_prompts_saved", "raw_outputs_saved", "credentials_saved", "raw_session_ids_saved"} and all(v is False for v in privacy.values()), "Recovery event privacy flags must all be false.")
        _reject_sensitive_keys(event)
        previous_state = event["to_state"]
    return previous_state


def validate_all(checkpoint, usage, events, policy):
    validate_checkpoint(checkpoint)
    validate_usage_decision(usage)
    _require(checkpoint["run_id"] == usage["run_id"] and checkpoint["task_id"] == usage["task_id"], "Checkpoint and usage decision must refer to the same run/task.")
    _require(checkpoint["attempt"] == usage["attempt"], "Checkpoint and usage decision attempt mismatch.")
    _require(usage["decision"] == "needs_human" and checkpoint["state"] in {"needs_review", "paused"} if usage["usage_signal"]["state"] in {"unknown", "unavailable"} else True, "Unknown usage must remain paused or needs_review.")
    _require(policy.get("provider") == "claude-code" and policy.get("billing_mode") == "subscription", "Recovery policy must remain Claude subscription-only.")
    _require(policy.get("max_concurrent_sessions") == 2 and policy.get("max_retries_per_run") == 2, "Recovery concurrency/retry bounds changed.")
    _require(policy.get("usage_gate") == {"continue_requires_authoritative_available_signal": True, "limit_reached_action": "pause", "unknown_or_unavailable_action": "needs_human", "estimated_usage_can_trigger_subscription_limit": False, "api_equivalent_estimate_is_allowance": False}, "Recovery policy weakens the authoritative usage gate.")
    _require(policy.get("billing_boundary") == {"api_fallback_allowed": False, "external_provider_fallback_allowed": False, "subscription_identity_switching_allowed": False}, "Recovery policy allows a billing/provider fallback.")
    _require(policy.get("recovery", {}).get("automatic_resume_after_limit") is False and policy.get("recovery", {}).get("human_approval_after_limit") is True, "Recovery policy weakens the usage-limit approval gate.")
    final_state = validate_events(events, checkpoint["run_id"], checkpoint["task_id"])
    _require(final_state == checkpoint["state"], "Final recovery event state must match checkpoint state.")
    return {"valid": True, "run_id": checkpoint["run_id"], "event_count": len(events), "final_state": final_state, "usage_decision": usage["decision"]}


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, default=ROOT / "tests/platform/fixtures/claude-run-checkpoint.example.json")
    parser.add_argument("--usage", type=Path, default=ROOT / "tests/platform/fixtures/claude-usage-gate.example.json")
    parser.add_argument("--events", type=Path, default=ROOT / "tests/platform/fixtures/claude-run-recovery-events.example.json")
    parser.add_argument("--policy", type=Path, default=ROOT / "registry/claude-recovery-policy.json")
    args = parser.parse_args(argv)
    try:
        result = validate_all(load(args.checkpoint), load(args.usage), load(args.events), load(args.policy))
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, json.JSONDecodeError, ContractError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
