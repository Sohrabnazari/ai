#!/usr/bin/env python3
"""Offline validators for V4 (brand/pillar/workflow model), V11 (relationship
context) and V14 (community/event discovery with source freshness).

Draft-first: this module never publishes, sends, follows, messages or connects.
No network access. All inputs are caller-supplied JSON documents; the shipped
fixtures are synthetic. Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import urlparse

REQUIRED_WORKFLOWS = ("profile", "content", "community", "weekly")
FORBIDDEN_STATES = {"published", "sent", "posted", "delivered", "scheduled", "submitted"}
CONSENT_STATES = ("none", "requested", "granted", "declined", "withdrawn")
DRAFT_STATES = ("draft", "needs_review", "ready_for_human_send", "rejected")
SAFETY = {"published": False, "sent": False, "external_writes": False, "network": False}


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
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _common(doc: dict[str, Any], errors: list[str]) -> None:
    if doc.get("synthetic") is not True:
        errors.append("document must declare synthetic=true (no real data in this repository)")
    if doc.get("live_evidence") is not False:
        errors.append("document must declare live_evidence=false")


def _scan_states(node: Any, path: str, errors: list[str]) -> None:
    """Reject any state/status value implying publication or sending."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in {"state", "status", "draft_state"} and isinstance(value, str) and value in FORBIDDEN_STATES:
                errors.append(f"{path}.{key}: '{value}' is forbidden; this tool is draft-first")
            _scan_states(value, f"{path}.{key}", errors)
    elif isinstance(node, list):
        for index, item in enumerate(node):
            _scan_states(item, f"{path}[{index}]", errors)


def _approval_ok(item: dict[str, Any], path: str, errors: list[str]) -> None:
    approval = item.get("human_approval")
    if not isinstance(approval, dict):
        errors.append(f"{path}: external-facing item requires a human_approval object")
        return
    if approval.get("required") is not True:
        errors.append(f"{path}.human_approval.required must be true")
    if approval.get("state") not in {"pending", "approved", "rejected"}:
        errors.append(f"{path}.human_approval.state must be pending, approved or rejected")
    if approval.get("state") == "approved" and not (_nonempty(approval.get("approved_by")) and _ts(approval.get("approved_at"))):
        errors.append(f"{path}.human_approval approved requires approved_by and approved_at")


