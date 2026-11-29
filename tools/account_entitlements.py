#!/usr/bin/env python3
"""Validate privacy-safe account entitlement policy and synthetic fixtures.

This tool never reads provider credentials, browser profiles, or live account state.
"""
import json
import re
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
    print("PASS: account entitlement policy and synthetic snapshot")
    print("PASS: plan tier is not treated as model capability; account rotation and quota pooling are disabled")


if __name__ == "__main__":
    main()
