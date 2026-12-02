#!/usr/bin/env python3
"""Offline V8b profile-audit intake and 30-day experiment planner."""
from __future__ import annotations

import argparse
import json
import os
import re
import stat
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

try:
    from tools.personal_visibility_accounts import (
        CaptureError, ROOT, read_json, validate_inventory, validate_schema,
        reject_sensitive, require_private_path, write_private_json,
    )
    from tools.personal_visibility_growth import score_account
except ModuleNotFoundError:
    from personal_visibility_accounts import (
        CaptureError, ROOT, read_json, validate_inventory, validate_schema,
        reject_sensitive, require_private_path, write_private_json,
    )
    from personal_visibility_growth import score_account

AUDIT_SCHEMA = ROOT / "schemas" / "social-account-audit.schema.json"
EXPERIMENT_SCHEMA = ROOT / "schemas" / "social-growth-experiment.schema.json"
FIXTURES = ROOT / "tests" / "platform" / "fixtures"
DEFAULT_HOME = Path.home() / ".local" / "state" / "ai-dev-kit"
REQUIRED_SCOPES = {"profile_read", "analytics_read"}
REQUIRED_CAPABILITIES = ["profile_read", "analytics_read"]
OBJECTIVES = {
    "professional_visibility", "relevant_connections",
    "career_opportunities", "community_participation",
}


class V8BError(CaptureError):
    pass