# ---------------------------------------------------------------- V4
def validate_brand_model(doc: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    _common(doc, errors)
    _scan_states(doc, "$", errors)
    pillars = doc.get("pillars")
    if not isinstance(pillars, list) or not pillars:
        errors.append("pillars must be a non-empty list")
        pillars = []
    ids: set[str] = set()
    for index, pillar in enumerate(pillars):
        path = f"pillars[{index}]"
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
        if not isinstance(evidence, dict) or not _nonempty(evidence.get("description")) or not evidence.get("acceptable_sources"):
            errors.append(f"{path}.evidence_requirement needs description and acceptable_sources")
        if pillar.get("hypothesis_status") not in {"hypothesis", "confirmed"}:
            errors.append(f"{path}.hypothesis_status must be hypothesis or confirmed")
        elif pillar["hypothesis_status"] == "confirmed" and not pillar.get("confirmation_ref"):
            errors.append(f"{path} confirmed pillar needs confirmation_ref (real audit evidence)")
    workflows = doc.get("workflows")
    if not isinstance(workflows, dict):
        errors.append("workflows must be an object")
        workflows = {}
    for name in REQUIRED_WORKFLOWS:
        wf = workflows.get(name)
        path = f"workflows.{name}"
        if not isinstance(wf, dict):
            errors.append(f"{path} missing")
            continue
        if not wf.get("steps"):
            errors.append(f"{path}.steps must be non-empty")
        for si, step in enumerate(wf.get("steps") or []):
            spath = f"{path}.steps[{si}]"
            for field in ("step_id", "role", "action", "output"):
                if not _nonempty(step.get(field)):
                    errors.append(f"{spath}.{field} required")
            if not isinstance(step.get("external_facing"), bool):
                errors.append(f"{spath}.external_facing must be boolean")
            elif step["external_facing"]:
                _approval_ok(step, spath, errors)
            for ref in step.get("pillar_refs", []):
                if ref not in ids:
                    errors.append(f"{spath}.pillar_refs references unknown pillar {ref}")
        if not wf.get("cadence"):
            errors.append(f"{path}.cadence required")
    return errors


# ---------------------------------------------------------------- V11
def validate_relationships(doc: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    _common(doc, errors)
    _scan_states(doc, "$", errors)
    records = doc.get("relationships")
    if not isinstance(records, list) or not records:
        errors.append("relationships must be a non-empty list")
        return errors
    for index, rec in enumerate(records):
        path = f"relationships[{index}]"
        if not _nonempty(rec.get("contact_ref")):
            errors.append(f"{path}.contact_ref required (opaque synthetic reference)")
        if rec.get("synthetic_person") is not True:
            errors.append(f"{path}.synthetic_person must be true")
        consent = rec.get("consent")
        if not isinstance(consent, dict) or consent.get("state") not in CONSENT_STATES:
            errors.append(f"{path}.consent.state must be one of {CONSENT_STATES}")
            consent = {}
        elif consent["state"] == "granted" and not (_nonempty(consent.get("evidence_ref")) and _ts(consent.get("recorded_at"))):
            errors.append(f"{path}.consent granted requires evidence_ref and recorded_at")
        source = rec.get("source")
        if not isinstance(source, dict) or not _nonempty(source.get("description")) or not _ts(source.get("retrieved_at")):
            errors.append(f"{path}.source needs description and retrieved_at")
        elif not _http_url(source.get("url")) and source.get("kind") != "user_provided":
            errors.append(f"{path}.source needs a url or kind=user_provided")
        for di, draft in enumerate(rec.get("outreach_drafts", [])):
            dpath = f"{path}.outreach_drafts[{di}]"
            if draft.get("state") not in DRAFT_STATES:
                errors.append(f"{dpath}.state must be one of {DRAFT_STATES}")
            if draft.get("state") == "ready_for_human_send" and consent.get("state") != "granted":
                errors.append(f"{dpath} cannot be ready_for_human_send without recorded consent")
            _approval_ok(draft, dpath, errors)
    return errors


def mark_outreach_ready(record: dict[str, Any], draft_id: str) -> dict[str, Any]:
    """Return a copy of the record with one draft moved to ready_for_human_send.

    Refuses without granted consent. Never sends: ready means a human may send.
    """
    consent = record.get("consent") or {}
    if consent.get("state") != "granted" or not consent.get("evidence_ref"):
        raise VisibilityError("outreach cannot be marked ready without recorded consent")
    result = json.loads(json.dumps(record))
    for draft in result.get("outreach_drafts", []):
        if draft.get("draft_id") == draft_id:
            draft["state"] = "ready_for_human_send"
            return result
    raise VisibilityError(f"unknown draft {draft_id}")


# ---------------------------------------------------------------- V14
def validate_discovery(doc: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    _common(doc, errors)
    _scan_states(doc, "$", errors)
    window = doc.get("freshness_window_days")
    if not isinstance(window, int) or isinstance(window, bool) or window <= 0:
        errors.append("freshness_window_days must be a positive integer")
    items = doc.get("items")
    if not isinstance(items, list) or not items:
        errors.append("items must be a non-empty list")
        return errors
    seen: set[str] = set()
    for index, item in enumerate(items):
        path = f"items[{index}]"
        iid = item.get("item_id")
        if not _nonempty(iid) or iid in seen:
            errors.append(f"{path}.item_id required and unique")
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


def evaluate_discovery(doc: dict[str, Any], now: datetime) -> dict[str, Any]:
    errors = validate_discovery(doc)
    if errors:
        raise VisibilityError("; ".join(errors))
    window = timedelta(days=doc["freshness_window_days"])
    recommended, stale, excluded = [], [], []
    for item in doc["items"]:
        age = now - _ts(item["source_retrieved_at"])
        entry = {"item_id": item["item_id"], "age_days": round(age.total_seconds() / 86400, 2)}
        if age < -timedelta(minutes=5):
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
