#!/usr/bin/env python3
"""Deterministic dashboard metrics generator (milestone U2, offline, no UI).

Reuses derive_progress (weights, denominator rules) and verification_gate (done gates); it does not
reimplement either. Every metric carries timestamp, filter scope, formula version and denominator
(docs/platform-api-and-storage-contracts.md, "Dashboard metric contract"). Progress is derived; any
agent-written percentage is ignored and reported. The timestamp is an input, never the wall clock,
so the same input gives byte-identical output.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import derive_progress as dp  # noqa: E402
import verification_gate as vg  # noqa: E402

FORMULA_VERSION = "u2-metrics-1.0.0"
METRIC_FIELDS = ("name", "value", "timestamp", "scope", "formula_version", "denominator")
AGENT_WRITTEN_KEYS = ("reported_percent", "progress", "percent_complete")


class MetricError(ValueError):
    pass


def metric(name, value, timestamp, scope, denominator_value, denominator_desc):
    return {"name": name, "value": value, "timestamp": timestamp, "scope": scope, "formula_version": FORMULA_VERSION,
            "denominator": {"value": denominator_value, "description": denominator_desc}}


def _scoped(records, scope):
    """Keep records matching every set scope key; a record lacking the key does not match a set filter."""
    return [r for r in records if all(scope.get(k) is None or r.get(k) == scope[k] for k in ("project", "area"))]


def build_dashboard(data: dict, generated_at: str, scope: dict | None = None) -> dict:
    """data: tasks, scope_changes, executions, approvals, usage_events. Pure and deterministic."""
    if not generated_at:
        raise MetricError("generated_at is required (explicit input, no wall clock)")
    scope = {"project": None, "area": None, **(scope or {})}
    tasks = copy.deepcopy(_scoped(data.get("tasks", []), scope))
    ignored = sorted(t["id"] for t in tasks if any(k in t for k in AGENT_WRITTEN_KEYS))
    for t in tasks:
        for k in AGENT_WRITTEN_KEYS:
            t.pop(k, None)
    tasks.sort(key=lambda t: t["id"])
    ids = {t["id"] for t in tasks}
    changes = [c for c in data.get("scope_changes", []) if c.get("task_id") in ids]
    raw = dp.derive(copy.deepcopy(tasks), scope_changes=changes)
    # Progress credits done/accepted only when the verification gate passes; otherwise weight as "verification".
    gated = copy.deepcopy(tasks)
    for t in gated:
        if t["status"] in ("done", "accepted") and not vg.is_done(t)[0]:
            t["status"] = "verification"
    derived = dp.derive(gated, scope_changes=changes)
    derived["counts"] = raw["counts"]
    removed = set(derived["removed_by_scope_change"])
    counted = [t for t in tasks if t["id"] not in removed]
    size_total = sum(t.get("size", 1) for t in counted)
    fc = [t["id"] for t in counted if t["status"] in ("failed", "cancelled")]
    metrics = [
        metric("progress.overall", derived["progress"], generated_at, scope, size_total,
               "sum of task sizes; failed and cancelled stay counted unless an audited scope change removed them; "
               "done/accepted tasks failing the verification gate are weighted as verification"),
        metric("progress.status_weighted", raw["progress"], generated_at, scope, size_total,
               "same formula using recorded statuses only, without the verification-gate check"),
        metric("status.counts", dict(sorted(derived["counts"].items())), generated_at, scope, len(counted), "tasks counted"),
        metric("progress.areas", dict(sorted(derived["areas"].items())), generated_at, scope, size_total, "per-area task size sum"),
    ]
    done_ok = {t["id"]: vg.is_done(t) for t in counted if t["status"] in ("done", "accepted")}
    unverified = sorted(i for i, (ok, _) in done_ok.items() if not ok)
    metrics.append(metric("verification.health", {"done_without_passing_gates": unverified}, generated_at, scope,
                          len(done_ok), "tasks marked done or accepted"))
    execs = [e for e in _scoped(data.get("executions", []), scope) if e.get("state") == "active"]
    metrics.append(metric("agent.activity", dict(sorted(Counter(f"{e['provider']}/{e['control_mode']}" for e in execs).items())),
                          generated_at, scope, len(execs), "active execution records"))
    pend = [a for a in _scoped(data.get("approvals", []), scope) if a.get("state") == "pending"]
    metrics.append(metric("approval.queue", dict(sorted(Counter(f"{a['risk']}/{a['action_type']}" for a in pend).items())),
                          generated_at, scope, len(pend), "pending approval requests"))
    by_id, anonymous = {}, []
    for u in _scoped(data.get("usage_events", []), scope):
        rid = u.get("provider_request_id")
        if rid:
            by_id[rid] = max(by_id.get(rid, 0.0), u.get("cost_usd", 0.0))  # duplicates: maximum, order independent
        else:
            anonymous.append(u.get("cost_usd", 0.0))
    cost, n = sum(by_id[k] for k in sorted(by_id)) + sum(sorted(anonymous)), len(by_id) + len(anonymous)
    metrics.append(metric("cost.usd", round(cost, 6), generated_at, scope, n,
                          "usage events after de-duplication by provider request id (maximum cost per duplicate id)"))
    return {"schema_version": "1.0.0", "generated_at": generated_at, "formula_version": FORMULA_VERSION, "scope": scope,
            "agent_written_progress_ignored": ignored, "failed_or_cancelled_in_denominator": sorted(fc), "metrics": metrics}


def validate_dashboard(doc: dict) -> None:
    if doc.get("formula_version") != FORMULA_VERSION:
        raise MetricError("unknown formula version")
    if not doc.get("metrics"):
        raise MetricError("no metrics")
    for m in doc["metrics"]:
        missing = [f for f in METRIC_FIELDS if f not in m]
        if missing:
            raise MetricError(f"metric {m.get('name')} missing {missing}")
        d = m["denominator"]
        if not isinstance(d, dict) or "value" not in d or not d.get("description"):
            raise MetricError(f"metric {m['name']} has no explained denominator")
        if not m["timestamp"] or not isinstance(m["scope"], dict) or m["formula_version"] != FORMULA_VERSION:
            raise MetricError(f"metric {m['name']} has empty timestamp, scope or wrong formula version")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("--generated-at", required=True)
    p.add_argument("--project")
    p.add_argument("--area")
    a = p.parse_args(argv)
    doc = build_dashboard(json.loads(Path(a.input).read_text()), a.generated_at, {"project": a.project, "area": a.area})
    validate_dashboard(doc)
    print(json.dumps(doc, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
