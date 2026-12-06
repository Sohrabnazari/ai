#!/usr/bin/env python3
"""Offline validators for V4 (brand/pillar/workflow model), V11 (relationship
context) and V14 (community/event discovery with source freshness).

Draft-first: this module never publishes, sends, follows, messages or connects.
No network access. All inputs are caller-supplied JSON documents; the shipped
fixtures are synthetic. Stdlib only. Validators return error lists and do not
raise on malformed input.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import urlparse

REQUIRED_WORKFLOWS = ("profile", "content", "community", "weekly")
FORBIDDEN_WORDS = {"published", "publication", "sent", "scheduled", "posted", "submitted", "delivered", "delivery"}
FORBIDDEN_VALUES = FORBIDDEN_WORDS | {"publish", "send", "post", "submit", "deliver", "schedule"}
EXTERNAL_ACTION_RE = re.compile(r"\b(publish|post|send|message|email|comment|reply|submit|share)\w*", re.IGNORECASE)
CONSENT_STATES = ("none", "requested", "granted", "declined", "withdrawn")
DRAFT_STATES = ("draft", "needs_review", "ready_for_human_send", "rejected")
CLOCK_SKEW = timedelta(minutes=1)
SAFETY = {"published": False, "sent": False, "external_writes": False, "network": False}

TOP_KEYS = {"schema_version", "synthetic", "live_evidence"}
PILLAR_KEYS = {"pillar_id", "name", "audience", "evidence_requirement", "claim_limit", "hypothesis_status", "confirmation_ref"}
EVIDENCE_KEYS = {"description", "acceptable_sources"}
WORKFLOW_KEYS = {"cadence", "steps"}
STEP_KEYS = {"step_id", "role", "action", "output", "pillar_refs", "external_facing", "human_approval"}
APPROVAL_KEYS = {"required", "state", "approved_by", "approved_at"}
REL_KEYS = {"contact_ref", "synthetic_person", "context_notes", "consent", "source", "outreach_drafts"}
CONSENT_KEYS = {"state", "evidence_ref", "recorded_at"}
SOURCE_KEYS = {"kind", "url", "description", "retrieved_at"}
DRAFT_KEYS = {"draft_id", "state", "body", "human_approval"}
ITEM_KEYS = {"item_id", "kind", "name", "source_url", "source_retrieved_at", "event_start", "notes", "human_approval"}


class VisibilityError(ValueError):
    pass


def _ts(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else None


def _nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _http_url(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = urlparse(value)
    except ValueError:
        return False
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _norm(text: str) -> str:
    return text.strip().casefold()


def _words(key: str) -> set[str]:
    return set(re.split(r"[^a-z0-9]+", _norm(key)))


def _obj(value: Any, path: str, errors: list[str]) -> dict[str, Any] | None:
    if isinstance(value, dict):
        return value
    errors.append(f"{path} must be an object")
    return None


def _keys(obj: dict[str, Any], allowed: set[str], path: str, errors: list[str]) -> None:
    for key in obj:
        if key not in allowed:
            errors.append(f"{path}: unknown key '{key}'")


def _common(doc: Any, allowed: set[str], errors: list[str]) -> dict[str, Any] | None:
    doc = _obj(doc, "$", errors)
    if doc is None:
        return None
    _keys(doc, TOP_KEYS | allowed, "$", errors)
    if doc.get("schema_version") != "1.0":
        errors.append("schema_version must be '1.0'")
    if doc.get("synthetic") is not True:
        errors.append("document must declare synthetic=true (no real data in this repository)")
    if doc.get("live_evidence") is not False:
        errors.append("document must declare live_evidence=false")
    _scan_states(doc, "$", errors)
    return doc


def _scan_states(node: Any, path: str, errors: list[str]) -> None:
    """Reject any key or string value that names a published/sent/scheduled state."""
    if isinstance(node, dict):
        for key, value in node.items():
            skey = str(key)
            if _words(skey) & FORBIDDEN_WORDS:
                errors.append(f"{path}.{skey}: key names a publication/sending state; this tool is draft-first")
            _scan_states(value, f"{path}.{skey}", errors)
    elif isinstance(node, list):
        for index, item in enumerate(node):
            _scan_states(item, f"{path}[{index}]", errors)
    elif isinstance(node, str) and _norm(node) in FORBIDDEN_VALUES:
        errors.append(f"{path}: value '{node}' names a publication/sending state; this tool is draft-first")


def _approval_ok(item: dict[str, Any], path: str, errors: list[str]) -> None:
    raw = item.get("human_approval")
    if raw is None:
        errors.append(f"{path}: external-facing item requires a human_approval object")
        return
    approval = _obj(raw, f"{path}.human_approval", errors)
    if approval is None:
        return
    _keys(approval, APPROVAL_KEYS, f"{path}.human_approval", errors)
    if approval.get("required") is not True:
        errors.append(f"{path}.human_approval.required must be true")
    if approval.get("state") not in {"pending", "approved", "rejected"}:
        errors.append(f"{path}.human_approval.state must be pending, approved or rejected")
    if approval.get("state") == "approved" and not (_nonempty(approval.get("approved_by")) and _ts(approval.get("approved_at"))):
        errors.append(f"{path}.human_approval approved requires approved_by and approved_at")


def _approval_state(draft: Any) -> str | None:
    approval = draft.get("human_approval") if isinstance(draft, dict) else None
    return approval.get("state") if isinstance(approval, dict) else None


# ---------------------------------------------------------------- V4
def validate_brand_model(doc: Any) -> list[str]:
    errors: list[str] = []
    doc = _common(doc, {"pillars", "workflows"}, errors)
    if doc is None:
        return errors
    pillars = doc.get("pillars")
    if not isinstance(pillars, list) or not pillars:
        errors.append("pillars must be a non-empty list")
        pillars = []
    ids: set[str] = set()
    for index, raw in enumerate(pillars):
        path = f"pillars[{index}]"
        pillar = _obj(raw, path, errors)
        if pillar is None:
            continue
        _keys(pillar, PILLAR_KEYS, path, errors)
        pid = pillar.get("pillar_id")
        if not _nonempty(pid):
            errors.append(f"{path}.pillar_id missing")
        elif pid in ids:
            errors.append(f"{path}.pillar_id duplicate: {pid}")
        else:
            ids.add(pid)
        for field in ("name", "audience", "claim_limit"):
            if not _nonempty(pillar.get(field)):
                errors.append(f"{path}.{field} is required and must be non-empty")
        evidence = pillar.get("evidence_requirement")
        if not isinstance(evidence, dict):
            errors.append(f"{path}.evidence_requirement needs description and acceptable_sources")
        else:
            _keys(evidence, EVIDENCE_KEYS, f"{path}.evidence_requirement", errors)
            sources = evidence.get("acceptable_sources")
            if not _nonempty(evidence.get("description")) or not isinstance(sources, list) or not sources:
                errors.append(f"{path}.evidence_requirement needs description and acceptable_sources")
        status = pillar.get("hypothesis_status")
        if status not in {"hypothesis", "confirmed"}:
            errors.append(f"{path}.hypothesis_status must be hypothesis or confirmed")
        elif status == "confirmed" and not pillar.get("confirmation_ref"):
            errors.append(f"{path} confirmed pillar needs confirmation_ref (real audit evidence)")
    workflows = doc.get("workflows")
    if not isinstance(workflows, dict):
        errors.append("workflows must be an object")
        workflows = {}
    for name in REQUIRED_WORKFLOWS:
        if name not in workflows:
            errors.append(f"workflows.{name} missing")
    for name, raw_wf in workflows.items():
        path = f"workflows.{name}"
        wf = _obj(raw_wf, path, errors)
        if wf is None:
            continue
        _keys(wf, WORKFLOW_KEYS, path, errors)
        if not _nonempty(wf.get("cadence")):
            errors.append(f"{path}.cadence required")
        steps = wf.get("steps")
        if not isinstance(steps, list) or not steps:
            errors.append(f"{path}.steps must be a non-empty list")
            continue
        for si, raw_step in enumerate(steps):
            spath = f"{path}.steps[{si}]"
            step = _obj(raw_step, spath, errors)
            if step is None:
                continue
            _keys(step, STEP_KEYS, spath, errors)
            for field in ("step_id", "role", "action", "output"):
                if not _nonempty(step.get(field)):
                    errors.append(f"{spath}.{field} required")
            flag = step.get("external_facing")
            if not isinstance(flag, bool):
                errors.append(f"{spath}.external_facing must be boolean")
            action = step.get("action")
            looks_external = isinstance(action, str) and EXTERNAL_ACTION_RE.search(action) is not None
            if flag is True or looks_external or "human_approval" in step:
                if flag is False and looks_external:
                    errors.append(f"{spath}: action text implies an external action but external_facing is false")
                _approval_ok(step, spath, errors)
            refs = step.get("pillar_refs", [])
            if not isinstance(refs, list):
                errors.append(f"{spath}.pillar_refs must be a list")
                refs = []
            for ref in refs:
                if not isinstance(ref, str) or ref not in ids:
                    errors.append(f"{spath}.pillar_refs references unknown pillar {ref!r}")
    return errors


# ---------------------------------------------------------------- V11
def validate_relationships(doc: Any) -> list[str]:
    errors: list[str] = []
    doc = _common(doc, {"relationships"}, errors)
    if doc is None:
        return errors
    records = doc.get("relationships")
    if not isinstance(records, list) or not records:
        errors.append("relationships must be a non-empty list")
        return errors
    for index, raw in enumerate(records):
        path = f"relationships[{index}]"
        rec = _obj(raw, path, errors)
        if rec is None:
            continue
        _keys(rec, REL_KEYS, path, errors)
        if not _nonempty(rec.get("contact_ref")):
            errors.append(f"{path}.contact_ref required (opaque synthetic reference)")
        if rec.get("synthetic_person") is not True:
            errors.append(f"{path}.synthetic_person must be true")
        consent = rec.get("consent")
        if not isinstance(consent, dict) or consent.get("state") not in CONSENT_STATES:
            errors.append(f"{path}.consent.state must be one of {CONSENT_STATES}")
            consent = {}
        else:
            _keys(consent, CONSENT_KEYS, f"{path}.consent", errors)
            if consent["state"] == "granted" and not (_nonempty(consent.get("evidence_ref")) and _ts(consent.get("recorded_at"))):
                errors.append(f"{path}.consent granted requires evidence_ref and recorded_at")
        source = rec.get("source")
        if not isinstance(source, dict):
            errors.append(f"{path}.source needs description and retrieved_at")
        else:
            _keys(source, SOURCE_KEYS, f"{path}.source", errors)
            if not _nonempty(source.get("description")) or not _ts(source.get("retrieved_at")):
                errors.append(f"{path}.source needs description and retrieved_at")
            elif not _http_url(source.get("url")) and source.get("kind") != "user_provided":
                errors.append(f"{path}.source needs a url or kind=user_provided")
        drafts = rec.get("outreach_drafts", [])
        if not isinstance(drafts, list):
            errors.append(f"{path}.outreach_drafts must be a list")
            drafts = []
        for di, raw_draft in enumerate(drafts):
            dpath = f"{path}.outreach_drafts[{di}]"
            draft = _obj(raw_draft, dpath, errors)
            if draft is None:
                continue
            _keys(draft, DRAFT_KEYS, dpath, errors)
            if not _nonempty(draft.get("draft_id")):
                errors.append(f"{dpath}.draft_id required")
            if not isinstance(draft.get("body"), str):
                errors.append(f"{dpath}.body must be a string")
            if draft.get("state") not in DRAFT_STATES:
                errors.append(f"{dpath}.state must be one of {DRAFT_STATES}")
            if draft.get("state") == "ready_for_human_send":
                if consent.get("state") != "granted":
                    errors.append(f"{dpath} cannot be ready_for_human_send without recorded consent")
                if _approval_state(draft) == "rejected":
                    errors.append(f"{dpath} cannot be ready_for_human_send with a rejected human_approval")
            _approval_ok(draft, dpath, errors)
    return errors


def mark_outreach_ready(record: Any, draft_id: str) -> dict[str, Any]:
    """Return a copy of the record with one draft moved to ready_for_human_send.

    Refuses without granted consent, or for a rejected draft or one whose
    human_approval is missing or rejected. Never sends: ready means a human may send.
    """
    if not isinstance(record, dict):
        raise VisibilityError("record must be an object")
    consent = record.get("consent")
    if not isinstance(consent, dict) or consent.get("state") != "granted" or not consent.get("evidence_ref"):
        raise VisibilityError("outreach cannot be marked ready without recorded consent")
    result = json.loads(json.dumps(record))
    drafts = result.get("outreach_drafts")
    for draft in drafts if isinstance(drafts, list) else []:
        if isinstance(draft, dict) and draft.get("draft_id") == draft_id:
            if draft.get("state") == "rejected":
                raise VisibilityError("a rejected draft cannot be marked ready")
            approval = draft.get("human_approval")
            if not isinstance(approval, dict) or approval.get("required") is not True:
                raise VisibilityError("draft has no valid human_approval")
            if approval.get("state") == "rejected":
                raise VisibilityError("draft human_approval is rejected")
            draft["state"] = "ready_for_human_send"
            return result
    raise VisibilityError(f"unknown draft {draft_id}")


# ---------------------------------------------------------------- V14
def validate_discovery(doc: Any) -> list[str]:
    errors: list[str] = []
    doc = _common(doc, {"freshness_window_days", "items"}, errors)
    if doc is None:
        return errors
    window = doc.get("freshness_window_days")
    if not isinstance(window, int) or isinstance(window, bool) or window <= 0:
        errors.append("freshness_window_days must be a positive integer")
    items = doc.get("items")
    if not isinstance(items, list) or not items:
        errors.append("items must be a non-empty list")
        return errors
    seen: set[str] = set()
    for index, raw in enumerate(items):
        path = f"items[{index}]"
        item = _obj(raw, path, errors)
        if item is None:
            continue
        _keys(item, ITEM_KEYS, path, errors)
        iid = item.get("item_id")
        if not _nonempty(iid):
            errors.append(f"{path}.item_id required and must be a string")
        elif iid in seen:
            errors.append(f"{path}.item_id duplicate")
        else:
            seen.add(iid)
        if item.get("kind") not in {"community", "event"}:
            errors.append(f"{path}.kind must be community or event")
        if not _nonempty(item.get("name")):
            errors.append(f"{path}.name required")
        if not _http_url(item.get("source_url")):
            errors.append(f"{path}.source_url must be an http(s) URL")
        if not _ts(item.get("source_retrieved_at")):
            errors.append(f"{path}.source_retrieved_at must be a timezone-aware ISO timestamp")
        if item.get("kind") == "event" and not _ts(item.get("event_start")):
            errors.append(f"{path}.event_start required for events")
        _approval_ok(item, path, errors)
    return errors


def evaluate_discovery(doc: Any, now: datetime) -> dict[str, Any]:
    errors = validate_discovery(doc)
    if errors:
        raise VisibilityError("; ".join(errors))
    window = timedelta(days=doc["freshness_window_days"])
    recommended, stale, excluded = [], [], []
    for item in doc["items"]:
        age = now - _ts(item["source_retrieved_at"])
        entry = {"item_id": item["item_id"], "age_days": round(age.total_seconds() / 86400, 2)}
        if age < -CLOCK_SKEW:
            excluded.append({**entry, "reason": "source_retrieved_at is in the future"})
        elif age > window:
            stale.append({**entry, "flag": "stale"})
            excluded.append({**entry, "reason": "stale: older than freshness window"})
        elif item["kind"] == "event" and _ts(item["event_start"]) < now:
            excluded.append({**entry, "reason": "event already started"})
        elif item["human_approval"]["state"] == "rejected":
            excluded.append({**entry, "reason": "human rejected"})
        else:
            recommended.append({**entry, "name": item["name"], "source_url": item["source_url"],
                                "human_approval_state": item["human_approval"]["state"]})
    return {"evaluated_at": now.isoformat(), "freshness_window_days": doc["freshness_window_days"],
            "recommended": recommended, "flagged_stale": stale, "excluded": excluded, "safety": dict(SAFETY)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["brand", "relationships", "discovery"])
    parser.add_argument("path")
    parser.add_argument("--now", help="ISO timestamp for discovery freshness (default: current UTC)")
    args = parser.parse_args(argv)
    with open(args.path, encoding="utf-8") as handle:
        doc = json.load(handle)
    if args.kind == "discovery":
        now = _ts(args.now) if args.now else datetime.now(timezone.utc)
        if now is None:
            parser.error("--now must be a timezone-aware ISO timestamp")
        try:
            print(json.dumps(evaluate_discovery(doc, now), indent=2))
        except VisibilityError as exc:
            print(f"INVALID: {exc}", file=sys.stderr)
            return 1
        return 0
    errors = validate_brand_model(doc) if args.kind == "brand" else validate_relationships(doc)
    for err in errors:
        print(f"INVALID: {err}", file=sys.stderr)
    if not errors:
        print(json.dumps({"valid": True, "safety": SAFETY}))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
