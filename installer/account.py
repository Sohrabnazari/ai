#!/usr/bin/env python3
"""Validate local Claude account evidence and recommend a subscription-safe workload profile.

This tool never logs in, reads OAuth/session files, reads API-key values, calls private
provider endpoints, or infers remaining quota from tokens. The operator records the
account facts shown by Claude Code /status, /usage, /model and account Settings.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "registry" / "claude-plan-entitlements.json"
TIERS = {"free", "pro", "max", "ultra", "team_standard", "team_premium", "enterprise_seat", "enterprise_usage_based", "api_payg", "unknown"}
AUTH = {"claude_subscription", "api_key", "bedrock", "vertex", "foundry", "unknown"}
SECRET_VALUE = re.compile(r"(sk-ant-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{12,})")
EMAIL_VALUE = re.compile(r"(?i)\b[^\s@]+@[^\s@]+\.[^\s@]+\b")
FORBIDDEN = {"email", "account_id", "organization_id", "org_id", "session_id", "oauth_token", "access_token", "refresh_token", "api_key", "anthropic_api_key", "credentials", "password", "cookie", "raw_status", "raw_output", "raw_usage", "billing_address", "payment_method"}
MAX_PLAN_AGE = timedelta(days=30)
MAX_AUTH_AGE = timedelta(minutes=60)
MAX_USAGE_AGE = timedelta(minutes=15)
MAX_MODEL_AGE = timedelta(hours=24)


class AccountError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AccountError(message)


def parse_time(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise AccountError(f"Invalid timestamp: {value!r}") from exc
    require(parsed.tzinfo is not None, "Timestamps must include a timezone.")
    return parsed.astimezone(timezone.utc)


def reject_private_fields(value, path="$") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", str(key)).lower().replace("-", "_")
            require(normalized not in FORBIDDEN, f"Private or credential field is not allowed: {path}.{key}")
            reject_private_fields(child, f"{path}.{key}")
    elif isinstance(value, str):
        require(not SECRET_VALUE.search(value), f"Credential-like value is not allowed: {path}")
        require(not EMAIL_VALUE.search(value), f"Personal email value is not allowed: {path}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            reject_private_fields(child, f"{path}[{index}]")


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AccountError(f"Cannot read JSON file {path}: {exc}") from exc


def validate_snapshot(snapshot: dict, catalog: dict) -> None:
    reject_private_fields(snapshot)
    required = {
        "schema_version", "snapshot_id", "provider", "plan_tier", "auth_method",
        "api_key_env_present", "subscription_status", "authentication_state", "authentication_observed_at", "plan_evidence", "usage_evidence", "usage_state",
        "usage_observed_at", "available_model_aliases", "models_observed_at",
        "models_source", "ultra_verification"
    }
    require(isinstance(snapshot, dict) and set(snapshot) <= required | {"notes", "feature_usage_evidence", "cli_version"} and required <= set(snapshot),
            "Account snapshot fields do not match the supported contract.")
    require(snapshot["schema_version"] == "1.0.0" and snapshot["provider"] == "claude-code",
            "Unsupported account snapshot schema/provider.")
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]{2,63}", snapshot["snapshot_id"]) is not None,
            "Invalid snapshot_id.")
    if snapshot.get("cli_version") is not None:
        require(isinstance(snapshot["cli_version"], str) and re.fullmatch(r"\d+\.\d+\.\d+", snapshot["cli_version"]), "Invalid Claude Code cli_version.")
    require(snapshot["plan_tier"] in TIERS and snapshot["auth_method"] in AUTH,
            "Unknown plan tier or authentication method.")
    require(isinstance(snapshot["api_key_env_present"], bool), "api_key_env_present must be boolean.")
    require(snapshot["subscription_status"] in {"active", "trial", "expired", "suspended", "unknown"}, "Invalid subscription_status.")
    require(snapshot["authentication_state"] in {"verified", "unverified", "expired", "unknown"}, "Invalid authentication_state.")
    require(snapshot["authentication_observed_at"] is None or isinstance(snapshot["authentication_observed_at"], str), "authentication_observed_at must be a timestamp or null.")
    if snapshot["authentication_observed_at"] is not None:
        parse_time(snapshot["authentication_observed_at"])
    plan = snapshot["plan_evidence"]
    require(set(plan) == {"state", "source", "observed_at"}, "Invalid plan_evidence fields.")
    require(plan["state"] in {"verified", "unverified"} and plan["source"] in {
        "claude_settings_billing", "team_admin", "manual_confirmation", "unknown"
    }, "Invalid plan evidence.")
    parse_time(plan["observed_at"])
    usage = snapshot["usage_evidence"]
    require(set(usage) == {"confidence", "source", "capture_mode"}, "Invalid usage_evidence fields.")
    require(usage["confidence"] in {"authoritative", "observed", "estimated", "unknown"}, "Invalid usage confidence.")
    require(usage["source"] in {"claude_code_usage", "claude_settings_usage", "team_admin", "unknown"}, "Invalid usage source.")
    require(usage["capture_mode"] in {"provider_native", "admin_console", "manual_observation", "unknown"}, "Invalid usage capture mode.")
    if usage["capture_mode"] in {"manual_observation", "unknown"}:
        require(usage["confidence"] != "authoritative", "Manual or unknown usage capture cannot be authoritative.")
    feature_usage = snapshot.get("feature_usage_evidence", {})
    require(isinstance(feature_usage, dict) and set(feature_usage) <= {"fable"}, "Unsupported feature_usage_evidence key.")
    if "fable" in feature_usage:
        evidence = feature_usage["fable"]
        required_feature_fields = {"state", "source", "confidence", "capture_mode", "billing_mode", "usage_credits_enabled", "usage_credits_approved", "observed_at"}
        require(isinstance(evidence, dict) and required_feature_fields <= set(evidence) and set(evidence) <= required_feature_fields | {"reset_at"}, "Invalid Fable feature usage evidence fields.")
        require(evidence["state"] in {"available", "near_limit", "limit_reached", "unknown", "unavailable"}, "Invalid Fable feature usage state.")
        require(evidence["source"] in {"claude_code_usage", "claude_settings_usage", "team_admin", "unknown"}, "Invalid Fable feature usage source.")
        require(evidence["confidence"] in {"authoritative", "observed", "estimated", "unknown"}, "Invalid Fable feature usage confidence.")
        require(evidence["capture_mode"] in {"provider_native", "admin_console", "manual_observation", "unknown"}, "Invalid Fable feature usage capture mode.")
        require(evidence["billing_mode"] in {"included_weekly_limit", "usage_credits", "unknown"}, "Invalid Fable billing mode.")
        require(evidence["usage_credits_enabled"] is None or isinstance(evidence["usage_credits_enabled"], bool), "usage_credits_enabled must be boolean or null.")
        require(evidence["usage_credits_approved"] is None or isinstance(evidence["usage_credits_approved"], bool), "usage_credits_approved must be boolean or null.")
        require(isinstance(evidence["observed_at"], str), "Fable feature usage observed_at is required.")
        parse_time(evidence["observed_at"])
        if "reset_at" in evidence and evidence["reset_at"] is not None:
            parse_time(evidence["reset_at"])
        if evidence["capture_mode"] in {"manual_observation", "unknown"}:
            require(evidence["confidence"] != "authoritative", "Manual or unknown Fable usage capture cannot be authoritative.")
        if evidence["billing_mode"] == "usage_credits":
            require(isinstance(evidence["usage_credits_enabled"], bool) and isinstance(evidence["usage_credits_approved"], bool), "Fable usage credits require explicit enabled and approval booleans.")
    require(snapshot["usage_state"] in {"available", "near_limit", "limit_reached", "unknown", "unavailable"},
            "Invalid usage_state.")
    if snapshot["usage_observed_at"] is not None:
        parse_time(snapshot["usage_observed_at"])
    require(isinstance(snapshot["available_model_aliases"], list) and len(set(snapshot["available_model_aliases"])) == len(snapshot["available_model_aliases"]),
            "available_model_aliases must be a unique array.")
    require(all(isinstance(x, str) and re.fullmatch(r"[a-zA-Z0-9._-]{1,80}", x) for x in snapshot["available_model_aliases"]),
            "Invalid model alias.")
    if snapshot["models_observed_at"] is not None:
        parse_time(snapshot["models_observed_at"])
    require(snapshot["models_source"] in {"claude_code_model", "unknown"}, "Invalid models_source.")
    require(snapshot["ultra_verification"] in {"verified", "unverified", "not_applicable"}, "Invalid Ultra verification.")
    if snapshot["plan_tier"] == "ultra":
        require(snapshot["ultra_verification"] in {"verified", "unverified"}, "Ultra verification state is required.")
    else:
        require(snapshot["ultra_verification"] == "not_applicable", "Ultra verification only applies to Ultra accounts.")
    if snapshot["plan_tier"] == "free":
        require(snapshot["auth_method"] != "claude_subscription", "Free does not include Claude Code subscription access.")
    if snapshot["plan_tier"] == "api_payg":
        require(snapshot["auth_method"] in {"api_key", "bedrock", "vertex", "foundry"}, "API PAYG tier requires an API/cloud auth method.")
    require(catalog.get("provider") == "claude-code" and snapshot["plan_tier"] in catalog.get("tiers", {}),
            "Plan tier is missing from the entitlement catalog.")
    reject_private_fields(snapshot)


def recommend(snapshot: dict, catalog: dict, now: datetime | None = None) -> dict:
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    validate_snapshot(snapshot, catalog)
    tier = snapshot["plan_tier"]
    entitlement = catalog["tiers"][tier]
    result = {
        "snapshot_id": snapshot["snapshot_id"],
        "plan_tier": tier,
        "status": "needs_human",
        "reason": "Account evidence has not been verified.",
        "workload_band": entitlement["workload_band"],
        "eligible_task_classes": [],
        "available_models": [],
        "recommended_default_model": None,
        "max_concurrent_sessions": catalog["capacity_policy"]["max_concurrent_sessions"],
        "concurrency_increased_by_tier": False,
        "usage_gate_required_before_each_run": True,
        "api_fallback_allowed": False,
        "external_provider_fallback_allowed": False,
        "ultra_no_five_hour_limit_applies": False
    }
    if tier == "free":
        result.update(status="blocked", reason="Claude Code is not included with the Free plan; do not attempt subscription execution.")
        return result
    if tier in {"api_payg", "enterprise_seat", "enterprise_usage_based"} or snapshot["auth_method"] not in {"claude_subscription", "unknown"}:
        result.update(status="blocked", reason="This Phase 12 profile is subscription-only; API/cloud/usage-billed authentication is a separate billing mode.")
        return result
    if snapshot["api_key_env_present"]:
        result.update(status="blocked", reason="ANTHROPIC_API_KEY is present in the environment and can override subscription authentication. Remove it from the Claude Code process environment, then re-check /status.")
        return result
    if snapshot["subscription_status"] in {"expired", "suspended"}:
        result.update(status="blocked", reason="The subscription is expired or suspended; do not dispatch against it.")
        return result
    if snapshot["subscription_status"] == "unknown":
        result.update(reason="Subscription status is unknown; verify that the plan is currently active in account Settings.")
        return result
    if snapshot["authentication_state"] != "verified" or not snapshot["authentication_observed_at"]:
        result.update(reason="Current subscription authentication is not verified; refresh /status before dispatch.")
        return result
    auth_age = now - parse_time(snapshot["authentication_observed_at"])
    if auth_age < timedelta(minutes=-5) or auth_age > MAX_AUTH_AGE:
        result.update(reason="Authentication evidence is stale; refresh /status immediately before dispatch.")
        return result
    if tier == "unknown" or snapshot["plan_evidence"]["state"] != "verified":
        result.update(reason="Plan tier is unknown or unverified; confirm it in Claude Settings > Billing or with the organization admin.")
        return result
    plan_age = now - parse_time(snapshot["plan_evidence"]["observed_at"])
    if plan_age < timedelta(minutes=-5) or plan_age > MAX_PLAN_AGE:
        result.update(reason="Plan evidence is stale or has a future timestamp; verify the current account tier.")
        return result
    if snapshot["usage_state"] != "available" or snapshot["usage_evidence"]["confidence"] != "authoritative" or snapshot["usage_evidence"]["source"] not in {"claude_code_usage", "claude_settings_usage", "team_admin"}:
        result.update(reason="Current usage is not authoritatively available; pause and review /usage or Settings > Usage. Token estimates are not subscription allowance.")
        return result
    if not snapshot["usage_observed_at"]:
        result.update(reason="Usage observation timestamp is missing; refresh /usage.")
        return result
    usage_age = now - parse_time(snapshot["usage_observed_at"])
    if usage_age < timedelta(minutes=-5) or usage_age > MAX_USAGE_AGE:
        result.update(reason="Usage evidence is stale; refresh /usage immediately before dispatch.")
        return result
    if snapshot["models_source"] != "claude_code_model" or not snapshot["models_observed_at"]:
        result.update(reason="Model availability has not been verified with /model.")
        return result
    model_age = now - parse_time(snapshot["models_observed_at"])
    if model_age < timedelta(minutes=-5) or model_age > MAX_MODEL_AGE:
        result.update(reason="Model availability evidence is stale; refresh /model.")
        return result
    aliases = set(snapshot["available_model_aliases"])
    result["available_models"] = sorted(aliases)
    result["recommended_default_model"] = "opus" if "opus" in aliases else ("sonnet" if "sonnet" in aliases else ("haiku" if "haiku" in aliases else None))
    if result["recommended_default_model"] is None:
        result.update(reason="No supported Claude Code model alias was confirmed by /model.")
        return result
    task_classes = {
        "pro": ["small", "standard"],
        "max": ["small", "standard", "advanced"],
        "ultra": ["small", "standard", "advanced"],
        "team_standard": ["small", "standard"],
        "team_premium": ["small", "standard", "advanced"],
        "enterprise_seat": ["organization_approved"],
    }.get(tier, [])
    if tier == "ultra" and snapshot["ultra_verification"] == "verified":
        task_classes.append("long_running")
        result["ultra_no_five_hour_limit_applies"] = True
    if tier in {"team_standard", "team_premium", "enterprise_seat"}:
        if snapshot["plan_evidence"]["source"] != "team_admin":
            result.update(reason="Organization seat entitlement requires confirmation from the Team/Enterprise admin.")
            return result
    result["eligible_task_classes"] = task_classes
    if "opus" in aliases:
        result["advanced_model_available"] = True
    else:
        result["advanced_model_available"] = False
    fable_evidence = snapshot.get("feature_usage_evidence", {}).get("fable")
    fable_usage_ready = False
    if isinstance(fable_evidence, dict):
        fable_age = now - parse_time(fable_evidence["observed_at"])
        fable_usage_ready = (
            fable_evidence["state"] == "available"
            and fable_evidence["confidence"] == "authoritative"
            and fable_evidence["source"] in {"claude_code_usage", "claude_settings_usage", "team_admin"}
            and fable_evidence["capture_mode"] in {"provider_native", "admin_console"}
            and timedelta(0) <= fable_age <= MAX_USAGE_AGE
        )
    cli_version = snapshot.get("cli_version")
    fable_version_ready = False
    if isinstance(cli_version, str) and re.fullmatch(r"\d+\.\d+\.\d+", cli_version):
        fable_version_ready = tuple(int(part) for part in cli_version.split(".")) >= (2, 1, 321)
    fable_model_visible = "claude-fable-5-2" in aliases
    fable_entitlement = entitlement.get("fable_entitlement", "unknown")
    fable_weekly_eligible = (
        fable_entitlement == "included_with_separate_weekly_limit"
        and isinstance(fable_evidence, dict)
        and fable_evidence.get("billing_mode") == "included_weekly_limit"
    )
    fable_credits_eligible = (
        tier in {"pro", "team_standard"}
        and isinstance(fable_evidence, dict)
        and fable_evidence.get("billing_mode") == "usage_credits"
        and fable_evidence.get("usage_credits_enabled") is True
        and fable_evidence.get("usage_credits_approved") is True
    )
    result["fable_model_visible"] = fable_model_visible
    result["fable_version_ready"] = fable_version_ready
    result["fable_usage_evidence_available"] = fable_usage_ready
    result["fable_entitlement_mode"] = "included_weekly_limit" if fable_weekly_eligible else ("usage_credits" if fable_credits_eligible else fable_entitlement)
    result["fable_available_by_plan_and_runtime"] = fable_model_visible and fable_version_ready and fable_usage_ready and (fable_weekly_eligible or fable_credits_eligible)
    result.update(status="eligible", reason="Verified subscription tier, current authoritative usage, and runtime model availability are present. P7 usage gate must still be re-evaluated before every run.")
    return result


def make_template() -> dict:
    return {
        "schema_version": "1.0.0",
        "snapshot_id": "replace-with-local-alias",
        "provider": "claude-code",
        "plan_tier": "unknown",
        "auth_method": "unknown",
        "api_key_env_present": False,
        "subscription_status": "unknown",
        "authentication_state": "unknown",
        "authentication_observed_at": None,
        "plan_evidence": {"state": "unverified", "source": "unknown", "observed_at": datetime.now(timezone.utc).isoformat()},
        "usage_evidence": {"confidence": "unknown", "source": "unknown", "capture_mode": "unknown"},
        "feature_usage_evidence": {},
        "cli_version": None,
        "usage_state": "unknown",
        "usage_observed_at": None,
        "available_model_aliases": [],
        "models_observed_at": None,
        "models_source": "unknown",
        "ultra_verification": "not_applicable",
        "notes": "Local-only snapshot. Do not add email, account IDs, credentials, raw /status output, or raw usage exports."
    }


def write_template(path: Path) -> Path:
    """Write an unknown-only account template outside the public repository."""
    requested = path.expanduser()
    require(not requested.is_symlink(),
            "Account snapshot destination must not be a symbolic link.")
    output = requested.resolve()
    repository_root = ROOT.resolve()
    require(not output.is_relative_to(repository_root),
            "Account snapshots must be stored outside the public repository.")
    output.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if os.name == "posix":
        directory_mode = stat.S_IMODE(output.parent.stat().st_mode)
        require(directory_mode & 0o077 == 0,
                "Account snapshot directory must be private (chmod 700).")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(output, flags, 0o600)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(json.dumps(make_template(), indent=2) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
    except Exception:
        output.unlink(missing_ok=True)
        raise
    return output


def doctor() -> dict:
    return {
        "claude_cli_available": bool(shutil.which("claude")),
        "anthropic_api_key_env_present": bool(os.environ.get("ANTHROPIC_API_KEY")),
        "account_or_authentication_inspected": False,
        "instructions": [
            "Inside Claude Code run /status and record only the auth method, whether authentication is verified, and the observation time.",
            "Run /usage and record the current status (available, near_limit, limit_reached, or unknown).",
            "For Fable 5.2, separately record its Settings > Usage allowance, source, timestamp, weekly/credits billing mode, and any credits opt-in/approval; never copy ordinary usage as Fable usage.",
            "Run /model and record only model aliases actually listed for this account.",
            "Confirm plan/seat tier in Claude Settings > Billing or with the organization admin.",
            "Do not paste raw terminal output, emails, account IDs, tokens, or credentials into the snapshot."
        ]
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    template = sub.add_parser("template")
    template.add_argument("--output", type=Path, required=True)
    for command in ("validate", "recommend"):
        item = sub.add_parser(command)
        item.add_argument("snapshot", type=Path)
        item.add_argument("--now", help="Override current time (ISO-8601) for deterministic validation.")
    args = parser.parse_args(argv)
    try:
        if args.command == "doctor":
            print(json.dumps(doctor(), indent=2))
            return 0
        if args.command == "template":
            output = write_template(args.output)
            print(json.dumps({"template": str(output), "account_inspected": False, "permissions": "0600"}, indent=2))
            return 0
        snapshot = load_json(args.snapshot.expanduser())
        catalog = load_json(CATALOG)
        now = parse_time(args.now) if args.now else None
        if args.command == "validate":
            validate_snapshot(snapshot, catalog)
            print(json.dumps({"valid": True, "snapshot_id": snapshot["snapshot_id"]}, indent=2))
            return 0
        result = recommend(snapshot, catalog, now)
        print(json.dumps(result, indent=2))
        return 0 if result["status"] == "eligible" else 1
    except (AccountError, OSError, json.JSONDecodeError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
