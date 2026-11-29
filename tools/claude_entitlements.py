#!/usr/bin/env python3
"""Validate and conservatively evaluate a Claude plan/entitlement snapshot."""
from __future__ import annotations
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

PLANS = {"free", "pro", "max_5x", "max_20x", "team", "enterprise", "unknown"}
SOURCES = {"operator_confirmed_account_settings", "unknown"}
CONFIDENCE = {"operator_confirmed", "unknown"}
CAP_SOURCES = {"operator_confirmed_account_settings", "claude_runtime_probe", "p6_runtime_evidence", "unknown"}
FORBIDDEN = {"email", "account_id", "accountid", "oauth", "access_token", "refresh_token", "session", "cookie", "payment_method", "card_number", "billing_address"}

class EntitlementError(ValueError):
    pass

def parse_time(value: str) -> datetime:
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise EntitlementError(f"Invalid ISO-8601 timestamp: {value}") from exc
    if dt.tzinfo is None:
        raise EntitlementError("Timestamps must include a timezone")
    return dt.astimezone(timezone.utc)

def reject_private_fields(value, path="$"):
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", str(key)).lower().replace("-", "_")
            if normalized in FORBIDDEN:
                raise EntitlementError(f"Private account field is forbidden: {path}.{key}")
            reject_private_fields(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            reject_private_fields(child, f"{path}[{index}]")

def validate(snapshot: dict) -> None:
    required = {"schema_version", "snapshot_id", "captured_at", "expires_at", "provider", "plan", "plan_source", "plan_confidence", "capabilities"}
    if not isinstance(snapshot, dict) or set(snapshot) - (required | {"notes"}) or required - set(snapshot):
        raise EntitlementError("Snapshot has missing or unexpected top-level fields")
    if snapshot["schema_version"] != "1.0.0" or snapshot["provider"] != "claude-code":
        raise EntitlementError("Unsupported schema version or provider")
    if snapshot["plan"] not in PLANS or snapshot["plan_source"] not in SOURCES or snapshot["plan_confidence"] not in CONFIDENCE:
        raise EntitlementError("Invalid plan/source/confidence")
    if snapshot["plan"] == "unknown" and snapshot["plan_confidence"] != "unknown":
        raise EntitlementError("Unknown plan must have unknown confidence")
    if snapshot["plan"] != "unknown" and (snapshot["plan_source"] != "operator_confirmed_account_settings" or snapshot["plan_confidence"] != "operator_confirmed"):
        raise EntitlementError("A named plan requires operator confirmation from account settings")
    if parse_time(snapshot["expires_at"]) <= parse_time(snapshot["captured_at"]):
        raise EntitlementError("expires_at must be later than captured_at")
    if not isinstance(snapshot["snapshot_id"], str) or not snapshot["snapshot_id"]:
        raise EntitlementError("snapshot_id is required")
    if not isinstance(snapshot["capabilities"], list):
        raise EntitlementError("capabilities must be an array")
    seen = set()
    for cap in snapshot["capabilities"]:
        if not isinstance(cap, dict) or set(cap) - {"capability_id", "state", "evidence_source", "observed_at", "evidence_digest"}:
            raise EntitlementError("Capability contains missing or unexpected fields")
        if not {"capability_id", "state", "evidence_source", "observed_at"} <= set(cap):
            raise EntitlementError("Capability is missing required fields")
        cid = cap["capability_id"]
        if not isinstance(cid, str) or not re.fullmatch(r"[a-z][a-z0-9:_-]{1,63}", cid) or cid in seen:
            raise EntitlementError("Invalid or duplicate capability_id")
        seen.add(cid)
        if cap["state"] not in {"enabled", "disabled", "unknown"} or cap["evidence_source"] not in CAP_SOURCES:
            raise EntitlementError(f"Invalid capability state/source: {cid}")
        parse_time(cap["observed_at"])
        if cap["state"] == "enabled" and cap["evidence_source"] == "unknown":
            raise EntitlementError(f"Enabled capability requires evidence: {cid}")
        if cid.startswith("model:") and cap["state"] == "enabled" and cap["evidence_source"] != "p6_runtime_evidence":
            raise EntitlementError(f"Model capability requires P6 runtime evidence: {cid}")
        if "evidence_digest" in cap and not re.fullmatch(r"[a-f0-9]{64}", cap["evidence_digest"]):
            raise EntitlementError(f"Invalid evidence digest: {cid}")
    reject_private_fields(snapshot)

def evaluate(snapshot: dict, now: datetime | None = None) -> dict:
    validate(snapshot)
    now = now or datetime.now(timezone.utc)
    stale = parse_time(snapshot["expires_at"]) <= now
    known = snapshot["plan"] != "unknown" and snapshot["plan_confidence"] == "operator_confirmed"
    capabilities = {}
    for cap in snapshot["capabilities"]:
        fresh = not stale and parse_time(cap["observed_at"]) <= now
        enabled = fresh and cap["state"] == "enabled"
        if cap["capability_id"].startswith("model:"):
            enabled = enabled and cap["evidence_source"] == "p6_runtime_evidence"
        capabilities[cap["capability_id"]] = "enabled" if enabled else "disabled_or_unverified"
    return {
        "snapshot_id": snapshot["snapshot_id"],
        "plan": snapshot["plan"] if known and not stale else "unknown",
        "plan_verified": bool(known and not stale),
        "snapshot_stale": stale,
        "routing_profile": "plan_aware" if known and not stale else "baseline_only",
        "capabilities": capabilities,
        "usage_quota": "not_inferred_from_plan",
        "concurrency": "bounded_by_P7_usage_gate_not_plan",
        "account_switching": False,
        "api_fallback": False
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("validate", "evaluate"))
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    try:
        snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
        result = evaluate(snapshot) if args.command == "evaluate" else (validate(snapshot) or {"valid": True})
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except (OSError, json.JSONDecodeError, EntitlementError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
