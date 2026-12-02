#!/usr/bin/env python3
"""Rank social channels using verified account access and explicit fit inputs.

This planner is offline and read-only. It never connects, publishes, messages,
follows, schedules, purchases, or recommends a paid upgrade.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

MAX_ACCOUNT_EVIDENCE_AGE = timedelta(days=30)
MAX_FUTURE_SKEW = timedelta(minutes=5)

WEIGHTS = {
    "objective_fit": 0.30,
    "audience_fit": 0.25,
    "content_fit": 0.20,
    "measurement_fit": 0.15,
    "effort_fit": 0.10,
}


def _evidence_is_fresh(value: str | None, now: datetime) -> bool:
    if not value:
        return False
    try:
        observed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    if observed.tzinfo is None:
        return False
    age = now - observed
    return -MAX_FUTURE_SKEW <= age <= MAX_ACCOUNT_EVIDENCE_AGE


def _verified_entitlement(account: dict[str, Any], feature_id: str, now: datetime) -> str:
    matches = [item for item in account.get("entitlements", []) if item["feature_id"] == feature_id]
    if not matches:
        return "unknown"
    item = matches[-1]
    if item["verification_state"] != "verified" or not _evidence_is_fresh(item.get("verified_at"), now):
        return "unknown"
    if item.get("source") not in {"account_billing_ui", "platform_account_ui"}:
        return "unknown"
    return item["state"]


def score_account(
    account: dict[str, Any],
    required_capabilities: list[str] | None = None,
    required_entitlements: list[str] | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    now = now or datetime.now(timezone.utc)
    required_capabilities = required_capabilities or ["profile_read", "analytics_read"]
    required_entitlements = required_entitlements or []
    fit = account.get("fit", {})
    missing_fit = [key for key in WEIGHTS if key not in fit]
    score = round(sum((fit.get(key, 0) / 5) * weight * 100 for key, weight in WEIGHTS.items()), 1)
    reasons: list[str] = []
    connection = account.get("connection_state", "unknown")
    eligibility = "eligible"

    if connection in {"not_connected", "unknown"}:
        eligibility = "blocked"
        reasons.append("Account is not connected or its connection state is unknown.")
    elif connection == "manual_only":
        eligibility = "manual_workflow"
        reasons.append("Only a user-assisted/manual workflow is evidenced.")

    access = account.get("access", {})
    unknown_capabilities = []
    denied_capabilities = []
    manual_capabilities = []
    for capability in required_capabilities:
        state = access.get(capability, "unknown")
        if state == "unknown":
            unknown_capabilities.append(capability)
        elif state == "denied":
            denied_capabilities.append(capability)
        elif state == "manual_only":
            manual_capabilities.append(capability)

    if denied_capabilities:
        eligibility = "manual_workflow" if eligibility != "blocked" else eligibility
        reasons.append("Required capabilities denied: " + ", ".join(denied_capabilities))
    if manual_capabilities and eligibility == "eligible":
        eligibility = "manual_workflow"
        reasons.append("Manual-only capabilities: " + ", ".join(manual_capabilities))
    if unknown_capabilities and eligibility == "eligible":
        eligibility = "conditional"
        reasons.append("Required capabilities are unverified: " + ", ".join(unknown_capabilities))

    premium_states = [_verified_entitlement(account, feature, now) for feature in required_entitlements]
    if "unavailable" in premium_states:
        eligibility = "manual_workflow" if eligibility not in {"blocked"} else eligibility
        reasons.append("A required premium entitlement is verified as unavailable.")
    elif "unknown" in premium_states:
        if eligibility == "eligible":
            eligibility = "conditional"
        reasons.append("A required premium entitlement is not verified; do not rely on it.")
    if missing_fit and eligibility == "eligible":
        eligibility = "conditional"
        reasons.append("Fit dimensions missing: " + ", ".join(missing_fit))
    if not reasons:
        reasons.append("Connected account and required capabilities are evidenced.")

    if not required_entitlements:
        premium_dependency = "none"
    elif all(state == "available" for state in premium_states):
        premium_dependency = "verified_available"
    elif "unavailable" in premium_states:
        premium_dependency = "unavailable"
    else:
        premium_dependency = "unknown"

    next_step = {
        "eligible": "Use existing verified access; start with a small, measurable experiment.",
        "conditional": "Verify missing access or entitlement evidence before depending on it.",
        "manual_workflow": "Use an approved manual workflow or choose a channel with available access.",
        "blocked": "Do not plan account actions until the account is explicitly connected and verified.",
    }[eligibility]
    plan = account.get("plan", {})
    plan_fresh = (
        plan.get("verification_state") == "verified"
        and plan.get("verification_source") in {"account_billing_ui", "platform_account_ui"}
        and _evidence_is_fresh(plan.get("verified_at"), now)
    )
    plan_verification_state = "verified" if plan_fresh else (
        "unknown" if plan.get("verification_state") in {"unknown", "not_applicable"} else "unverified"
    )
    if plan.get("verification_state") == "verified" and not plan_fresh:
        reasons.append("Plan-tier evidence is stale or lacks account UI provenance; recheck Billing/Plan.")
    verified_entitlements = [
        {
            "feature_id": item["feature_id"],
            "state": item["state"],
            "verification_state": "verified",
            "source": item["source"],
            "verified_at": item["verified_at"],
        }
        for item in account.get("entitlements", [])
        if item.get("verification_state") == "verified"
        and item.get("state") in {"available", "unavailable"}
        and item.get("source") in {"account_billing_ui", "platform_account_ui"}
        and _evidence_is_fresh(item.get("verified_at"), now)
    ]
    return {
        "account_ref": account["account_ref"],
        "platform": account["platform"],
        "plan_tier": {
            "tier_label": plan.get("tier_label", "Unknown"),
            "tier_class": plan.get("tier_class", "unknown"),
            "verification_state": plan_verification_state,
            **({"verification_source": plan["verification_source"]} if plan.get("verification_source") else {}),
            **({"verified_at": plan["verified_at"]} if plan.get("verified_at") else {}),
        },
        "verified_entitlements": verified_entitlements,
        "score": score,
        "eligibility": eligibility,
        "reasons": reasons,
        "premium_dependency": premium_dependency,
        "recommended_next_step": next_step,
    }


def evaluate_inventory(
    inventory: dict[str, Any],
    objective: str = "professional_visibility",
    required_capabilities: list[str] | None = None,
    required_entitlements: list[str] | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    now = now or datetime.now(timezone.utc)
    rankings = [
        score_account(account, required_capabilities, required_entitlements, now)
        for account in inventory["accounts"]
    ]
    rankings.sort(key=lambda item: (item["eligibility"] != "eligible", -item["score"], item["platform"]))
    return {
        "plan_id": "growth_account-aware-preview",
        "generated_at": inventory["captured_at"],
        "objective": objective,
        "scoring_model": {
            "weights": WEIGHTS,
            "tier_is_direct_score_factor": False,
        },
        "account_rankings": rankings,
        "safety": {
            "no_upgrade_assumption": True,
            "no_external_writes": True,
            "unknown_is_not_available": True,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path, help="Private account inventory JSON path")
    parser.add_argument("--objective", default="professional_visibility")
    parser.add_argument("--require-capability", action="append", default=[])
    parser.add_argument("--require-entitlement", action="append", default=[])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
    result = evaluate_inventory(
        inventory,
        objective=args.objective,
        required_capabilities=args.require_capability or None,
        required_entitlements=args.require_entitlement or None,
    )
    rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
