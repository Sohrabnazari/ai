#!/usr/bin/env python3
"""Evaluate a local Claude subscription snapshot before dispatch.

The evaluator is deterministic and does not dispatch work. It reuses the P8
snapshot validator and entitlement recommender, then applies an exact requested
model gate. It never inspects credentials, browser state, provider sessions,
or live account endpoints.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "installer"))
import account as account_evidence  # noqa: E402


AUTHORITATIVE_USAGE_SOURCES = {
    "claude_code_usage",
    "claude_settings_usage",
    "team_admin",
}
TEAM_TIERS = {"team_standard", "team_premium"}
SEPARATELY_BILLED_TIERS = {
    "api_payg",
    "enterprise_usage_based",
    "enterprise_seat",
}


def make_decision(snapshot, model_alias, status, reason_code=None, *,
                  workload_band=None, task_classes=None,
                  long_running_tasks_allowed=False, usage_window=None,
                  max_concurrent_sessions=0):
    tier = snapshot.get("plan_tier", "unknown") if isinstance(snapshot, dict) else "unknown"
    if not isinstance(tier, str) or not tier:
        tier = "unknown"
    requested_model = model_alias if isinstance(model_alias, str) and model_alias else "unknown"
    return {
        "schema_version": "1.0.0",
        "decision": status,
        "provider": "claude-code",
        "plan_tier": tier,
        "requested_model": requested_model,
        "workload_band": workload_band,
        "task_classes": task_classes or [],
        "long_running_tasks_allowed": bool(long_running_tasks_allowed),
        "effective_usage_window": usage_window,
        "reason_codes": [reason_code] if reason_code else [],
        "max_concurrent_sessions": max_concurrent_sessions,
        "subscription_only": True,
        "api_fallback_allowed": False,
        "external_provider_fallback_allowed": False,
    }


def is_fresh(value, now, max_age):
    try:
        observed = account_evidence.parse_time(value)
    except account_evidence.AccountError:
        return False
    age = now - observed
    return timedelta(minutes=-5) <= age <= max_age


def safe_policy(policy, plan_catalog):
    selection = policy.get("selection", {}) if isinstance(policy, dict) else {}
    eligibility = policy.get("eligibility", {}) if isinstance(policy, dict) else {}
    freshness = policy.get("freshness", {}) if isinstance(policy, dict) else {}
    capacity = plan_catalog.get("capacity_policy", {}) if isinstance(plan_catalog, dict) else {}

    required_false = (
        selection.get("allow_quota_pooling") is False
        and selection.get("allow_subscription_identity_switching") is False
        and selection.get("allow_automatic_account_rotation") is False
        and selection.get("allow_automatic_plan_upgrade") is False
        and selection.get("allow_api_fallback") is False
        and selection.get("plan_tier_numeric_ranking") is False
        and capacity.get("tier_may_raise_concurrency") is False
        and capacity.get("api_billing_fallback_allowed") is False
        and capacity.get("external_provider_fallback_allowed") is False
    )
    required_true = (
        eligibility.get("require_authenticated_account") is True
        and eligibility.get("require_model_access_capability_available") is True
        and eligibility.get("require_active_plan_for_subscription_billing") is True
        and eligibility.get("estimated_usage_is_authoritative_quota") is False
        and capacity.get("tier_may_select_workload_band") is True
        and capacity.get("actual_usage_gate_required_before_each_run") is True
        and capacity.get("model_must_be_confirmed_by_runtime") is True
    )
    freshness_valid = all(
        isinstance(freshness.get(key), int)
        and not isinstance(freshness.get(key), bool)
        and freshness[key] > 0
        for key in (
            "authentication_max_age_minutes",
            "plan_max_age_hours",
            "capability_max_age_hours",
            "usage_max_age_minutes",
        )
    )
    concurrency = capacity.get("max_concurrent_sessions")
    concurrency_valid = (
        isinstance(concurrency, int)
        and not isinstance(concurrency, bool)
        and 1 <= concurrency <= 2
    )
    return required_false and required_true and freshness_valid and concurrency_valid


def reason_code_for(message):
    mappings = (
        ("Claude Code is not included", "plan_does_not_include_claude_code"),
        ("subscription-only", "non_subscription_authentication"),
        ("ANTHROPIC_API_KEY is present", "api_key_environment_present"),
        ("expired or suspended", "subscription_inactive"),
        ("Subscription status is unknown", "subscription_status_unknown"),
        ("authentication is not verified", "authentication_not_verified"),
        ("Authentication evidence is stale", "authentication_evidence_stale"),
        ("Plan tier is unknown or unverified", "plan_evidence_unverified"),
        ("Plan evidence is stale", "plan_evidence_stale"),
        ("Current usage is not authoritatively available", "usage_not_authoritative"),
        ("Usage observation timestamp is missing", "usage_observation_missing"),
        ("Usage evidence is stale", "usage_evidence_stale"),
        ("Model availability has not been verified", "model_evidence_unverified"),
        ("Model availability evidence is stale", "model_evidence_stale"),
        ("No supported Claude Code model alias", "model_alias_unavailable"),
        ("Organization seat entitlement requires", "organization_admin_evidence_required"),
    )
    for fragment, code in mappings:
        if fragment in message:
            return code
    return "account_evidence_not_eligible"


def evaluate(snapshot, model_alias, now, plan_catalog, policy):
    """Return an eligibility decision; never start a model session or dispatch."""
    if not isinstance(snapshot, dict) or not isinstance(model_alias, str) or not model_alias:
        return make_decision(snapshot, model_alias, "needs_human", "snapshot_or_model_missing")
    if not isinstance(now, datetime) or now.tzinfo is None:
        return make_decision(snapshot, model_alias, "needs_human", "evaluation_time_invalid")
    now = now.astimezone(timezone.utc)

    try:
        account_evidence.validate_snapshot(snapshot, plan_catalog)
    except (account_evidence.AccountError, TypeError, KeyError):
        return make_decision(snapshot, model_alias, "needs_human", "snapshot_invalid")

    if snapshot.get("provider") != "claude-code":
        return make_decision(snapshot, model_alias, "blocked", "provider_not_supported")
    if not safe_policy(policy, plan_catalog):
        return make_decision(snapshot, model_alias, "blocked", "unsafe_policy_configuration")

    tier = snapshot["plan_tier"]
    tier_facts = plan_catalog.get("tiers", {}).get(tier)
    if tier == "unknown" or not isinstance(tier_facts, dict):
        return make_decision(snapshot, model_alias, "needs_human", "plan_tier_unknown")
    if tier in SEPARATELY_BILLED_TIERS or tier_facts.get("claude_code_included") is False:
        return make_decision(snapshot, model_alias, "blocked", "plan_not_included_in_subscription_route")

    auth_method = snapshot["auth_method"]
    if auth_method == "unknown":
        return make_decision(snapshot, model_alias, "needs_human", "authentication_unknown")
    if auth_method != "claude_subscription":
        return make_decision(snapshot, model_alias, "blocked", "non_subscription_authentication")
    if snapshot["api_key_env_present"] is True:
        return make_decision(snapshot, model_alias, "blocked", "api_key_environment_present")
    if snapshot["api_key_env_present"] is not False:
        return make_decision(snapshot, model_alias, "needs_human", "api_key_environment_state_unknown")

    subscription_status = snapshot["subscription_status"]
    if subscription_status in {"expired", "suspended"}:
        return make_decision(snapshot, model_alias, "blocked", "subscription_inactive")
    if subscription_status not in {"active", "trial"}:
        return make_decision(snapshot, model_alias, "needs_human", "subscription_status_unknown")

    freshness = policy["freshness"]
    auth_age = timedelta(minutes=freshness["authentication_max_age_minutes"])
    plan_age = timedelta(hours=freshness["plan_max_age_hours"])
    usage_age = timedelta(minutes=freshness["usage_max_age_minutes"])
    model_age = timedelta(hours=freshness["capability_max_age_hours"])

    if snapshot["authentication_state"] != "verified":
        return make_decision(snapshot, model_alias, "needs_human", "authentication_not_verified")
    if not is_fresh(snapshot["authentication_observed_at"], now, auth_age):
        return make_decision(snapshot, model_alias, "needs_human", "authentication_evidence_stale")

    plan_evidence = snapshot["plan_evidence"]
    if plan_evidence["state"] != "verified":
        return make_decision(snapshot, model_alias, "needs_human", "plan_evidence_unverified")
    if not is_fresh(plan_evidence["observed_at"], now, plan_age):
        return make_decision(snapshot, model_alias, "needs_human", "plan_evidence_stale")
    if tier in TEAM_TIERS and plan_evidence["source"] != "team_admin":
        return make_decision(snapshot, model_alias, "needs_human", "organization_admin_evidence_required")

    usage_evidence = snapshot["usage_evidence"]
    if usage_evidence["confidence"] != "authoritative" or usage_evidence["source"] not in AUTHORITATIVE_USAGE_SOURCES:
        return make_decision(snapshot, model_alias, "needs_human", "usage_not_authoritative")
    if not is_fresh(snapshot["usage_observed_at"], now, usage_age):
        return make_decision(snapshot, model_alias, "needs_human", "usage_evidence_stale")
    if snapshot["usage_state"] == "limit_reached":
        return make_decision(snapshot, model_alias, "paused", "authoritative_usage_limit_reached")
    if snapshot["usage_state"] == "near_limit":
        return make_decision(snapshot, model_alias, "needs_human", "usage_near_limit")
    if snapshot["usage_state"] != "available":
        return make_decision(snapshot, model_alias, "needs_human", "usage_unknown_or_unavailable")

    if snapshot["models_source"] != "claude_code_model":
        return make_decision(snapshot, model_alias, "needs_human", "model_evidence_source_unknown")
    if not is_fresh(snapshot["models_observed_at"], now, model_age):
        return make_decision(snapshot, model_alias, "needs_human", "model_evidence_stale")
    if model_alias not in snapshot["available_model_aliases"]:
        return make_decision(snapshot, model_alias, "blocked", "requested_model_not_available")

    # Fable has a separate allowance not represented in the current P8 usage
    # snapshot. A plan/model match alone must not authorize it.
    if model_alias == "fable":
        if tier_facts.get("fable_entitlement") == "not_included":
            return make_decision(snapshot, model_alias, "blocked", "feature_not_included_in_plan")
        return make_decision(snapshot, model_alias, "needs_human", "separate_feature_usage_unverified")

    recommendation = account_evidence.recommend(snapshot, plan_catalog, now)
    if recommendation["status"] == "blocked":
        return make_decision(
            snapshot, model_alias, "blocked", reason_code_for(recommendation["reason"])
        )
    if recommendation["status"] != "eligible":
        return make_decision(
            snapshot, model_alias, "needs_human", reason_code_for(recommendation["reason"])
        )

    usage_window = tier_facts.get("usage_window")
    if tier == "ultra":
        usage_window = "weekly_only" if snapshot["ultra_verification"] == "verified" else "five_hour_and_weekly"
    capacity = plan_catalog["capacity_policy"]
    max_sessions = min(2, capacity["max_concurrent_sessions"], recommendation["max_concurrent_sessions"])
    if max_sessions < 1:
        return make_decision(snapshot, model_alias, "blocked", "no_safe_session_capacity")

    return make_decision(
        snapshot,
        model_alias,
        "eligible",
        workload_band=recommendation["workload_band"],
        task_classes=recommendation["eligible_task_classes"],
        long_running_tasks_allowed="long_running" in recommendation["eligible_task_classes"],
        usage_window=usage_window,
        max_concurrent_sessions=max_sessions,
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", required=True, help="Path to a private local account snapshot.")
    parser.add_argument("--model", required=True, help="Exact alias observed from Claude Code /model.")
    parser.add_argument("--now", help="Timezone-aware ISO-8601 evaluation time; defaults to UTC now.")
    parser.add_argument("--catalog", default=str(ROOT / "registry/claude-plan-entitlements.json"))
    parser.add_argument("--policy", default=str(ROOT / "registry/account-entitlement-routing-policy.json"))
    args = parser.parse_args(argv)

    try:
        now = account_evidence.parse_time(args.now) if args.now else datetime.now(timezone.utc)
        result = evaluate(
            account_evidence.load_json(Path(args.snapshot).expanduser()),
            args.model,
            now,
            account_evidence.load_json(Path(args.catalog)),
            account_evidence.load_json(Path(args.policy)),
        )
    except (account_evidence.AccountError, OSError, json.JSONDecodeError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2

    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["decision"] == "eligible" else 1


if __name__ == "__main__":
    raise SystemExit(main())
