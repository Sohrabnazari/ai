#!/usr/bin/env python3
"""Evaluate a local Claude subscription snapshot without dispatching work.

This is a deterministic policy evaluator. It does not inspect credentials,
environment variables, browser profiles, provider sessions, or live accounts.
"""
import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FABLE_MODEL_ALIASES = {"fable", "claude-fable-5-2"}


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
             usage_window=None, max_concurrent_sessions=0):
    return {
        "schema_version": "1.0.0",
        "decision": status,
        "provider": "claude-code",
        "plan_tier": tier or snapshot.get("plan_tier", "unknown"),
        "observed_plan_tier": snapshot.get("plan_tier", "unknown"),
        "requested_model": model_alias,
        "workload_band": workload_band,
        "effective_usage_window": usage_window,
        "reason_codes": [reason] if reason else [],
        "max_concurrent_sessions": max_concurrent_sessions,
        "subscription_only": True,
        "api_fallback_allowed": False,
        "external_provider_fallback_allowed": False,
    }


def evaluate(snapshot, model_alias, now, plan_catalog, policy):
    """Return eligible, needs_human, paused, or blocked; never dispatch."""
    if not isinstance(snapshot, dict) or not model_alias:
        return decision(snapshot if isinstance(snapshot, dict) else {}, model_alias,
                        "needs_human", "snapshot_or_model_missing")

    required = {
        "provider", "plan_tier", "auth_method", "api_key_env_present", "subscription_status", "authentication_state",
        "authentication_observed_at", "plan_evidence", "usage_evidence",
        "usage_state", "usage_observed_at", "available_model_aliases",
        "models_observed_at", "models_source", "ultra_verification",
    }
    if not required.issubset(snapshot):
        return decision(snapshot, model_alias, "needs_human", "snapshot_incomplete")

    if snapshot["provider"] != "claude-code":
        return decision(snapshot, model_alias, "blocked", "provider_not_supported")

    observed_tier = snapshot["plan_tier"]
    tier = plan_catalog.get("legacy_tier_aliases", {}).get(observed_tier, {}).get("canonical_tier", observed_tier)
    tier_facts = plan_catalog.get("tiers", {}).get(tier)
    if tier == "unknown" or tier_facts is None:
        return decision(snapshot, model_alias, "needs_human", "plan_tier_unknown", tier=tier)

    if snapshot["auth_method"] == "unknown":
        return decision(snapshot, model_alias, "needs_human", "authentication_unknown", tier=tier)
    if snapshot["auth_method"] != "claude_subscription":
        return decision(snapshot, model_alias, "blocked", "non_subscription_authentication", tier=tier)
    if snapshot["api_key_env_present"] is True:
        return decision(snapshot, model_alias, "blocked", "api_key_environment_present", tier=tier)
    if snapshot["api_key_env_present"] is not False:
        return decision(snapshot, model_alias, "needs_human", "api_key_environment_state_unknown", tier=tier)
    if snapshot["subscription_status"] in {"expired", "suspended"}:
        return decision(snapshot, model_alias, "blocked", "subscription_not_active", tier=tier)
    if snapshot["subscription_status"] not in {"active", "trial"}:
        return decision(snapshot, model_alias, "needs_human", "subscription_status_unknown", tier=tier)
    if snapshot["authentication_state"] != "verified":
        return decision(snapshot, model_alias, "needs_human", "authentication_state_not_verified", tier=tier)

    if tier in {"enterprise_seat", "enterprise_usage_based", "api_payg"}:
        return decision(snapshot, model_alias, "blocked", "separately_billed_plan_not_allowed", tier=tier)
    if tier_facts.get("claude_code_included") is False:
        return decision(snapshot, model_alias, "blocked", "plan_does_not_include_claude_code", tier=tier)
    if tier_facts.get("claude_code_included") is not True:
        return decision(snapshot, model_alias, "needs_human", "plan_entitlement_unknown", tier=tier)

    freshness = policy["freshness"]
    auth_age = timedelta(minutes=freshness["authentication_max_age_minutes"])
    plan_age = timedelta(hours=freshness["plan_max_age_hours"])
    model_age = timedelta(hours=freshness["capability_max_age_hours"])
    usage_age = timedelta(minutes=freshness["usage_max_age_minutes"])

    if not is_fresh(snapshot["authentication_observed_at"], now, auth_age):
        return decision(snapshot, model_alias, "needs_human", "authentication_evidence_stale_or_missing", tier=tier)
    plan_evidence = snapshot["plan_evidence"]
    if not isinstance(plan_evidence, dict) or plan_evidence.get("state") != "verified":
        return decision(snapshot, model_alias, "needs_human", "plan_evidence_unverified", tier=tier)
    if not is_fresh(plan_evidence.get("observed_at"), now, plan_age):
        return decision(snapshot, model_alias, "needs_human", "plan_evidence_stale", tier=tier)
    if tier in {"team_standard", "team_premium"} and plan_evidence.get("source") != "team_admin":
        return decision(snapshot, model_alias, "needs_human", "team_plan_requires_admin_evidence", tier=tier)

    # Validate provenance and freshness before trusting any usage state.
    # Estimates and token counts are never quota evidence.
    usage_state = snapshot["usage_state"]
    usage_evidence = snapshot["usage_evidence"]
    if not isinstance(usage_evidence, dict) or usage_evidence.get("confidence") != "authoritative":
        return decision(snapshot, model_alias, "needs_human", "usage_not_authoritative", tier=tier)
    if usage_evidence.get("capture_mode") not in {"provider_native", "admin_console"}:
        return decision(snapshot, model_alias, "needs_human", "usage_not_provider_native", tier=tier)
    if usage_evidence.get("source") not in {"claude_code_usage", "claude_settings_usage", "team_admin"}:
        return decision(snapshot, model_alias, "needs_human", "usage_source_not_authoritative", tier=tier)
    if not is_fresh(snapshot["usage_observed_at"], now, usage_age):
        return decision(snapshot, model_alias, "needs_human", "usage_evidence_stale_or_missing", tier=tier)
    if usage_state == "limit_reached":
        return decision(snapshot, model_alias, "paused", "authoritative_usage_limit_reached", tier=tier)
    if usage_state == "near_limit":
        return decision(snapshot, model_alias, "needs_human", "usage_near_limit", tier=tier)
    if usage_state != "available":
        return decision(snapshot, model_alias, "needs_human", "usage_unknown_or_unavailable", tier=tier)

    # Plan tier never proves access to a specific model. The installed runtime does.
    if snapshot["models_source"] != "claude_code_model":
        return decision(snapshot, model_alias, "needs_human", "model_evidence_source_unknown", tier=tier)
    if not is_fresh(snapshot["models_observed_at"], now, model_age):
        return decision(snapshot, model_alias, "needs_human", "model_evidence_stale_or_missing", tier=tier)
    aliases = snapshot["available_model_aliases"]
    if not isinstance(aliases, list) or model_alias not in aliases:
        return decision(snapshot, model_alias, "blocked", "requested_model_not_available", tier=tier)

    if model_alias in FABLE_MODEL_ALIASES:
        fable = tier_facts.get("fable_entitlement", "unknown")
        if fable == "not_included":
            return decision(snapshot, model_alias, "blocked", "feature_not_included_in_plan", tier=tier)
        if fable != "included_with_separate_weekly_limit":
            return decision(snapshot, model_alias, "needs_human", "separate_feature_entitlement_unverified", tier=tier)

        # Fable has a separate allowance. General account usage cannot stand in for it.
        fable_usage = snapshot.get("fable_usage")
        if not isinstance(fable_usage, dict):
            return decision(snapshot, model_alias, "needs_human", "fable_usage_evidence_missing", tier=tier)
        if set(fable_usage) != {"state", "observed_at", "evidence"} or fable_usage.get("state") not in {
            "available", "near_limit", "limit_reached", "unknown", "unavailable"
        }:
            return decision(snapshot, model_alias, "needs_human", "fable_usage_evidence_invalid", tier=tier)
        fable_evidence = fable_usage.get("evidence")
        if not isinstance(fable_evidence, dict) or set(fable_evidence) != {
            "confidence", "source", "capture_mode"
        }:
            return decision(snapshot, model_alias, "needs_human", "fable_usage_evidence_invalid", tier=tier)
        if fable_evidence.get("confidence") != "authoritative":
            return decision(snapshot, model_alias, "needs_human", "fable_usage_not_authoritative", tier=tier)
        if fable_evidence.get("capture_mode") not in {"provider_native", "admin_console"}:
            return decision(snapshot, model_alias, "needs_human", "fable_usage_not_provider_native", tier=tier)
        if fable_evidence.get("source") not in {"claude_code_usage", "claude_settings_usage", "team_admin"}:
            return decision(snapshot, model_alias, "needs_human", "fable_usage_source_not_authoritative", tier=tier)
        if not is_fresh(fable_usage.get("observed_at"), now, usage_age):
            return decision(snapshot, model_alias, "needs_human", "fable_usage_stale_or_missing", tier=tier)
        if fable_usage["state"] == "limit_reached":
            return decision(snapshot, model_alias, "paused", "authoritative_fable_usage_limit_reached", tier=tier)
        if fable_usage["state"] == "near_limit":
            return decision(snapshot, model_alias, "needs_human", "fable_usage_near_limit", tier=tier)
        if fable_usage["state"] != "available":
            return decision(snapshot, model_alias, "needs_human", "fable_usage_unknown_or_unavailable", tier=tier)

    usage_window = tier_facts.get("usage_window")
    if tier == "ultra" and snapshot["ultra_verification"] != "verified":
        usage_window = "five_hour_and_weekly"

    return decision(
        snapshot, model_alias, "eligible", None, tier=tier,
        workload_band=tier_facts.get("workload_band"),
        usage_window=usage_window,
        max_concurrent_sessions=plan_catalog.get("capacity_policy", {}).get("max_concurrent_sessions", 2),
    )


def main():
    parser = argparse.ArgumentParser(description="Evaluate a local Claude subscription entitlement snapshot.")
    parser.add_argument("--snapshot", required=True, help="Path to a private local JSON snapshot.")
    parser.add_argument("--model", required=True, help="Exact alias observed from Claude Code /model.")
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
    )
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
