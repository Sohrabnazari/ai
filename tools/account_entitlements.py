#!/usr/bin/env python3
"""Validate privacy-safe account entitlement snapshots and evaluate capability gates.

This tool validates exported evidence only. It does not log in to providers,
inspect credentials, scrape account pages, or query live subscription accounts.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas/account-entitlement-snapshot.schema.json"
POLICY_PATH = ROOT / "registry/account-entitlement-policy.json"
PROVIDER_POLICY_PATH = ROOT / "registry/claude-routing-policy.json"
ACCOUNT_REF = re.compile(r"^acct_[a-z0-9]{8,32}$")
EMAIL_VALUE = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
FORBIDDEN_KEYS = {
    "email", "username", "account_id", "provider_account_id", "user_id",
    "session_id", "cookie", "cookies", "access_token", "refresh_token",
    "oauth_token", "api_key", "credentials", "private_key", "browser_state",
    "raw_usage_export"
}


class ContractError(ValueError):
    """Raised when an entitlement snapshot violates the contract."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(message)


def _timestamp(value: object) -> datetime:
    _require(isinstance(value, str), "Timestamp must be a string.")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise ContractError("Timestamp must be ISO-8601.") from error
    _require(parsed.tzinfo is not None, "Timestamp must include a timezone.")
    return parsed.astimezone(timezone.utc)


