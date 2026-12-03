#!/usr/bin/env python3
"""Verification and evidence gate (milestone E5). Offline; no credential, no network.

A task is done only after required verification, review and approval gates pass. Failed and cancelled tasks
stay visible and stay in the progress denominator unless a scope change was audited. An agent's own
percentage is never evidence.
"""
from __future__ import annotations

GATES = ("tests", "review", "approval")
KINDS = {"tests": ("test_run", "ci_run"), "review": ("review_report",), "approval": ("approval",)}
PASSING = ("passed", "approved", "accepted")


def gate_results(task: dict) -> dict[str, dict]:
    """For each required gate, whether passing evidence exists and what blocks it."""
    required = task.get("required_gates", list(GATES))
    out = {}
    for gate in required:
        if gate not in GATES:
            raise ValueError(f"unknown gate: {gate}")
        items = [e for e in task.get("evidence", []) if e.get("kind") in KINDS[gate]]
        passing = [e for e in items if e.get("result") in PASSING and e.get("ref")]
        out[gate] = {"passed": bool(passing),
                     "reason": "ok" if passing else ("no evidence" if not items else "evidence not passing or missing a reference")}
    return out


def is_done(task: dict) -> tuple[bool, list[str]]:
    """Done requires every required gate to pass. Returns (done, blocking reasons)."""
    if task.get("status") in ("cancelled", "failed"):
        return False, [f"task is {task['status']}"]
    results = gate_results(task)
    blockers = [f"{g}: {r['reason']}" for g, r in results.items() if not r["passed"]]
    return not blockers, blockers


def audited_scope_change(change: dict) -> bool:
    """Only an audited scope change may remove a task from the denominator."""
    return bool(change.get("approver") and change.get("reason") and change.get("audit_ref"))
