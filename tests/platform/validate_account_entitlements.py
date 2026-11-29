#!/usr/bin/env python3
"""Validate account-entitlement snapshots and premium-aware routing policy."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "schemas" / "provider-account-entitlement.schema.json"
POLICY = ROOT / "registry" / "subscription-account-policy.json"
FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "provider-account-entitlements.example.json"


def fail(message: str) -> None:
    raise SystemExit(f"account entitlement validation failed: {message}")


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot read {path.relative_to(ROOT)}: {error}")


def validate_snapshot(account: dict, provider_policy: dict) -> None:
    if account.get("schema_version") != "1.0.0":
        fail("unsupported account snapshot schema version")
    alias = account.get("account_ref", "")
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", alias):
        fail("account_ref must be a pseudonymous local alias")
    forbidden = {"email", "account_id", "user_id", "access_token", "refresh_token", "cookie", "session_token"}
    if forbidden.intersection(account):
        fail(f"raw identity or credential field found for {alias}")
    plan = account.get("plan", {})
    if plan.get("normalized_tier") != "unknown" and plan.get("tier_confidence") not in {"authoritative", "user_confirmed"}:
        fail(f"non-unknown tier requires authoritative or user-confirmed evidence: {alias}")
    if plan.get("normalized_tier") == "unknown" and plan.get("tier_confidence") != "unknown":
        fail(f"unknown tier must carry unknown confidence: {alias}")
    if plan.get("normalized_tier") != "unknown" and not plan.get("provider_plan_label"):
        fail(f"known tier requires a provider plan label: {alias}")

    for usage in account.get("usage_windows", []):
        if usage.get("state") in {"available", "near_limit", "limit_reached"}:
            if usage.get("confidence") != "authoritative" or usage.get("source") != "account_usage_source":
                fail(f"actionable quota state must be authoritative: {alias}/{usage.get('window')}")
            if usage.get("remaining_percent") is None:
                fail(f"actionable quota state requires remaining_percent: {alias}/{usage.get('window')}")
        elif usage.get("remaining_percent") is not None:
            fail(f"unknown/unavailable quota cannot claim remaining percentage: {alias}/{usage.get('window')}")
        if usage.get("state") == "limit_reached" and usage.get("remaining_percent") != 0:
            fail(f"limit_reached must have zero authoritative remaining percentage: {alias}")

    provider = next((item for item in provider_policy["providers"] if item["provider_id"] == account["provider_id"]), None)
    if provider is None:
        fail(f"unknown provider in account snapshot: {account['provider_id']}")
    if account["authorization"]["selected_for_new_runs"]:
        if not account["authorization"]["enabled"]:
            fail(f"selected account must be enabled: {alias}")
        if provider["enabled"] is not True:
            fail(f"account selected for a disabled provider: {alias}")
        if account["authentication"]["state"] != "valid":
            fail(f"selected account must have valid authentication: {alias}")
        if account["availability"]["state"] != "available":
            fail(f"selected account must be available: {alias}")
        if not account["capabilities"]["available_models"]:
            fail(f"selected account must have runtime-discovered models: {alias}")
        if not account["authorization"]["allowed_project_refs"] or not account["authorization"]["allowed_task_classes"]:
            fail(f"selected account requires explicit project and task scopes: {alias}")
        if provider["usage_gate"] == "authoritative_required":
            if not any(
                item["state"] == "available"
                and item["source"] == "account_usage_source"
                and item["confidence"] == "authoritative"
                for item in account["usage_windows"]
            ):
                fail(f"selected subscription account needs authoritative available usage: {alias}")
            if any(item["state"] == "limit_reached" for item in account["usage_windows"]):
                fail(f"selected subscription account cannot have an exhausted usage window: {alias}")


def main() -> None:
    schema = read_json(SCHEMA)
    policy = read_json(POLICY)
    fixture = read_json(FIXTURE)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("account entitlement schema must use JSON Schema Draft 2020-12")
    if schema.get("type") != "object" or not schema.get("required"):
        fail("account entitlement schema must define a required object contract")
    if policy.get("schema_version") != "1.0.0":
        fail("unsupported account policy schema version")
    selection = policy.get("selection", {})
    safety = policy.get("safety", {})
    if selection.get("automatic_account_rotation") is not False:
        fail("automatic account rotation must be disabled")
    if selection.get("subscription_identity_switching_mid_run") is not False:
        fail("subscription identity switching mid-run must be disabled")
    if selection.get("plan_tier_is_sufficient_for_eligibility") is not False:
        fail("plan tier alone must never establish eligibility")
    if selection.get("prefer_higher_tier_when_other_signals_equal") is not True:
        fail("verified plan tier must be a tie-breaker after hard eligibility and task quality")
    if selection.get("require_fresh_snapshot") is not True or policy.get("snapshot_max_age_seconds", 0) <= 0:
        fail("account snapshots must have a configurable positive freshness limit")
    if safety.get("quota_exhaustion_never_triggers_account_rotation") is not True:
        fail("quota exhaustion must never trigger account rotation")
    if safety.get("unknown_usage_is_never_zero") is not True:
        fail("unknown usage must not be coerced to zero")
    if safety.get("api_equivalent_cost_is_never_subscription_quota") is not True:
        fail("API-equivalent cost must not be treated as subscription quota")
    providers = {item["provider_id"]: item for item in policy.get("providers", [])}
    if len(providers) != len(policy.get("providers", [])):
        fail("provider IDs must be unique")
    enabled_providers = {key for key, value in providers.items() if value.get("enabled") is True}
    if enabled_providers != {"claude-code"}:
        fail("the reconciled initial policy must keep Claude Code as the only enabled provider")

    accounts = fixture.get("accounts", [])
    if fixture.get("synthetic") is not True or not accounts:
        fail("fixture must be explicitly synthetic and contain account snapshots")
    aliases = set()
    selected_by_provider: dict[str, int] = {}
    for account in accounts:
        if account["account_ref"] in aliases:
            fail("account aliases must be unique")
        aliases.add(account["account_ref"])
        validate_snapshot(account, policy)
        if account["authorization"]["selected_for_new_runs"]:
            selected_by_provider[account["provider_id"]] = selected_by_provider.get(account["provider_id"], 0) + 1
    if any(count > 1 for count in selected_by_provider.values()):
        fail("at most one subscription identity may be selected per provider")
    if len(accounts) < 2:
        fail("fixture should exercise more than one discovered account")
    if not any(a["plan"]["normalized_tier"] == "premium" for a in accounts):
        fail("fixture must cover a premium-tier account")
    if not any(a["plan"]["normalized_tier"] == "unknown" for a in accounts):
        fail("fixture must cover unknown tier fail-closed behavior")
    print(
        f"Validated account entitlement schema, {len(providers)} provider policies, "
        f"{len(accounts)} synthetic account snapshots, and no-rotation safety invariants."
    )


if __name__ == "__main__":
    main()
