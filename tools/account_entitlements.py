#!/usr/bin/env python3
"""Validate account entitlement contracts and evaluate privacy-safe eligibility.

This distribution tool never logs in, reads credentials/browser profiles, calls provider
account APIs, or exports account identities. Live account discovery belongs in the Hub.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_KEYS = {
    "email", "username", "user_id", "account_id", "customer_id", "access_token",
    "refresh_token", "oauth_token", "cookie", "session_cookie", "api_key",
    "secret", "password", "billing_address", "payment_method"
}
SECRET_VALUE = re.compile(r"(sk-ant-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{12,})")
EMAIL_VALUE = re.compile(r"(?i)\b[^\s@]+@[^\s@]+\.[^\s@]+\b")
MAX_AUTH_AGE = timedelta(minutes=60)
MAX_PLAN_AGE = timedelta(days=7)
MAX_CAPABILITY_AGE = timedelta(hours=24)
MAX_USAGE_AGE = timedelta(minutes=15)


def load(path):
    with (ROOT / path).open(encoding="utf-8") as handle:
        return json.load(handle)


def require(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)


def parse_time(value, field):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise SystemExit("FAIL: invalid timestamp for " + field) from exc
    require(parsed.tzinfo is not None, field + " must include a timezone")
    return parsed.astimezone(timezone.utc)


def walk_private_data(value, path="$"):
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", str(key)).lower().replace("-", "_")
            require(normalized not in FORBIDDEN_KEYS, "sensitive field is forbidden: " + path + "." + key)
            yield from walk_private_data(child, path + "." + key)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk_private_data(child, path + "[" + str(index) + "]")
    elif isinstance(value, str):
        require(not SECRET_VALUE.search(value), "credential-like value is forbidden at " + path)
        require(not EMAIL_VALUE.search(value), "personal email value is forbidden at " + path)


def validate_snapshot(snapshot):
    required = {"schema_version", "snapshot_id", "account_ref", "provider", "captured_at", "account_state", "authentication", "billing_mode", "plan", "capabilities", "source"}
    require(set(snapshot) == required | ({"usage"} if "usage" in snapshot else set()), "snapshot fields do not match the contract")
    require(snapshot.get("schema_version") == "1.0.0", "unsupported snapshot version")
    require(isinstance(snapshot.get("snapshot_id"), str) and snapshot["snapshot_id"], "snapshot_id is required")
    parse_time(snapshot.get("captured_at"), "captured_at")
    require(isinstance(snapshot.get("source"), str) and 1 <= len(snapshot["source"]) <= 160, "source provenance is required")
    require(re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", snapshot.get("account_ref", "")) is not None,
            "account_ref must be an opaque local alias")
    require(snapshot.get("provider") in {"claude_code", "openai", "openai_codex", "xai", "google", "cursor", "other"},
            "invalid provider")
    require(snapshot.get("account_state") in {"available", "unavailable", "unknown"}, "invalid account state")
    require(snapshot.get("billing_mode") in {"subscription", "api", "managed_workspace", "local", "unknown"},
            "invalid billing mode")
    auth = snapshot.get("authentication", {})
    require(auth.get("state") in {"authenticated", "not_authenticated", "expired", "unknown"},
            "invalid authentication state")
    require(auth.get("method") in {"native_subscription", "provider_api", "managed_workspace", "local_runtime", "unknown"},
            "invalid authentication method")
    require(auth.get("confidence") in {"authoritative", "observed", "operator_asserted", "unknown"},
            "invalid authentication confidence")
    require(set(auth) <= {"state", "method", "confidence", "verified_at"}, "unexpected authentication fields")
    if auth.get("verified_at"):
        parse_time(auth["verified_at"], "authentication.verified_at")
    plan = snapshot.get("plan", {})
    require(plan.get("tier") in {"free", "paid", "plus", "pro", "max", "team", "business",
                                 "enterprise", "premium", "premium_plus", "ultra", "other", "unknown"},
            "invalid plan tier")
    require(plan.get("status") in {"active", "trial", "expired", "cancelled", "unknown"}, "invalid plan status")
    require(plan.get("evidence_source") in {"provider_account_api", "provider_cli", "operator_assertion", "manual_import", "unknown"},
            "invalid plan evidence source")
    require(plan.get("confidence") in {"authoritative", "observed", "operator_asserted", "unknown"},
            "invalid plan confidence")
    require(set(plan) <= {"tier", "label", "status", "evidence_source", "confidence", "verified_at", "expires_at"},
            "unexpected plan fields")
    if plan.get("verified_at"):
        parse_time(plan["verified_at"], "plan.verified_at")
    if plan.get("expires_at"):
        parse_time(plan["expires_at"], "plan.expires_at")
    expected_auth_method = {"subscription": "native_subscription", "api": "provider_api",
                            "managed_workspace": "managed_workspace", "local": "local_runtime"}
    if snapshot.get("billing_mode") in expected_auth_method:
        require(auth.get("method") == expected_auth_method[snapshot["billing_mode"]],
                "authentication method does not match billing mode")
    if snapshot.get("billing_mode") == "subscription":
        require(plan.get("status") in {"active", "trial", "unknown"},
                "inactive subscription cannot be considered eligible")
    capability_keys = {"model_access", "tool_access", "context_window", "parallel_sessions",
                       "usage_window", "priority_access", "api_access", "structured_output", "computer_use"}
    for capability in snapshot.get("capabilities", []):
        require(capability.get("key") in capability_keys, "invalid capability key")
        require(capability.get("state") in {"available", "unavailable", "unknown"}, "invalid capability state")
        require(capability.get("source") in {"provider_account_api", "provider_cli", "runtime_probe",
                                              "operator_assertion", "manual_import", "unknown"},
                "invalid capability source")
        require(capability.get("confidence") in {"authoritative", "observed", "operator_asserted", "unknown"},
                "invalid capability confidence")
        if capability.get("verified_at"):
            parse_time(capability["verified_at"], "capability.verified_at")
    usage = snapshot.get("usage", {})
    require(set(usage) <= {"state", "source", "confidence", "remaining_units", "reset_at", "verified_at"},
            "unexpected usage fields")
    if "remaining_units" in usage:
        require(isinstance(usage["remaining_units"], (int, float)) and usage["remaining_units"] >= 0,
                "remaining_units must be non-negative")
    if usage.get("reset_at"):
        parse_time(usage["reset_at"], "usage.reset_at")
    require(usage.get("state") in {"available", "near_limit", "limit_reached", "unknown", "unavailable"},
            "invalid usage state")
    require(usage.get("source") in {"provider_account_api", "provider_cli", "runtime_signal",
                                    "operator_assertion", "unknown"},
            "invalid usage source")
    require(usage.get("confidence") in {"authoritative", "observed", "operator_asserted", "unknown"},
            "invalid usage confidence")
    if usage.get("verified_at"):
        parse_time(usage["verified_at"], "usage.verified_at")
    if usage.get("confidence") != "authoritative":
        require(usage.get("state") not in {"available", "near_limit", "limit_reached"},
                "non-authoritative usage cannot claim a quota state")
    if usage.get("source") == "operator_assertion":
        require(usage.get("confidence") != "authoritative",
                "operator-transcribed usage cannot be marked authoritative")
    if usage.get("confidence") == "authoritative":
        require(usage.get("source") in {"provider_account_api", "provider_cli", "runtime_signal"},
                "authoritative usage must come from a provider-native or runtime source")
    for _ in walk_private_data(snapshot):
        pass


def _fresh(timestamp, max_age, now):
    if not timestamp:
        return False
    observed = parse_time(timestamp, "evidence timestamp")
    age = now - observed
    return timedelta(0) <= age <= max_age


def evaluate_subscription_eligibility(snapshot, requested_model, now):
    """Return a fail-closed decision without probing credentials or contacting providers."""
    if snapshot.get("account_state") != "available":
        return "ineligible_account_unavailable"
    auth = snapshot.get("authentication", {})
    if auth.get("state") != "authenticated" or auth.get("confidence") not in {"authoritative", "observed"}:
        return "ineligible_authentication_unverified"
    if not _fresh(auth.get("verified_at"), MAX_AUTH_AGE, now):
        return "needs_human_authentication_stale"
    if snapshot.get("billing_mode") != "subscription":
        return "ineligible_billing_mode"

    plan = snapshot.get("plan", {})
    if plan.get("status") not in {"active", "trial"} or plan.get("tier") in {None, "unknown"}:
        return "ineligible_subscription_status"
    if plan.get("confidence") not in {"authoritative", "observed", "operator_asserted"}:
        return "needs_human_plan_unverified"
    if not _fresh(plan.get("verified_at"), MAX_PLAN_AGE, now):
        return "needs_human_plan_stale"

    model_access = [
        item for item in snapshot.get("capabilities", [])
        if item.get("key") == "model_access" and item.get("value") == requested_model
    ]
    if not model_access:
        return "ineligible_model_not_verified"
    capability = model_access[0]
    if capability.get("state") != "available" or capability.get("confidence") not in {"authoritative", "observed"}:
        return "ineligible_model_not_verified"
    if not _fresh(capability.get("verified_at"), MAX_CAPABILITY_AGE, now):
        return "needs_human_capability_stale"

    usage = snapshot.get("usage", {})
    if usage.get("source") not in {"provider_account_api", "provider_cli", "runtime_signal"} or usage.get("confidence") != "authoritative" or usage.get("state") in {"unknown", "unavailable"}:
        return "needs_human_usage_unknown"
    if usage.get("state") == "near_limit":
        return "pause_or_human_usage_near_limit"
    if usage.get("state") == "limit_reached":
        return "pause_usage_limit_reached"
    if usage.get("state") != "available":
        return "needs_human_usage_unknown"
    if not _fresh(usage.get("verified_at"), MAX_USAGE_AGE, now):
        return "needs_human_usage_stale"

    # Plan tier is descriptive metadata; exact model access is proven by the capability record.
    return "eligible"


def evaluate_api_candidate(snapshot, requested_model, now):
    """Report an API account as an approval-gated candidate; never authorize its use."""
    if snapshot.get("account_state") != "available":
        return "ineligible_account_unavailable"
    auth = snapshot.get("authentication", {})
    if auth.get("state") != "authenticated" or auth.get("confidence") not in {"authoritative", "observed"}:
        return "ineligible_authentication_unverified"
    if not _fresh(auth.get("verified_at"), MAX_AUTH_AGE, now):
        return "needs_human_authentication_stale"
    if snapshot.get("billing_mode") != "api" or auth.get("method") != "provider_api":
        return "ineligible_billing_mode"
    matching = [item for item in snapshot.get("capabilities", [])
                if item.get("key") == "model_access" and item.get("value") == requested_model]
    if not matching or matching[0].get("state") != "available" or matching[0].get("confidence") not in {"authoritative", "observed"}:
        return "ineligible_model_not_verified"
    if not _fresh(matching[0].get("verified_at"), MAX_CAPABILITY_AGE, now):
        return "needs_human_capability_stale"
    usage = snapshot.get("usage", {})
    if usage.get("source") not in {"provider_account_api", "provider_cli", "runtime_signal"} or usage.get("confidence") != "authoritative" or usage.get("state") != "available" or not _fresh(usage.get("verified_at"), MAX_USAGE_AGE, now):
        return "needs_human_budget_review"
    return "api_candidate_requires_explicit_human_approval"


def select_accounts(snapshots, requested_model, now):
    """Prefer existing eligible subscriptions; expose API candidates without selecting them."""
    subscriptions, api_candidates, rejected = [], [], []
    for snapshot in snapshots:
        validate_snapshot(snapshot)
        if snapshot.get("billing_mode") == "api":
            decision = evaluate_api_candidate(snapshot, requested_model, now)
            if decision == "api_candidate_requires_explicit_human_approval":
                api_candidates.append(snapshot["account_ref"])
            else:
                rejected.append({"account_ref": snapshot.get("account_ref"), "decision": decision})
        else:
            decision = evaluate_subscription_eligibility(snapshot, requested_model, now)
            if decision == "eligible":
                subscriptions.append(snapshot["account_ref"])
            else:
                rejected.append({"account_ref": snapshot.get("account_ref"), "decision": decision})
    selected = subscriptions[0] if len(subscriptions) == 1 else None
    if len(subscriptions) == 1:
        state = "subscription_selected"
    elif len(subscriptions) > 1:
        state = "human_select_between_subscriptions"
    else:
        state = "no_eligible_subscription"
    return {
        "state": state,
        "selected_account_ref": selected,
        "eligible_subscription_candidates": subscriptions,
        "api_candidates_requiring_approval": api_candidates,
        "rejected_accounts": rejected,
        "automatic_rotation": False,
        "quota_pooling": False,
        "api_fallback_authorized": False
    }


def validate_policy(policy):
    require(policy["schema_version"] == "1.0.0", "unsupported policy version")
    discovery = policy["account_discovery"]
    require(discovery["plan_tier_alone_proves_model_access"] is False,
            "plan tier must not imply model access")
    require(discovery["require_runtime_model_capability_for_dispatch"] is True,
            "runtime model capability verification is mandatory")
    selection = policy["selection"]
    for key in ("allow_quota_pooling", "allow_subscription_identity_switching",
                "allow_automatic_account_rotation", "allow_automatic_plan_upgrade", "allow_api_fallback"):
        require(selection[key] is False, key + " must remain disabled")
    require(selection["prefer_existing_eligible_subscription_accounts"] is True,
            "existing eligible subscriptions should be preferred")
    require(selection["api_fallback_requires_explicit_human_approval"] is True,
            "API fallback requires human approval")
    require(selection["plan_tier_numeric_ranking"] is False,
            "plan tier must not be used as a numeric account ranking")
    require(selection["multiple_eligible_subscriptions_action"] == "human_select_without_automatic_rotation",
            "multiple eligible subscriptions require an explicit operator choice")
    require(selection["api_candidate_action"] == "list_for_human_approval_only",
            "API candidates must not be selected automatically")
    require(policy["privacy"]["public_repository_may_contain_real_account_snapshots"] is False,
            "real account snapshots must remain private")
    require(policy["freshness"]["authentication_max_age_minutes"] == 60 and
            policy["freshness"]["capability_max_age_hours"] == 24 and
            policy["freshness"]["plan_max_age_hours"] == 168 and
            policy["freshness"]["usage_max_age_minutes"] == 15,
            "evidence freshness windows must match the validator")


def main():
    policy = load("registry/account-entitlement-routing-policy.json")
    snapshot = load("tests/platform/fixtures/account-entitlement-snapshot.example.json")
    schema = load("schemas/account-entitlement-snapshot.schema.json")
    require(schema["$schema"].endswith("2020-12/schema"), "schema dialect must be Draft 2020-12")
    require(schema["additionalProperties"] is False, "snapshot schema must reject undeclared fields")
    validate_policy(policy)
    validate_snapshot(snapshot)
    decision = evaluate_subscription_eligibility(snapshot, "opus", datetime(2026, 11, 29, 12, 1, tzinfo=timezone.utc))
    require(decision == "needs_human_usage_unknown", "unknown account usage must require human review")
    print("PASS: account entitlement policy and synthetic snapshot")
    print("PASS: plan tier is not treated as model capability; account rotation and quota pooling are disabled")


if __name__ == "__main__":
    main()
