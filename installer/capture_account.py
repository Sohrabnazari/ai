#!/usr/bin/env python3
"""Capture a privacy-safe, operator-verified Claude Code entitlement snapshot.

This command does not authenticate, inspect credential stores, invoke provider
account APIs, or read raw /status, /usage, or /model output. The operator enters
only the structured facts shown by the provider's supported UI/commands.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import account

ROOT = Path(__file__).resolve().parents[1]
TIERS = (
    "free", "pro", "max", "ultra", "team_standard", "team_premium",
    "enterprise_seat", "enterprise_usage_based", "api_payg", "unknown",
)
AUTH_METHODS = ("claude_subscription", "api_key", "bedrock", "vertex", "foundry", "unknown")
PLAN_SOURCES = ("claude_settings_billing", "team_admin", "manual_confirmation", "unknown")
PLAN_STATES = ("verified", "unverified")
USAGE_STATES = ("available", "near_limit", "limit_reached", "unknown", "unavailable")
USAGE_SOURCES = ("claude_code_usage", "claude_settings_usage", "team_admin", "unknown")
USAGE_CONFIDENCE = ("authoritative", "observed", "estimated", "unknown")
ULTRA_STATES = ("verified", "unverified")
ALIAS = re.compile(r"^[a-zA-Z0-9._-]{1,80}$")


def ask_choice(label: str, choices: tuple[str, ...], default: str, input_fn=input) -> str:
    while True:
        answer = input_fn(f"{label} ({'/'.join(choices)}) [{default}]: ").strip() or default
        if answer in choices:
            return answer
        print("Invalid value; choose one of the listed options.", file=sys.stderr)


def ask_timestamp(label: str, default: str, input_fn=input) -> str:
    while True:
        answer = input_fn(f"{label} [UTC/ISO-8601; default {default}]: ").strip() or default
        try:
            account.parse_time(answer)
            return answer
        except account.AccountError:
            print("Invalid timestamp; include a timezone, for example 2026-11-29T10:00:00Z.", file=sys.stderr)


def ask_aliases(input_fn=input) -> list[str]:
    while True:
        raw = input_fn("Model aliases actually shown by Claude Code /model (comma-separated; blank if unknown): ").strip()
        aliases = [item.strip() for item in raw.split(",") if item.strip()]
        if len(aliases) == len(set(aliases)) and all(ALIAS.fullmatch(item) for item in aliases):
            return aliases
        print("Aliases must be unique and contain only letters, digits, dot, underscore, or hyphen.", file=sys.stderr)


def capture_snapshot(input_fn=input, now: datetime | None = None, environ=None) -> dict:
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    now_text = now.isoformat(timespec="seconds").replace("+00:00", "Z")
    env = os.environ if environ is None else environ
    snapshot = account.make_template()
    snapshot["snapshot_id"] = "local-" + now.strftime("%Y%m%d-%H%M%S-%f")

    print("\nRecord only facts you have just checked in Claude Code or Claude Settings.")
    print("Do not paste raw command output, email addresses, account IDs, or credentials.\n")
    snapshot["plan_tier"] = ask_choice("Plan tier", TIERS, "unknown", input_fn)
    snapshot["auth_method"] = ask_choice("Authentication method", AUTH_METHODS, "unknown", input_fn)
    snapshot["api_key_env_present"] = "ANTHROPIC_API_KEY" in env

    plan_source_default = "manual_confirmation" if snapshot["plan_tier"] != "unknown" else "unknown"
    plan_source = ask_choice("Plan evidence source", PLAN_SOURCES, plan_source_default, input_fn)
    plan_state_default = "verified" if plan_source != "unknown" and snapshot["plan_tier"] != "unknown" else "unverified"
    snapshot["plan_evidence"] = {
        "state": ask_choice("Plan evidence state", PLAN_STATES, plan_state_default, input_fn),
        "source": plan_source,
        "observed_at": ask_timestamp("When was the plan tier checked?", now_text, input_fn),
    }

    usage_state = ask_choice("Current usage state from /usage or Settings > Usage", USAGE_STATES, "unknown", input_fn)
    usage_source_default = "claude_code_usage" if usage_state != "unknown" else "unknown"
    usage_source = ask_choice("Usage evidence source", USAGE_SOURCES, usage_source_default, input_fn)
    confidence_default = "authoritative" if usage_source in {"claude_code_usage", "claude_settings_usage", "team_admin"} else "unknown"
    usage_confidence = ask_choice("Usage evidence confidence", USAGE_CONFIDENCE, confidence_default, input_fn)
    snapshot["usage_state"] = usage_state
    snapshot["usage_evidence"] = {"confidence": usage_confidence, "source": usage_source}
    snapshot["usage_observed_at"] = (
        ask_timestamp("When was usage checked?", now_text, input_fn)
        if usage_state in {"available", "near_limit", "limit_reached"} else None
    )

    aliases = ask_aliases(input_fn)
    snapshot["available_model_aliases"] = aliases
    snapshot["models_source"] = "claude_code_model" if aliases else "unknown"
    snapshot["models_observed_at"] = ask_timestamp("When was /model checked?", now_text, input_fn) if aliases else None
    snapshot["ultra_verification"] = (
        ask_choice("Ultra no-five-hour-limit evidence", ULTRA_STATES, "unverified", input_fn)
        if snapshot["plan_tier"] == "ultra" else "not_applicable"
    )
    return snapshot


def default_output_path(now: datetime | None = None) -> Path:
    now = now or datetime.now(timezone.utc)
    config_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")).expanduser()
    filename = "claude-account-" + now.astimezone(timezone.utc).strftime("%Y%m%d-%H%M%S-%f") + ".json"
    return config_home / "ai-dev-kit" / "account-entitlements" / filename


def write_private_snapshot(snapshot: dict, output: Path) -> Path:
    output = output.expanduser()
    if not output.is_absolute():
        output = Path.cwd() / output
    if output.is_symlink() or output.exists():
        raise account.AccountError("Refusing to overwrite an existing file or follow an output symlink.")
    resolved = output.resolve(strict=False)
    try:
        resolved.relative_to(ROOT.resolve())
    except ValueError:
        pass
    else:
        raise account.AccountError("Account snapshots must stay outside the repository checkout.")

    parent = resolved.parent
    parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if parent.is_symlink() or not parent.is_dir():
        raise account.AccountError("Snapshot parent must be a real private directory.")
    if parent.stat().st_mode & 0o077:
        raise account.AccountError("Snapshot parent is accessible by group/others; choose a directory with mode 0700.")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    payload = (json.dumps(snapshot, indent=2, sort_keys=True) + "\n").encode("utf-8")
    descriptor = os.open(resolved, flags, 0o600)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(resolved, 0o600)
    except Exception:
        try:
            resolved.unlink()
        except OSError:
            pass
        raise
    return resolved


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Private output path; defaults to the XDG config directory.")
    args = parser.parse_args(argv)
    try:
        snapshot = capture_snapshot()
        catalog = account.load_json(account.CATALOG)
        account.validate_snapshot(snapshot, catalog)
        recommendation = account.recommend(snapshot, catalog)
        output = args.output or default_output_path()
        saved = write_private_snapshot(snapshot, output)
        print(json.dumps({
            "saved": True,
            "snapshot_id": snapshot["snapshot_id"],
            "plan_tier": snapshot["plan_tier"],
            "recommendation_status": recommendation["status"],
            "recommendation_reason": recommendation["reason"],
            "path": str(saved),
            "file_mode": "0600",
            "directory_mode": "0700",
            "account_credentials_read": False,
            "provider_account_api_called": False,
        }, indent=2))
        return 0
    except (account.AccountError, OSError, json.JSONDecodeError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
