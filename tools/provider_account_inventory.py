#!/usr/bin/env python3
"""Validate and summarize a private, redacted provider account inventory.

This tool performs no network requests, provider login, shell probes, or credential reads.
The inventory is supplied by the operator and should remain outside the public repository.
"""
from __future__ import annotations
import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SENSITIVE_KEYS = {"email", "username", "account_id", "user_id", "oauth_token", "access_token", "refresh_token", "api_key", "token", "secret", "cookie", "session_id", "credential_value", "raw_credentials", "password", "authorization"}
EVIDENCE_LEVELS = {"authoritative", "operator_verified", "observed", "unknown"}
EVIDENCE_SOURCES = {"official_account_portal", "official_provider_api", "provider_cli", "manual_entry", "unknown"}
ALLOWED_ROOT = {"$schema", "schema_version", "inventory_id", "generated_at", "accounts", "policy"}
ALLOWED_ACCOUNT = {"account_ref", "provider_id", "client_id", "label", "auth_state", "auth_method", "auth_evidence", "plan", "capabilities", "usage", "notes"}
AUTH_METHODS = {"claude_subscription", "oauth_token", "chatgpt_subscription", "api_key", "third_party", "workload_identity", "none", "unknown"}
ALLOWED_EVIDENCE = {"level", "source", "verified_at"}
ALLOWED_PLAN = {"billing_mode", "tier_id", "tier_label", "evidence"}
ALLOWED_CAPABILITY = {"capability_id", "state", "models", "evidence"}
ALLOWED_USAGE = {"state", "confidence", "source", "observed_at", "remaining_percent"}
ALLOWED_POLICY = {"allow_api_billing", "allow_external_provider_fallback", "allow_account_rotation_for_quota", "require_connected_auth", "require_verified_capability", "unknown_usage_action"}

def fail(message: str) -> None:
    raise ValueError(message)

def check_keys(value: dict[str, Any], allowed: set[str], where: str) -> None:
    extra = set(value) - allowed
    if extra:
        fail(f"{where}: unexpected fields {sorted(extra)}")

