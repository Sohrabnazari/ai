#!/usr/bin/env python3
"""Local-only Claude subscription entitlement preflight.

This tool never authenticates, calls Anthropic, reads OAuth/session files, or
scrapes account endpoints. Plan and Usage values are entered by the operator
from Claude Settings > Usage. Only non-secret environment-variable presence
is inspected to detect likely API/provider overrides.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0.0"
USAGE_URL = "https://claude.ai/settings/usage"
API_KEY_ENV = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")
PROVIDER_ENV = (
    "ANTHROPIC_BASE_URL",
    "CLAUDE_CODE_USE_BEDROCK",
    "CLAUDE_CODE_USE_VERTEX",
    "CLAUDE_CODE_USE_FOUNDRY",
)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def parse_time(value: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError("Timestamp must be a string.")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Timestamp must include a timezone, preferably UTC (Z).")
    return parsed.astimezone(timezone.utc)


def default_path() -> Path:
    root = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return root / "ai-dev-kit" / "claude" / "entitlement.json"


def detect_local_environment() -> dict[str, Any]:
    executable = shutil.which("claude")
    version = None
    if executable:
        try:
            result = subprocess.run(
                [executable, "--version"],
                check=False,
                capture_output=True,
                text=True,
                timeout=5,
                env={k: v for k, v in os.environ.items() if k not in API_KEY_ENV},
            )
            if result.returncode == 0:
                version = (result.stdout or result.stderr).strip()[:100] or None
        except (OSError, subprocess.TimeoutExpired):
            version = None
    return {
        "claude_cli_found": executable is not None,
        "claude_cli_version": version,
        "api_key_environment_present": any(bool(os.environ.get(k)) for k in API_KEY_ENV),
        "provider_override_environment_present": any(bool(os.environ.get(k)) for k in PROVIDER_ENV),
    }


def validate_snapshot(snapshot: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not isinstance(snapshot, dict):
        return ["Snapshot must be a JSON object."]
    required = {
        "schema_version", "record_type", "provider", "product", "plan_tier",
        "subscription_auth_confirmed", "usage_credits_enabled", "ultra_verification",
        "weekly_usage_percent", "source", "local_preflight",
    }
    optional = {
        "current_session_bar_visible", "fable_weekly_usage_percent", "weekly_reset_at",
        "decision", "reasons",
    }
    missing = sorted(required - snapshot.keys())
    unknown = sorted(snapshot.keys() - required - optional)
    if missing:
        errors.append("Missing required fields: " + ", ".join(missing))
        return errors
    if unknown:
        errors.append("Unknown fields: " + ", ".join(unknown))
    if snapshot["schema_version"] != SCHEMA_VERSION:
        errors.append("Unsupported schema_version.")
    if snapshot["record_type"] != "claude_subscription_entitlement_snapshot":
        errors.append("Invalid record_type.")
    if snapshot["provider"] != "anthropic" or snapshot["product"] != "claude_code":
        errors.append("Snapshot must describe Anthropic Claude Code.")
    if not isinstance(snapshot["plan_tier"], str) or snapshot["plan_tier"] not in {"pro", "max", "ultra", "team", "enterprise", "unknown"}:
        errors.append("Unsupported plan_tier.")
    if not isinstance(snapshot["subscription_auth_confirmed"], bool):
        errors.append("subscription_auth_confirmed must be boolean.")
    credits = snapshot["usage_credits_enabled"]
    if not (credits is True or credits is False or credits == "unknown"):
        errors.append("usage_credits_enabled must be true, false, or unknown.")
    verification = snapshot["ultra_verification"]
    if not isinstance(verification, str) or verification not in {"verified", "temporary_limit", "not_applicable", "unknown"}:
        errors.append("Invalid ultra_verification.")
    bar_visible = snapshot.get("current_session_bar_visible")
    if bar_visible is not None and not isinstance(bar_visible, bool):
        errors.append("current_session_bar_visible must be boolean or null.")
    if snapshot["plan_tier"] == "ultra":
        if verification == "verified" and bar_visible is not False:
            errors.append("Verified Ultra must record that the Current session bar is absent.")
        if verification == "temporary_limit" and bar_visible is not True:
            errors.append("Temporary Ultra limit must record that the Current session bar is visible.")
    elif verification != "not_applicable":
        errors.append("Non-Ultra plans must use not_applicable for ultra_verification.")
    for key in ("weekly_usage_percent", "fable_weekly_usage_percent"):
        value = snapshot.get(key)
        if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 100):
            errors.append(f"{key} must be a number from 0 to 100 or null.")
    source = snapshot.get("source")
    if not isinstance(source, dict):
        errors.append("source must be an object.")
    else:
        if set(source) != {"kind", "url", "observed_at"}:
            errors.append("source must contain only kind, url, and observed_at.")
        if source.get("kind") != "manual_claude_settings_usage" or source.get("url") != USAGE_URL:
            errors.append("Usage source must be the official Settings > Usage page.")
        try:
            parse_time(source["observed_at"])
        except (KeyError, TypeError, ValueError):
            errors.append("source.observed_at must be a timezone-aware timestamp.")
    if snapshot.get("weekly_reset_at") is not None:
        try:
            parse_time(snapshot["weekly_reset_at"])
        except (TypeError, ValueError):
            errors.append("weekly_reset_at must be a timezone-aware timestamp or null.")
    local = snapshot.get("local_preflight")
    local_keys = {"claude_cli_found", "claude_cli_version", "api_key_environment_present", "provider_override_environment_present"}
    if not isinstance(local, dict):
        errors.append("local_preflight must be an object.")
    else:
        if set(local) != local_keys:
            errors.append("local_preflight contains missing or unknown fields.")
        for key in ("claude_cli_found", "api_key_environment_present", "provider_override_environment_present"):
            if not isinstance(local.get(key), bool):
                errors.append(f"local_preflight.{key} must be boolean.")
        if local.get("claude_cli_version") is not None and not isinstance(local.get("claude_cli_version"), str):
            errors.append("local_preflight.claude_cli_version must be a string or null.")
        if isinstance(local.get("claude_cli_version"), str) and len(local["claude_cli_version"]) > 100:
            errors.append("local_preflight.claude_cli_version exceeds 100 characters.")
    decision = snapshot.get("decision")
    if decision is not None and (not isinstance(decision, str) or decision not in {"eligible", "needs_review", "pause", "blocked"}):
        errors.append("Invalid decision.")
    reasons = snapshot.get("reasons")
    if reasons is not None and (not isinstance(reasons, list) or any(not isinstance(item, str) or len(item) > 240 for item in reasons)):
        errors.append("reasons must be an array of strings no longer than 240 characters.")
    return errors

def evaluate(snapshot: dict[str, Any], now: datetime | None = None) -> tuple[str, list[str]]:
    now = now or utc_now()
    local = snapshot["local_preflight"]
    blocked: list[str] = []
    if not snapshot["subscription_auth_confirmed"]:
        blocked.append("Operator did not confirm Claude subscription authentication.")
    if local["api_key_environment_present"]:
        blocked.append("An API-key/token environment variable is present; subscription-only execution is not proven.")
    if local["provider_override_environment_present"]:
        blocked.append("A provider override environment variable is present.")
    if snapshot["usage_credits_enabled"] is True:
        blocked.append("Usage credits can switch execution to pay-as-you-go billing.")
    if not local["claude_cli_found"]:
        blocked.append("Claude Code CLI was not found on PATH.")
    if blocked:
        return "blocked", blocked

    review: list[str] = []
    try:
        observed = parse_time(snapshot["source"]["observed_at"])
        age = now - observed
        if age < timedelta(minutes=-5):
            review.append("Usage observation timestamp is in the future.")
        elif age > timedelta(hours=24):
            review.append("Usage observation is older than 24 hours.")
    except (KeyError, TypeError, ValueError):
        review.append("Usage observation timestamp is unavailable.")
    if snapshot["plan_tier"] != "ultra":
        review.append("The observed plan is not Ultra; this profile is configured for one Ultra subscription only.")
    if snapshot["ultra_verification"] != "verified":
        review.append("Ultra verification is not confirmed as verified.")
    if snapshot["usage_credits_enabled"] == "unknown":
        review.append("Usage-credits status is unknown; pay-as-you-go fallback must be ruled out.")
    usage = snapshot.get("weekly_usage_percent")
    if usage is None:
        review.append("Weekly plan usage is missing; no allowance is inferred from token telemetry.")
    if not local.get("claude_cli_version"):
        review.append("Claude Code version could not be verified.")
    if review:
        return "needs_review", review
    if usage >= 95:
        return "pause", ["Weekly plan usage is at or above the local 95% pause threshold."]
    if usage >= 80:
        return "needs_review", ["Weekly plan usage reached the local 80% review threshold."]
    return "eligible", ["Ultra plan and local subscription-only preflight were manually confirmed; this is not a live quota guarantee."]

def ask(prompt: str, allowed: set[str]) -> str:
    while True:
        value = input(prompt).strip().lower()
        if value in allowed:
            return value
        print("Choose one of: " + ", ".join(sorted(allowed)))


def ask_percent(prompt: str, optional: bool = False) -> float | None:
    while True:
        raw = input(prompt).strip()
        if optional and not raw:
            return None
        try:
            value = float(raw)
            if 0 <= value <= 100:
                return value
        except ValueError:
            pass
        print("Enter a number from 0 to 100" + (" or leave blank" if optional else "") + ".")


def capture(output: Path, overwrite: bool) -> int:
    print("Confirm your plan on the Claude account plan page; read usage at: " + USAGE_URL)
    print("This capture is manual and local. Do not paste credentials, email addresses, or account IDs.")
    tier = ask("Observed plan [ultra/max/pro/team/enterprise/unknown]: ", {"ultra", "max", "pro", "team", "enterprise", "unknown"})
    auth = ask("Confirm Claude Code is signed in with this Claude subscription (not Console/API)? [yes/no]: ", {"yes", "no"}) == "yes"
    if tier == "ultra":
        verification = ask("Ultra status [verified/temporary_limit/unknown] (verified means no Current session bar): ", {"verified", "temporary_limit", "unknown"})
        bar_visible = verification == "temporary_limit" if verification != "unknown" else None
    else:
        verification, bar_visible = "not_applicable", None
    credits = ask("Are Usage credits enabled? [yes/no/unknown]: ", {"yes", "no", "unknown"})
    weekly = ask_percent("Weekly plan usage used (%) [required]: ")
    fable = ask_percent("Fable weekly usage used (%) [optional, Enter to skip]: ", optional=True)
    reset = input("Weekly reset timestamp with timezone (optional, e.g. 2026-12-01T00:00:00Z): ").strip() or None
    if reset:
        try:
            parse_time(reset)
        except ValueError as exc:
            print(f"Invalid reset timestamp: {exc}", file=sys.stderr)
            return 2

    snapshot: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "record_type": "claude_subscription_entitlement_snapshot",
        "provider": "anthropic",
        "product": "claude_code",
        "plan_tier": tier,
        "subscription_auth_confirmed": auth,
        "usage_credits_enabled": {"yes": True, "no": False, "unknown": "unknown"}[credits],
        "ultra_verification": verification,
        "current_session_bar_visible": bar_visible,
        "weekly_usage_percent": weekly,
        "fable_weekly_usage_percent": fable,
        "weekly_reset_at": reset,
        "source": {
            "kind": "manual_claude_settings_usage",
            "url": USAGE_URL,
            "observed_at": utc_now().isoformat().replace("+00:00", "Z"),
        },
        "local_preflight": detect_local_environment(),
    }
    snapshot["decision"], snapshot["reasons"] = evaluate(snapshot)
    errors = validate_snapshot(snapshot)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 2
    if output.exists() and not overwrite:
        print(f"Refusing to overwrite {output}; pass --overwrite explicitly.", file=sys.stderr)
        return 2
    output.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        output.parent.chmod(0o700)
    except OSError:
        pass
    output.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
    try:
        output.chmod(0o600)
    except OSError:
        pass
    print_report(snapshot, output)
    return 0 if snapshot["decision"] == "eligible" else 1


def print_report(snapshot: dict[str, Any], path: Path | None = None) -> None:
    print(f"Decision: {snapshot.get('decision', 'unavailable')}")
    print(f"Plan tier: {snapshot.get('plan_tier', 'unknown')}")
    print(f"Weekly usage: {snapshot.get('weekly_usage_percent', 'unknown')}%")
    if path:
        print(f"Local snapshot: {path}")
    for reason in snapshot.get("reasons", []):
        print(f"- {reason}")


def load_snapshot(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    cap = sub.add_parser("capture", help="Manually capture the plan/usage shown in Claude Settings > Usage.")
    cap.add_argument("--output", type=Path, default=default_path())
    cap.add_argument("--overwrite", action="store_true")
    val = sub.add_parser("validate", help="Validate a local entitlement snapshot.")
    val.add_argument("snapshot", type=Path)
    status = sub.add_parser("status", help="Re-evaluate the local snapshot freshness and guardrails.")
    status.add_argument("--snapshot", type=Path, default=default_path())
    args = parser.parse_args()
    if args.command == "capture":
        return capture(args.output, args.overwrite)
    try:
        snapshot = load_snapshot(args.snapshot)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Cannot read snapshot: {exc}", file=sys.stderr)
        return 2
    errors = validate_snapshot(snapshot)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 2
    if args.command == "validate":
        print("Snapshot structure is valid.")
        return 0
    snapshot["local_preflight"] = detect_local_environment()
    decision, reasons = evaluate(snapshot)
    snapshot["decision"], snapshot["reasons"] = decision, reasons
    print_report(snapshot, args.snapshot)
    return 0 if decision == "eligible" else 1


if __name__ == "__main__":
    raise SystemExit(main())
