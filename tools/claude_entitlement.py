#!/usr/bin/env python3
"""Create and validate privacy-safe, operator-attested Claude entitlement snapshots.

This tool intentionally does not log in, read browser/OAuth state, call account APIs,
inspect billing pages, or infer subscription allowance from token telemetry.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLANS = {"unknown", "free", "pro", "max", "team", "enterprise"}
SOURCES = {"unknown", "operator_attested", "admin_confirmed"}
STATUSES = {"unknown", "active", "inactive"}
FORBIDDEN_KEYS = {"email", "account_id", "user_id", "organization_id", "token", "access_token", "refresh_token", "api_key", "cookie", "session_id", "credentials", "raw_usage", "remaining_quota"}


class EntitlementError(ValueError):
    pass


def assessment(plan: str, status: str, cli_available: bool, plan_source: str = "unknown") -> str:
    if plan == "free" or status == "inactive":
        return "blocked"
    if plan in {"pro", "max", "team", "enterprise"} and status == "active" and cli_available and plan_source in {"operator_attested", "admin_confirmed"}:
        return "eligible"
    return "unknown"


def _reject_private_fields(value, path="$"):
    if isinstance(value, dict):
        for key, child in value.items():
            if key.lower() in FORBIDDEN_KEYS:
                raise EntitlementError(f"Private or unsupported field at {path}.{key}")
            _reject_private_fields(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_private_fields(child, f"{path}[{index}]")


def validate(data: dict) -> dict:
    required = {"schema_version", "snapshot_id", "observed_at", "provider", "plan_tier", "plan_source", "subscription_status", "cli", "assessment", "execution", "usage", "privacy"}
    if not isinstance(data, dict) or set(data) != required:
        raise EntitlementError("Snapshot fields do not match the versioned contract.")
    if data["schema_version"] != "1.0.0" or data["provider"] != "claude-code":
        raise EntitlementError("Unsupported schema version or provider.")
    try:
        observed = datetime.fromisoformat(data["observed_at"].replace("Z", "+00:00"))
        if observed.tzinfo is None:
            raise ValueError
    except (AttributeError, TypeError, ValueError):
        raise EntitlementError("observed_at must be a timezone-aware ISO-8601 timestamp.")
    if data["plan_tier"] not in PLANS or data["plan_source"] not in SOURCES or data["subscription_status"] not in STATUSES:
        raise EntitlementError("Unknown plan, source, or subscription status.")
    cli = data["cli"]
    if set(cli) != {"available", "version"} or not isinstance(cli["available"], bool):
        raise EntitlementError("Invalid CLI evidence.")
    if cli["version"] is not None and not isinstance(cli["version"], str):
        raise EntitlementError("CLI version must be text or null.")
    expected = assessment(data["plan_tier"], data["subscription_status"], cli["available"], data["plan_source"])
    if data["assessment"] != expected:
        raise EntitlementError(f"Assessment must be {expected!r} for the supplied evidence.")
    execution = data["execution"]
    if execution != {
        "mode": "supervised" if expected == "eligible" else "needs_human",
        "max_concurrent_sessions": 1,
        "model_capabilities_verified": False,
        "api_fallback_allowed": False,
        "external_provider_fallback_allowed": False,
    }:
        raise EntitlementError("Execution policy must remain conservative until runtime and usage evidence pass.")
    if data["usage"] != {"state": "unknown", "source": "unknown", "confidence": "unknown"}:
        raise EntitlementError("Entitlement tier is not proof of remaining subscription allowance.")
    if data["privacy"] != {"account_identifiers_saved": False, "credentials_saved": False, "raw_usage_saved": False}:
        raise EntitlementError("Privacy invariants must remain false.")
    _reject_private_fields(data)
    if not isinstance(data["snapshot_id"], str) or not data["snapshot_id"]:
        raise EntitlementError("snapshot_id is required.")
    return {"valid": True, "assessment": expected, "plan_tier": data["plan_tier"], "max_concurrent_sessions": 1}


def build(args) -> dict:
    plan = args.plan_tier
    status = args.subscription_status
    source = args.plan_source
    cli_available = bool(args.cli_version)
    result = assessment(plan, status, cli_available, source)
    return {
        "schema_version": "1.0.0",
        "snapshot_id": args.snapshot_id,
        "observed_at": args.observed_at or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "provider": "claude-code",
        "plan_tier": plan,
        "plan_source": source,
        "subscription_status": status,
        "cli": {"available": cli_available, "version": args.cli_version},
        "assessment": result,
        "execution": {
            "mode": "supervised" if result == "eligible" else "needs_human",
            "max_concurrent_sessions": 1,
            "model_capabilities_verified": False,
            "api_fallback_allowed": False,
            "external_provider_fallback_allowed": False
        },
        "usage": {"state": "unknown", "source": "unknown", "confidence": "unknown"},
        "privacy": {"account_identifiers_saved": False, "credentials_saved": False, "raw_usage_saved": False}
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    capture = commands.add_parser("capture", help="Create a snapshot from manually confirmed plan details.")
    capture.add_argument("--plan-tier", choices=sorted(PLANS), default="unknown")
    capture.add_argument("--plan-source", choices=sorted(SOURCES), default="unknown")
    capture.add_argument("--subscription-status", choices=sorted(STATUSES), default="unknown")
    capture.add_argument("--cli-version", help="Output of 'claude --version'; omit if CLI is unavailable.")
    capture.add_argument("--snapshot-id", default="local-entitlement-snapshot")
    capture.add_argument("--observed-at")
    capture.add_argument("--output", type=Path, required=True)
    check = commands.add_parser("validate", help="Validate an entitlement snapshot.")
    check.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "capture":
            data = build(args)
            validate(data)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            print(json.dumps({"valid": True, "assessment": data["assessment"], "plan_tier": data["plan_tier"], "output": str(args.output)}))
        else:
            result = validate(json.loads(args.snapshot.read_text(encoding="utf-8")))
            print(json.dumps(result))
    except (OSError, json.JSONDecodeError, EntitlementError) as exc:
        print(f"entitlement error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