def scan_sensitive(value: Any, where: str = "$") -> None:
    if isinstance(value, dict):
        forbidden = {re.sub(r"[^a-z0-9]", "", key) for key in SENSITIVE_KEYS}
        for key, child in value.items():
            if re.sub(r"[^a-z0-9]", "", key.lower()) in forbidden:
                fail(f"{where}: sensitive field name is forbidden ({key})")
            scan_sensitive(child, f"{where}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            scan_sensitive(child, f"{where}[{index}]")

def timestamp(value: Any, where: str, nullable: bool = False) -> None:
    if value is None and nullable:
        return
    if not isinstance(value, str):
        fail(f"{where}: expected ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        fail(f"{where}: invalid ISO-8601 timestamp")
    if parsed.tzinfo is None:
        fail(f"{where}: timestamp must include timezone")

def validate_evidence(evidence: Any, where: str) -> None:
    if not isinstance(evidence, dict):
        fail(f"{where}: expected object")
    check_keys(evidence, ALLOWED_EVIDENCE, where)
    if set(evidence) != ALLOWED_EVIDENCE:
        fail(f"{where}: requires level, source, verified_at")
    if evidence["level"] not in EVIDENCE_LEVELS or evidence["source"] not in EVIDENCE_SOURCES:
        fail(f"{where}: invalid evidence level or source")
    timestamp(evidence["verified_at"], f"{where}.verified_at", nullable=True)
    if evidence["level"] == "unknown" and evidence["verified_at"] is not None:
        fail(f"{where}: unknown evidence cannot have a verification timestamp")
    if evidence["level"] != "unknown" and evidence["verified_at"] is None:
        fail(f"{where}: verified evidence requires verified_at")
    if evidence["level"] == "authoritative" and evidence["source"] not in {"official_account_portal", "official_provider_api"}:
        fail(f"{where}: authoritative evidence must come from an official account source")

def validate_inventory(data: Any) -> None:
    if not isinstance(data, dict):
        fail("root: expected object")
    scan_sensitive(data)
    check_keys(data, ALLOWED_ROOT, "$")
    required = {"schema_version", "inventory_id", "generated_at", "accounts", "policy"}
    if not required.issubset(data):
        fail(f"root: missing fields {sorted(required - set(data))}")
    if data["schema_version"] != "1.0.0":
        fail("unsupported schema_version")
    if not isinstance(data["inventory_id"], str) or not re.fullmatch(r"inv_[a-z0-9][a-z0-9-]{2,63}", data["inventory_id"]):
        fail("inventory_id must be a non-identifying inv_ reference")
    timestamp(data["generated_at"], "generated_at")
    if not isinstance(data["accounts"], list):
        fail("accounts: expected array")
    seen_refs: set[str] = set()
    for index, account in enumerate(data["accounts"]):
        where = f"accounts[{index}]"
        if not isinstance(account, dict):
            fail(f"{where}: expected object")
        check_keys(account, ALLOWED_ACCOUNT, where)
        required_account = {"account_ref", "provider_id", "client_id", "auth_state", "auth_evidence", "plan", "capabilities", "usage"}
        if not required_account.issubset(account):
            fail(f"{where}: missing fields {sorted(required_account - set(account))}")
        ref = account["account_ref"]
        if not isinstance(ref, str) or not re.fullmatch(r"acct_[a-z0-9][a-z0-9-]{1,48}", ref):
            fail(f"{where}: account_ref must be a symbolic acct_ alias")
        if ref in seen_refs:
            fail(f"{where}: duplicate account_ref {ref}")
        seen_refs.add(ref)
        for field in ("provider_id", "client_id"):
            if not isinstance(account[field], str) or not account[field] or len(account[field]) > 64:
                fail(f"{where}.{field}: expected non-empty string")
        if account["auth_state"] not in {"connected", "disconnected", "expired", "unknown"}:
            fail(f"{where}.auth_state: invalid state")
        if "auth_method" in account and account["auth_method"] not in AUTH_METHODS:
            fail(f"{where}.auth_method: invalid or unsupported method")
        validate_evidence(account["auth_evidence"], f"{where}.auth_evidence")
        auth_evidence = account["auth_evidence"]
        auth_is_verified = auth_evidence["level"] in {"authoritative", "operator_verified"}
        auth_is_cli_observed = auth_evidence["level"] == "observed" and auth_evidence["source"] == "provider_cli"
        if account["auth_state"] == "connected" and not (auth_is_verified or auth_is_cli_observed):
            fail(f"{where}: connected auth requires verified evidence or a provider CLI observation")
        plan = account["plan"]
        if not isinstance(plan, dict):
            fail(f"{where}.plan: expected object")
        check_keys(plan, ALLOWED_PLAN, f"{where}.plan")
        if set(plan) != ALLOWED_PLAN:
            fail(f"{where}.plan: missing required plan fields")
        if plan["billing_mode"] not in {"subscription", "free", "api_metered", "enterprise_contract", "unknown"}:
            fail(f"{where}.plan.billing_mode: invalid value")
        if not isinstance(plan["tier_id"], str) or not plan["tier_id"] or len(plan["tier_id"]) > 64:
            fail(f"{where}.plan.tier_id: invalid value")
        validate_evidence(plan["evidence"], f"{where}.plan.evidence")
        if plan["tier_id"] != "unknown" and plan["evidence"]["level"] == "unknown":
            fail(f"{where}: a named plan tier requires non-unknown evidence")
        if plan["billing_mode"] == "unknown" and plan["tier_id"] != "unknown":
            fail(f"{where}: unknown billing mode cannot claim a known tier")
        capabilities = account["capabilities"]
        if not isinstance(capabilities, list):
            fail(f"{where}.capabilities: expected array")
        seen_capabilities: set[str] = set()
        for cap_index, cap in enumerate(capabilities):
            cap_where = f"{where}.capabilities[{cap_index}]"
            if not isinstance(cap, dict):
                fail(f"{cap_where}: expected object")
            check_keys(cap, ALLOWED_CAPABILITY, cap_where)
            if not {"capability_id", "state", "evidence"}.issubset(cap):
                fail(f"{cap_where}: missing required fields")
            cap_id = cap["capability_id"]
            if not isinstance(cap_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{1,95}", cap_id):
                fail(f"{cap_where}.capability_id: invalid identifier")
            if cap_id in seen_capabilities:
                fail(f"{cap_where}: duplicate capability")
            seen_capabilities.add(cap_id)
            if cap["state"] not in {"available", "unavailable", "unknown"}:
                fail(f"{cap_where}.state: invalid state")
            if "models" in cap and (not isinstance(cap["models"], list) or any(not isinstance(x, str) for x in cap["models"])):
                fail(f"{cap_where}.models: expected string array")
            validate_evidence(cap["evidence"], f"{cap_where}.evidence")
            if cap["state"] == "available" and cap["evidence"]["level"] not in {"authoritative", "operator_verified"}:
                fail(f"{cap_where}: available capability requires verified evidence")
        usage = account["usage"]
        if not isinstance(usage, dict):
            fail(f"{where}.usage: expected object")
        check_keys(usage, ALLOWED_USAGE, f"{where}.usage")
        if not {"state", "confidence", "source", "observed_at"}.issubset(usage):
            fail(f"{where}.usage: missing required fields")
        if usage["state"] not in {"available", "near_limit", "limit_reached", "unavailable", "unknown"}:
            fail(f"{where}.usage.state: invalid state")
        if usage["confidence"] not in {"authoritative", "operator_verified", "observed", "estimated", "unknown"}:
            fail(f"{where}.usage.confidence: invalid value")
        if usage["source"] not in EVIDENCE_SOURCES:
            fail(f"{where}.usage.source: invalid source")
        timestamp(usage["observed_at"], f"{where}.usage.observed_at", nullable=True)
        if usage["confidence"] == "authoritative" and usage["source"] not in {"official_account_portal", "official_provider_api"}:
            fail(f"{where}.usage: authoritative usage must come from an official account source")
        if usage["state"] == "unknown" and "remaining_percent" in usage:
            fail(f"{where}.usage: unknown usage cannot contain remaining_percent")
        if "remaining_percent" in usage:
            value = usage["remaining_percent"]
            if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= 100:
                fail(f"{where}.usage.remaining_percent: expected 0..100")
            if usage["confidence"] not in {"authoritative", "operator_verified"}:
                fail(f"{where}.usage.remaining_percent: numeric remaining value requires verified evidence")
    policy = data["policy"]
    if not isinstance(policy, dict):
        fail("policy: expected object")
    check_keys(policy, ALLOWED_POLICY, "policy")
    if set(policy) != ALLOWED_POLICY:
        fail("policy: missing required policy fields")
    if policy["allow_account_rotation_for_quota"] is not False:
        fail("policy must prohibit account rotation for quota")
    if policy["require_connected_auth"] is not True or policy["require_verified_capability"] is not True:
        fail("policy must require connected auth and verified capability")
    if policy["unknown_usage_action"] != "needs_human_review":
        fail("unknown usage must require human review")
    for field in ("allow_api_billing", "allow_external_provider_fallback"):
        if not isinstance(policy[field], bool):
            fail(f"policy.{field}: expected boolean")

def account_report(data: dict[str, Any]) -> dict[str, Any]:
    result = []
    for account in data["accounts"]:
        plan, usage = account["plan"], account["usage"]
        auth_level = account["auth_evidence"]["level"]
        plan_level = plan["evidence"]["level"]
        usage_is_authoritative = (
            usage["state"] == "available"
            and usage["confidence"] == "authoritative"
            and usage["source"] in {"official_account_portal", "official_provider_api"}
        )
        auth_method = account.get("auth_method", "unknown")
        billing_auth_compatible = (
            (auth_method in {"claude_subscription", "oauth_token", "chatgpt_subscription"}
             and plan["billing_mode"] in {"subscription", "free", "enterprise_contract"})
            or (auth_method == "api_key" and plan["billing_mode"] == "api_metered"
                and data["policy"]["allow_api_billing"])
        )
        result.append({
            "account_ref": account["account_ref"],
            "provider_id": account["provider_id"],
            "client_id": account["client_id"],
            "account_available": account["auth_state"] == "connected" and auth_level in {"authoritative", "operator_verified", "observed"},
            "auth_state": account["auth_state"],
            "auth_method": auth_method,
            "billing_auth_compatible": billing_auth_compatible,
            "auth_evidence": auth_level,
            "billing_mode": plan["billing_mode"],
            "tier_id": plan["tier_id"],
            "tier_label": plan["tier_label"],
            "plan_evidence": plan_level,
            "capabilities": [
                {"id": cap["capability_id"], "state": cap["state"], "evidence": cap["evidence"]["level"]}
                for cap in account["capabilities"]
            ],
            "usage_state": usage["state"],
            "usage_confidence": usage["confidence"],
            "usage_source": usage["source"],
            "routing_ready": (
                account["auth_state"] == "connected"
                and auth_level in {"authoritative", "operator_verified"}
                and plan["tier_id"] != "unknown"
                and plan_level in {"authoritative", "operator_verified"}
                and billing_auth_compatible
                and (plan["billing_mode"] != "api_metered" or data["policy"]["allow_api_billing"])
                and any(
                    cap["state"] == "available"
                    and cap["evidence"]["level"] in {"authoritative", "operator_verified"}
                    for cap in account["capabilities"]
                )
                and usage_is_authoritative
            )
        })
    return {"inventory_id": data["inventory_id"], "account_count": len(result), "accounts": result}

def make_template() -> dict[str, Any]:
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    return {"schema_version": "1.0.0", "inventory_id": "inv_replace-with-local-alias", "generated_at": now, "accounts": [], "policy": {
        "allow_api_billing": False, "allow_external_provider_fallback": False,
        "allow_account_rotation_for_quota": False, "require_connected_auth": True,
        "require_verified_capability": True, "unknown_usage_action": "needs_human_review"
    }}

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    template = sub.add_parser("template", help="create a private empty inventory template")
    template.add_argument("--output", required=True, type=Path)
    validate = sub.add_parser("validate", help="validate a local inventory file")
    validate.add_argument("inventory", type=Path)
    report = sub.add_parser("report", help="print a redacted account/tier/capability summary")
    report.add_argument("inventory", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "template":
            args.output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(make_template(), stream, indent=2)
                stream.write("\n")
            print(f"Created private template: {args.output} (mode 0600; no overwrite)")
            return 0
        data = json.loads(args.inventory.read_text(encoding="utf-8"))
        validate_inventory(data)
        if args.command == "validate":
            print(f"Valid provider account inventory: {len(data['accounts'])} symbolic account slots.")
        else:
            print(json.dumps(account_report(data), indent=2))
        return 0
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"provider account inventory error: {error}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
