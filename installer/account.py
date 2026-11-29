#!/usr/bin/env python3
"""Validate local Claude account evidence and recommend a subscription-safe workload profile.

This tool never logs in, reads OAuth/session files, reads API-key values, calls private
provider endpoints, or infers remaining quota from tokens. The operator records the
account facts shown by Claude Code /status, /model, and account Billing/Usage settings.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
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
MAX_PLAN_AGE = timedelta(days=7)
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
    required = {
        "schema_version", "snapshot_id", "provider", "plan_tier", "auth_method",
        "api_key_env_present", "auth_evidence", "plan_evidence", "usage_evidence", "usage_state",
        "usage_observed_at", "available_model_aliases", "models_observed_at",
        "models_source", "ultra_verification"
    }
    require(isinstance(snapshot, dict) and set(snapshot) <= required | {"notes"} and required <= set(snapshot),
            "Account snapshot fields do not match the supported contract.")
    require(snapshot["schema_version"] == "1.0.0" and snapshot["provider"] == "claude-code",
            "Unsupported account snapshot schema/provider.")
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]{2,63}", snapshot["snapshot_id"]) is not None,
            "Invalid snapshot_id.")
    require(snapshot["plan_tier"] in TIERS and snapshot["auth_method"] in AUTH,
            "Unknown plan tier or authentication method.")
    require(isinstance(snapshot["api_key_env_present"], bool), "api_key_env_present must be boolean.")
    auth = snapshot["auth_evidence"]
    require(set(auth) == {"state", "source", "observed_at"}, "Invalid auth_evidence fields.")
    require(auth["state"] in {"authenticated", "not_authenticated", "unknown"} and
            auth["source"] in {"claude_code_status", "operator_confirmation", "unknown"},
            "Invalid authentication evidence.")
    parse_time(auth["observed_at"])
    plan = snapshot["plan_evidence"]
    require(set(plan) == {"state", "source", "observed_at"}, "Invalid plan_evidence fields.")
    require(plan["state"] in {"verified", "unverified"} and plan["source"] in {
        "claude_settings_billing", "team_admin", "manual_confirmation", "unknown"
    }, "Invalid plan evidence.")
    parse_time(plan["observed_at"])
    usage = snapshot["usage_evidence"]
    require(set(usage) == {"confidence", "source"}, "Invalid usage_evidence fields.")
    require(usage["confidence"] in {"authoritative", "observed", "estimated", "unknown"}, "Invalid usage confidence.")
    require(usage["source"] in {"claude_code_status", "claude_code_usage", "claude_settings_usage", "team_admin", "unknown"}, "Invalid usage source.")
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
    if tier in {"api_payg", "enterprise_usage_based"} or snapshot["auth_method"] != "claude_subscription":
        result.update(status="blocked", reason="This Phase 12 profile is subscription-only; API/cloud/usage-billed authentication is a separate billing mode.")
        return result
    if snapshot["api_key_env_present"]:
        result.update(status="blocked", reason="ANTHROPIC_API_KEY is present in the environment and can override subscription authentication. Remove it from the Claude Code process environment, then re-check /status.")
        return result
    auth_evidence = snapshot["auth_evidence"]
    if auth_evidence["state"] == "not_authenticated":
        result.update(status="blocked", reason="Claude Code is not authenticated for this account.")
        return result
    if auth_evidence["state"] != "authenticated":
        result.update(reason="Authentication is unknown; confirm it with Claude Code /status.")
        return result
    if auth_evidence["source"] == "unknown":
        result.update(reason="Authentication evidence source is unknown; confirm it with Claude Code /status.")
        return result
    auth_age = now - parse_time(auth_evidence["observed_at"])
    if auth_age < timedelta(minutes=-5) or auth_age > MAX_AUTH_AGE:
        result.update(reason="Authentication evidence is stale; refresh Claude Code /status before dispatch.")
        return result
    if tier == "unknown" or snapshot["plan_evidence"]["state"] != "verified":
        result.update(reason="Plan tier is unknown or unverified; confirm it in Claude Settings > Billing or with the organization admin.")
        return result
    if snapshot["plan_evidence"]["source"] == "unknown":
        result.update(reason="Plan evidence source is unknown; verify the plan in Claude Settings > Billing.")
        return result
    plan_age = now - parse_time(snapshot["plan_evidence"]["observed_at"])
    if plan_age < timedelta(minutes=-5) or plan_age > MAX_PLAN_AGE:
        result.update(reason="Plan evidence is stale or has a future timestamp; verify the current account tier.")
        return result
    if snapshot["usage_state"] != "available" or snapshot["usage_evidence"]["confidence"] != "authoritative" or snapshot["usage_evidence"]["source"] not in {"claude_code_status", "claude_code_usage", "claude_settings_usage", "team_admin"}:
        result.update(reason="Current usage is not authoritatively available; pause and review Claude Code /status or Settings > Usage. Token estimates are not subscription allowance.")
        return result
    if not snapshot["usage_observed_at"]:
        result.update(reason="Usage observation timestamp is missing; refresh Claude Code /status or Settings > Usage.")
        return result
    usage_age = now - parse_time(snapshot["usage_observed_at"])
    if usage_age < timedelta(minutes=-5) or usage_age > MAX_USAGE_AGE:
        result.update(reason="Usage evidence is stale; refresh Claude Code /status immediately before dispatch.")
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
    result["recommended_default_model"] = "sonnet" if "sonnet" in aliases else ("haiku" if "haiku" in aliases else ("opus" if "opus" in aliases else None))
    if result["recommended_default_model"] is None:
        result.update(reason="No supported Claude Code model alias was confirmed by /model.")
        return result
    # Runtime-discovered aliases, not subscription labels, determine model/task capability.
    task_classes = []
    if "haiku" in aliases:
        task_classes.append("small")
    if "sonnet" in aliases:
        task_classes.append("standard")
    if "opus" in aliases:
        task_classes.append("advanced")
    if tier == "ultra" and snapshot["ultra_verification"] == "verified":
        task_classes.append("long_running")
        result["ultra_no_five_hour_limit_applies"] = True
    if tier in {"team_standard", "team_premium", "enterprise_seat"}:
        if snapshot["plan_evidence"]["source"] != "team_admin":
            result.update(reason="Organization seat entitlement requires confirmation from the Team/Enterprise admin.")
            return result
    result["eligible_task_classes"] = task_classes
    result["advanced_model_available"] = "opus" in aliases
    if "fable" in aliases and entitlement["fable_entitlement"] == "included_with_separate_weekly_limit":
        result["fable_available_by_plan_and_runtime"] = True
    else:
        result["fable_available_by_plan_and_runtime"] = False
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
        "auth_evidence": {"state": "unknown", "source": "unknown", "observed_at": datetime.now(timezone.utc).isoformat()},
        "plan_evidence": {"state": "unverified", "source": "unknown", "observed_at": datetime.now(timezone.utc).isoformat()},
        "usage_evidence": {"confidence": "unknown", "source": "unknown"},
        "usage_state": "unknown",
        "usage_observed_at": None,
        "available_model_aliases": [],
        "models_observed_at": None,
        "models_source": "unknown",
        "ultra_verification": "not_applicable",
        "notes": "Local-only snapshot. Do not add email, account IDs, credentials, raw /status output, or raw usage exports."
    }


def doctor() -> dict:
    return {
        "claude_cli_available": bool(shutil.which("claude")),
        "anthropic_api_key_env_present": bool(os.environ.get("ANTHROPIC_API_KEY")),
        "account_or_authentication_inspected": False,
        "instructions": [
            "Inside Claude Code run /status and record the authentication state/method and current usage status.",
            "Use Settings > Usage when the exact session/weekly reset state is needed; do not estimate remaining quota.",
            "Run /model and record only model aliases actually listed for this account.",
            "Confirm plan/seat tier in Claude Settings > Billing or with the organization admin.",
            "Do not paste raw terminal output, emails, account IDs, tokens, or credentials into the snapshot."
        ]
    }



def ask_choice(input_fn, label: str, choices: set[str], default: str) -> str:
    options = ", ".join(sorted(choices))
    value = input_fn(f"{label} ({options}) [{default}]: ").strip() or default
    require(value in choices, f"Invalid {label}: {value!r}")
    return value


def capture_snapshot(input_fn=input, now: datetime | None = None) -> dict:
    """Build a redacted snapshot from operator-entered facts; never reads provider state."""
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    observed_at = now.isoformat()
    snapshot_id = input_fn("Local account alias (not email, username, or account ID): ").strip()
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]{2,63}", snapshot_id) is not None,
            "Use a lowercase local alias containing 3-64 letters, digits, or hyphens.")
    plan_tier = ask_choice(input_fn, "Plan tier", TIERS, "unknown")
    auth_method = ask_choice(input_fn, "Authentication method", AUTH, "unknown")
    auth_state = ask_choice(input_fn, "Authentication state from /status",
                            {"authenticated", "not_authenticated", "unknown"}, "unknown")
    auth_source = ask_choice(input_fn, "Authentication evidence source",
                              {"claude_code_status", "operator_confirmation", "unknown"},
                              "claude_code_status" if auth_state != "unknown" else "unknown")
    plan_state = ask_choice(input_fn, "Plan evidence state", {"verified", "unverified"}, "unverified")
    plan_source = ask_choice(input_fn, "Plan evidence source",
                             {"claude_settings_billing", "team_admin", "manual_confirmation", "unknown"},
                             "claude_settings_billing" if plan_state == "verified" else "unknown")
    usage_state = ask_choice(input_fn, "Current usage state from /status or Settings > Usage",
                             {"available", "near_limit", "limit_reached", "unknown", "unavailable"}, "unknown")
    usage_source = ask_choice(input_fn, "Usage evidence source",
                              {"claude_code_status", "claude_code_usage", "claude_settings_usage", "team_admin", "unknown"},
                              "claude_code_status" if usage_state != "unknown" else "unknown")
    aliases_raw = input_fn("Model aliases shown by /model (comma-separated; blank if unknown): ").strip()
    aliases = sorted({item.strip() for item in aliases_raw.split(",") if item.strip()})
    require(all(re.fullmatch(r"[a-zA-Z0-9._-]{1,80}", item) for item in aliases),
            "Model aliases may contain only letters, digits, dot, underscore, and hyphen.")
    ultra_verification = "not_applicable"
    if plan_tier == "ultra":
        ultra_verification = ask_choice(input_fn, "Ultra no-five-hour-limit verification",
                                         {"verified", "unverified"}, "unverified")
    usage_confidence = "authoritative" if usage_source != "unknown" else "unknown"
    return {
        "schema_version": "1.0.0",
        "snapshot_id": snapshot_id,
        "provider": "claude-code",
        "plan_tier": plan_tier,
        "auth_method": auth_method,
        "api_key_env_present": bool(os.environ.get("ANTHROPIC_API_KEY")),
        "auth_evidence": {"state": auth_state, "source": auth_source, "observed_at": observed_at},
        "plan_evidence": {
            "state": plan_state if plan_tier != "unknown" else "unverified",
            "source": plan_source,
            "observed_at": observed_at
        },
        "usage_evidence": {"confidence": usage_confidence, "source": usage_source},
        "usage_state": usage_state,
        "usage_observed_at": observed_at if usage_source != "unknown" else None,
        "available_model_aliases": aliases,
        "models_observed_at": observed_at if aliases else None,
        "models_source": "claude_code_model" if aliases else "unknown",
        "ultra_verification": ultra_verification,
        "notes": "Local-only operator capture. Raw command output, account identifiers, credentials, and billing details are intentionally excluded."
    }


def write_private_json(path: Path, value: dict, overwrite: bool = False) -> None:
    path = path.expanduser()
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    flags = os.O_WRONLY | os.O_CREAT
    flags |= os.O_TRUNC if overwrite else os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(path, flags, 0o600)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            fd = -1
            json.dump(value, handle, indent=2)
            handle.write("\n")
    finally:
        if fd >= 0:
            os.close(fd)


def require_private_output_path(path: Path) -> Path:
    resolved = path.expanduser().resolve()
    require(resolved != ROOT and ROOT not in resolved.parents,
            "Account snapshots must be stored outside the public repository checkout.")
    return resolved

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    template = sub.add_parser("template")
    template.add_argument("--output", type=Path, required=True)
    template.add_argument("--overwrite", action="store_true")
    capture = sub.add_parser("capture", help="Guided local capture; no live provider API or credential reads.")
    capture.add_argument("--output", type=Path, required=True)
    capture.add_argument("--overwrite", action="store_true")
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
            output = require_private_output_path(args.output)
            write_private_json(output, make_template(), overwrite=args.overwrite)
            print(json.dumps({"template": str(output), "account_inspected": False, "mode": "private"}, indent=2))
            return 0
        if args.command == "capture":
            output = require_private_output_path(args.output)
            snapshot = capture_snapshot()
            catalog = load_json(CATALOG)
            validate_snapshot(snapshot, catalog)
            write_private_json(output, snapshot, overwrite=args.overwrite)
            print(json.dumps({"snapshot": str(output), "snapshot_id": snapshot["snapshot_id"], "account_state": snapshot["auth_evidence"]["state"], "real_account_data_stored": True, "permissions": "0600"}, indent=2))
            return 0
        snapshot = load_json(args.snapshot)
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
