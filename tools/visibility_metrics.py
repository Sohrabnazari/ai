#!/usr/bin/env python3
"""Offline contract for V16: visibility, relationship, career and participation metrics.

Same pattern as the U2 dashboard (tools/dashboard_metrics.py): metrics are always
recomputed from raw records. Each metric carries numerator, an explicit denominator
with description, filter scope, formula version and a caller-supplied timestamp.
A stored summary is only accepted when recomputation reproduces it exactly; a
disagreeing total is refused, not silently corrected. A zero denominator gives
value null and status not_applicable, never 0 or 100 percent.

Records are counts of things a human did or decided (draft approved, follow-up
approved, event attended, career draft made). No engagement or follower numbers,
no network. Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.content_proposal import alias, is_id, require_now, strict_ts  # noqa: E402
from tools.personal_visibility_v4_v11_v14 import CLOCK_SKEW, SAFETY, _common, _keys, _obj  # noqa: E402

FORMULA_VERSION = "v16-metrics-1.0.0"
FAMILIES = {
    "visibility.content_approval_rate": ("content", "content drafts in scope", "content drafts a human approved"),
    "relationship.followup_approval_rate": ("followup", "follow-up drafts in scope", "follow-up drafts a human approved"),
    "participation.event_attendance_rate": ("event", "planned events in scope", "planned events marked attended"),
    "career.draft_rate": ("career", "career opportunities in scope", "opportunities with a human-approved draft"),
}
RECORD_FAMILIES = ("content", "followup", "event", "career")
OUTCOMES = ("open", "achieved", "dropped")
DOC_KEYS = {"records"}
RECORD_KEYS = {"record_id", "family", "date", "outcome"}
METRIC_KEYS = {"name", "value", "status", "numerator", "denominator", "timestamp", "scope", "formula_version"}
REPORT_KEYS = {"schema_version", "generated_at", "formula_version", "scope", "metrics"}
SCOPE_KEYS = {"from", "to", "families"}


class MetricsError(ValueError):
    pass


def validate_records(doc: Any) -> list[str]:
    errors: list[str] = []
    doc = _common(doc, DOC_KEYS, errors)
    if doc is None:
        return errors
    records = doc.get("records")
    if not isinstance(records, list):
        errors.append("records must be a list")
        return errors
    seen: set[str] = set()
    for i, raw in enumerate(records):
        path = f"records[{i}]"
        rec = _obj(raw, path, errors)
        if rec is None:
            continue
        _keys(rec, RECORD_KEYS, path, errors)
        rid = rec.get("record_id")
        if not is_id(rid):
            errors.append(f"{path}.record_id must be a canonical lowercase ascii id")
        elif alias(rid) in seen:
            errors.append(f"{path}.record_id duplicate or lookalike: {rid}")
        else:
            seen.add(alias(rid))
        if rec.get("family") not in RECORD_FAMILIES:
            errors.append(f"{path}.family must be one of {RECORD_FAMILIES}")
        if strict_ts(rec.get("date")) is None:
            errors.append(f"{path}.date must be a strict timezone-aware ISO timestamp")
        if rec.get("outcome") not in OUTCOMES:
            errors.append(f"{path}.outcome must be one of {OUTCOMES}")
    return errors


def _scope(scope: Any) -> dict[str, Any]:
    scope = scope or {}
    if not isinstance(scope, dict) or set(scope) - SCOPE_KEYS:
        raise MetricsError(f"scope keys must be within {sorted(SCOPE_KEYS)}")
    lo, hi = scope.get("from"), scope.get("to")
    if (lo is not None and strict_ts(lo) is None) or (hi is not None and strict_ts(hi) is None):
        raise MetricsError("scope from/to must be strict timezone-aware timestamps")
    if lo is not None and hi is not None and strict_ts(lo) > strict_ts(hi):
        raise MetricsError("scope from is after to")
    fams = scope.get("families")
    if fams is not None and (not isinstance(fams, list) or not fams
                             or not all(isinstance(f, str) and f in RECORD_FAMILIES for f in fams)):
        raise MetricsError("scope families must be a non-empty subset of the known families")
    return {"from": lo, "to": hi, "families": sorted(fams) if fams else None}


def compute_metrics(doc: Any, generated_at: datetime, scope: dict[str, Any] | None = None) -> dict[str, Any]:
    """Recompute every metric from raw records. Pure; same input gives the same output."""
    require_now(generated_at, MetricsError)
    errors = validate_records(doc)
    if errors:
        raise MetricsError("; ".join(errors))
    scope = _scope(scope)
    ts = generated_at.isoformat()
    lo = strict_ts(scope["from"]) if scope["from"] else None
    hi = strict_ts(scope["to"]) if scope["to"] else None
    for rec in doc["records"]:
        if strict_ts(rec["date"]) - generated_at > CLOCK_SKEW:
            raise MetricsError(f"record {rec['record_id']} is dated after generated_at")
    metrics = []
    for name, (family, den_desc, num_desc) in FAMILIES.items():
        if scope["families"] is not None and family not in scope["families"]:
            continue
        inside = [r for r in doc["records"] if r["family"] == family
                  and (lo is None or strict_ts(r["date"]) >= lo) and (hi is None or strict_ts(r["date"]) <= hi)]
        considered = [r for r in inside if r["outcome"] != "dropped"]
        den = len(considered)
        num = sum(1 for r in considered if r["outcome"] == "achieved")
        metrics.append({
            "name": name, "value": round(num / den, 6) if den else None,
            "status": "ok" if den else "not_applicable", "numerator": {"value": num, "description": num_desc},
            "denominator": {"value": den, "description": den_desc + " (dropped records excluded)"},
            "timestamp": ts, "scope": scope, "formula_version": FORMULA_VERSION})
    return {"schema_version": "1.0", "generated_at": ts, "formula_version": FORMULA_VERSION, "scope": scope,
            "metrics": metrics, "safety": dict(SAFETY)}


def _canon(value: Any) -> str:
    """Canonical JSON text, so True != 1 and 2.0 != 2 when comparing reports."""
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise MetricsError(f"report is not canonical JSON: {exc}") from exc


def verify_report(report: Any, doc: Any) -> None:
    """Refuse a stored report whose totals, scope, formula or timestamps disagree with recomputation."""
    if not isinstance(report, dict):
        raise MetricsError("report must be an object")
    unknown = set(report) - REPORT_KEYS - {"safety"}
    if unknown:
        raise MetricsError(f"report has unknown keys {sorted(unknown)}")
    stamp = strict_ts(report.get("generated_at"))
    if stamp is None:
        raise MetricsError("report generated_at must be a strict timestamp")
    stored_metrics = report.get("metrics")
    if not isinstance(stored_metrics, list):
        raise MetricsError("report metrics must be a list")
    for m in stored_metrics:
        if not isinstance(m, dict) or set(m) - METRIC_KEYS:
            raise MetricsError("report metric has unknown keys or wrong shape")
    expected = compute_metrics(doc, stamp, report.get("scope"))
    if _canon(report) != _canon(expected):
        diffs = [e["name"] for e, s in zip(expected["metrics"], stored_metrics) if _canon(e) != _canon(s)]
        if len(stored_metrics) != len(expected["metrics"]):
            diffs.append("metric count")
        raise MetricsError(f"stored summary disagrees with recomputation from records: {diffs or ['envelope']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records")
    parser.add_argument("--generated-at", required=True)
    parser.add_argument("--from", dest="lo")
    parser.add_argument("--to")
    parser.add_argument("--verify", help="stored report to check against the records")
    args = parser.parse_args(argv)
    stamp = strict_ts(args.generated_at)
    if stamp is None:
        parser.error("--generated-at must be a strict timezone-aware ISO timestamp")
    doc = json.loads(Path(args.records).read_text(encoding="utf-8"))
    try:
        if args.verify:
            verify_report(json.loads(Path(args.verify).read_text(encoding="utf-8")), doc)
            print(json.dumps({"verified": True}))
        else:
            print(json.dumps(compute_metrics(doc, stamp, {"from": args.lo, "to": args.to}), indent=2, sort_keys=True))
    except MetricsError as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
