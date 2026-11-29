#!/usr/bin/env python3
"""Evaluate request-level Claude entitlement without dispatching or scheduling work.

P8 owns account/plan evidence. P7 owns authoritative usage and recovery.
Phase 13 owns subscription-account capacity. This evaluator only decides
whether one requested model is supported by the local account snapshot.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "installer"))
import account


def load_json(path: Path):
    return account.load_json(Path(path))


def parse_time(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def is_fresh(value, now, max_age):
    observed = parse_time(value)
    if observed is None:
        return False
    age = now - observed
    return timedelta(minutes=-5) <= age <= max_age


def decision(snapshot, model_alias, status, reason, tier=None, workload_band=None,
             usage_window=None):
    snapshot = snapshot if isinstance(snapshot, dict) else {}
    return {
        "schema_version": "1.0.0",
        "snapshot_id": snapshot.get("snapshot_id") or "unknown",
        "decision": status,
        "provider": "claude-code",
        "plan_tier": tier or snapshot.get("plan_tier") or "unknown",
        "requested_model": model_alias if isinstance(model_alias, str) and model_alias else "unknown",
        "workload_band": workload_band,
        "effective_usage_window": usage_window,
        "reason_codes": [reason] if reason else ["eligible"],
        "decision_scope": "account_model_entitlement_only",
        "capacity_check_required": True,
        "capacity_authority": "phase13_subscription_account_capacity",
        "dispatch_authorized": False,
        "subscription_only": True,
        "api_fallback_allowed": False,
        "external_provider_fallback_allowed": False,
    }


def evaluate(snapshot, model_alias, now, plan_catalog, policy):
    """Return eligible, needs_human, paused, or blocked; never dispatch."""
    if not isinstance(snapshot, dict) or not isinstance(model_alias, str) or not model_alias.strip():
        return decision(snapshot, model_alias, "needs_human", "snapshot_or_model_missing")
    model_alias = model_alias.strip()
    if not isinstance(now, datetime) or now.tzinfo is None:
        return decision(snapshot, model_alias, "needs_human", "evaluation_time_invalid")

    try:
        account.validate_snapshot(snapshot, plan_catalog)
    except (account.AccountError, AttributeError, KeyError, TypeError, ValueError):
        return decision(snapshot, model_alias, "needs_human", "snapshot_invalid_or_incomplete")

    if snapshot["provider"] != "claude-code":
        return decision(snapshot, model_alias, "blocked", "provider_not_supported")
    tier = snapshot["plan_tier"]
    facts = plan_catalog.get("tiers", {}).get(tier)
    if tier == "unknown" or facts is None:
        return decision(snapshot, model_alias, "needs_human", "plan_tier_unknown", tier=tier)
    if facts.get("claude_code_included") is False:
        return decision(snapshot, model_alias, "blocked", "plan_tier_not_eligible", tier=tier)
    if facts.get("claude_code_included") is not True:
        return decision(snapshot, model_alias, "needs_human", "plan_entitlement_unknown", tier=tier)

    if tier in {"api_payg", "enterprise_seat", "enterprise_usage_based"}:
        return decision(snapshot, model_alias, "blocked", "separately_billed_plan_not_allowed", tier=tier)
    if snapshot["auth_method"] != "claude_subscription":
        return decision(snapshot, model_alias, "blocked", "non_subscription_authentication", tier=tier)
    if snapshot["api_key_env_present"] is True:
        return decision(snapshot, model_alias, "blocked", "api_key_environment_present", tier=tier)

    subscription = snapshot["subscription_status"]
    if subscription in {"expired", "suspended"}:
        return decision(snapshot, model_alias, "blocked", "subscription_inactive", tier=tier)
    if subscription not in {"active", "trial"}:
        return decision(snapshot, model_alias, "needs_human", "subscription_status_unknown", tier=tier)

    auth_state = snapshot["authentication_state"]
    if auth_state == "expired":
        return decision(snapshot, model_alias, "blocked", "authentication_expired", tier=tier)
    if auth_state != "verified":
        return decision(snapshot, model_alias, "needs_human", "authentication_not_verified", tier=tier)

    if not isinstance(policy, dict) or not isinstance(policy.get("freshness"), dict):
        return decision(snapshot, model_alias, "needs_human", "policy_invalid", tier=tier)
    freshness = policy["freshness"]
    try:
        auth_age = timedelta(minutes=freshness["authentication_max_age_minutes"])
        plan_age = timedelta(hours=freshness["plan_max_age_hours"])
        usage_age = timedelta(minutes=freshness["usage_max_age_minutes"])
        model_age = timedelta(hours=freshness["capability_max_age_hours"])
    except (KeyError, TypeError, ValueError):
        return decision(snapshot, model_alias, "needs_human", "policy_invalid", tier=tier)

    if not is_fresh(snapshot["authentication_observed_at"], now, auth_age):
        return decision(snapshot, model_alias, "needs_human", "authentication_evidence_stale_or_missing", tier=tier)

    plan = snapshot["plan_evidence"]
    if plan["state"] != "verified":
        return decision(snapshot, model_alias, "needs_human", "plan_evidence_unverified", tier=tier)
    if not is_fresh(plan["observed_at"], now, plan_age):
        return decision(snapshot, model_alias, "needs_human", "plan_evidence_stale_or_missing", tier=tier)
    if tier in {"team_standard", "team_premium", "enterprise_seat"} and plan["source"] != "team_admin":
        return decision(snapshot, model_alias, "needs_human", "team_plan_requires_admin_evidence", tier=tier)

    usage = snapshot["usage_evidence"]
    if usage["confidence"] != "authoritative":
        return decision(snapshot, model_alias, "needs_human", "usage_not_authoritative", tier=tier)
    if usage["source"] not in {"claude_code_usage", "claude_settings_usage", "team_admin"}:
        return decision(snapshot, model_alias, "needs_human", "usage_source_not_authoritative", tier=tier)
    if not is_fresh(snapshot["usage_observed_at"], now, usage_age):
        return decision(snapshot, model_alias, "needs_human", "usage_evidence_stale_or_missing", tier=tier)
    if snapshot["usage_state"] == "limit_reached":
        return decision(snapshot, model_alias, "paused", "authoritative_usage_limit_reached", tier=tier)
    if snapshot["usage_state"] == "near_limit":
        return decision(snapshot, model_alias, "needs_human", "usage_near_limit", tier=tier)
    if snapshot["usage_state"] != "available":
        return decision(snapshot, model_alias, "needs_human", "usage_unknown_or_unavailable", tier=tier)

    if snapshot["models_source"] != "claude_code_model":
        return decision(snapshot, model_alias, "needs_human", "model_evidence_source_unknown", tier=tier)
    if not is_fresh(snapshot["models_observed_at"], now, model_age):
        return decision(snapshot, model_alias, "needs_human", "model_evidence_stale_or_missing", tier=tier)
    if model_alias not in snapshot["available_model_aliases"]:
        return decision(snapshot, model_alias, "blocked", "requested_model_not_available", tier=tier)

    if model_alias == "fable":
        entitlement = facts.get("fable_entitlement", "unknown")
        if entitlement == "not_included":
            return decision(snapshot, model_alias, "blocked", "feature_not_included_in_plan", tier=tier)
        # The snapshot has no separate Fable weekly-usage observation. Never
        # infer its remaining allowance from the general Claude Code /usage signal.
        return decision(snapshot, model_alias, "needs_human", "feature_specific_usage_evidence_missing", tier=tier)

    usage_window = facts.get("usage_window")
    if tier == "ultra":
        usage_window = "weekly_only" if snapshot["ultra_verification"] == "verified" else "five_hour_and_weekly"

    return decision(
        snapshot, model_alias, "eligible", None, tier=tier,
        workload_band=facts.get("workload_band"), usage_window=usage_window,
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", required=True, type=Path, help="Path to a private local P8 account snapshot.")
    parser.add_argument("--model", required=True, help="Exact model alias observed from Claude Code /model.")
    parser.add_argument("--now", help="Timezone-aware ISO-8601 evaluation time; defaults to current UTC.")
    parser.add_argument("--catalog", type=Path, default=ROOT / "registry/claude-plan-entitlements.json")
    parser.add_argument("--policy", type=Path, default=ROOT / "registry/account-entitlement-routing-policy.json")
    args = parser.parse_args(argv)
    now = parse_time(args.now) if args.now else datetime.now(timezone.utc)
    if now is None:
        parser.error("--now must be a timezone-aware ISO-8601 timestamp")
    try:
        result = evaluate(
            load_json(args.snapshot), args.model, now,
            load_json(args.catalog), load_json(args.policy),
        )
    except (account.AccountError, OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["decision"] == "eligible" else 1


if __name__ == "__main__":
    raise SystemExit(main())
