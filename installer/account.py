#!/usr/bin/env python3
"""Validate local Claude account evidence and recommend a subscription-safe workload profile.

This tool runs only the documented read-only claude auth status command. It never logs in,
reads OAuth/session files, reads API-key values, calls private provider endpoints, or infers
remaining quota from tokens. Plan, usage and model facts are operator-confirmed in Claude UI.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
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
    required = {
        "schema_version", "snapshot_id", "provider", "plan_tier", "auth_method",
        "api_key_env_present", "subscription_status", "authentication_state", "authentication_observed_at", "plan_evidence", "usage_evidence", "usage_state",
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
    require(usage["capture_mode"] in {"manual_observation", "provider_native", "admin_console"}, "Invalid usage capture mode.")
    if usage["capture_mode"] == "manual_observation":
        require(usage["confidence"] != "authoritative", "Manually transcribed usage cannot be authoritative.")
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
    if tier in {"api_payg", "enterprise_seat", "enterprise_usage_based"} or snapshot["auth_method"] != "claude_subscription":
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
    if snapshot["usage_state"] != "available" or snapshot["usage_evidence"]["confidence"] != "authoritative" or snapshot["usage_evidence"]["capture_mode"] not in {"provider_native", "admin_console"} or snapshot["usage_evidence"]["source"] not in {"claude_code_usage", "claude_settings_usage", "team_admin"}:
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
    result["recommended_default_model"] = "sonnet" if "sonnet" in aliases else ("haiku" if "haiku" in aliases else None)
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
    fable_model_visible = "claude-fable-5-2" in aliases
    result["fable_model_visible_in_runtime"] = fable_model_visible
    result["fable_entitlement"] = entitlement["fable_entitlement"]
    result["fable_available_by_plan_and_runtime"] = (
        fable_model_visible
        and entitlement["fable_entitlement"] == "included_with_separate_weekly_limit"
    )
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
        "usage_evidence": {"confidence": "unknown", "source": "unknown", "capture_mode": "manual_observation"},
        "usage_state": "unknown",
        "usage_observed_at": None,
        "available_model_aliases": [],
        "models_observed_at": None,
        "models_source": "unknown",
        "ultra_verification": "not_applicable",
        "notes": "Local-only snapshot. Do not add email, account IDs, credentials, raw /status output, or raw usage exports."
    }


def probe_claude_auth(*, runner=None, which=None, environ=None, now=None) -> dict:
    """Read only the documented JSON auth status; never persist or print raw output."""
    runner = runner or subprocess.run
    which = which or shutil.which
    environ = os.environ if environ is None else environ
    observed_at = (now or datetime.now(timezone.utc)).astimezone(timezone.utc).isoformat()
    api_key_present = any(bool(environ.get(name)) for name in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"))
    executable = which("claude")
    result = {
        "probe_status": "cli_missing" if not executable else "unavailable",
        "cli_available": bool(executable),
        "logged_in": False,
        "auth_kind": "api_key" if api_key_present else "unknown",
        "api_key_env_present": api_key_present,
        "authentication_state": "unknown",
        "authentication_observed_at": None,
    }
    if not executable:
        return result
    try:
        completed = runner(
            [executable, "auth", "status"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return result
    if completed.returncode not in (0, 1):
        return result
    try:
        payload = json.loads(completed.stdout)
    except (TypeError, json.JSONDecodeError):
        result["probe_status"] = "invalid_response"
        return result
    if not isinstance(payload, dict):
        result["probe_status"] = "invalid_response"
        return result

    # The CLI documents exit code 0 for logged in and 1 for logged out.
    logged_in = completed.returncode == 0
    reported_logged_in = payload.get("loggedIn")
    if reported_logged_in is not None and (
        not isinstance(reported_logged_in, bool) or reported_logged_in != logged_in
    ):
        result["probe_status"] = "invalid_response"
        return result
    method = payload.get("authMethod")
    if not isinstance(method, str):
        method = None
    provider = payload.get("apiProvider")
    auth_kind = "unknown"
    if method in {"claude.ai", "oauth_token"}:
        auth_kind = "claude_account"
    elif method in {"api_key", "api_key_helper"}:
        auth_kind = "api_key"
    elif method == "third_party":
        auth_kind = {
            "bedrock": "bedrock",
            "vertex": "vertex",
            "foundry": "foundry",
        }.get(provider if isinstance(provider, str) else None, "unknown")
    if api_key_present:
        auth_kind = "api_key"

    result.update(
        probe_status="authenticated" if logged_in else "unauthenticated",
        logged_in=logged_in,
        auth_kind=auth_kind if logged_in else ("api_key" if api_key_present else "unknown"),
        authentication_state="verified" if logged_in else "unverified",
        authentication_observed_at=observed_at,
    )
    return result


def _ask_choice(label: str, choices: set[str], input_fn, default: str) -> str:
    value = input_fn(f"{label} [{'/'.join(sorted(choices))}] (default {default}): ").strip().lower()
    if not value:
        return default
    if value not in choices:
        raise AccountError(f"Invalid {label}: choose one of {', '.join(sorted(choices))}.")
    return value


def _ask_yes_no(label: str, input_fn) -> bool:
    value = input_fn(f"{label} [y/N]: ").strip().lower()
    if value in {"y", "yes"}:
        return True
    if value in {"", "n", "no"}:
        return False
    raise AccountError(f"Invalid answer for {label}; enter yes or no.")


def capture_account_snapshot(probe: dict, snapshot_id: str, *, input_fn=input, now=None) -> dict:
    """Combine native auth evidence with operator-confirmed plan, usage and /model facts."""
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]{2,63}", snapshot_id) is not None, "Invalid snapshot_id.")
    observed = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    timestamp = observed.isoformat(timespec="seconds").replace("+00:00", "Z")

    print("\nClaude auth status checks sign-in and auth method; it does not expose your subscription tier or remaining allowance.")
    print("Check Settings > Billing before confirming a plan. Never paste account identifiers or raw command output.")
    tier = _ask_choice("Plan tier shown in Settings > Billing", TIERS, input_fn, "unknown")
    plan_verified = tier != "unknown" and _ask_yes_no("Did you just verify this tier in Settings > Billing (or with your Team admin)", input_fn)
    team_tiers = {"team_standard", "team_premium", "enterprise_seat"}
    plan_source = ("team_admin" if tier in team_tiers else "claude_settings_billing") if plan_verified else ("manual_confirmation" if tier != "unknown" else "unknown")
    plan_state = "verified" if plan_verified else "unverified"
    subscription_status = "unknown"
    if plan_verified:
        subscription_status = _ask_choice(
            "Subscription status shown by the provider",
            {"active", "trial", "expired", "suspended", "unknown"},
            input_fn,
            "active",
        )

    auth_method = "unknown"
    if probe["auth_kind"] in {"api_key", "bedrock", "vertex", "foundry"}:
        auth_method = probe["auth_kind"]
    elif probe["auth_kind"] == "claude_account" and plan_verified and tier not in {"free", "api_payg", "enterprise_usage_based"}:
        auth_method = "claude_subscription"

    ultra_verification = "not_applicable"
    if tier == "ultra":
        print("Anthropic says verified Ultra accounts do not show a Current session bar in Settings > Usage.")
        ultra_verified = _ask_yes_no("Does Settings > Usage show no Current session bar (verified Ultra)", input_fn)
        ultra_verification = "verified" if ultra_verified else "unverified"

    usage_checked = _ask_yes_no("Did you just check /usage or Settings > Usage for this same account", input_fn)
    usage_state = "unknown"
    usage_evidence = {"confidence": "unknown", "source": "unknown"}
    usage_observed_at = None
    if usage_checked:
        usage_state = _ask_choice(
            "Current usage state",
            {"available", "near_limit", "limit_reached", "unknown", "unavailable"},
            input_fn,
            "unknown",
        )
        usage_evidence = {
            "confidence": "observed" if usage_state in {"available", "near_limit", "limit_reached"} else "unknown",
            "source": "claude_code_usage",
            "capture_mode": "manual_observation",
        }
        usage_observed_at = timestamp

    models_checked = _ask_yes_no("Did you just check /model and confirm the aliases listed for this account", input_fn)
    aliases = []
    models_observed_at = None
    models_source = "unknown"
    if models_checked:
        raw_aliases = input_fn("Exact model aliases shown by /model (comma-separated; blank if none): ").strip()
        aliases = sorted({part.strip() for part in raw_aliases.split(",") if part.strip()})
        if any(re.fullmatch(r"[A-Za-z0-9._-]{1,80}", alias) is None for alias in aliases):
            raise AccountError("A model alias contains unsupported characters.")
        models_observed_at = timestamp if aliases else None
        models_source = "claude_code_model" if aliases else "unknown"

    return {
        "schema_version": "1.0.0",
        "snapshot_id": snapshot_id,
        "provider": "claude-code",
        "plan_tier": tier,
        "auth_method": auth_method,
        "api_key_env_present": bool(probe["api_key_env_present"]),
        "subscription_status": subscription_status,
        "authentication_state": probe["authentication_state"],
        "authentication_observed_at": probe["authentication_observed_at"],
        "plan_evidence": {"state": plan_state, "source": plan_source, "observed_at": timestamp},
        "usage_evidence": usage_evidence,
        "usage_state": usage_state,
        "usage_observed_at": usage_observed_at,
        "available_model_aliases": aliases,
        "models_observed_at": models_observed_at,
        "models_source": models_source,
        "ultra_verification": ultra_verification,
        "notes": "Local-private discovery snapshot. Native auth metadata is sanitized; UI evidence is recorded only when explicitly confirmed."
    }


def write_private_snapshot(path: Path, snapshot: dict) -> Path:
    """Create a mode-0600 snapshot outside this repository; never overwrite."""
    candidate = Path(os.path.abspath(path.expanduser()))
    if candidate.is_symlink():
        raise AccountError("Refusing to write through a symlink destination.")
    resolved = candidate.resolve(strict=False)
    repository = ROOT.resolve()
    if candidate == repository or repository in candidate.parents or resolved == repository or repository in resolved.parents:
        raise AccountError("Refusing to store account data inside the public repository.")
    resolved.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    try:
        descriptor = os.open(resolved, flags, 0o600)
    except FileExistsError as exc:
        raise AccountError(f"Refusing to overwrite existing account snapshot: {resolved}") from exc
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(json.dumps(snapshot, indent=2) + "\n")
    except Exception:
        try:
            resolved.unlink()
        except OSError:
            pass
        raise
    return resolved


def discover_account(output: Path, snapshot_id: str, *, runner=None, which=None, environ=None, input_fn=input, now=None) -> dict:
    probe = probe_claude_auth(runner=runner, which=which, environ=environ, now=now)
    snapshot = capture_account_snapshot(probe, snapshot_id, input_fn=input_fn, now=now)
    validate_snapshot(snapshot, load_json(CATALOG))
    saved_to = write_private_snapshot(output, snapshot)
    return {
        "saved_to": str(saved_to),
        "probe_status": probe["probe_status"],
        "cli_available": probe["cli_available"],
        "logged_in": probe["logged_in"],
        "auth_method": snapshot["auth_method"],
        "authentication_state": snapshot["authentication_state"],
        "api_key_env_present": snapshot["api_key_env_present"],
        "plan_tier": snapshot["plan_tier"],
        "plan_verified": snapshot["plan_evidence"]["state"] == "verified",
        "subscription_status": snapshot["subscription_status"],
        "usage_state": snapshot["usage_state"],
        "model_aliases": snapshot["available_model_aliases"],
        "snapshot_id": snapshot["snapshot_id"],
    }


def doctor() -> dict:
    return {
        "claude_cli_available": bool(shutil.which("claude")),
        "anthropic_api_or_auth_token_env_present": any(bool(os.environ.get(name)) for name in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")),
        "account_or_authentication_inspected": False,
        "instructions": [
            "Inside Claude Code run /status and record only the auth method, whether authentication is verified, and the observation time.",
            "Run /usage and record the current status (available, near_limit, limit_reached, or unknown).",
            "Run /model and record only model aliases actually listed for this account.",
            "Confirm plan/seat tier in Claude Settings > Billing or with the organization admin.",
            "Do not paste raw terminal output, emails, account IDs, tokens, or credentials into the snapshot."
        ]
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    discover = sub.add_parser("discover", help="probe native Claude auth and capture plan/usage/model evidence locally")
    discover.add_argument("--output", type=Path, default=Path.home() / ".config" / "ai" / "claude-account.json")
    discover.add_argument("--snapshot-id", default="claude-primary")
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
        if args.command == "discover":
            result = discover_account(args.output, args.snapshot_id)
            print(json.dumps(result, indent=2))
            print("Next: run `python3 installer/account.py recommend " + result["saved_to"] + "` after confirming the captured evidence is still fresh.")
            return 0
        if args.command == "template":
            output = write_template(args.output)
            print(json.dumps({"template": str(output), "account_inspected": False, "permissions": "0600"}, indent=2))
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