def _reject_private_data(value: object, path: str = "$") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            _require(key.lower() not in FORBIDDEN_KEYS, f"Sensitive field is prohibited at {path}.{key}.")
            _reject_private_data(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_private_data(child, f"{path}[{index}]")
    elif isinstance(value, str):
        _require(not EMAIL_VALUE.search(value), f"Email-like personal identifier is prohibited at {path}.")


def _exact_keys(value: dict, expected: set[str], label: str) -> None:
    _require(set(value) == expected, f"{label} fields do not match the contract.")


def validate_snapshot(snapshot: dict) -> bool:
    _require(isinstance(snapshot, dict), "Snapshot must be an object.")
    _exact_keys(snapshot, {
        "schema_version", "snapshot_kind", "snapshot_id", "provider_id", "account_ref",
        "account_state", "selected_for_execution", "auth_mode", "billing_mode",
        "plan", "entitlements", "runtime_compatibility", "observed_at",
        "expires_at", "privacy"
    }, "Snapshot")
    _require(snapshot["schema_version"] == "1.0.0", "Unsupported schema version.")
    _require(snapshot["snapshot_kind"] in {"observed", "synthetic"}, "Invalid snapshot_kind.")
    _require(bool(snapshot["snapshot_id"]), "snapshot_id is required.")
    _require(bool(re.fullmatch(r"[a-z0-9][a-z0-9-]*", snapshot["provider_id"])), "Invalid provider_id.")
    _require(bool(ACCOUNT_REF.fullmatch(snapshot["account_ref"])), "account_ref must be an opaque local reference.")
    _require(snapshot["account_state"] in {"connected", "disconnected", "reauth_required", "unknown"}, "Invalid account state.")
    _require(isinstance(snapshot["selected_for_execution"], bool), "selected_for_execution must be boolean.")
    if snapshot["selected_for_execution"]:
        _require(snapshot["account_state"] == "connected", "Only a connected account may be selected.")
    _require(snapshot["auth_mode"] in {"native_subscription", "oauth", "api_key", "cloud_iam", "gateway"}, "Invalid auth mode.")
    _require(snapshot["billing_mode"] in {"subscription", "api_metered", "unknown"}, "Invalid billing mode.")

    plan = snapshot["plan"]
    _require(isinstance(plan, dict), "plan must be an object.")
    _exact_keys(plan, {"status", "provider_plan_id", "display_name", "tier_class", "evidence_source", "evidence_ref", "observed_at"}, "Plan")
    _require(plan["status"] in {"verified", "unverified", "unavailable", "unknown"}, "Invalid plan status.")
    _require(plan["tier_class"] in {"free", "standard", "premium", "enterprise", "unknown"}, "Invalid tier class.")
    _require(plan["evidence_source"] in {"provider_documented_cli", "provider_documented_api", "operator_confirmed", "unknown"}, "Invalid plan evidence source.")
    _timestamp(plan["observed_at"])
    if plan["status"] == "verified":
        _require(plan["evidence_source"] in {"provider_documented_cli", "provider_documented_api"}, "Only provider-documented sources can verify a plan.")
        _require(bool(plan["provider_plan_id"]) and bool(plan["evidence_ref"]), "Verified plan requires provider plan ID and evidence reference.")
        _require(plan["tier_class"] != "unknown", "Verified plan requires a classified tier.")
    else:
        _require(plan["evidence_source"] != "provider_documented_cli" or bool(plan["evidence_ref"]), "Documented plan evidence requires a reference.")

    _require(isinstance(snapshot["entitlements"], list), "entitlements must be an array.")
    seen = set()
    for item in snapshot["entitlements"]:
        _require(isinstance(item, dict), "Each entitlement must be an object.")
        _exact_keys(item, {"capability_id", "status", "evidence_state", "evidence_source", "evidence_ref", "observed_at"}, "Entitlement")
        capability = item["capability_id"]
        _require(isinstance(capability, str) and bool(re.fullmatch(r"[a-z0-9][a-z0-9:._-]*", capability)), "Invalid capability_id.")
        _require(capability not in seen, f"Duplicate capability: {capability}.")
        seen.add(capability)
        _require(item["status"] in {"available", "unavailable", "unknown"}, "Invalid entitlement status.")
        _require(item["evidence_state"] in {"verified", "unverified", "unavailable"}, "Invalid entitlement evidence state.")
        _require(item["evidence_source"] in {"provider_documented_cli", "provider_documented_api", "runtime_probe", "operator_confirmed", "unknown"}, "Invalid entitlement evidence source.")
        _timestamp(item["observed_at"])
        if item["status"] == "available":
            _require(item["evidence_state"] == "verified", "Available capabilities require verified evidence.")
            _require(item["evidence_source"] in {"provider_documented_cli", "provider_documented_api", "runtime_probe"}, "Operator confirmation cannot verify a capability.")
            _require(bool(item["evidence_ref"]), "Verified capability requires an evidence reference.")

    runtime = snapshot["runtime_compatibility"]
    _require(isinstance(runtime, dict), "runtime_compatibility must be an object.")
    _exact_keys(runtime, {"evidence_state", "adapter_version", "cli_version", "tested_at", "evidence_ref"}, "Runtime compatibility")
    _require(runtime["evidence_state"] in {"not_tested", "partial", "passed", "failed"}, "Invalid runtime compatibility state.")
    if runtime["evidence_state"] == "passed":
        _require(bool(runtime["adapter_version"]) and bool(runtime["tested_at"]) and bool(runtime["evidence_ref"]), "Passed runtime evidence requires version, timestamp, and reference.")
        _timestamp(runtime["tested_at"])
    elif runtime["tested_at"] is not None:
        _timestamp(runtime["tested_at"])

    observed = _timestamp(snapshot["observed_at"])
    expires = _timestamp(snapshot["expires_at"])
    _require(expires > observed, "Snapshot expiry must be later than observation.")
    privacy = snapshot["privacy"]
    _require(privacy == {
        "raw_account_identifiers_saved": False,
        "credentials_saved": False,
        "browser_state_saved": False,
        "private_usage_exports_saved": False
    }, "Privacy flags must prohibit raw account identifiers, credentials, browser state, and private usage exports.")
    _reject_private_data(snapshot)
    return True


def eligible_capabilities(snapshot: dict, policy: dict, claude_policy: dict, now: datetime | None = None) -> list[str]:
    validate_snapshot(snapshot)
    now = now or datetime.now(timezone.utc)
    _require(now.tzinfo is not None, "Evaluation time must include a timezone.")
    observed = _timestamp(snapshot["observed_at"])
    expires = _timestamp(snapshot["expires_at"])
    if snapshot["snapshot_kind"] != "observed":
        return []
    max_age = int(policy["snapshot_max_age_hours"])
    if observed > now.astimezone(timezone.utc):
        return []
    if (now.astimezone(timezone.utc) - observed).total_seconds() > max_age * 3600:
        return []
    if now.astimezone(timezone.utc) >= expires:
        return []
    if snapshot["account_state"] != "connected" or not snapshot["selected_for_execution"]:
        return []
    execution_constraint = policy.get("provider_execution_constraints", {}).get(snapshot["provider_id"])
    if execution_constraint and (
        snapshot["auth_mode"] != execution_constraint["auth_mode"]
        or snapshot["billing_mode"] != execution_constraint["billing_mode"]
    ):
        return []
    if snapshot["runtime_compatibility"]["evidence_state"] != "passed":
        return []
    if policy["eligibility"]["provider_must_be_enabled_in_phase_12_claude_routing_policy"]:
        if snapshot["provider_id"] != claude_policy.get("provider"):
            return []
        authentication = claude_policy.get("authentication", {})
        if (
            claude_policy.get("execution_mode") != "subscription"
            or authentication.get("method") != "claude_subscription"
            or authentication.get("api_key_fallback") is not False
            or authentication.get("external_provider_fallback") is not False
        ):
            return []
    enabled_models = {
        model["alias"] for model in claude_policy.get("models", [])
        if model.get("enabled") is True and model.get("requires_runtime_verification") is True
    }
    return sorted(
        item["capability_id"]
        for item in snapshot["entitlements"]
        if item["status"] == "available"
        and item["evidence_state"] == "verified"
        and (not item["capability_id"].startswith("model:") or item["capability_id"].split(":", 1)[1] in enabled_models)
        and item["evidence_source"] in policy["allowed_evidence_sources"]
        and _timestamp(item["observed_at"]) <= now.astimezone(timezone.utc)
        and (now.astimezone(timezone.utc) - _timestamp(item["observed_at"])).total_seconds() <= max_age * 3600
    )


def evaluate(snapshot: dict, capability_id: str, policy: dict, provider_policy: dict, now: datetime | None = None) -> dict:
    available = eligible_capabilities(snapshot, policy, claude_policy, now)
    allowed = capability_id in available
    return {
        "provider_id": snapshot["provider_id"],
        "account_ref": snapshot["account_ref"],
        "capability_id": capability_id,
        "eligible": allowed,
        "decision": "allow" if allowed else "deny",
        "reason": "verified_account_entitlement" if allowed else "missing_or_unverified_account_entitlement"
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help="Path to a sanitized entitlement snapshot JSON file.")
    parser.add_argument("--capability", help="Evaluate one capability instead of listing all eligible capabilities.")
    parser.add_argument("--now", help="Optional ISO-8601 evaluation timestamp for reproducible tests.")
    args = parser.parse_args()
    try:
        snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
        policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
        claude_policy = json.loads(PROVIDER_POLICY_PATH.read_text(encoding="utf-8"))
        validate_snapshot(snapshot)
        now = _timestamp(args.now) if args.now else None
        if args.capability:
            result = evaluate(snapshot, args.capability, policy, claude_policy, now)
        else:
            result = {"provider_id": snapshot["provider_id"], "account_ref": snapshot["account_ref"], "eligible_capabilities": eligible_capabilities(snapshot, policy, provider_policy, now)}
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, json.JSONDecodeError, ContractError, KeyError, TypeError) as error:
        parser.error(str(error))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
