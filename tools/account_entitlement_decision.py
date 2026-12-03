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
    return timedelta(0) <= age <= max_age


def decision(snapshot, model_alias, status, reason, tier=None, workload_band=None,
             usage_window=None, role=None):
    snapshot = snapshot if isinstance(snapshot, dict) else {}
    return {
        "schema_version": "1.0.0",
        "snapshot_id": snapshot.get("snapshot_id") or "unknown",
        "decision": status,
        "provider": "claude-code",
        "plan_tier": tier or snapshot.get("plan_tier") or "unknown",
        "requested_model": model_alias.strip() if isinstance(model_alias, str) and model_alias.strip() else "unknown",
        "requested_role": role if isinstance(role, str) and role in {"advisor", "worker"} else None,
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


def evaluate(snapshot, model_alias, now, plan_catalog, policy, role=None):
    """Return eligible, needs_human, paused, or blocked; never dispatch."""
    def decide(*args, **kwargs):
        kwargs["role"] = role
        return decision(*args, **kwargs)

    if not isinstance(snapshot, dict) or not isinstance(model_alias, str) or not model_alias.strip():
        return decide(snapshot, model_alias, "needs_human", "snapshot_or_model_missing")
    if not isinstance(now, datetime) or now.tzinfo is None:
        return decide(snapshot, model_alias, "needs_human", "evaluation_time_invalid")

    try:
        account.validate_snapshot(snapshot, plan_catalog)
    except (account.AccountError, AttributeError, KeyError, TypeError, ValueError):
        return decide(snapshot, model_alias, "needs_human", "snapshot_invalid_or_incomplete")

    model_alias = model_alias.strip()
    if not isinstance(policy, dict):
        return decide(snapshot, model_alias, "needs_human", "policy_invalid")
    if snapshot["provider"] != "claude-code":
        return decide(snapshot, model_alias, "blocked", "provider_not_supported")
    if role is not None:
        if not isinstance(role, str):
            return decide(snapshot, model_alias, "blocked", "unsupported_agent_role")
        role_models = policy.get("agent_role_model_requirements")
        if not isinstance(role_models, dict) or policy.get("allow_role_model_downgrade") is not False:
            return decide(snapshot, model_alias, "needs_human", "role_policy_invalid")
        if role not in role_models:
            return decide(snapshot, model_alias, "blocked", "unsupported_agent_role")
        expected_model = role_models[role]
        if not isinstance(expected_model, str) or not expected_model:
            return decide(snapshot, model_alias, "needs_human", "role_policy_invalid")
        if model_alias != expected_model:
            return decide(snapshot, model_alias, "blocked", "role_model_mismatch")
    tier = snapshot["plan_tier"]
    facts = plan_catalog.get("tiers", {}).get(tier)
    if tier == "unknown" or facts is None:
        return decide(snapshot, model_alias, "needs_human", "plan_tier_unknown", tier=tier)
    if facts.get("claude_code_included") is False:
        return decide(snapshot, model_alias, "blocked", "plan_tier_not_eligible", tier=tier)
    if facts.get("claude_code_included") is not True:
        return decide(snapshot, model_alias, "needs_human", "plan_entitlement_unknown", tier=tier)

    if tier in {"enterprise_seat", "api_payg", "enterprise_usage_based"}:
        return decide(snapshot, model_alias, "blocked", "separately_billed_plan_not_allowed", tier=tier)
    if snapshot["auth_method"] == "unknown":
        return decide(snapshot, model_alias, "needs_human", "authentication_method_unknown", tier=tier)
    if snapshot["auth_method"] != "claude_subscription":
        return decide(snapshot, model_alias, "blocked", "non_subscription_authentication", tier=tier)
    if snapshot["api_key_env_present"] is True:
        return decide(snapshot, model_alias, "blocked", "api_key_environment_present", tier=tier)

    subscription = snapshot["subscription_status"]
    if subscription in {"expired", "suspended"}:
        return decide(snapshot, model_alias, "blocked", "subscription_inactive", tier=tier)
    if subscription not in {"active", "trial"}:
        return decide(snapshot, model_alias, "needs_human", "subscription_status_unknown", tier=tier)

    auth_state = snapshot["authentication_state"]
    if auth_state == "expired":
        return decide(snapshot, model_alias, "blocked", "authentication_expired", tier=tier)
    if auth_state != "verified":
        return decide(snapshot, model_alias, "needs_human", "authentication_not_verified", tier=tier)

    freshness = policy.get("freshness", {})
    try:
        auth_age = timedelta(minutes=freshness["authentication_max_age_minutes"])
        plan_age = timedelta(hours=freshness["plan_max_age_hours"])
        usage_age = timedelta(minutes=freshness["usage_max_age_minutes"])
        model_age = timedelta(hours=freshness["capability_max_age_hours"])
    except (KeyError, TypeError, ValueError):
        return decide(snapshot, model_alias, "needs_human", "policy_invalid", tier=tier)

    if not is_fresh(snapshot["authentication_observed_at"], now, auth_age):
        return decide(snapshot, model_alias, "needs_human", "authentication_evidence_stale_or_missing", tier=tier)

    plan = snapshot["plan_evidence"]
    if plan["state"] != "verified":
        return decide(snapshot, model_alias, "needs_human", "plan_evidence_unverified", tier=tier)
    if not is_fresh(plan["observed_at"], now, plan_age):
        return decide(snapshot, model_alias, "needs_human", "plan_evidence_stale_or_missing", tier=tier)
    if tier in {"team_standard", "team_premium", "enterprise_seat"} and plan["source"] != "team_admin":
        return decide(snapshot, model_alias, "needs_human", "team_plan_requires_admin_evidence", tier=tier)

    usage = snapshot["usage_evidence"]
    if usage["confidence"] != "authoritative":
        return decide(snapshot, model_alias, "needs_human", "usage_not_authoritative", tier=tier)
    if usage["source"] not in {"claude_code_usage", "claude_settings_usage", "team_admin"}:
        return decide(snapshot, model_alias, "needs_human", "usage_source_not_authoritative", tier=tier)
    if not is_fresh(snapshot["usage_observed_at"], now, usage_age):
        return decide(snapshot, model_alias, "needs_human", "usage_evidence_stale_or_missing", tier=tier)
    if snapshot["usage_state"] == "limit_reached":
        return decide(snapshot, model_alias, "paused", "authoritative_usage_limit_reached", tier=tier)
    if snapshot["usage_state"] == "near_limit":
        return decide(snapshot, model_alias, "needs_human", "usage_near_limit", tier=tier)
    if snapshot["usage_state"] != "available":
        return decide(snapshot, model_alias, "needs_human", "usage_unknown_or_unavailable", tier=tier)

    if snapshot["models_source"] != "claude_code_model":
        return decide(snapshot, model_alias, "needs_human", "model_evidence_source_unknown", tier=tier)
    if not is_fresh(snapshot["models_observed_at"], now, model_age):
        return decide(snapshot, model_alias, "needs_human", "model_evidence_stale_or_missing", tier=tier)
    if model_alias not in snapshot["available_model_aliases"]:
        return decide(snapshot, model_alias, "blocked", "requested_model_not_available", tier=tier)

    if model_alias == "fable":
        return decide(snapshot, model_alias, "blocked", "fable_5_2_exact_alias_required", tier=tier)

    if model_alias == "claude-fable-5-2":
        entitlement = facts.get("fable_entitlement", "unknown")
        evidence = snapshot.get("feature_usage_evidence", {}).get("fable")
        if not isinstance(evidence, dict):
            return decide(snapshot, model_alias, "needs_human", "feature_specific_usage_evidence_missing", tier=tier)
        cli_version = snapshot.get("cli_version")
        if not cli_version:
            return decide(snapshot, model_alias, "needs_human", "cli_version_evidence_missing", tier=tier)
        if tuple(int(part) for part in cli_version.split(".")) < (2, 1, 321):
            return decide(snapshot, model_alias, "blocked", "minimum_cli_version_not_met", tier=tier)
        if evidence.get("confidence") != "authoritative":
            return decide(snapshot, model_alias, "needs_human", "feature_specific_usage_not_authoritative", tier=tier)
        if evidence.get("source") not in {"claude_code_usage", "claude_settings_usage", "team_admin"} or evidence.get("capture_mode") not in {"provider_native", "admin_console"}:
            return decide(snapshot, model_alias, "needs_human", "feature_specific_usage_source_not_authoritative", tier=tier)
        if not is_fresh(evidence.get("observed_at"), now, usage_age):
            return decide(snapshot, model_alias, "needs_human", "feature_specific_usage_evidence_stale_or_missing", tier=tier)
        feature_state = evidence.get("state")
        if feature_state == "limit_reached":
            return decide(snapshot, model_alias, "paused", "feature_specific_usage_limit_reached", tier=tier)
        if feature_state == "near_limit":
            return decide(snapshot, model_alias, "needs_human", "feature_specific_usage_near_limit", tier=tier)
        if feature_state != "available":
            return decide(snapshot, model_alias, "needs_human", "feature_specific_usage_unknown_or_unavailable", tier=tier)

        billing_mode = evidence.get("billing_mode")
        if entitlement == "included_with_separate_weekly_limit":
            if billing_mode != "included_weekly_limit":
                return decide(snapshot, model_alias, "needs_human", "feature_usage_billing_mode_mismatch", tier=tier)
            usage_window = "fable_separate_weekly"
        elif entitlement == "usage_credits_only" or (tier == "team_standard" and entitlement == "not_included"):
            if billing_mode != "usage_credits":
                return decide(snapshot, model_alias, "blocked", "feature_not_included_in_plan", tier=tier)
            if evidence.get("usage_credits_enabled") is not True:
                return decide(snapshot, model_alias, "blocked", "usage_credits_not_enabled", tier=tier)
            if evidence.get("usage_credits_approved") is not True:
                return decide(snapshot, model_alias, "needs_human", "usage_credits_approval_required", tier=tier)
            usage_window = "fable_usage_credits"
        elif entitlement == "unknown":
            return decide(snapshot, model_alias, "needs_human", "feature_entitlement_unknown", tier=tier)
        else:
            return decide(snapshot, model_alias, "blocked", "feature_not_included_in_plan", tier=tier)

        return decide(
            snapshot, model_alias, "eligible", None, tier=tier,
            workload_band=facts.get("workload_band"), usage_window=usage_window,
        )

    usage_window = facts.get("usage_window")
    if tier == "ultra":
        usage_window = "weekly_only" if snapshot["ultra_verification"] == "verified" else "five_hour_and_weekly"

    return decide(
        snapshot, model_alias, "eligible", None, tier=tier,
        workload_band=facts.get("workload_band"), usage_window=usage_window,
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", required=True, type=Path, help="Path to a private local P8 account snapshot.")
    parser.add_argument("--model", required=True, help="Exact model alias observed from Claude Code /model.")
    parser.add_argument("--role", choices=["advisor", "worker"], help="Optional role constraint: advisor requires Opus; worker requires Haiku.")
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
            load_json(args.catalog), load_json(args.policy), role=args.role,
        )
    except (account.AccountError, OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["decision"] == "eligible" else 1


if __name__ == "__main__":
    raise SystemExit(main())
