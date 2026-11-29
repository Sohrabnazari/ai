#!/usr/bin/env python3
"""Validate privacy-safe account entitlement policy and synthetic fixtures.

This tool never reads provider credentials, browser profiles, or live account state.
"""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_KEYS = {
    "email", "username", "user_id", "account_id", "customer_id", "access_token",
    "refresh_token", "oauth_token", "cookie", "session_cookie", "api_key",
    "secret", "password", "billing_address", "payment_method"
}


def load(path):
    with (ROOT / path).open(encoding="utf-8") as handle:
        return json.load(handle)


def require(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)


def walk_keys(value, path="$"):
    if isinstance(value, dict):
        for key, child in value.items():
            yield path, key
            yield from walk_keys(child, path + "." + key)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk_keys(child, path + "[" + str(index) + "]")


def validate_snapshot(snapshot):
    require(snapshot.get("schema_version") == "1.0.0", "unsupported snapshot version")
    require(re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", snapshot.get("account_ref", "")) is not None,
            "account_ref must be an opaque local alias")
    require(snapshot.get("account_state") in {"available", "unavailable", "unknown"},
            "invalid account state")
    auth = snapshot.get("authentication", {})
    require(auth.get("state") in {"authenticated", "not_authenticated", "expired", "unknown"},
            "invalid authentication state")
    plan = snapshot.get("plan", {})
    require(plan.get("tier") in {"free", "paid", "plus", "pro", "max", "team", "business",
                                 "enterprise", "premium", "premium_plus", "ultra", "other", "unknown"},
            "invalid plan tier")
    require(plan.get("status") in {"active", "trial", "expired", "cancelled", "unknown"},
            "invalid plan status")
    if snapshot.get("billing_mode") == "subscription":
        require(plan.get("status") in {"active", "trial", "unknown"},
                "inactive subscription cannot be considered eligible")
    for _, key in walk_keys(snapshot):
        require(key.lower() not in FORBIDDEN_KEYS, "sensitive field is forbidden: " + key)
    for capability in snapshot.get("capabilities", []):
        require(capability.get("state") in {"available", "unavailable", "unknown"},
                "invalid capability state")
        require(capability.get("confidence") in {"authoritative", "observed", "operator_asserted", "unknown"},
                "invalid capability confidence")
    usage = snapshot.get("usage", {})
    require(usage.get("state") in {"available", "near_limit", "limit_reached", "unknown", "unavailable"},
            "invalid usage state")
    if usage.get("confidence") != "authoritative":
        require(usage.get("state") not in {"available", "near_limit", "limit_reached"},
                "non-authoritative usage cannot claim a quota state")


def evaluate_subscription_eligibility(snapshot, requested_model, now):
    """Return an eligibility decision without probing credentials or contacting providers."""
    if snapshot.get("account_state") != "available":
        return "ineligible_account_unavailable"

    auth = snapshot.get("authentication", {})
    if auth.get("state") != "authenticated" or auth.get("confidence") not in {"authoritative", "observed"}:
        return "ineligible_authentication_unverified"
    auth_at = auth.get("verified_at")
    if not auth_at:
        return "needs_human_authentication_stale"
    auth_age = (now - datetime.fromisoformat(auth_at.replace("Z", "+00:00"))).total_seconds()
    if auth_age < 0 or auth_age > 60 * 60:
        return "needs_human_authentication_stale"

    if snapshot.get("billing_mode") != "subscription":
        return "ineligible_billing_mode"
    plan = snapshot.get("plan", {})
    if plan.get("status") not in {"active", "trial"}:
        return "ineligible_subscription_status"

    model_access = [
        item for item in snapshot.get("capabilities", [])
        if item.get("key") == "model_access" and item.get("value") == requested_model
    ]
    if not model_access:
        return "ineligible_model_not_verified"
    capability = model_access[0]
    if capability.get("state") != "available" or capability.get("confidence") not in {"authoritative", "observed"}:
        return "ineligible_model_not_verified"
    verified_at = capability.get("verified_at")
    if not verified_at:
        return "needs_human_capability_stale"
    age = (now - datetime.fromisoformat(verified_at.replace("Z", "+00:00"))).total_seconds()
    if age < 0 or age > 24 * 60 * 60:
        return "needs_human_capability_stale"

    usage = snapshot.get("usage", {})
    if usage.get("confidence") != "authoritative" or usage.get("state") in {"unknown", "unavailable"}:
        return "needs_human_usage_unknown"
    if usage.get("state") == "near_limit":
        return "pause_or_human_usage_near_limit"
    if usage.get("state") == "limit_reached":
        return "pause_usage_limit_reached"
    if usage.get("state") != "available":
        return "needs_human_usage_unknown"
    usage_at = usage.get("verified_at")
    if not usage_at:
        return "needs_human_usage_stale"
    usage_age = (now - datetime.fromisoformat(usage_at.replace("Z", "+00:00"))).total_seconds()
    if usage_age < 0 or usage_age > 15 * 60:
        return "needs_human_usage_stale"

    # The plan tier is intentionally not consulted as a proxy for model access.
    return "eligible"


def validate_policy(policy):
    require(policy["schema_version"] == "1.0.0", "unsupported policy version")
    discovery = policy["account_discovery"]
    require(discovery["plan_tier_alone_proves_model_access"] is False,
            "plan tier must not imply model access")
    require(discovery["require_runtime_model_capability_for_dispatch"] is True,
            "runtime model capability verification is mandatory")
    selection = policy["selection"]
    for key in ("allow_quota_pooling", "allow_subscription_identity_switching",
                "allow_automatic_account_rotation", "allow_automatic_plan_upgrade"):
        require(selection[key] is False, key + " must remain disabled")
    require(selection["prefer_existing_eligible_subscription_accounts"] is True,
            "existing eligible subscriptions should be preferred")
    require(selection["api_fallback_requires_explicit_human_approval"] is True,
            "API fallback requires human approval")
    require(policy["privacy"]["public_repository_may_contain_real_account_snapshots"] is False,
            "real account snapshots must remain private")


def main():
    policy = load("registry/account-entitlement-routing-policy.json")
    snapshot = load("tests/platform/fixtures/account-entitlement-snapshot.example.json")
    schema = load("schemas/account-entitlement-snapshot.schema.json")
    require(schema["$schema"].endswith("2020-12/schema"), "schema dialect must be Draft 2020-12")
    require(schema["additionalProperties"] is False, "snapshot schema must reject undeclared fields")
    validate_policy(policy)
    validate_snapshot(snapshot)
    decision = evaluate_subscription_eligibility(snapshot, "opus", datetime(2026, 11, 29, 12, 1, tzinfo=timezone.utc))\n    require(decision == "needs_human_usage_unknown", "unknown account usage must require human review")\n    print("PASS: account entitlement policy and synthetic snapshot")
    print("PASS: plan tier is not treated as model capability; account rotation and quota pooling are disabled")


if __name__ == "__main__":
    main()
