#!/usr/bin/env python3
"""Planning and advisor approval workflow (milestone E4). Offline; no credential, no network.

A plan is drafted, reviewed by an advisor, then approved. The approval is bound to the plan's hash through
approval_binding, so a changed plan needs a new approval. Whether the approval may be automatic comes from
platform_policy: supervised autonomy always needs a human; semi and highly autonomous may approve a routine
plan automatically within policy.
"""
from __future__ import annotations

import approval_binding
import platform_policy

STATES = ("draft", "advisor_review", "changes_requested", "approved", "superseded", "rejected")
TRANSITIONS = {
    "draft": ("advisor_review", "rejected"),
    "advisor_review": ("approved", "changes_requested", "rejected"),
    "changes_requested": ("draft", "rejected"),
    "approved": ("superseded",),
    "superseded": (),
    "rejected": (),
}


def new_plan(plan_id: str, steps: list[dict], *, allowed_paths: list[str], risk: str = "routine") -> dict:
    if not steps or any("goal" not in s for s in steps):
        raise ValueError("a plan needs steps, each with a goal")
    body = {"id": plan_id, "steps": steps, "allowed_paths": sorted(allowed_paths), "risk": risk}
    return {**body, "state": "draft", "plan_hash": approval_binding.payload_hash(body), "advisor": None, "approval": None}


def _body(plan: dict) -> dict:
    return {k: plan[k] for k in ("id", "steps", "allowed_paths", "risk")}


def transition(plan: dict, to: str) -> dict:
    if to not in TRANSITIONS[plan["state"]]:
        raise ValueError(f"cannot go from {plan['state']} to {to}")
    out = dict(plan)
    out["state"] = to
    return out


def advisor_review(plan: dict, *, advisor: str, verdict: str, notes: str) -> dict:
    """Record the advisor's verdict. The advisor reviews the exact plan hash it saw."""
    if plan["state"] != "advisor_review":
        raise ValueError("plan is not in advisor_review")
    if verdict not in ("approve", "changes", "reject"):
        raise ValueError("verdict must be approve, changes or reject")
    out = dict(plan)
    out["advisor"] = {"advisor": advisor, "verdict": verdict, "notes": notes, "plan_hash": plan["plan_hash"]}
    return out


def can_auto_approve(plan: dict, chain: list[dict]) -> bool:
    """Automatic approval only for a routine plan, after an approving advisor review, when policy allows it."""
    if plan["risk"] != "routine" or not plan.get("advisor") or plan["advisor"]["verdict"] != "approve":
        return False
    return platform_policy.evaluate(chain, "task.plan")["decision"] == "allow" and \
        platform_policy.evaluate(chain, "agent.dispatch")["decision"] == "allow"


def approve(plan: dict, *, approver: str, automatic: bool = False, chain: list[dict] | None = None) -> dict:
    """Approve the plan as reviewed. The advisor must have approved the same hash."""
    if plan["state"] != "advisor_review" or not plan.get("advisor") or plan["advisor"]["verdict"] != "approve":
        raise ValueError("an approving advisor review is required first")
    if plan["advisor"]["plan_hash"] != approval_binding.payload_hash(_body(plan)):
        raise ValueError("plan changed after the advisor review")
    if automatic and not can_auto_approve(plan, chain or []):
        raise PermissionError("policy does not allow automatic approval of this plan")
    out = transition(plan, "approved")
    out["approval"] = {"approver": approver, "automatic": automatic, "plan_hash": out["plan_hash"]}
    return out


def approval_valid(plan: dict) -> bool:
    """An approval holds only while the plan content still matches the approved hash."""
    return plan["state"] == "approved" and bool(plan.get("approval")) and \
        plan["approval"]["plan_hash"] == approval_binding.payload_hash(_body(plan))
