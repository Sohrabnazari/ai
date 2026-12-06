#!/usr/bin/env python3
"""Offline contract for V12: consent-aware follow-up and relationship maintenance.

A follow-up is a draft for one relationship. It may exist as a candidate only when
the relationship has current recorded consent (granted, evidence, not expired, not
withdrawn) at the moment of every check. Consent is re-evaluated on each call, so a
follow-up that was fine at one check is blocked at a later check once consent has
expired or been withdrawn. A human approval is bound to the follow-up content hash;
editing the body or retargeting the follow-up invalidates it. ready_for_human_send
only means a human may send by hand outside this repository; nothing is sent here.

`now` is caller-supplied. No network, no contact sync, stdlib only.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.content_proposal import HASH_RE, alias, is_id, require_now, strict_ts  # noqa: E402
from tools.personal_visibility_v4_v11_v14 import CLOCK_SKEW, SAFETY, _common, _keys, _nonempty, _obj  # noqa: E402

FOLLOWUP_STATES = ("draft", "needs_review", "ready_for_human_send", "rejected")
REL_KEYS = {"contact_ref", "synthetic_person", "consent", "followups"}
CONSENT_KEYS = {"state", "evidence_ref", "recorded_at", "expires_at"}
FOLLOWUP_KEYS = {"followup_id", "state", "author", "body", "approvals"}
APPROVAL_KEYS = {"reviewer", "decision", "approved_at", "expires_at", "content_hash"}
MAX_TTL = timedelta(days=30)
DEFAULT_TTL = timedelta(days=7)


class FollowupError(ValueError):
    pass


def followup_hash(contact_ref: str, followup: dict[str, Any]) -> str:
    """Hash over target contact, id, author and body. Approvals and state excluded."""
    content = {"contact_ref": contact_ref, "followup_id": followup.get("followup_id"),
               "author": followup.get("author"), "body": followup.get("body")}
    blob = json.dumps(content, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(blob.encode("ascii")).hexdigest()


def consent_current(rel: Any, now: datetime) -> tuple[bool, str]:
    """(True, '') only for granted, evidenced, recorded in the past, unexpired consent."""
    consent = rel.get("consent") if isinstance(rel, dict) else None
    if not isinstance(consent, dict):
        return False, "no consent record"
    state = consent.get("state")
    if state != "granted":
        return False, f"consent state is {state!r}, not granted"
    if not _nonempty(consent.get("evidence_ref")):
        return False, "consent has no evidence_ref"
    recorded, expires = strict_ts(consent.get("recorded_at")), strict_ts(consent.get("expires_at"))
    if recorded is None or expires is None:
        return False, "consent needs strict recorded_at and expires_at"
    if recorded > now:
        return False, "consent recorded_at is in the future"
    if now >= expires:
        return False, "consent expired"
    return True, ""


def validate_followups(doc: Any) -> list[str]:
    errors: list[str] = []
    doc = _common(doc, {"relationships"}, errors)
    if doc is None:
        return errors
    rels = doc.get("relationships")
    if not isinstance(rels, list) or not rels:
        errors.append("relationships must be a non-empty list")
        return errors
    seen_refs: set[str] = set()
    seen_fu: set[str] = set()
    for i, raw in enumerate(rels):
        path = f"relationships[{i}]"
        rel = _obj(raw, path, errors)
        if rel is None:
            continue
        _keys(rel, REL_KEYS, path, errors)
        ref = rel.get("contact_ref")
        if not is_id(ref):
            errors.append(f"{path}.contact_ref must be a canonical lowercase ascii id")
        elif alias(ref) in seen_refs:
            errors.append(f"{path}.contact_ref duplicate or lookalike: {ref}")
        else:
            seen_refs.add(alias(ref))
        if rel.get("synthetic_person") is not True:
            errors.append(f"{path}.synthetic_person must be true")
        consent = _obj(rel.get("consent"), f"{path}.consent", errors)
        if consent is not None:
            _keys(consent, CONSENT_KEYS, f"{path}.consent", errors)
            if consent.get("state") not in ("none", "requested", "granted", "declined", "withdrawn"):
                errors.append(f"{path}.consent.state invalid")
            if consent.get("state") == "granted":
                a, b = strict_ts(consent.get("recorded_at")), strict_ts(consent.get("expires_at"))
                if not _nonempty(consent.get("evidence_ref")) or a is None or b is None:
                    errors.append(f"{path}.consent granted requires evidence_ref, recorded_at and expires_at")
                elif b <= a:
                    errors.append(f"{path}.consent.expires_at must be after recorded_at")
        fus = rel.get("followups", [])
        if not isinstance(fus, list):
            errors.append(f"{path}.followups must be a list")
            continue
        for j, rawf in enumerate(fus):
            fpath = f"{path}.followups[{j}]"
            fu = _obj(rawf, fpath, errors)
            if fu is None:
                continue
            _keys(fu, FOLLOWUP_KEYS, fpath, errors)
            fid = fu.get("followup_id")
            if not is_id(fid):
                errors.append(f"{fpath}.followup_id must be a canonical lowercase ascii id")
            elif alias(fid) in seen_fu:
                errors.append(f"{fpath}.followup_id duplicate or lookalike: {fid}")
            else:
                seen_fu.add(alias(fid))
            if fu.get("state") not in FOLLOWUP_STATES:
                errors.append(f"{fpath}.state must be one of {FOLLOWUP_STATES}")
            if not is_id(fu.get("author")):
                errors.append(f"{fpath}.author must be a canonical lowercase ascii id")
            if not _nonempty(fu.get("body")):
                errors.append(f"{fpath}.body required")
            approvals = fu.get("approvals", [])
            if not isinstance(approvals, list):
                errors.append(f"{fpath}.approvals must be a list")
                continue
            for k, rawa in enumerate(approvals):
                apath = f"{fpath}.approvals[{k}]"
                ap = _obj(rawa, apath, errors)
                if ap is None:
                    continue
                _keys(ap, APPROVAL_KEYS, apath, errors)
                if not is_id(ap.get("reviewer")):
                    errors.append(f"{apath}.reviewer must be a canonical lowercase ascii id")
                elif is_id(fu.get("author")) and alias(ap["reviewer"]) == alias(fu["author"]):
                    errors.append(f"{apath}.reviewer must differ from the author")
                if ap.get("decision") not in ("approved", "rejected"):
                    errors.append(f"{apath}.decision must be approved or rejected")
                a, b = strict_ts(ap.get("approved_at")), strict_ts(ap.get("expires_at"))
                if a is None or b is None or b <= a:
                    errors.append(f"{apath} needs strict approved_at and later expires_at")
                if not (isinstance(ap.get("content_hash"), str) and HASH_RE.fullmatch(ap["content_hash"])):
                    errors.append(f"{apath}.content_hash must be 64 lowercase hex characters")
    return errors


def _valid_approval(rel: dict[str, Any], fu: dict[str, Any], now: datetime) -> tuple[dict[str, Any] | None, str]:
    """A rejection of the current hash is sticky: it blocks even after its own expiry."""
    current = followup_hash(rel["contact_ref"], fu)
    matching = [a for a in fu.get("approvals", []) if a.get("content_hash") == current]
    if not matching:
        return None, "no approval bound to the current content hash" if fu.get("approvals") else "no approval recorded"
    if any(a["decision"] == "rejected" for a in matching):
        return None, "a reviewer rejected this exact content"
    recorded = strict_ts(rel["consent"].get("recorded_at"))
    for a in sorted((a for a in matching if now < strict_ts(a["expires_at"])), key=lambda a: strict_ts(a["approved_at"])):
        start = strict_ts(a["approved_at"])
        if recorded is not None and start < recorded:
            continue
        if start - now <= CLOCK_SKEW:
            return a, ""
    return None, "approval expired, not yet valid or older than the consent record"


def evaluate_followups(doc: Any, now: datetime) -> dict[str, Any]:
    """Per follow-up decision at `now`. Consent is checked now, not trusted from stored state."""
    require_now(now, FollowupError)
    errors = validate_followups(doc)
    if errors:
        raise FollowupError("; ".join(errors))
    results = []
    for rel in doc["relationships"]:
        ok, why = consent_current(rel, now)
        for fu in rel.get("followups", []):
            entry = {"followup_id": fu["followup_id"], "contact_ref": rel["contact_ref"],
                     "stored_state": fu["state"], "content_hash": followup_hash(rel["contact_ref"], fu)}
            if fu["state"] == "rejected":
                entry.update(effective_state="rejected", blocked_reason="rejected by a human")
            elif not ok:
                entry.update(effective_state="blocked", blocked_reason=why)
            else:
                approval, reason = _valid_approval(rel, fu, now)
                if approval is None:
                    entry.update(effective_state="draft_awaiting_approval", blocked_reason=reason)
                else:
                    entry.update(effective_state="ready_for_human_send", blocked_reason=None,
                                 approved_by=approval["reviewer"])
            if fu["state"] == "ready_for_human_send" and entry["effective_state"] != "ready_for_human_send":
                entry["stale_stored_state"] = True
            results.append(entry)
    return {"evaluated_at": now.isoformat(), "followups": results, "safety": dict(SAFETY)}


def _find(doc: Any, contact_ref: str, followup_id: str) -> tuple[dict[str, Any], dict[str, Any]]:
    for rel in doc.get("relationships", []):
        if rel.get("contact_ref") == contact_ref:
            for fu in rel.get("followups", []):
                if fu.get("followup_id") == followup_id:
                    return rel, fu
    raise FollowupError(f"unknown follow-up {contact_ref}/{followup_id}")


def create_draft(doc: Any, contact_ref: str, followup_id: str, author: str, body: str, now: datetime) -> dict[str, Any]:
    """Return a copy with a new draft follow-up. Refused without current consent."""
    require_now(now, FollowupError)
    errors = validate_followups(doc)
    if errors:
        raise FollowupError("; ".join(errors))
    result = copy.deepcopy(doc)
    rel = next((r for r in result["relationships"] if r["contact_ref"] == contact_ref), None)
    if rel is None:
        raise FollowupError(f"unknown contact {contact_ref!r}")
    ok, why = consent_current(rel, now)
    if not ok:
        raise FollowupError(f"follow-up refused: {why}")
    rel.setdefault("followups", []).append({"followup_id": followup_id, "state": "draft", "author": author, "body": body})
    errors = validate_followups(result)
    if errors:
        raise FollowupError("; ".join(errors))
    return result


def approve_followup(doc: Any, contact_ref: str, followup_id: str, reviewer: str, now: datetime,
                     ttl: timedelta = DEFAULT_TTL) -> dict[str, Any]:
    require_now(now, FollowupError)
    errors = validate_followups(doc)
    if errors:
        raise FollowupError("; ".join(errors))
    if not isinstance(ttl, timedelta) or not timedelta(0) < ttl <= MAX_TTL:
        raise FollowupError("ttl must be positive and within 30 days")
    result = copy.deepcopy(doc)
    rel, fu = _find(result, contact_ref, followup_id)
    ok, why = consent_current(rel, now)
    if not ok:
        raise FollowupError(f"approval refused: {why}")
    if fu["state"] == "rejected":
        raise FollowupError("a rejected follow-up cannot be approved")
    if not is_id(reviewer) or alias(reviewer) == alias(fu["author"]):
        raise FollowupError("reviewer must be a canonical id distinct from the author")
    if any(a.get("decision") == "rejected" and a.get("content_hash") == followup_hash(contact_ref, fu)
           for a in fu.get("approvals", [])):
        raise FollowupError("a reviewer rejected this exact content")
    fu.setdefault("approvals", []).append({
        "reviewer": reviewer, "decision": "approved", "approved_at": now.isoformat(),
        "expires_at": (now + ttl).isoformat(), "content_hash": followup_hash(contact_ref, fu)})
    return result


def mark_ready(doc: Any, contact_ref: str, followup_id: str, now: datetime) -> dict[str, Any]:
    """Move one follow-up to ready_for_human_send. Needs current consent and a valid hash-bound approval."""
    require_now(now, FollowupError)
    errors = validate_followups(doc)
    if errors:
        raise FollowupError("; ".join(errors))
    result = copy.deepcopy(doc)
    rel, fu = _find(result, contact_ref, followup_id)
    ok, why = consent_current(rel, now)
    if not ok:
        raise FollowupError(f"cannot mark ready: {why}")
    if fu["state"] == "rejected":
        raise FollowupError("a rejected follow-up cannot be marked ready")
    approval, reason = _valid_approval(rel, fu, now)
    if approval is None:
        raise FollowupError(f"cannot mark ready: {reason}")
    fu["state"] = "ready_for_human_send"
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("--now", required=True, help="timezone-aware ISO timestamp")
    args = parser.parse_args(argv)
    now = strict_ts(args.now)
    if now is None:
        parser.error("--now must be a strict timezone-aware ISO timestamp")
    try:
        print(json.dumps(evaluate_followups(json.loads(Path(args.path).read_text(encoding="utf-8")), now), indent=2))
    except FollowupError as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
