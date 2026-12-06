#!/usr/bin/env python3
"""N6 offline application CRM contract: records, human-attested states, interview feedback, derived analytics.

The tool never records an application as applied (or any later state) without a human actor, never submits,
and never syncs with an ATS or CRM. Analytics are always recomputed from raw records; a supplied summary that
disagrees is refused. No network, no real data, stdlib only. Validators return error lists and do not raise.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import re
from pathlib import Path
from typing import Any

_TOOLS = Path(__file__).resolve().parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, _TOOLS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


je = _load("job_evaluation")
career_jobs = je.career_jobs
visibility = je.visibility

SCHEMA_VERSION = "1.0"
STATES = ("prospect", "applied_by_human", "screening", "interview", "offer", "rejected", "withdrawn")
TRANSITIONS = {
    "prospect": ("applied_by_human", "withdrawn"),
    "applied_by_human": ("screening", "rejected", "withdrawn"),
    "screening": ("interview", "rejected", "withdrawn"),
    "interview": ("offer", "rejected", "withdrawn"),
    "offer": ("rejected", "withdrawn"),
    "rejected": (),
    "withdrawn": (),
}
FEEDBACK_SOURCES = ("candidate_notes", "recruiter_message", "interviewer_message", "transcript_excerpt", "synthetic_fixture")
FEEDBACK_STAGES = ("screening", "interview", "offer")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")

TOP_KEYS = {"schema_version", "synthetic", "live_evidence", "applications", "summary"}
APP_KEYS = {"application_id", "job_id", "company", "role_title", "state", "history", "interviews"}
EVENT_KEYS = {"seq", "from", "to", "at", "actor", "source"}
ACTOR_KEYS = {"type", "id"}
FEEDBACK_KEYS = {"feedback_id", "date", "stage", "source", "summary"}
FSOURCE_KEYS = {"kind", "ref"}

# (name, from-stage, to-stage): numerator = records that ever reached to-stage among those that ever reached from-stage
CONVERSIONS = (
    ("prospect_to_applied", "prospect", "applied_by_human"),
    ("applied_to_screening", "applied_by_human", "screening"),
    ("screening_to_interview", "screening", "interview"),
    ("interview_to_offer", "interview", "offer"),
    ("applied_to_offer", "applied_by_human", "offer"),
)


class CrmError(ValueError):
    pass


guard = je.guard(CrmError)


def _ts(value: Any):
    try:
        return career_jobs.parse_ts(value)
    except career_jobs.JobContractError:
        return None


def _valid_actor(actor: Any, path: str, errors: list, human_required: bool, forbidden: set = frozenset()) -> bool:
    if not isinstance(actor, dict):
        errors.append(f"{path} must be an object")
        return False
    je._strict(actor, ACTOR_KEYS, ACTOR_KEYS, path, errors)
    if actor.get("type") not in ("human", "tool"):
        errors.append(f"{path}.type must be 'human' or 'tool'")
        return False
    if not je._ne(actor.get("id")):
        errors.append(f"{path}.id must be a non-empty string")
        return False
    if actor.get("type") == "human":
        errors += je.human_id_errors(actor.get("id"), f"{path}.id", forbidden)
    if human_required and actor.get("type") != "human":
        errors.append(f"{path}: a human-recorded actor is required for this state change; the tool cannot set it")
        return False
    return True


# ------------------------------------------------------------ validation
def validate_application(app: Any, path: str = "application", now: Any = None, extra_tool_ids: Any = ()) -> list[str]:
    errors: list[str] = []
    if not isinstance(app, dict):
        return [f"{path} must be an object"]
    je._strict(app, APP_KEYS, APP_KEYS, path, errors)
    if not je._valid_id(app.get("application_id")):
        errors.append(f"{path}.application_id must match [a-z][a-z0-9_-]* (ASCII lowercase)")
    if not (isinstance(app.get("job_id"), str) and je.JOB_ID_RE.fullmatch(app["job_id"])):
        errors.append(f"{path}.job_id must look like job_<16 hex>")
    for f in ("company", "role_title"):
        if not je._ne(app.get(f)):
            errors.append(f"{path}.{f} must be a non-empty string")
    if app.get("state") not in STATES:
        errors.append(f"{path}.state must be one of {STATES}")
    history = app.get("history")
    if not isinstance(history, list) or not history:
        errors.append(f"{path}.history must be a non-empty list")
        return errors
    prev_state, prev_time, first_date, terminal_date = None, None, None, None
    tool_ids = set(extra_tool_ids) | {e["actor"]["id"] for e in history if isinstance(e, dict) and isinstance(e.get("actor"), dict)
                and e["actor"].get("type") == "tool" and isinstance(e["actor"].get("id"), str)}
    for n, ev in enumerate(history):
        p = f"{path}.history[{n}]"
        if not isinstance(ev, dict):
            errors.append(f"{p} must be an object")
            return errors
        je._strict(ev, EVENT_KEYS, EVENT_KEYS, p, errors)
        if type(ev.get("seq")) is not int or ev["seq"] != n + 1:
            errors.append(f"{p}.seq must be {n + 1}")
        to = ev.get("to")
        if to not in STATES:
            errors.append(f"{p}.to must be one of {STATES}")
            return errors
        if ev.get("from") != prev_state:
            errors.append(f"{p}.from must equal the previous state ({prev_state!r})")
        if n == 0 and to != "prospect":
            errors.append(f"{p}: a record starts in prospect")
        if n > 0 and prev_state in STATES and to not in TRANSITIONS[prev_state]:
            errors.append(f"{p}: transition {prev_state} -> {to} is not allowed")
        t = _ts(ev.get("at"))
        if t is None:
            errors.append(f"{p}.at must be a timezone-aware timestamp")
        elif prev_time is not None and t < prev_time:
            errors.append(f"{p}.at is earlier than the previous event")
        if t is not None:
            prev_time = t
        if not je._ne(ev.get("source")):
            errors.append(f"{p}.source must be a non-empty string")
        _valid_actor(ev.get("actor"), f"{p}.actor", errors, human_required=n > 0, forbidden=tool_ids)
        if to == "applied_by_human" and t is not None:
            first_date = t.astimezone(dt.timezone.utc).date()
        if to in ("rejected", "withdrawn") and t is not None:
            terminal_date = t.astimezone(dt.timezone.utc).date()
        prev_state = to
    if app.get("state") != prev_state:
        errors.append(f"{path}.state '{app.get('state')}' does not match the last history event '{prev_state}'")
    errors += _validate_interviews(app, first_date, terminal_date, path, now)
    return errors


def _validate_interviews(app: dict, applied_date, terminal_date, path: str, now: Any) -> list[str]:
    errors: list[str] = []
    if now is None:
        now_dt = dt.datetime.now(dt.timezone.utc)
    else:
        now_dt = _ts(now)
        if now_dt is None:
            return [f"{path}: now must be a timezone-aware timestamp"]
    today = now_dt.astimezone(dt.timezone.utc).date()
    items = app.get("interviews")
    if not isinstance(items, list):
        return [f"{path}.interviews must be a list"]
    reached = {e.get("to") for e in app["history"] if isinstance(e, dict)}
    ids = []
    for n, fb in enumerate(items):
        p = f"{path}.interviews[{n}]"
        if not isinstance(fb, dict):
            errors.append(f"{p} must be an object")
            continue
        je._strict(fb, FEEDBACK_KEYS, FEEDBACK_KEYS, p, errors)
        ids.append(fb.get("feedback_id"))
        if not je._valid_id(fb.get("feedback_id")):
            errors.append(f"{p}.feedback_id must match [a-z][a-z0-9_-]* (ASCII lowercase)")
        date = None
        raw = fb.get("date")
        if isinstance(raw, str) and DATE_RE.fullmatch(raw):
            try:
                date = dt.date.fromisoformat(raw)
            except ValueError:
                date = None
        if date is None:
            errors.append(f"{p}.date must be a valid YYYY-MM-DD date")
        elif applied_date is not None and date < applied_date:
            errors.append(f"{p}.date is before the application was recorded as applied")
        elif date is not None and date > today:
            errors.append(f"{p}.date is in the future")
        elif date is not None and terminal_date is not None and date > terminal_date:
            errors.append(f"{p}.date is after the terminal state ({terminal_date.isoformat()}); no feedback after rejected or withdrawn")
        if fb.get("stage") not in FEEDBACK_STAGES:
            errors.append(f"{p}.stage must be one of {FEEDBACK_STAGES}")
        elif fb["stage"] not in reached:
            errors.append(f"{p}: the application never reached stage '{fb['stage']}'")
        src = fb.get("source")
        if not isinstance(src, dict):
            errors.append(f"{p}.source must be an object with kind and ref")
        else:
            je._strict(src, FSOURCE_KEYS, FSOURCE_KEYS, f"{p}.source", errors)
            if src.get("kind") not in FEEDBACK_SOURCES:
                errors.append(f"{p}.source.kind must be one of {FEEDBACK_SOURCES}")
            if not je._ne(src.get("ref")):
                errors.append(f"{p}.source.ref must be a non-empty string")
        if not je._ne(fb.get("summary")):
            errors.append(f"{p}.summary must be a non-empty string")
    je._unique_ids(ids, f"{path}.interviews", errors)
    return errors


def _tool_ids(apps: list) -> set:
    out = set()
    for a in apps:
        for e in (a.get("history") if isinstance(a, dict) and isinstance(a.get("history"), list) else []):
            actor = e.get("actor") if isinstance(e, dict) else None
            if isinstance(actor, dict) and actor.get("type") == "tool" and isinstance(actor.get("id"), str):
                out.add(actor["id"])
    return out


def validate_applications(apps: Any, now: Any = None, extra_tool_ids: Any = ()) -> list[str]:
    if not isinstance(apps, list):
        return ["applications must be a list"]
    errors: list[str] = []
    all_tools = _tool_ids(apps) | set(extra_tool_ids)
    for n, a in enumerate(apps):
        errors += validate_application(a, f"applications[{n}]", now, all_tools)
    je._unique_ids([a.get("application_id") for a in apps if isinstance(a, dict)], "applications", errors)
    return errors


# ------------------------------------------------------------ mutation (returns new records)
@guard
def new_record(application_id: str, job_id: str, company: str, role_title: str, at: str, actor: dict,
               source: str = "job_discovery") -> dict:
    rec = {"application_id": application_id, "job_id": job_id, "company": company, "role_title": role_title,
           "state": "prospect", "interviews": [],
           "history": [{"seq": 1, "from": None, "to": "prospect", "at": at, "actor": dict(actor) if isinstance(actor, dict) else actor, "source": source}]}
    _fail(validate_application(rec))
    return rec


def _fail(errors: list[str]) -> None:
    if errors:
        raise CrmError("; ".join(errors))


@guard
def transition(rec: dict, to: str, actor: dict, at: str, source: str, tool_ids: Any = ()) -> dict:
    """Advance a record. Every change after creation needs a human actor; a tool actor is always refused."""
    if not isinstance(actor, dict) or actor.get("type") != "human" or not je._ne(actor.get("id")):
        raise CrmError("a human-recorded actor is required; the tool never sets application state itself")
    _fail(validate_application(rec, extra_tool_ids=tool_ids))
    out = json.loads(json.dumps(rec))
    out["history"].append({"seq": len(out["history"]) + 1, "from": out["state"], "to": to, "at": at,
                           "actor": {"type": "human", "id": actor["id"]}, "source": source})
    out["state"] = to
    _fail(validate_application(out, extra_tool_ids=tool_ids))
    return out


def mark_submitted(*_args, **_kwargs):
    raise CrmError("this tool never submits or marks applications submitted; a human records applied_by_human")


@guard
def add_feedback(rec: dict, feedback_id: str, date: str, stage: str, source_kind: str, source_ref: str, summary: str,
                 now: Any = None) -> dict:
    _fail(validate_application(rec, now=now))
    out = json.loads(json.dumps(rec))
    out["interviews"].append({"feedback_id": feedback_id, "date": date, "stage": stage,
                              "source": {"kind": source_kind, "ref": source_ref}, "summary": summary})
    _fail(validate_application(out, now=now))
    return out


# ------------------------------------------------------------ analytics (always derived from raw records)
def _reached(app: dict) -> set:
    return {e["to"] for e in app["history"]}


@guard
def compute_analytics(apps: list[dict], now: Any = None) -> dict:
    _fail(validate_applications(apps, now))
    current = {s: 0 for s in STATES}
    ever = {s: 0 for s in STATES}
    for a in apps:
        current[a["state"]] += 1
        for s in _reached(a):
            ever[s] += 1
    conversions = []
    for name, src, dst in CONVERSIONS:
        den = ever[src]
        num = sum(1 for a in apps if src in _reached(a) and dst in _reached(a))
        row = {"name": name, "from_stage": src, "to_stage": dst, "numerator": num, "denominator": den}
        if den == 0:
            row.update(rate=None, status="not_applicable", reason="zero denominator")
        else:
            row.update(rate=round(num / den, 4), status="ok", reason=None)
        conversions.append(row)
    return {"application_count": len(apps), "current_state_counts": current, "ever_reached_counts": ever,
            "interview_feedback_count": sum(len(a["interviews"]) for a in apps), "conversions": conversions}


def verify_summary(apps: list[dict], summary: Any, now: Any = None) -> list[str]:
    """Return errors when a stored summary disagrees with the figures recomputed from raw records."""
    try:
        expected = compute_analytics(apps, now)
    except CrmError as error:
        return [f"cannot verify summary, records invalid: {error}"]
    return [] if je.same(summary, expected) else ["summary disagrees with analytics recomputed from raw records (forged or stale totals)"]


def validate_crm_document(doc: Any, now: Any = None) -> list[str]:
    errors: list[str] = []
    if not isinstance(doc, dict):
        return ["$ must be an object"]
    for key in doc:
        if key not in TOP_KEYS:
            errors.append(f"$: unknown key '{key}'")
    if doc.get("schema_version") != SCHEMA_VERSION:
        errors.append("schema_version must be '1.0'")
    if doc.get("synthetic") is not True:
        errors.append("document must declare synthetic=true")
    if doc.get("live_evidence") is not False:
        errors.append("document must declare live_evidence=false")
    visibility._scan_states(doc, "$", errors)
    rec_errors = validate_applications(doc.get("applications"), now)
    errors += rec_errors
    if "summary" in doc and not rec_errors:
        errors += verify_summary(doc["applications"], doc["summary"], now)
    return errors
