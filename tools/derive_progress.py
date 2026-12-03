#!/usr/bin/env python3
"""Derived progress views (milestone E7). Offline; no credential, no network.

progress = sum(task.size * status.weight) / sum(task.size), from registry/progress-weights.json.
A blocked task keeps its last valid weight and is also counted as blocked. An agent's self-reported
percentage is ignored. Failed and cancelled tasks stay in the denominator unless an audited scope change
removed them.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

WEIGHTS = Path(__file__).resolve().parents[1] / "registry" / "progress-weights.json"


def load_weights(path: Path = WEIGHTS) -> dict[str, float]:
    return json.loads(path.read_text(encoding="utf-8"))["weights"]


def task_weight(task: dict, weights: dict[str, float]) -> float:
    status = task["status"]
    if status == "blocked":
        status = task.get("last_valid_status", "todo")
    if status in ("failed", "cancelled"):
        return 0.0
    if status not in weights:
        raise ValueError(f"no weight for status: {status}")
    return weights[status]


def derive(tasks: list[dict], weights: dict[str, float] | None = None, scope_changes: list[dict] | None = None) -> dict:
    weights = weights or load_weights()
    removed = {c["task_id"] for c in (scope_changes or []) if c.get("approver") and c.get("reason") and c.get("audit_ref")}
    counted = [t for t in tasks if t["id"] not in removed]
    for task in counted:
        if "reported_percent" in task:
            task.pop("reported_percent")  # never a source of truth
    total = sum(t.get("size", 1) for t in counted)
    earned = sum(t.get("size", 1) * task_weight(t, weights) for t in counted)
    by_area: dict[str, list[dict]] = {}
    for task in counted:
        by_area.setdefault(task.get("area", "unassigned"), []).append(task)
    areas = {a: round(100 * sum(t.get("size", 1) * task_weight(t, weights) for t in ts) / sum(t.get("size", 1) for t in ts), 1)
             for a, ts in by_area.items()}
    return {"progress": round(100 * earned / total, 1) if total else 0.0, "tasks": len(counted),
            "counts": dict(Counter(t["status"] for t in counted)), "blocked": [t["id"] for t in counted if t["status"] == "blocked"],
            "areas": areas, "removed_by_scope_change": sorted(removed)}
