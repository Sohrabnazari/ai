#!/usr/bin/env python3
"""Offline contract for V15: weekly social activity plan and experience journal.

A plan item must reference a source item that carries a human approval in state
approved (approved_by, approved_at not in the future). References are exact
canonical ids; case or lookalike variants do not resolve. Journal entries record
what the user says they did or learned, each with a date and a source (a plan item
or an approved source item). Nothing is scheduled, registered or posted; the plan is
a list for a human to act on. Journal data in this repository is synthetic only.

`now` is caller-supplied. No network, stdlib only.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.content_proposal import alias, is_id, require_now, strict_ts  # noqa: E402
from tools.personal_visibility_v4_v11_v14 import CLOCK_SKEW, SAFETY, _common, _http_url, _keys, _nonempty, _obj  # noqa: E402

DOC_KEYS = {"week_start", "source_items", "plan_items", "journal"}
SOURCE_KEYS = {"item_id", "kind", "name", "origin", "source_url", "source_retrieved_at", "human_approval"}
APPROVAL_KEYS = {"required", "state", "approved_by", "approved_at"}
PLAN_KEYS = {"plan_item_id", "source_item_id", "day", "activity"}
JOURNAL_KEYS = {"entry_id", "date", "source", "text"}
JOURNAL_SOURCE_KEYS = {"kind", "ref"}
ORIGINS = ("v8", "v14", "n3")
KINDS = ("community", "event", "content", "career")


class PlanningError(ValueError):
    pass


DAY_RE = re.compile(r"\d{4}-\d{2}-\d{2}", re.ASCII)


def _day(value: Any) -> date | None:
    if not isinstance(value, str) or DAY_RE.fullmatch(value) is None:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def approved_source(item: dict[str, Any], now: datetime | None = None) -> tuple[bool, str]:
    ap = item.get("human_approval")
    if not isinstance(ap, dict) or ap.get("required") is not True:
        return False, "no human_approval"
    if ap.get("state") != "approved":
        return False, f"human_approval state is {ap.get('state')!r}"
    at = strict_ts(ap.get("approved_at"))
    if not is_id(ap.get("approved_by")) or at is None:
        return False, "approval lacks approved_by or approved_at"
    if now is not None and at - now > CLOCK_SKEW:
        return False, "approval approved_at is in the future"
    return True, ""


def _source_floor(item: dict[str, Any]) -> date | None:
    """Earliest date a journal entry may cite this source: the later of retrieval and approval."""
    stamps = [strict_ts(item.get("source_retrieved_at")), strict_ts((item.get("human_approval") or {}).get("approved_at"))
              if isinstance(item.get("human_approval"), dict) else None]
    stamps = [t.astimezone(timezone.utc) for t in stamps if t is not None]
    return max(stamps).date() if stamps else None


def validate_plan(doc: Any, now: datetime | None = None) -> list[str]:
    errors: list[str] = []
    doc = _common(doc, DOC_KEYS, errors)
    if doc is None:
        return errors
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        errors.append("a timezone-aware now is required to check approvals and journal dates")
        now = None
    week = _day(doc.get("week_start"))
    if week is None:
        errors.append("week_start must be an ISO date")
    elif week.weekday() != 0:
        errors.append("week_start must be a Monday")
    sources: dict[str, dict[str, Any]] = {}
    raw_sources = doc.get("source_items")
    if not isinstance(raw_sources, list):
        errors.append("source_items must be a list")
        raw_sources = []
    seen: set[str] = set()
    for i, raw in enumerate(raw_sources):
        path = f"source_items[{i}]"
        item = _obj(raw, path, errors)
        if item is None:
            continue
        _keys(item, SOURCE_KEYS, path, errors)
        iid = item.get("item_id")
        if not is_id(iid):
            errors.append(f"{path}.item_id must be a canonical lowercase ascii id")
        elif alias(iid) in seen:
            errors.append(f"{path}.item_id duplicate or lookalike: {iid}")
        else:
            seen.add(alias(iid))
            sources[iid] = item
        if item.get("kind") not in KINDS:
            errors.append(f"{path}.kind must be one of {KINDS}")
        if item.get("origin") not in ORIGINS:
            errors.append(f"{path}.origin must be one of {ORIGINS}")
        if not _nonempty(item.get("name")):
            errors.append(f"{path}.name required")
        if not _http_url(item.get("source_url")) or strict_ts(item.get("source_retrieved_at")) is None:
            errors.append(f"{path} needs http(s) source_url and strict source_retrieved_at")
        ap = item.get("human_approval")
        if isinstance(ap, dict):
            _keys(ap, APPROVAL_KEYS, f"{path}.human_approval", errors)
        elif ap is not None:
            errors.append(f"{path}.human_approval must be an object")
    plan_ids: set[str] = set()
    plan = doc.get("plan_items", [])
    if not isinstance(plan, list):
        errors.append("plan_items must be a list")
        plan = []
    for i, raw in enumerate(plan):
        path = f"plan_items[{i}]"
        item = _obj(raw, path, errors)
        if item is None:
            continue
        _keys(item, PLAN_KEYS, path, errors)
        pid = item.get("plan_item_id")
        if not is_id(pid):
            errors.append(f"{path}.plan_item_id must be a canonical lowercase ascii id")
        elif alias(pid) in plan_ids:
            errors.append(f"{path}.plan_item_id duplicate or lookalike: {pid}")
        else:
            plan_ids.add(alias(pid))
        sid = item.get("source_item_id")
        src = sources.get(sid) if isinstance(sid, str) else None
        if src is None:
            errors.append(f"{path}.source_item_id {sid!r} does not match any source item exactly")
        else:
            ok, why = approved_source(src, now)
            if not ok:
                errors.append(f"{path}: source item {sid} is not human-approved ({why})")
        d = _day(item.get("day"))
        if d is None:
            errors.append(f"{path}.day must be an ISO date")
        elif week is not None and not week <= d < week + timedelta(days=7):
            errors.append(f"{path}.day is outside the planned week")
        if not _nonempty(item.get("activity")):
            errors.append(f"{path}.activity required")
    journal = doc.get("journal", [])
    if not isinstance(journal, list):
        errors.append("journal must be a list")
        journal = []
    entry_ids: set[str] = set()
    plan_by_id = {p["plan_item_id"]: p for p in plan if isinstance(p, dict) and isinstance(p.get("plan_item_id"), str)}
    for i, raw in enumerate(journal):
        path = f"journal[{i}]"
        entry = _obj(raw, path, errors)
        if entry is None:
            continue
        _keys(entry, JOURNAL_KEYS, path, errors)
        eid = entry.get("entry_id")
        if not is_id(eid):
            errors.append(f"{path}.entry_id must be a canonical lowercase ascii id")
        elif alias(eid) in entry_ids:
            errors.append(f"{path}.entry_id duplicate or lookalike: {eid}")
        else:
            entry_ids.add(alias(eid))
        d = _day(entry.get("date"))
        if d is None:
            errors.append(f"{path}.date must be an ISO date")
        elif now is not None and d > now.astimezone(timezone.utc).date():
            errors.append(f"{path}.date is in the future (UTC)")
        if not _nonempty(entry.get("text")):
            errors.append(f"{path}.text required")
        src = _obj(entry.get("source"), f"{path}.source", errors)
        if src is not None:
            _keys(src, JOURNAL_SOURCE_KEYS, f"{path}.source", errors)
            ref = src.get("ref")
            found = None
            if src.get("kind") == "plan_item":
                plan_item = plan_by_id.get(ref) if isinstance(ref, str) else None
                if plan_item is None:
                    errors.append(f"{path}.source.ref does not match any plan item exactly")
                else:
                    found = sources.get(plan_item.get("source_item_id")) if isinstance(plan_item.get("source_item_id"), str) else None
            elif src.get("kind") == "source_item":
                found = sources.get(ref) if isinstance(ref, str) else None
                if found is None:
                    errors.append(f"{path}.source.ref does not match any source item exactly")
                elif not approved_source(found, now)[0]:
                    errors.append(f"{path}.source.ref names a source item that is not human-approved")
                    found = None
            else:
                errors.append(f"{path}.source.kind must be plan_item or source_item")
            floor = _source_floor(found) if found is not None else None
            if floor is not None and d is not None and d < floor:
                errors.append(f"{path}.date is before its source was retrieved or approved ({floor.isoformat()})")
    return errors


def build_weekly_plan(doc: Any, now: datetime) -> dict[str, Any]:
    """Validated plan grouped by day, each item carrying its source provenance. Raises on any error."""
    require_now(now, PlanningError)
    errors = validate_plan(doc, now)
    if errors:
        raise PlanningError("; ".join(errors))
    sources = {s["item_id"]: s for s in doc["source_items"]}
    days: dict[str, list[dict[str, Any]]] = {}
    for p in sorted(doc.get("plan_items", []), key=lambda p: (p["day"], p["plan_item_id"])):
        s = sources[p["source_item_id"]]
        days.setdefault(p["day"], []).append({
            "plan_item_id": p["plan_item_id"], "activity": p["activity"],
            "provenance": {"source_item_id": s["item_id"], "origin": s["origin"], "source_url": s["source_url"],
                           "source_retrieved_at": s["source_retrieved_at"],
                           "approved_by": s["human_approval"]["approved_by"],
                           "approved_at": s["human_approval"]["approved_at"]}})
    return {"week_start": doc["week_start"], "generated_at": now.isoformat(), "days": days,
            "journal_entries": len(doc.get("journal", [])), "safety": dict(SAFETY)}


def add_plan_item(doc: Any, plan_item_id: str, source_item_id: str, day: str, activity: str, now: datetime) -> dict[str, Any]:
    """Return a copy with one new plan item; refused unless its source item is human-approved."""
    require_now(now, PlanningError)
    if not isinstance(doc, dict):
        raise PlanningError("plan document must be an object")
    result = copy.deepcopy(doc)
    if not isinstance(result.get("plan_items", []), list):
        raise PlanningError("plan_items must be a list")
    result.setdefault("plan_items", []).append(
        {"plan_item_id": plan_item_id, "source_item_id": source_item_id, "day": day, "activity": activity})
    errors = validate_plan(result, now)
    if errors:
        raise PlanningError("; ".join(errors))
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("--now", required=True)
    args = parser.parse_args(argv)
    now = strict_ts(args.now)
    if now is None:
        parser.error("--now must be a strict timezone-aware ISO timestamp")
    try:
        print(json.dumps(build_weekly_plan(json.loads(Path(args.path).read_text(encoding="utf-8")), now), indent=2))
    except PlanningError as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
