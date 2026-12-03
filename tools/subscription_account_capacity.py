#!/usr/bin/env python3
"""Validate subscription entitlement snapshots and calculate conservative capacity."""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_KEYS = {
    "email", "account_email", "provider_account_id", "user_id", "api_key",
    "access_token", "refresh_token", "oauth_token", "credential", "password",
    "cookie", "session_id", "raw_session_id", "raw_usage_export", "private_path",
}


class ContractError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(message)


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ContractError(f"cannot load {path}: {exc}") from exc


def reject_private_fields(value, path="$"):
    if isinstance(value, dict):
        for key, child in value.items():
            require(key.lower() not in FORBIDDEN_KEYS, f"private field prohibited: {path}.{key}")
            reject_private_fields(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            reject_private_fields(child, f"{path}[{index}]")


def timestamp(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise ContractError(f"invalid timestamp: {value!r}") from exc
    require(parsed.tzinfo is not None, "timestamps must include a timezone")
    return parsed.astimezone(timezone.utc)


def is_fresh(value, now, max_age_seconds):
    age = (now - timestamp(value)).total_seconds()
    return 0 <= age <= max_age_seconds


def workload_band_for(provider, tier_id, tier_verified):
    if provider != "claude-code" or not tier_verified:
        return "unknown"
    catalog_path = ROOT / "registry" / "claude-plan-entitlements.json"
    if not catalog_path.exists():
        return "unknown"
    catalog = load(catalog_path)
    tier = catalog.get("tiers", {}).get(tier_id)
    return tier.get("workload_band", "unknown") if tier else "unknown"


def validate_snapshot(snapshot):
    require(snapshot.get("schema_version") == "1.0.0", "unsupported snapshot schema")
    require(snapshot.get("discovery_status") in {"complete", "partial", "unavailable", "not_run"}, "invalid discovery status")
    timestamp(snapshot.get("observed_at"))
    accounts = snapshot.get("accounts")
    require(isinstance(accounts, list), "accounts must be a list")
    refs = [a.get("account_ref") for a in accounts]
    require(all(isinstance(x, str) and x for x in refs), "every account needs an opaque account_ref")
    require(len(refs) == len(set(refs)), "account_ref values must be unique")
    allowed_providers = {"claude-code", "grok-cli", "openai-chatgpt", "codex", "cursor", "gemini-apps"}
    for account in accounts:
        require(account.get("provider") in allowed_providers, "unsupported provider")
        auth, subscription = account.get("authentication", {}), account.get("subscription", {})
        plan, usage, runtime, limits = account.get("plan", {}), account.get("usage", {}), account.get("runtime", {}), account.get("limits", {})
        require(auth.get("state") in {"authenticated", "unauthenticated", "expired", "unknown"}, "invalid authentication state")
        require(subscription.get("state") in {"active", "grace_period", "expired", "suspended", "unknown"}, "invalid subscription state")
        require(subscription.get("billing_mode") == "subscription", "only subscription billing is supported")
        require(plan.get("verification") in {"verified", "operator_attested", "unverified", "unknown"}, "invalid plan verification")
        require(plan.get("source") in {"official_entitlement_source", "provider_cli", "operator_attestation", "unknown"}, "invalid plan source")
        if plan.get("verification") == "verified":
            require(plan.get("source") in {"official_entitlement_source", "provider_cli"}, "verified tier requires a provider source")
        require(usage.get("state") in {"available", "near_limit", "limit_reached", "unknown", "unavailable"}, "invalid usage state")
        require(usage.get("confidence") in {"authoritative", "observed", "estimated", "unknown"}, "invalid usage confidence")
        if usage.get("remaining_ratio") is not None:
            require(0 <= usage["remaining_ratio"] <= 1, "remaining_ratio must be between 0 and 1")
        require(runtime.get("probe_state") in {"passed", "failed", "not_run"}, "invalid runtime probe state")
        require(0 <= runtime.get("tested_max_concurrent_sessions", -1) <= 8, "invalid tested concurrency")
        cap_verified = limits.get("provider_tier_cap_verified", False)
        cap_source = limits.get("provider_tier_cap_source", "unknown")
        require(isinstance(cap_verified, bool), "provider concurrency cap verification is required")
        if cap_verified:
            require(1 <= limits.get("provider_tier_max_sessions", 0) <= 8, "invalid verified provider concurrency cap")
            require(cap_source in {"official_provider_documentation", "official_entitlement_source", "provider_cli"}, "verified concurrency cap requires official evidence")
        else:
            require(cap_source in {"not_published", "unknown"}, "unverified provider concurrency source must remain unknown")
        require(1 <= limits.get("operator_max_sessions", 0) <= 8, "invalid operator cap")
        for item in [auth, subscription, plan, usage, runtime]:
            timestamp(item.get("observed_at"))
    privacy = snapshot.get("privacy", {})
    require(privacy == {
        "credentials_exported": False,
        "account_identifiers_exported": False,
        "raw_usage_exports_saved": False,
    }, "snapshot privacy guarantees must all be false")
    reject_private_fields(snapshot)
    return True


def validate_policy(policy):
    require(policy.get("schema_version") == "1.0.0", "unsupported policy schema")
    require(set(policy.get("providers", [])) == {"claude-code", "grok-cli", "openai-chatgpt", "codex", "cursor", "gemini-apps"}, "only reviewed subscription providers are allowed")
    require(policy["discovery"]["read_only"] is True, "account discovery must be read-only")
    require(policy["discovery"]["web_account_scraping_allowed"] is False, "private account scraping is prohibited")
    require(policy["discovery"]["credential_export_allowed"] is False, "credentials must never be exported")
    require(policy["eligibility"]["requires_verified_plan_tier_for_scaling"] is True, "tier verification is mandatory for scaling")
    require(policy["eligibility"]["requires_authoritative_usage_for_dispatch"] is True, "authoritative usage is mandatory for dispatch")
    capacity = policy["capacity"]
    require(capacity["initial_global_sessions"] == 1, "initial concurrency must remain one")
    require(capacity["max_global_sessions_until_live_validation"] == 2, "global cap must remain two before live validation")
    require(1 <= capacity["max_per_account_sessions_until_live_validation"] <= 2, "per-account cap cannot exceed two before live validation")
    require(capacity["max_policy_ceiling"] <= 2, "policy ceiling cannot exceed two before live validation")
    require(capacity["scale_up_requires_operator_approval"] is True, "scale-up requires operator approval")
    selection = policy["account_selection"]
    require(selection["explicit_account_assignment_required"] is True, "account assignment must be explicit")
    require(selection["automatic_identity_rotation_allowed"] is False, "automatic account rotation is prohibited")
    require(selection["automatic_quota_failover_allowed"] is False, "automatic quota failover is prohibited")
    require(selection["same_task_account_switch_allowed"] is False, "a task cannot switch account mid-run")
    billing = policy["billing"]
    require(billing["subscription_only"] is True and billing["api_fallback_allowed"] is False, "API billing fallback is prohibited")
    require(billing["token_counts_are_quota"] is False, "token counts are not subscription allowance")
    return True


def evaluate_account(snapshot, account_ref, policy, *, now=None, previous_cap=1,
                     consecutive_authoritative_observations=0, canary_successes=0,
                     operator_approved=False):
    validate_snapshot(snapshot)
    accounts = [a for a in snapshot["accounts"] if a["account_ref"] == account_ref]
    require(len(accounts) == 1, f"unknown account_ref: {account_ref}")
    account = accounts[0]
    now = now or datetime.now(timezone.utc)
    if isinstance(now, str):
        now = timestamp(now)
    require(now.tzinfo is not None, "evaluation time must include a timezone")
    now = now.astimezone(timezone.utc)
    stale_seconds = policy["discovery"]["stale_observation_minutes"] * 60
    reasons = []
    if not is_fresh(snapshot["observed_at"], now, stale_seconds):
        reasons.append("snapshot_stale")
    if not account["enabled"]:
        reasons.append("disabled")
    auth = account["authentication"]
    auth_fresh = is_fresh(auth["observed_at"], now, stale_seconds)
    if auth["state"] != "authenticated" or auth["source"] not in {"native_cli_status", "official_account_source"} or not auth_fresh:
        reasons.append("authentication_unverified")
    subscription = account["subscription"]
    subscription_fresh = is_fresh(subscription["observed_at"], now, stale_seconds)
    if subscription["state"] != "active" or not subscription_fresh:
        reasons.append("subscription_inactive")

    plan = account["plan"]
    plan_fresh = is_fresh(plan["observed_at"], now, stale_seconds)
    tier_verified = plan["verification"] == "verified" and plan["source"] in {"official_entitlement_source", "provider_cli"} and plan_fresh
    if not tier_verified:
        reasons.append("plan_unverified")

    usage = account["usage"]
    usage_fresh = is_fresh(usage["observed_at"], now, stale_seconds)
    authoritative_usage = (
        usage["state"] in {"available", "near_limit", "limit_reached"}
        and usage["source"] in {"account_usage_source", "provider_cli"}
        and usage["confidence"] == "authoritative"
        and usage["availability"] == "available"
        and usage_fresh
    )
    if not authoritative_usage:
        reasons.append("usage_not_authoritative")
    usage_state = usage["state"]
    if usage_state == "available" and usage.get("remaining_ratio") is not None and usage["remaining_ratio"] <= policy["capacity"]["usage_near_limit_ratio"]:
        usage_state = "near_limit"
    if usage_state == "near_limit":
        reasons.append("usage_near_limit")
    if usage_state == "limit_reached":
        reasons.append("usage_limit_reached")

    runtime = account["runtime"]
    runtime_fresh = is_fresh(runtime["observed_at"], now, stale_seconds)
    if runtime["probe_state"] != "passed" or runtime["tested_max_concurrent_sessions"] < 1 or not runtime_fresh:
        reasons.append("runtime_not_verified")

    account_state_cap = policy["capacity"]["max_per_account_sessions_until_live_validation"]
    if (not account["enabled"] or not auth_fresh or auth["state"] != "authenticated"
            or not subscription_fresh or subscription["state"] != "active"
            or not is_fresh(snapshot["observed_at"], now, stale_seconds)):
        account_state_cap = 0
    if not tier_verified:
        provider_concurrency_cap = 0
    elif account["limits"].get("provider_tier_cap_verified", False):
        provider_concurrency_cap = account["limits"]["provider_tier_max_sessions"]
    else:
        provider_concurrency_cap = policy["capacity"]["max_per_account_sessions_until_live_validation"]
        reasons.append("provider_concurrency_limit_not_published_policy_cap_used")
    runtime_cap = runtime["tested_max_concurrent_sessions"] if runtime["probe_state"] == "passed" and runtime_fresh else 0
    operator_cap = account["limits"]["operator_max_sessions"]
    policy_cap = min(policy["capacity"]["max_per_account_sessions_until_live_validation"],
                     policy["capacity"]["max_policy_ceiling"])
    usage_cap = policy["capacity"]["usage_caps"].get(usage_state, 0)
    if usage_state == "near_limit":
        usage_cap = min(usage_cap, 1)
    if not authoritative_usage:
        usage_cap = 0
    effective = min(account_state_cap, provider_concurrency_cap, runtime_cap, operator_cap, policy_cap, usage_cap)
    if not tier_verified:
        reasons.append("tier_limit_unknown")
    if operator_cap < policy_cap:
        reasons.append("operator_limit")
    if effective < policy_cap:
        reasons.append("policy_limit")

    hard_blockers = {"snapshot_stale", "disabled", "authentication_unverified", "subscription_inactive",
                     "plan_unverified", "usage_not_authoritative", "usage_limit_reached",
                     "runtime_not_verified"}
    eligible = effective > 0 and not (hard_blockers & set(reasons))
    if eligible and not reasons:
        reasons.append("eligible")

    previous_cap = max(0, min(int(previous_cap), 8))
    if effective < previous_cap:
        action, next_cap = ("pause", 0) if effective == 0 else ("scale_down", effective)
        approval = False
    elif effective > previous_cap:
        ready_to_scale = (
            consecutive_authoritative_observations >= policy["capacity"]["scale_up_requires_consecutive_authoritative_observations"]
            and canary_successes >= policy["capacity"]["scale_up_requires_canary_successes"]
            and operator_approved
        )
        if ready_to_scale:
            action, next_cap, approval = "scale_up", effective, True
        else:
            action, next_cap, approval = "hold", previous_cap, True
    else:
        action, next_cap, approval = "hold", previous_cap, False

    return {
        "schema_version": "1.0.0",
        "decision_id": f"capacity-{snapshot['snapshot_id']}-{account_ref}",
        "snapshot_id": snapshot["snapshot_id"],
        "account_ref": account_ref,
        "evaluated_at": now.isoformat().replace("+00:00", "Z"),
        "eligible": eligible,
        "dispatch_authorized": False,
        "dispatch_gate_owner": "phase12-p9-entitlement-dispatch",
        "account_summary": {
            "provider": account["provider"],
            "plan": {
                "tier_id": plan["tier_id"],
                "tier_label": plan["tier_label"],
                "verification": plan["verification"],
                "source": plan["source"],
            },
            "subscription_state": subscription["state"],
            "authentication_state": auth["state"],
            "usage_state": usage_state,
            "usage_confidence": usage["confidence"],
            "runtime_probe_state": runtime["probe_state"],
            "workload_band": workload_band_for(account["provider"], plan["tier_id"], tier_verified),
            "tier_may_raise_concurrency": False,
            "provider_concurrency_cap_source": (
                account["limits"].get("provider_tier_cap_source", "unknown") if account["limits"].get("provider_tier_cap_verified", False)
                else ("policy_ceiling" if tier_verified else "unknown")
            ),
        },
        "reason_codes": sorted(set(reasons)) or ["eligible"],
        "capacity": {
            "account_state_cap": account_state_cap,
            "provider_concurrency_cap": provider_concurrency_cap,
            "runtime_tested_cap": runtime_cap,
            "operator_cap": operator_cap,
            "policy_cap": policy_cap,
            "usage_cap": usage_cap,
            "effective_cap": effective,
        },
        "scaling": {
            "previous_cap": previous_cap,
            "next_cap": next_cap,
            "action": action,
            "requires_operator_approval": approval,
            "evidence_refs": [runtime.get("capability_evidence_ref", "missing-runtime-evidence")],
        },
    }


def aggregate_effective_capacity(decisions, policy):
    """Sum independently eligible account slots, then enforce the global ceiling."""
    total = sum(item["capacity"]["effective_cap"] for item in decisions if item["eligible"])
    return min(total, policy["capacity"]["max_global_sessions_until_live_validation"])


def build_report(snapshot, policy, *, now=None):
    """Return a sanitized account/tier/capacity report without changing runtime state."""
    now = now or datetime.now(timezone.utc)
    if isinstance(now, str):
        now = timestamp(now)
    decisions = []
    for account in snapshot["accounts"]:
        decision = evaluate_account(
            snapshot,
            account["account_ref"],
            policy,
            now=now,
            previous_cap=policy["capacity"]["initial_global_sessions"],
        )
        validate_decision(decision)
        decisions.append(decision)
    effective_cap = aggregate_effective_capacity(decisions, policy)
    current_cap = policy["capacity"]["initial_global_sessions"]
    if effective_cap == 0:
        growth_status = "blocked"
    elif effective_cap > current_cap:
        growth_status = "operator_review_required"
    else:
        growth_status = "hold_at_current_cap"
    report = {
        "schema_version": "1.0.0",
        "snapshot_id": snapshot["snapshot_id"],
        "observed_at": now.isoformat().replace("+00:00", "Z"),
        "discovery_status": snapshot["discovery_status"],
        "accounts": decisions,
        "global_capacity": {
            "effective_cap": effective_cap,
            "current_cap": current_cap,
            "maximum_cap": policy["capacity"]["max_global_sessions_until_live_validation"],
            "growth_status": growth_status,
            "scale_up_ready": False,
            "scale_up_requires_operator_approval": True,
            "consecutive_observations_required": policy["capacity"]["scale_up_requires_consecutive_authoritative_observations"],
            "canary_successes_required": policy["capacity"]["scale_up_requires_canary_successes"],
        },
    }
    validate_report(report, policy)
    return report


def validate_report(report, policy):
    require(report.get("schema_version") == "1.0.0", "unsupported report schema")
    require(isinstance(report.get("accounts"), list), "report accounts must be a list")
    refs = [item.get("account_ref") for item in report["accounts"]]
    require(len(refs) == len(set(refs)), "report account refs must be unique")
    for decision in report["accounts"]:
        validate_decision(decision)
    global_capacity = report["global_capacity"]
    expected = aggregate_effective_capacity(report["accounts"], policy)
    require(global_capacity["effective_cap"] == expected, "reported global cap does not match account decisions")
    require(global_capacity["current_cap"] == policy["capacity"]["initial_global_sessions"], "current cap does not match policy")
    require(global_capacity["maximum_cap"] == policy["capacity"]["max_global_sessions_until_live_validation"], "maximum cap does not match policy")
    require(global_capacity["scale_up_ready"] is False, "a report cannot self-authorize scale-up")
    require(global_capacity["scale_up_requires_operator_approval"] is True, "scale-up approval must remain required")
    return True


def validate_decision(decision):
    capacity = decision["capacity"]
    expected = min(capacity[k] for k in (
        "account_state_cap", "provider_concurrency_cap", "runtime_tested_cap",
        "operator_cap", "policy_cap", "usage_cap"
    ))
    require(capacity["effective_cap"] == expected, "effective cap must equal the minimum eligible constraint")
    scaling = decision["scaling"]
    require(scaling["next_cap"] <= capacity["effective_cap"], "next cap exceeds evidence-backed capacity")
    require(decision.get("dispatch_authorized") is False, "capacity evaluation cannot authorize dispatch")
    require(decision.get("dispatch_gate_owner") == "phase12-p9-entitlement-dispatch", "P9 remains the dispatch gate")
    if scaling["action"] == "scale_up":
        require(scaling["next_cap"] > scaling["previous_cap"] and scaling["requires_operator_approval"], "scale-up requires an increase and approval")
    else:
        require(scaling["next_cap"] <= scaling["previous_cap"], "unapproved scale-up is prohibited")
    if not decision["eligible"]:
        require(capacity["effective_cap"] == 0, "ineligible account must have zero effective capacity")
    return True


def write_private_json(path: Path, document: dict) -> Path:
    output = path.expanduser().resolve()
    require(not output.is_relative_to(ROOT.resolve()),
            "account capacity reports must be written outside this repository")
    output.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(document, indent=2) + "\n")
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=ROOT / "tests/platform/fixtures/subscription-account-snapshot.example.json")
    parser.add_argument("--policy", type=Path, default=ROOT / "registry/subscription-account-capacity-policy.example.json")
    parser.add_argument("--account", default="claude-slot-a")
    parser.add_argument("--report", action="store_true", help="report all account tiers and effective capacity")
    parser.add_argument("--now", help="ISO-8601 evaluation time; defaults to current UTC time")
    parser.add_argument("--output", type=Path, help="write a private report outside this repository")
    args = parser.parse_args(argv)
    try:
        snapshot, policy = load(args.snapshot.expanduser()), load(args.policy.expanduser())
        validate_policy(policy)
        now = timestamp(args.now) if args.now else datetime.now(timezone.utc)
        if args.report:
            result = build_report(snapshot, policy, now=now)
        else:
            result = evaluate_account(snapshot, args.account, policy, now=now,
                                      previous_cap=policy["capacity"]["initial_global_sessions"])
            validate_decision(result)
        rendered = json.dumps(result, indent=2) + "\n"
        if args.output:
            output = write_private_json(args.output, result)
            print(json.dumps({"private_report_path": str(output)}, indent=2), file=sys.stderr)
        print(rendered, end="")
        return 0
    except (ContractError, KeyError, TypeError, ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
