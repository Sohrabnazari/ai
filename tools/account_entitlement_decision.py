#!/usr/bin/env python3
"""Evaluate a local Claude subscription snapshot without dispatching work.

This is a deterministic policy evaluator. It does not inspect credentials,
environment variables, browser profiles, provider sessions, or live accounts.
"""
import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "installer"))
import account as claude_account


def load_json(path):
    with Path(path).open(encoding="utf-8") as handle:
        return json.load(handle)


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
    return timedelta(0) <= age <= max_age


def decision(snapshot, model_alias, status, reason, tier=None, workload_band=None,
             usage_window=None, max_concurrent_sessions=0, role=None):
    return {
        "schema_version": "1.0.0",
        "decision": status,
        "provider": "claude-code",
        "plan_tier": tier or snapshot.get("plan_tier", "unknown"),
        "requested_model": model_alias,
        "requested_role": role,
        "workload_band": workload_band,
        "effective_usage_window": usage_window,
        "reason_codes": [reason] if reason else [],
        "max_concurrent_sessions": max_concurrent_sessions,
        "subscription_only": True,
        "api_fallback_allowed": False,
        "external_provider_fallback_allowed": False,
    }


def evaluate(snapshot, model_alias, now, plan_catalog, policy, role=None):
    """Return eligible, needs_human, paused, or blocked; never dispatch."""
    def decide(*args, **kwargs):
        kwargs["role"] = role
        return decision(*args, **kwargs)

    if not isinstance(snapshot, dict) or not model_alias:
        return decide(snapshot if isinstance(snapshot, dict) else {}, model_alias,
                        "needs_human", "snapshot_or_model_missing")

    required = {
        "provider", "plan_tier", "auth_method", "api_key_env_present",
        "subscription_status", "authentication_state", "authentication_observed_at",
        "plan_evidence", "usage_evidence",
        "usage_state", "usage_observed_at", "available_model_aliases",
        "models_observed_at", "models_source", "ultra_verification",
    }
    if not required.issubset(snapshot):
        return decide(snapshot, model_alias, "needs_human", "snapshot_incomplete")

    if snapshot["provider"] != "claude-code":
        return decide(snapshot, model_alias, "blocked", "provider_not_supported")

    role_models = {"advisor": "opus", "worker": "haiku"}
    if role is not None and role not in role_models:
        return decide(snapshot, model_alias, "blocked", "unsupported_agent_role")
    if role is not None and model_alias != role_models[role]:
        return decide(snapshot, model_alias, "blocked", "role_model_mismatch")

    tier = snapshot["plan_tier"]
    tier_facts = plan_catalog.get("tiers", {}).get(tier)
    if tier == "unknown" or tier_facts is None:
        return decide(snapshot, model_alias, "needs_human", "plan_tier_unknown", tier=tier)

    if snapshot["auth_method"] == "unknown":
        return decide(snapshot, model_alias, "needs_human", "authentication_unknown", tier=tier)
    if snapshot["auth_method"] != "claude_subscription":
        return decide(snapshot, model_alias, "blocked", "non_subscription_authentication", tier=tier)
    if snapshot["api_key_env_present"] is True:
        return decide(snapshot, model_alias, "blocked", "api_key_environment_present", tier=tier)
    if snapshot["api_key_env_present"] is not False:
        return decide(snapshot, model_alias, "needs_human", "api_key_environment_state_unknown", tier=tier)

    if tier in {"enterprise_seat", "enterprise_usage_based", "api_payg"}:
        return decide(snapshot, model_alias, "blocked", "separately_billed_plan_not_allowed", tier=tier)
    if tier_facts.get("claude_code_included") is False:
        return decide(snapshot, model_alias, "blocked", "plan_does_not_include_claude_code", tier=tier)
    if tier_facts.get("claude_code_included") is not True:
        return decide(snapshot, model_alias, "needs_human", "plan_entitlement_unknown", tier=tier)

    try:
        claude_account.validate_snapshot(snapshot, plan_catalog)
    except (claude_account.AccountError, KeyError, TypeError, ValueError):
        return decide(snapshot, model_alias, "needs_human", "snapshot_invalid", tier=tier)

    if snapshot["subscription_status"] in {"expired", "suspended"}:
        return decide(snapshot, model_alias, "blocked", "subscription_inactive", tier=tier)
    if snapshot["subscription_status"] == "unknown":
        return decide(snapshot, model_alias, "needs_human", "subscription_status_unknown", tier=tier)
    if snapshot["authentication_state"] != "verified":
        return decide(snapshot, model_alias, "needs_human", "authentication_state_unverified", tier=tier)

    freshness = policy["freshness"]
    auth_age = timedelta(minutes=freshness["authentication_max_age_minutes"])
    plan_age = timedelta(hours=freshness["plan_max_age_hours"])
    model_age = timedelta(hours=freshness["capability_max_age_hours"])
    usage_age = timedelta(minutes=freshness["usage_max_age_minutes"])

    if not is_fresh(snapshot["authentication_observed_at"], now, auth_age):
        return decide(snapshot, model_alias, "needs_human", "authentication_evidence_stale_or_missing", tier=tier)
    plan_evidence = snapshot["plan_evidence"]
    if not isinstance(plan_evidence, dict) or plan_evidence.get("state") != "verified":
        return decide(snapshot, model_alias, "needs_human", "plan_evidence_unverified", tier=tier)
    if not is_fresh(plan_evidence.get("observed_at"), now, plan_age):
        return decide(snapshot, model_alias, "needs_human", "plan_evidence_stale", tier=tier)

    # Validate provenance and freshness before trusting any usage state.
    # Estimates and token counts are never quota evidence.
    usage_state = snapshot["usage_state"]
    usage_evidence = snapshot["usage_evidence"]
    if not isinstance(usage_evidence, dict) or usage_evidence.get("confidence") != "authoritative":
        return decide(snapshot, model_alias, "needs_human", "usage_not_authoritative", tier=tier)
    if usage_evidence.get("source") not in {"claude_code_usage", "claude_settings_usage", "team_admin"}:
        return decide(snapshot, model_alias, "needs_human", "usage_source_not_authoritative", tier=tier)
    if not is_fresh(snapshot["usage_observed_at"], now, usage_age):
        return decide(snapshot, model_alias, "needs_human", "usage_evidence_stale_or_missing", tier=tier)
    if usage_state == "limit_reached":
        return decide(snapshot, model_alias, "paused", "authoritative_usage_limit_reached", tier=tier)
    if usage_state == "near_limit":
        return decide(snapshot, model_alias, "needs_human", "usage_near_limit", tier=tier)
    if usage_state != "available":
        return decide(snapshot, model_alias, "needs_human", "usage_unknown_or_unavailable", tier=tier)

    # Plan tier never proves access to a specific model. The installed runtime does.
    if snapshot["models_source"] != "claude_code_model":
        return decide(snapshot, model_alias, "needs_human", "model_evidence_source_unknown", tier=tier)
    if not is_fresh(snapshot["models_observed_at"], now, model_age):
        return decide(snapshot, model_alias, "needs_human", "model_evidence_stale_or_missing", tier=tier)
    aliases = snapshot["available_model_aliases"]
    if not isinstance(aliases, list) or model_alias not in aliases:
        return decide(snapshot, model_alias, "blocked", "requested_model_not_available", tier=tier)

    if model_alias == "fable":
        fable = tier_facts.get("fable_entitlement", "unknown")
        if fable == "not_included":
            return decide(snapshot, model_alias, "blocked", "feature_not_included_in_plan", tier=tier)
        if fable in {"usage_credits_only", "unknown"}:
            return decide(snapshot, model_alias, "needs_human", "separate_feature_entitlement_unverified", tier=tier)

    usage_window = tier_facts.get("usage_window")
    if tier == "ultra" and snapshot["ultra_verification"] != "verified":
        usage_window = "five_hour_and_weekly"

    return decide(
        snapshot, model_alias, "eligible", None, tier=tier,
        workload_band=tier_facts.get("workload_band"),
        usage_window=usage_window,
        max_concurrent_sessions=plan_catalog.get("capacity_policy", {}).get("max_concurrent_sessions", 2),
    )


def main():
    parser = argparse.ArgumentParser(description="Evaluate a local Claude subscription entitlement snapshot.")
    parser.add_argument("--snapshot", required=True, help="Path to a private local JSON snapshot.")
    parser.add_argument("--model", required=True, help="Exact alias observed from Claude Code /model.")
    parser.add_argument("--role", required=True, choices=["advisor", "worker"],
                        help="advisor requires Opus; worker requires Haiku. No silent model downgrade.")
    parser.add_argument("--now", help="UTC ISO-8601 evaluation time; defaults to the current UTC time.")
    parser.add_argument("--catalog", default=str(ROOT / "registry/claude-plan-entitlements.json"))
    parser.add_argument("--policy", default=str(ROOT / "registry/account-entitlement-routing-policy.json"))
    args = parser.parse_args()

    now = parse_time(args.now) if args.now else datetime.now(timezone.utc)
    if now is None:
        parser.error("--now must be a timezone-aware ISO-8601 timestamp")
    result = evaluate(
        load_json(args.snapshot),
        args.model,
        now,
        load_json(args.catalog),
        load_json(args.policy),
        role=args.role,
    )
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
