#!/usr/bin/env python3
"""Offline-first account entitlement snapshot validator and eligibility preflight.

This tool never authenticates, calls a provider, reads credential stores, or switches accounts.
It consumes only an operator-sanitized JSON snapshot supplied explicitly.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "account-entitlement-snapshot.schema.json"
POLICY_PATH = ROOT / "registry" / "account-entitlement-policy.json"
sys.path.insert(0, str(ROOT / "tests" / "platform"))
from validate_contracts import validate  # noqa: E402

MAX_INPUT_BYTES = 256 * 1024


def read_json(path: Path) -> Any:
    try:
        if path.stat().st_size > MAX_INPUT_BYTES:
            raise ValueError("input exceeds 256 KiB safety limit")
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"cannot read {path}: {error}") from error


def provider_policy(provider_id: str) -> dict[str, Any] | None:
    policy = read_json(POLICY_PATH)
    return next((item for item in policy["providers"] if item["provider_id"] == provider_id), None)


def validate_snapshot(snapshot: dict[str, Any]) -> None:
    schema = read_json(SCHEMA_PATH)
    validate(snapshot, schema, "$")
    plan = snapshot["plan"]
    trusted_sources = {"provider_cli_status", "provider_account_portal", "official_api"}
    if plan["tier_confidence"] == "authoritative" and plan["source"] not in trusted_sources:
        raise ValueError("authoritative plan tier requires a provider-reported source")
    if plan["tier_confidence"] == "authoritative" and plan["normalized_tier"] == "unknown":
        raise ValueError("unknown plan tier cannot be authoritative")
    if plan["source"] in {"manual_operator", "config", "unknown"} and plan["tier_confidence"] == "authoritative":
        raise ValueError("manual/configured plan labels cannot be treated as authoritative")
    auth = snapshot["authentication"]
    if auth["state"] == "authenticated" and auth["source"] not in trusted_sources:
        raise ValueError("authenticated state requires provider-reported evidence")
    for model in snapshot["model_access"]:
        if model["confidence"] == "authoritative" and model["source"] not in trusted_sources:
            raise ValueError("authoritative model access requires provider-reported evidence")
    for window in snapshot["usage_windows"]:
        if window["state"] in {"available", "near_limit", "limit_reached"}:
            if window["authority"] != "authoritative":
                raise ValueError(f"{window['window_id']}: actionable usage state requires authoritative evidence")
            if window["source"] not in trusted_sources:
                raise ValueError(f"{window['window_id']}: authoritative usage requires provider-reported evidence")
            if window.get("remaining_units") is None:
                raise ValueError(f"{window['window_id']}: actionable usage state requires remaining_units")
        if window["state"] == "available" and window.get("remaining_units", 0) <= 0:
            raise ValueError(f"{window['window_id']}: available state requires remaining usage")
        if window["state"] == "limit_reached" and window.get("remaining_units") != 0:
            raise ValueError(f"{window['window_id']}: limit_reached requires zero remaining usage")
        if all(key in window for key in ("used_units", "limit_units", "remaining_units")):
            if window["used_units"] + window["remaining_units"] > window["limit_units"] + 1e-9:
                raise ValueError(f"{window['window_id']}: used plus remaining exceeds limit")
    if snapshot["evidence"]["raw_evidence_retained"] is not False:
        raise ValueError("raw provider output must never be retained")


def parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamps must include a timezone")
    return parsed.astimezone(timezone.utc)


def evaluate_snapshot(
    snapshot: dict[str, Any],
    required_model_tier: str = "standard",
    max_age_hours: int = 24,
    now: datetime | None = None,
) -> dict[str, Any]:
    validate_snapshot(snapshot)
    now = now or datetime.now(timezone.utc)
    policy = read_json(POLICY_PATH)
    max_age_hours = min(max_age_hours, policy["eligibility"]["max_snapshot_age_hours"])
    reasons: list[str] = []
    outcome = "eligible"

    def review(reason: str) -> None:
        nonlocal outcome
        if outcome == "eligible":
            outcome = "needs_human"
        reasons.append(reason)

    def reject(reason: str) -> None:
        nonlocal outcome
        outcome = "ineligible"
        reasons.append(reason)

    age_hours = (now - parse_time(snapshot["captured_at"])).total_seconds() / 3600
    if age_hours < -0.05 or age_hours > max_age_hours:
        review("snapshot_stale_or_future_dated")

    configured_provider = provider_policy(snapshot["provider_id"])
    if configured_provider is None or not configured_provider["enabled"]:
        reject("provider_disabled_by_policy")

    if snapshot["account_status"] in {"expired", "suspended"}:
        reject("account_not_active")
    elif snapshot["account_status"] != "active":
        review("account_status_unknown")

    auth = snapshot["authentication"]
    if auth["state"] in {"expired", "unauthenticated"}:
        reject("authentication_not_valid")
    elif auth["state"] != "authenticated":
        review("authentication_unverified")

    plan = snapshot["plan"]
    if plan["normalized_tier"] == "unknown" or plan["tier_confidence"] != "authoritative":
        review("plan_tier_not_authoritatively_verified")
    if plan.get("expires_at") and parse_time(plan["expires_at"]) <= now:
        reject("subscription_expired")
    if configured_provider and plan["billing_mode"] not in configured_provider["allowed_billing_modes"]:
        reject("billing_mode_not_allowed_by_provider_policy")
    if plan["billing_mode"] == "api_billing" and not read_json(POLICY_PATH)["billing"]["api_billing_allowed"]:
        reject("api_billing_disabled_by_policy")
    if plan["billing_mode"] == "unknown":
        review("billing_mode_unknown")

    models = [item for item in snapshot["model_access"] if item["model_tier"] == required_model_tier]
    if not models or not any(
        item["status"] == "available" and item["confidence"] == "authoritative"
        for item in models
    ):
        review("required_model_access_not_verified")

    windows = snapshot["usage_windows"]
    if not windows:
        review("authoritative_usage_window_missing")
    for window in windows:
        observed_age = (now - parse_time(window["observed_at"])).total_seconds() / 3600
        if observed_age < -0.05 or observed_age > max_age_hours:
            review("usage_snapshot_stale")
        if window["state"] == "limit_reached":
            reject("authoritative_limit_reached")
        elif window["state"] == "near_limit":
            review("authoritative_usage_near_limit")
        elif window["state"] != "available" or window["authority"] != "authoritative":
            review("authoritative_usage_unavailable")
        elif window.get("remaining_units", 0) <= 0:
            reject("no_remaining_usage")

    return {
        "snapshot_id": snapshot["snapshot_id"],
        "provider_id": snapshot["provider_id"],
        "account_slot_id": snapshot["account_slot_id"],
        "reported_plan_tier": plan["normalized_tier"],
        "plan_tier_confidence": plan["tier_confidence"],
        "required_model_tier": required_model_tier,
        "decision": outcome,
        "reason_codes": sorted(set(reasons)) if reasons else ["all_required_evidence_current_and_verified"],
        "dispatch_performed": False,
        "account_switch_performed": False,
    }


def make_template(provider_id: str, slot_id: str) -> dict[str, Any]:
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    return {
        "schema_version": "1.0.0",
        "snapshot_id": "replace-with-unique-snapshot-id",
        "data_classification": "sanitized_local",
        "provider_id": provider_id,
        "account_slot_id": slot_id,
        "captured_at": now,
        "account_status": "unknown",
        "authentication": {"state": "unknown", "method": "unknown", "source": "unknown", "observed_at": now},
        "plan": {"billing_mode": "unknown", "normalized_tier": "unknown", "tier_confidence": "unknown", "source": "unknown", "observed_at": now},
        "model_access": [],
        "usage_windows": [],
        "evidence": {"redacted": True, "raw_evidence_retained": False},
    }


def write_private(path: Path, payload: dict[str, Any]) -> None:
    encoded = (json.dumps(payload, indent=2) + "\n").encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb") as output:
            output.write(encoded)
    except Exception:
        try:
            path.unlink()
        except OSError:
            pass
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate sanitized provider account entitlement snapshots.")
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="write an unknown-state local snapshot template")
    init.add_argument("--provider-id", required=True)
    init.add_argument("--account-slot-id", required=True)
    init.add_argument("--output", required=True, help="new file path, or - for stdout")
    for name in ("validate", "inspect"):
        command = sub.add_parser(name)
        command.add_argument("snapshot", type=Path)
    evaluate = sub.add_parser("evaluate", help="preflight one explicitly selected account; never dispatches")
    evaluate.add_argument("snapshot", type=Path)
    evaluate.add_argument("--required-model-tier", choices=("lightweight", "standard", "advanced"), default="standard")
    evaluate.add_argument("--max-age-hours", type=int, default=24)
    args = parser.parse_args()

    try:
        if args.command == "init":
            if not args.provider_id.islower() or not args.provider_id.replace("-", "").isalnum():
                raise ValueError("provider ID must be a lowercase alias")
            if not args.account_slot_id.islower() or not args.account_slot_id.replace("-", "").isalnum():
                raise ValueError("account slot ID must be a lowercase alias")
            payload = make_template(args.provider_id, args.account_slot_id)
            if args.output == "-":
                print(json.dumps(payload, indent=2))
            else:
                write_private(Path(args.output), payload)
                print(f"Created owner-only template: {args.output}")
            return 0

        snapshot = read_json(args.snapshot)
        validate_snapshot(snapshot)
        if args.command == "validate":
            print("Valid sanitized account entitlement snapshot.")
        elif args.command == "inspect":
            print(json.dumps({
                "provider_id": snapshot["provider_id"],
                "account_slot_id": snapshot["account_slot_id"],
                "account_status": snapshot["account_status"],
                "authentication": snapshot["authentication"]["state"],
                "billing_mode": snapshot["plan"]["billing_mode"],
                "plan_tier": snapshot["plan"]["normalized_tier"],
                "plan_tier_confidence": snapshot["plan"]["tier_confidence"],
                "model_access": snapshot["model_access"],
                "usage_windows": [
                    {"kind": item["kind"], "state": item["state"], "authority": item["authority"], "remaining_units": item.get("remaining_units"), "unit": item["unit"]}
                    for item in snapshot["usage_windows"]
                ],
                "data_classification": snapshot["data_classification"],
            }, indent=2))
        elif args.command == "evaluate":
            if args.max_age_hours < 1 or args.max_age_hours > 168:
                raise ValueError("--max-age-hours must be between 1 and 168")
            print(json.dumps(evaluate_snapshot(snapshot, args.required_model_tier, args.max_age_hours), indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"entitlement tool error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
