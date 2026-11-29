#!/usr/bin/env python3
"""Validate and evaluate offline-first Claude subscription entitlement snapshots."""
from __future__ import annotations
import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TIERS = {"free", "pro", "max_5x", "max_20x", "team", "enterprise", "unknown"}
MODEL_TIERS = {"haiku", "sonnet", "opus"}
FORBIDDEN = {"account_id", "raw_account_id", "email", "username", "api_key", "access_token", "refresh_token", "oauth_token", "session_id", "raw_usage", "remaining_quota", "remaining_tokens", "prompt", "raw_prompt", "raw_output"}

class EntitlementError(ValueError):
    pass

def parse_time(value):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise EntitlementError("Timestamps must be ISO-8601 values.") from exc
    if parsed.tzinfo is None:
        raise EntitlementError("Timestamps must include a timezone.")
    return parsed.astimezone(timezone.utc)

def reject_private_fields(value, path="$"):
    if isinstance(value, dict):
        for key, child in value.items():
            if key.lower() in FORBIDDEN:
                raise EntitlementError(f"Forbidden private/usage field at {path}.{key}")
            reject_private_fields(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            reject_private_fields(child, f"{path}[{index}]")

def validate_snapshot(snapshot):
    required = {"schema_version","snapshot_id","provider","plan_tier","status","source","confidence","observed_at","expires_at","entitlements","privacy"}
    if not isinstance(snapshot, dict) or set(snapshot) != required:
        raise EntitlementError("Snapshot top-level fields do not match the contract.")
    if snapshot["schema_version"] != "1.0.0" or snapshot["provider"] != "claude-code":
        raise EntitlementError("Unsupported schema version or provider.")
    if snapshot["plan_tier"] not in TIERS or snapshot["status"] not in {"active","expired","unknown"}:
        raise EntitlementError("Unknown plan tier or invalid entitlement status.")
    source_confidence = {"official_account_source":"authoritative","claude_cli":"observed","operator_confirmed":"manual","unknown":"unknown"}
    if snapshot["source"] not in source_confidence or snapshot["confidence"] != source_confidence[snapshot["source"]]:
        raise EntitlementError("Source and confidence must match; manual confirmation is not authoritative.")
    observed, expires = parse_time(snapshot["observed_at"]), parse_time(snapshot["expires_at"])
    if expires <= observed:
        raise EntitlementError("Snapshot expiry must be later than its observation.")
    if expires > observed + timedelta(hours=24):
        raise EntitlementError("Snapshot validity cannot exceed the 24-hour offline cache policy.")
    if snapshot["plan_tier"] == "unknown" and snapshot["status"] != "unknown":
        raise EntitlementError("Unknown plan tier cannot be marked active or expired.")
    ent = snapshot["entitlements"]
    ent_keys = {"claude_code_access","subagents_access","agent_teams_access","declared_model_tiers"}
    if not isinstance(ent, dict) or set(ent) != ent_keys:
        raise EntitlementError("Entitlement fields do not match the contract.")
    for key in ("claude_code_access","subagents_access","agent_teams_access"):
        if not isinstance(ent[key], bool):
            raise EntitlementError(f"{key} must be boolean.")
    models = ent["declared_model_tiers"]
    if not isinstance(models, list) or len(models) != len(set(models)) or not set(models) <= MODEL_TIERS:
        raise EntitlementError("Declared model tiers must be unique supported aliases.")
    if snapshot["source"] == "unknown":
        if snapshot["plan_tier"] != "unknown" or snapshot["status"] != "unknown":
            raise EntitlementError("Unknown source cannot assert a plan tier or active status.")
        if any((ent["claude_code_access"],ent["subagents_access"],ent["agent_teams_access"],models)):
            raise EntitlementError("Unknown source cannot grant capabilities.")
    privacy = snapshot["privacy"]
    privacy_keys = {"raw_account_id_saved","credentials_saved","session_ids_saved","raw_usage_saved"}
    if not isinstance(privacy, dict) or set(privacy) != privacy_keys or any(privacy[k] is not False for k in privacy_keys):
        raise EntitlementError("Private identifiers, credentials, session IDs and raw usage must not be stored.")
    reject_private_fields(snapshot)
    return True

def evaluate(snapshot, runtime_capabilities, now=None):
    validate_snapshot(snapshot)
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    expires, observed = parse_time(snapshot["expires_at"]), parse_time(snapshot["observed_at"])
    if now < observed:
        return {"decision":"needs_human","reason":"snapshot_from_future","plan_tier":"unknown","enabled_model_tiers":[]}
    if now >= expires:
        return {"decision":"needs_human","reason":"snapshot_expired","plan_tier":"unknown","enabled_model_tiers":[]}
    if snapshot["status"] != "active" or snapshot["source"] == "unknown":
        return {"decision":"needs_human","reason":"entitlement_unknown_or_inactive","plan_tier":"unknown","enabled_model_tiers":[]}
    if not snapshot["entitlements"]["claude_code_access"]:
        return {"decision":"stop","reason":"claude_code_not_entitled","plan_tier":snapshot["plan_tier"],"enabled_model_tiers":[]}
    runtime_models = set(runtime_capabilities.get("verified_model_tiers", []))
    if not runtime_models <= MODEL_TIERS:
        raise EntitlementError("Runtime capability snapshot contains an unsupported model tier.")
    enabled = sorted(set(snapshot["entitlements"]["declared_model_tiers"]) & runtime_models)
    if not enabled:
        return {"decision":"needs_human","reason":"no_verified_model_intersection","plan_tier":snapshot["plan_tier"],"enabled_model_tiers":[]}
    return {
        "decision":"eligible",
        "reason":"active_entitlement_intersected_with_runtime_evidence",
        "plan_tier":snapshot["plan_tier"],
        "enabled_model_tiers":enabled,
        "subagents_access":snapshot["entitlements"]["subagents_access"] and bool(runtime_capabilities.get("subagents_verified",False)),
        "agent_teams_access":snapshot["entitlements"]["agent_teams_access"] and bool(runtime_capabilities.get("agent_teams_verified",False)),
        "usage_gate":"phase_12_p7_authoritative_usage_gate_required",
        "manual_confirmation_is_authoritative":False
    }

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", nargs="?", type=Path, default=ROOT / "registry/claude-account-entitlement.example.json")
    parser.add_argument("--runtime", type=Path, help="Private runtime capability snapshot; never write it to this repository.")
    parser.add_argument("--now", help="Optional ISO-8601 timestamp for deterministic evaluation.")
    args = parser.parse_args(argv)
    try:
        snapshot = load(args.snapshot)
        validate_snapshot(snapshot)
        if args.runtime:
            runtime = load(args.runtime)
            now = parse_time(args.now) if args.now else None
            print(json.dumps(evaluate(snapshot,runtime,now),indent=2))
        else:
            print(json.dumps({"valid":True,"plan_tier":snapshot["plan_tier"],"source":snapshot["source"],"confidence":snapshot["confidence"],"runtime_evaluation":"not_run"},indent=2))
        return 0
    except (OSError,json.JSONDecodeError,EntitlementError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
