#!/usr/bin/env python3
"""Evaluate Claude Code release features against private P8 account snapshots.

This tool is offline. It never logs in, reads credentials, contacts Anthropic, or
selects/rotates accounts automatically. Real snapshots must stay outside Git.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "registry/claude-code-release-capabilities.json"
sys.path.insert(0, str(ROOT / "tools"))
import account_entitlements as p8  # noqa: E402

MAX_AUTH_AGE = timedelta(minutes=60)
MAX_PLAN_AGE = timedelta(days=7)
MAX_CAPABILITY_AGE = timedelta(hours=24)
MAX_USAGE_AGE = timedelta(minutes=15)
TEAM_LABELS = {
    "team standard": "team_standard",
    "team premium": "team_premium",
}


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read JSON file {path}: {exc}") from exc


def parse_time(value: str) -> datetime:
    return p8.parse_time(value, "evidence timestamp")


def fresh(value: str | None, max_age: timedelta, now: datetime) -> bool:
    if not value:
        return False
    age = now - parse_time(value)
    return timedelta(0) <= age <= max_age


def plan_class(plan: dict) -> str:
    tier = plan.get("tier", "unknown")
    if tier == "team":
        # P8 stores a generic Team tier. Only an exact verified label can
        # distinguish Standard from Premium; never infer the seat class.
        label = str(plan.get("label", "")).strip().lower()
        return TEAM_LABELS.get(label, "unknown")
    return tier


def capability_record(snapshot: dict, key: str, value: str) -> dict | None:
    return next((item for item in snapshot.get("capabilities", [])
                 if item.get("key") == key and item.get("value") == value), None)


def decision(snapshot: dict, capability_id: str, status: str, reason: str, **extra) -> dict:
    return {
        "account_ref": snapshot.get("account_ref", "unknown"),
        "capability_id": capability_id,
        "status": status,
        "reason": reason,
        **extra,
    }


def version_tuple(value: str) -> tuple[int, int, int]:
    if not isinstance(value, str) or re.fullmatch(r"\d+\.\d+\.\d+", value) is None:
        raise ValueError(f"Invalid CLI version: {value!r}")
    return tuple(int(part) for part in value.split("."))


def evaluate(snapshot: dict, capability_id: str, release_catalog: dict,
             now: datetime, cli_version: str) -> dict:
    p8.validate_snapshot(snapshot)
    feature = next((item for item in release_catalog.get("capabilities", [])
                    if item.get("id") == capability_id), None)
    if feature is None:
        raise ValueError(f"Unknown release capability: {capability_id}")
    if feature.get("evidence_state") == "expired_promotion":
        return decision(snapshot, capability_id, "blocked", "promotion_expired")
    evidence_state = feature.get("evidence_state")
    if evidence_state not in {"documented_verified", "runtime_verified"}:
        return decision(snapshot, capability_id, "conditional", "feature_source_not_verified")
    if evidence_state == "documented_verified" and not str(feature.get("evidence_reference", "")).startswith("https://"):
        return decision(snapshot, capability_id, "conditional", "feature_source_reference_missing")

    if snapshot.get("provider") != "claude_code":
        return decision(snapshot, capability_id, "blocked", "not_a_claude_code_account")
    if version_tuple(cli_version) < version_tuple(feature["minimum_cli_version"]):
        return decision(snapshot, capability_id, "blocked", "cli_version_below_minimum")
    if snapshot.get("account_state") != "available":
        return decision(snapshot, capability_id, "blocked", "account_not_available")

    auth = snapshot.get("authentication", {})
    if auth.get("state") != "authenticated" or auth.get("confidence") not in {"authoritative", "observed"}:
        return decision(snapshot, capability_id, "conditional", "authentication_not_verified")
    if not fresh(auth.get("verified_at"), MAX_AUTH_AGE, now):
        return decision(snapshot, capability_id, "conditional", "authentication_stale")
    if snapshot.get("billing_mode") != "subscription":
        return decision(snapshot, capability_id, "blocked", "subscription_billing_required")

    plan = snapshot.get("plan", {})
    tier = plan_class(plan)
    if plan.get("status") not in {"active", "trial"}:
        return decision(snapshot, capability_id, "blocked", "subscription_not_active")
    if plan.get("confidence") not in {"authoritative", "observed"}:
        return decision(snapshot, capability_id, "conditional", "plan_not_verified")
    if not fresh(plan.get("verified_at"), MAX_PLAN_AGE, now):
        return decision(snapshot, capability_id, "conditional", "plan_evidence_stale")
    if tier == "unknown":
        return decision(snapshot, capability_id, "conditional", "exact_plan_tier_unknown")
    if tier not in feature.get("availability", []):
        return decision(snapshot, capability_id, "blocked", "plan_not_listed_for_feature")

    # The exact entitlement must be independently observed; the paid plan label
    # is never used as a proxy for a model or feature.
    if capability_id == "fable_5_2_model":
        evidence = capability_record(snapshot, "model_access", release_catalog["release"]["model_alias"])
        if evidence is None:
            return decision(snapshot, capability_id, "conditional", "exact_feature_entitlement_missing")
        if tier in {"pro", "team_standard"}:
            credits = capability_record(snapshot, "tool_access", "fable_usage_credits_opted_in")
            if (credits is None or credits.get("state") != "available"
                    or credits.get("confidence") not in {"authoritative", "observed"}
                    or credits.get("source") not in {"provider_account_api", "provider_cli", "runtime_probe"}):
                return decision(snapshot, capability_id, "conditional", "fable_usage_credit_opt_in_not_verified")
            if not fresh(credits.get("verified_at"), MAX_CAPABILITY_AGE, now):
                return decision(snapshot, capability_id, "conditional", "fable_usage_credit_opt_in_stale")
    elif capability_id == "fable_reset_for_eligible_legacy_subscribers":
        evidence = capability_record(snapshot, "usage_window", "fable_limit_reset")
        if (evidence is None or evidence.get("state") != "available"
                or evidence.get("confidence") not in {"authoritative", "observed"}
                or evidence.get("source") not in {"provider_account_api", "provider_cli", "runtime_probe"}):
            return decision(snapshot, capability_id, "conditional", "fable_reset_not_verified")
        if not fresh(evidence.get("verified_at"), MAX_CAPABILITY_AGE, now):
            return decision(snapshot, capability_id, "conditional", "fable_reset_evidence_stale")
        expiry = evidence.get("reset_at")
        if not expiry:
            return decision(snapshot, capability_id, "conditional", "fable_reset_expiry_missing")
        expiry_time = parse_time(expiry)
        reset_deadline = datetime(2027, 3, 9, 7, 59, tzinfo=timezone.utc)
        if now > expiry_time or expiry_time > reset_deadline:
            return decision(snapshot, capability_id, "blocked", "fable_reset_expired_or_outside_offer_window")
    else:
        evidence = capability_record(snapshot, "tool_access", capability_id)
    if evidence is None:
        return decision(snapshot, capability_id, "conditional", "exact_feature_entitlement_missing")
    if (evidence.get("state") != "available" or evidence.get("confidence") not in {"authoritative", "observed"}
            or evidence.get("source") not in {"provider_account_api", "provider_cli", "runtime_probe"}):
        return decision(snapshot, capability_id, "conditional", "exact_feature_entitlement_not_available")
    if not fresh(evidence.get("verified_at"), MAX_CAPABILITY_AGE, now):
        return decision(snapshot, capability_id, "conditional", "feature_entitlement_stale")

    usage = snapshot.get("usage", {})
    if (usage.get("state") != "available" or usage.get("confidence") != "authoritative"
            or usage.get("source") not in {"provider_account_api", "provider_cli", "runtime_signal"}):
        return decision(snapshot, capability_id, "conditional", "authoritative_usage_not_available")
    if not fresh(usage.get("verified_at"), MAX_USAGE_AGE, now):
        return decision(snapshot, capability_id, "conditional", "usage_evidence_stale")

    return decision(snapshot, capability_id, "eligible", "verified_account_feature_and_usage",
                    plan_tier=tier, minimum_cli_version=feature["minimum_cli_version"])


def evaluate_many(snapshots: list[dict], capability_id: str, release_catalog: dict,
                  now: datetime, cli_version: str) -> dict:
    rows = [evaluate(item, capability_id, release_catalog, now, cli_version) for item in snapshots]
    eligible = [row["account_ref"] for row in rows if row["status"] == "eligible"]
    selected = eligible[0] if len(eligible) == 1 else None
    state = ("one_eligible_account" if len(eligible) == 1 else
             "operator_must_choose" if len(eligible) > 1 else "no_eligible_account")
    return {
        "capability_id": capability_id,
        "state": state,
        "selected_account_ref": selected,
        "eligible_account_refs": eligible,
        "automatic_rotation": False,
        "quota_pooling": False,
        "api_fallback_authorized": False,
        "accounts": rows,
    }


def write_template(path: Path, account_ref: str) -> Path:
    if re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", account_ref) is None:
        raise ValueError("Account reference must be an opaque lowercase alias.")
    target = path.expanduser()
    if target.is_symlink() or target.exists():
        raise FileExistsError(f"Refusing to overwrite existing path: {target}")
    resolved = target.resolve()
    if resolved == ROOT or ROOT in resolved.parents:
        raise ValueError("Private account snapshots must be stored outside this repository.")
    resolved.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    snapshot = {
        "schema_version": "1.0.0",
        "snapshot_id": f"snapshot-{account_ref}-{datetime.now(timezone.utc):%Y%m%d}",
        "account_ref": account_ref,
        "provider": "claude_code",
        "captured_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "account_state": "unknown",
        "authentication": {"state": "unknown", "method": "unknown", "confidence": "unknown"},
        "billing_mode": "unknown",
        "plan": {"tier": "unknown", "status": "unknown", "evidence_source": "unknown", "confidence": "unknown"},
        "capabilities": [],
        "usage": {"state": "unknown", "source": "unknown", "confidence": "unknown"},
        "source": "operator-entered sanitized facts from Claude Code status, model, usage and account settings"
    }
    descriptor = os.open(resolved, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        json.dump(snapshot, handle, indent=2)
        handle.write("\n")
    return resolved


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template-output", type=Path, help="Create a private blank P8 snapshot and exit")
    parser.add_argument("--account-ref", default="claude-primary", help="Opaque alias used by --template-output")
    parser.add_argument("--capability", help="Capability ID from the release catalog")
    parser.add_argument("--cli-version", help="Version reported by claude --version")
    parser.add_argument("--now", help="Timezone-aware timestamp override for deterministic checks")
    parser.add_argument("snapshots", nargs="*", type=Path, help="Private P8 account snapshot JSON files")
    args = parser.parse_args()
    if args.template_output:
        output = write_template(args.template_output, args.account_ref)
        print(f"Created private account template: {output}")
        return 0
    if not args.capability or not args.cli_version or not args.snapshots:
        parser.error("provide --capability, --cli-version and at least one snapshot, or use --template-output")
    now = parse_time(args.now) if args.now else datetime.now(timezone.utc)
    catalog = load_json(CATALOG_PATH)
    snapshots = [load_json(path) for path in args.snapshots]
    report = evaluate_many(snapshots, args.capability, catalog, now, args.cli_version)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["state"] == "one_eligible_account" else 2


if __name__ == "__main__":
    raise SystemExit(main())