def utc_now(now: datetime | None = None) -> str:
    value = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    return value.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_datetime(value: str, label: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as error:
        raise V8BError(f"{label} must be an ISO-8601 datetime") from error
    if parsed.tzinfo is None:
        raise V8BError(f"{label} must include a timezone")
    return parsed


def is_synthetic_fixture(path: Path, value: dict[str, Any]) -> bool:
    try:
        resolved = path.expanduser().resolve()
        resolved.relative_to(FIXTURES.resolve())
    except (OSError, ValueError):
        return False
    return "synthetic test data only" in str(value.get("source_note", "")).lower()


def load_private_json(path: Path, allow_synthetic_fixture: bool = True) -> dict[str, Any]:
    expanded = path.expanduser()
    if expanded.is_symlink():
        raise V8BError(f"refusing symlinked private file: {expanded}")
    resolved = expanded.resolve()
    try:
        resolved.relative_to(FIXTURES.resolve())
        fixture_path = True
    except ValueError:
        fixture_path = False
    if fixture_path:
        if not allow_synthetic_fixture:
            raise V8BError("repository-local inputs are allowed only for synthetic fixtures")
        value = read_json(resolved)
        if not isinstance(value, dict):
            raise V8BError(f"{resolved} must contain a JSON object")
        if not is_synthetic_fixture(resolved, value):
            raise V8BError("repository-local input is not a marked synthetic fixture")
    else:
        resolved = require_private_path(expanded)
        value = read_json(resolved)
        if not isinstance(value, dict):
            raise V8BError(f"{resolved} must contain a JSON object")
        if os.name == "posix":
            mode = stat.S_IMODE(resolved.stat().st_mode)
            if mode & 0o077:
                raise V8BError(f"private file {resolved} has unsafe permissions {mode:04o}; chmod 600 it")
    return value


def validate_inventory_file(path: Path) -> dict[str, Any]:
    inventory = load_private_json(path, allow_synthetic_fixture=True)
    validate_inventory(inventory)
    return inventory


def validate_session(session: dict[str, Any]) -> None:
    required = {
        "schema_version", "session_id", "account_ref", "platform", "created_at",
        "manual_read_only_attestation", "audit", "source_note",
    }
    if set(session) != required:
        raise V8BError(f"session fields must be exactly {sorted(required)}")
    if session["schema_version"] != "1.0.0":
        raise V8BError("unsupported V8b session schema version")
    if not re.fullmatch(r"v8b_[a-z0-9][a-z0-9-]{2,63}", session["session_id"]):
        raise V8BError("session_id must be an opaque v8b_ reference")
    if not re.fullmatch(r"acct_[a-z0-9][a-z0-9-]{2,63}", session["account_ref"]):
        raise V8BError("account_ref must be an opaque acct_ reference")
    if session["platform"] not in {"linkedin", "x", "github", "personal_blog", "dev_to", "instagram", "youtube", "other"}:
        raise V8BError("unsupported platform")
    parse_datetime(session["created_at"], "created_at")
    if not isinstance(session["source_note"], str) or not session["source_note"].strip():
        raise V8BError("source_note is required")
    reject_sensitive({"source_note": session["source_note"]})

    attestation = session["manual_read_only_attestation"]
    if set(attestation) != {"confirmed", "confirmed_at", "scopes", "external_writes_allowed"}:
        raise V8BError("manual_read_only_attestation has unsupported fields")
    if not isinstance(attestation["confirmed"], bool):
        raise V8BError("attestation.confirmed must be boolean")
    if attestation["external_writes_allowed"] is not False:
        raise V8BError("V8b is read-only; external_writes_allowed must remain false")
    scopes = attestation["scopes"]
    if not isinstance(scopes, list) or len(scopes) != len(set(scopes)) or not set(scopes).issubset(REQUIRED_SCOPES):
        raise V8BError("attestation scopes must be unique profile_read/analytics_read values")
    if attestation["confirmed"]:
        if not REQUIRED_SCOPES.issubset(set(scopes)):
            raise V8BError("confirmed read-only attestation requires profile_read and analytics_read")
        parse_datetime(attestation["confirmed_at"], "attestation.confirmed_at")
    elif attestation["confirmed_at"] is not None or scopes:
        raise V8BError("unconfirmed attestation must have null confirmed_at and no scopes")

    validate_schema(session["audit"], read_json(AUDIT_SCHEMA), "$.audit")
    if "profile_url" in session["audit"] or "account_label" in session["audit"]:
        raise V8BError("profile_url and account_label are forbidden; use the opaque account_ref")
    reject_sensitive(session["audit"])
    if session["audit"]["platform"] != session["platform"]:
        raise V8BError("audit platform must match inventory account platform")
    if session["audit"].get("source") not in {"manual_review", "user_provided"}:
        raise V8BError("V8b accepts only manual_review or user_provided audit evidence")


def validate_session_with_inventory(session: dict[str, Any], inventory: dict[str, Any]) -> dict[str, Any]:
    validate_inventory(inventory)
    validate_session(session)
    matches = [item for item in inventory["accounts"] if item["account_ref"] == session["account_ref"]]
    if len(matches) != 1:
        raise V8BError("session account_ref must match exactly one private inventory entry")
    account = matches[0]
    if account["platform"] != session["platform"]:
        raise V8BError("session platform does not match the inventory account")
    return account


def load_session_file(path: Path, inventory: dict[str, Any]) -> dict[str, Any]:
    session = load_private_json(path, allow_synthetic_fixture=True)
    validate_session_with_inventory(session, inventory)
    return session


def ensure_private_parent(path: Path) -> None:
    path = path.expanduser()
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if os.name == "posix":
        mode = stat.S_IMODE(path.parent.stat().st_mode)
        if mode & 0o077:
            raise V8BError(f"directory {path.parent} is not private (mode {mode:04o}); chmod 700 it")


def session_template(account: dict[str, Any], now: datetime | None = None) -> dict[str, Any]:
    suffix = account["account_ref"][5:]
    timestamp = utc_now(now)
    return {
        "schema_version": "1.0.0",
        "session_id": f"v8b_{suffix}",
        "account_ref": account["account_ref"],
        "platform": account["platform"],
        "created_at": timestamp,
        "manual_read_only_attestation": {
            "confirmed": False,
            "confirmed_at": None,
            "scopes": [],
            "external_writes_allowed": False,
        },
        "audit": {
            "audit_id": f"aud_{suffix}",
            "platform": account["platform"],
            "captured_at": timestamp,
            "source": "manual_review",
            "baseline_state": "partial",
            "objectives": ["professional_visibility"],
            "findings": [],
            "metrics": [],
            "limitations": ["Template only. Add user-reviewed profile and analytics evidence before planning."],
        },
        "source_note": "Private local session. User-entered evidence only; no connector or account login is performed.",
    }


def create_template(inventory_path: Path, account_ref: str, output: Path | None = None, now: datetime | None = None) -> Path:
    inventory = validate_inventory_file(inventory_path)
    matches = [item for item in inventory["accounts"] if item["account_ref"] == account_ref]
    if len(matches) != 1:
        raise V8BError("account_ref must match exactly one inventory entry")
    if output is None:
        output = DEFAULT_HOME / "profile-audits" / f"{account_ref}.json"
    output = require_private_path(output.expanduser())
    ensure_private_parent(output)
    write_private_json(output, session_template(matches[0], now))
    return output


def record_manual_read_only_attestation(
    inventory_path: Path, session_path: Path, confirmed: bool, scopes: list[str], now: datetime | None = None
) -> dict[str, Any]:
    if not confirmed:
        raise V8BError("explicit --confirm-manual-read-only-scope is required")
    inventory = validate_inventory_file(inventory_path)
    session_path = require_private_path(session_path.expanduser())
    session = load_session_file(session_path, inventory)
    if set(scopes) != REQUIRED_SCOPES or len(scopes) != len(REQUIRED_SCOPES):
        raise V8BError("manual read-only confirmation must include exactly profile_read and analytics_read")
    session["manual_read_only_attestation"] = {
        "confirmed": True,
        "confirmed_at": utc_now(now),
        "scopes": ["profile_read", "analytics_read"],
        "external_writes_allowed": False,
    }
    validate_session_with_inventory(session, inventory)
    ensure_private_parent(session_path)
    write_private_json(session_path, session, overwrite=True)
    return session


def readiness(session: dict[str, Any], account: dict[str, Any], now: datetime | None = None) -> str:
    attestation = session["manual_read_only_attestation"]
    audit = session["audit"]
    if not attestation["confirmed"] or audit["baseline_state"] != "captured" or not audit["metrics"]:
        return "pending"
    scored = score_account(account, REQUIRED_CAPABILITIES, [], now=now)
    if scored["eligibility"] in {"blocked", "conditional"}:
        return "blocked"
    return scored["eligibility"]


def build_experiment(
    inventory: dict[str, Any],
    session: dict[str, Any],
    objective: str,
    metric_name: str,
    start_date: str,
    target_growth_percent: float = 10.0,
    stop_decline_percent: float = 20.0,
    required_capabilities: list[str] | None = None,
    required_entitlements: list[str] | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    account = validate_session_with_inventory(session, inventory)
    if not session["manual_read_only_attestation"]["confirmed"]:
        raise V8BError("read-only profile and analytics scope has not been confirmed")
    if not REQUIRED_SCOPES.issubset(set(session["manual_read_only_attestation"]["scopes"])):
        raise V8BError("profile_read and analytics_read attestation is required")
    if session["audit"]["baseline_state"] != "captured":
        raise V8BError("profile audit baseline must be captured before experiment planning")
    if session["audit"].get("source") not in {"manual_review", "user_provided"}:
        raise V8BError("unsupported audit evidence source")
    if objective not in OBJECTIVES or objective not in session["audit"]["objectives"]:
        raise V8BError("objective must be supported and present in the audit")
    if not 1 <= target_growth_percent <= 50:
        raise V8BError("target_growth_percent must be between 1 and 50")
    if not 5 <= stop_decline_percent <= 50:
        raise V8BError("stop_decline_percent must be between 5 and 50")
    try:
        start = date.fromisoformat(start_date)
    except ValueError as error:
        raise V8BError("start_date must use YYYY-MM-DD") from error

    capabilities = required_capabilities or REQUIRED_CAPABILITIES
    entitlements = required_entitlements or []
    if account["connection_state"] not in {"connected", "manual_only"}:
        raise V8BError("account is not connected or available for a manual workflow")
    for capability in capabilities:
        if account["access"].get(capability, "unknown") not in {"granted", "manual_only"}:
            raise V8BError(f"required capability is not available: {capability}")
    scored = score_account(account, capabilities, entitlements, now=now)
    if scored["eligibility"] not in {"eligible", "manual_workflow"}:
        raise V8BError("account eligibility is not verified: " + "; ".join(scored["reasons"]))
    if scored["premium_dependency"] not in {"none", "verified_available"}:
        raise V8BError("required premium entitlement is not fresh and verified as available")
    execution_mode = "manual_only" if account["connection_state"] == "manual_only" or any(account["access"].get(cap) == "manual_only" for cap in capabilities) else "read_only"

    audit = session["audit"]
    metrics = [item for item in audit["metrics"] if item["name"] == metric_name]
    if not metrics:
        raise V8BError(f"baseline metric not found: {metric_name}")
    metric = sorted(metrics, key=lambda item: item["period_end"])[-1]
    if metric["value"] <= 0:
        raise V8BError("percentage growth target requires a baseline value greater than zero")
    period_end = parse_datetime(metric["period_end"], "metric.period_end").date()
    if period_end >= start:
        raise V8BError("baseline metric period must end before the experiment start date")
    end = start + timedelta(days=29)
    timezone_name = audit.get("reporting_window", {}).get("timezone", "UTC")
    suffix = account["account_ref"][5:]
    plan = {
        "schema_version": "1.0.0",
        "experiment_id": f"exp_{suffix}-{start.isoformat()}",
        "account_ref": account["account_ref"],
        "platform": account["platform"],
        "objective": objective,
        "status": "proposed",
        "eligibility": scored["eligibility"],
        "execution_mode": execution_mode,
        "plan_tier": scored["plan_tier"],
        "premium_dependency": scored["premium_dependency"],
        "fit_score": scored["score"],
        "required_capabilities": capabilities,
        "required_entitlements": entitlements,
        "primary_metric": {
            "name": metric["name"], "unit": metric["unit"],
            "baseline_value": metric["value"],
            "target_value": round(metric["value"] * (1 + target_growth_percent / 100), 2),
            "target_growth_percent": target_growth_percent,
            "source": metric["source"],
            "period_start": metric["period_start"], "period_end": metric["period_end"],
        },
        "window": {
            "start_date": start.isoformat(), "end_date": end.isoformat(),
            "duration_days": 30, "timezone": timezone_name,
        },
        "checkpoints": [
            {"day": day, "due_date": (start + timedelta(days=day - 1)).isoformat(), "status": "pending"}
            for day in (7, 14, 21, 28, 30)
        ],
        "stop_conditions": [
            f"Pause if {metric_name} falls at least {stop_decline_percent}% below the baseline at a checkpoint.",
            "Pause if account access, plan entitlement, or analytics evidence becomes unknown, stale, or denied.",
            "Pause if the platform warns, restricts, or challenges the account; review platform rules before resuming.",
            "Any publish, message, follow, schedule, or profile-change action requires separate human approval and is outside this plan.",
        ],
        "approval": {"required": True, "state": "pending", "external_writes_allowed": False},
        "safety": {
            "no_external_writes": True, "no_upgrade_assumption": True,
            "unknown_is_not_available": True, "one_account_one_metric": True,
        },
        "source": {
            "audit_id": audit["audit_id"], "audit_source": audit["source"],
            "captured_at": audit["captured_at"],
        },
        "created_at": utc_now(now),
    }
    validate_experiment(plan)
    return plan


def validate_experiment(plan: dict[str, Any]) -> None:
    validate_schema(plan, read_json(EXPERIMENT_SCHEMA), "$.experiment")
    start = date.fromisoformat(plan["window"]["start_date"])
    end = date.fromisoformat(plan["window"]["end_date"])
    if (end - start).days != 29 or plan["window"]["duration_days"] != 30:
        raise V8BError("experiment window must cover exactly 30 calendar days")
    if [item["day"] for item in plan["checkpoints"]] != [7, 14, 21, 28, 30]:
        raise V8BError("experiment must have weekly checkpoints plus a day-30 closeout")
    if plan["approval"]["external_writes_allowed"] is not False:
        raise V8BError("external writes must remain disabled")


def validate_files(inventory_path: Path, session_path: Path, now: datetime | None = None) -> dict[str, Any]:
    inventory = validate_inventory_file(inventory_path)
    session = load_session_file(session_path, inventory)
    account = validate_session_with_inventory(session, inventory)
    return {
        "valid": True, "account_ref": account["account_ref"], "platform": account["platform"],
        "readiness": readiness(session, account, now=now),
        "manual_read_only_confirmed": session["manual_read_only_attestation"]["confirmed"],
        "baseline_state": session["audit"]["baseline_state"],
        "metric_count": len(session["audit"]["metrics"]), "external_writes_allowed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    template = commands.add_parser("template", help="create a private, unknown-by-default audit session")
    template.add_argument("--inventory", type=Path, required=True)
    template.add_argument("--account-ref", required=True)
    template.add_argument("--output", type=Path)
    attest = commands.add_parser("attest", help="record a local manual read-only attestation; no platform auth")
    attest.add_argument("--inventory", type=Path, required=True)
    attest.add_argument("--session", type=Path, required=True)
    attest.add_argument("--confirm-manual-read-only-scope", action="store_true")
    attest.add_argument("--scope", action="append", choices=sorted(REQUIRED_SCOPES), default=[])
    validate = commands.add_parser("validate", help="validate private inventory and audit session")
    validate.add_argument("--inventory", type=Path, required=True)
    validate.add_argument("--session", type=Path, required=True)
    plan = commands.add_parser("plan", help="create a 30-day experiment proposal; no external actions")
    plan.add_argument("--inventory", type=Path, required=True)
    plan.add_argument("--session", type=Path, required=True)
    plan.add_argument("--objective", choices=sorted(OBJECTIVES), default="professional_visibility")
    plan.add_argument("--metric", required=True)
    plan.add_argument("--start-date", required=True)
    plan.add_argument("--target-growth-percent", type=float, default=10.0)
    plan.add_argument("--stop-decline-percent", type=float, default=20.0)
    plan.add_argument("--require-capability", action="append", default=[])
    plan.add_argument("--require-entitlement", action="append", default=[])
    plan.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "template":
            path = create_template(args.inventory, args.account_ref, args.output)
            print(json.dumps({"created": str(path), "account_ref": args.account_ref, "state": "pending"}, indent=2))
        elif args.command == "attest":
            session = record_manual_read_only_attestation(args.inventory, args.session, args.confirm_manual_read_only_scope, args.scope)
            print(json.dumps({"account_ref": session["account_ref"], "confirmed": True, "scopes": session["manual_read_only_attestation"]["scopes"], "external_writes_allowed": False}, indent=2))
        elif args.command == "validate":
            print(json.dumps(validate_files(args.inventory, args.session), indent=2))
        elif args.command == "plan":
            inventory = validate_inventory_file(args.inventory)
            session = load_session_file(args.session, inventory)
            result = build_experiment(
                inventory, session, args.objective, args.metric, args.start_date,
                args.target_growth_percent, args.stop_decline_percent,
                args.require_capability or None, args.require_entitlement or None,
            )
            if args.output:
                output = require_private_path(args.output.expanduser())
                ensure_private_parent(output)
                write_private_json(output, result)
                print(json.dumps({"created": str(output), "experiment_id": result["experiment_id"], "state": result["status"], "external_writes_allowed": False}, indent=2))
            else:
                output = DEFAULT_HOME / "growth-experiments" / f"{result['experiment_id']}.json"
                output = require_private_path(output)
                ensure_private_parent(output)
                write_private_json(output, result)
                print(json.dumps({"created": str(output), "experiment_id": result["experiment_id"], "state": result["status"], "external_writes_allowed": False}, indent=2))
        return 0
    except (V8BError, CaptureError, OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"personal visibility V8b failed: {error}") from error


if __name__ == "__main__":
    raise SystemExit(main())
