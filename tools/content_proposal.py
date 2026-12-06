#!/usr/bin/env python3
"""Offline contract for V5: evidence-backed content proposals and editorial approval.

Draft-first: nothing here publishes, sends or schedules. No network access, stdlib
only. Inputs are caller-supplied JSON documents; shipped fixtures are synthetic.
Reuses the draft-first scanner from tools/personal_visibility_v4_v11_v14.py, so any
published/sent/scheduled state is rejected anywhere in a document.

Approval model: a human reviewer, distinct from the author, approves one exact
content hash. Any edit changes the hash and so invalidates the approval; approvals
also expire. Identifiers must already be canonical (lowercase ASCII); they are
never normalised, so case, whitespace and unicode-lookalike variants are refused
rather than silently matched.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.personal_visibility_v4_v11_v14 import (  # noqa: E402
    CLOCK_SKEW, FORBIDDEN_WORDS, SAFETY, _common, _http_url, _keys, _nonempty, _obj,
)

CHANNELS = ("linkedin", "blog", "newsletter")
ID_RE = re.compile(r"[a-z0-9](?:[a-z0-9._-]{0,62}[a-z0-9])")
TS_RE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})", re.ASCII)
STATE_WORDS = FORBIDDEN_WORDS | {"publish"}
HASH_RE = re.compile(r"[0-9a-f]{64}")
DISCLOSURE_FIELDS = ("ai_assistance", "affiliation", "sponsorship", "sender_identity", "unsubscribe_footer_text")
MAX_EVIDENCE_AGE = timedelta(days=90)
MAX_APPROVAL_TTL = timedelta(days=30)
DEFAULT_APPROVAL_TTL = timedelta(days=7)

PROPOSAL_KEYS = {"proposal_id", "channel", "author", "title", "body", "claims", "evidence", "disclosures", "approvals"}
CLAIM_KEYS = {"claim_id", "text", "evidence_refs"}
EVIDENCE_KEYS = {"evidence_id", "source", "retrieved_at", "sha256"}
SOURCE_KEYS = {"kind", "url", "description"}
APPROVAL_KEYS = {"reviewer", "decision", "approved_at", "expires_at", "content_hash"}
CONTENT_FIELDS = ("proposal_id", "channel", "author", "title", "body", "claims", "evidence", "disclosures")


class ProposalError(ValueError):
    pass


def strict_ts(value: Any) -> datetime | None:
    """Parse only full ISO form with Z or +hh:mm (no lowercase z, no compact forms)."""
    if not isinstance(value, str) or TS_RE.fullmatch(value) is None:
        return None
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
    except ValueError:
        return None
    return parsed if parsed.tzinfo else None


def alias(value: str) -> str:
    """Alias key for identity comparison: case-folded, separator runs collapsed, edges stripped."""
    return re.sub(r"[._-]+", "-", value.strip().casefold()).strip("-")


def require_now(now: Any, exc: type[Exception] | None = None) -> None:
    exc = exc or ProposalError
    if not isinstance(now, datetime):
        raise exc("now must be a datetime")
    if now.tzinfo is None or now.utcoffset() is None:
        raise exc("now must be timezone-aware")


def is_id(value: Any) -> bool:
    return isinstance(value, str) and value.isascii() and ID_RE.fullmatch(value) is not None


def content_hash(proposal: dict[str, Any]) -> str:
    """SHA-256 over the canonical JSON of the content fields (approvals excluded)."""
    content = {key: proposal.get(key) for key in CONTENT_FIELDS}
    blob = json.dumps(content, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(blob.encode("ascii")).hexdigest()


def _validate_evidence(items: Any, errors: list[str]) -> set[str]:
    ids: set[str] = set()
    if not isinstance(items, list) or not items:
        errors.append("evidence must be a non-empty list")
        return ids
    for index, raw in enumerate(items):
        path = f"evidence[{index}]"
        item = _obj(raw, path, errors)
        if item is None:
            continue
        _keys(item, EVIDENCE_KEYS, path, errors)
        eid = item.get("evidence_id")
        if not is_id(eid):
            errors.append(f"{path}.evidence_id must be a canonical lowercase ascii id")
        elif eid in ids:
            errors.append(f"{path}.evidence_id duplicate: {eid}")
        else:
            ids.add(eid)
        source = item.get("source")
        if not isinstance(source, dict):
            errors.append(f"{path}.source must be an object")
        else:
            _keys(source, SOURCE_KEYS, f"{path}.source", errors)
            if source.get("kind") == "url":
                if not _http_url(source.get("url")):
                    errors.append(f"{path}.source.url must be an http(s) URL when kind=url")
            elif source.get("kind") == "user_provided":
                if not _nonempty(source.get("description")):
                    errors.append(f"{path}.source.description required when kind=user_provided")
            else:
                errors.append(f"{path}.source.kind must be url or user_provided")
        if not strict_ts(item.get("retrieved_at")):
            errors.append(f"{path}.retrieved_at must be a timezone-aware ISO timestamp")
        digest = item.get("sha256")
        if not (isinstance(digest, str) and HASH_RE.fullmatch(digest)):
            errors.append(f"{path}.sha256 must be 64 lowercase hex characters")
    return ids


def _validate_claims(claims: Any, body: Any, evidence_ids: set[str], errors: list[str]) -> None:
    if not isinstance(claims, list) or not claims:
        errors.append("claims must be a non-empty list")
        return
    seen: set[str] = set()
    for index, raw in enumerate(claims):
        path = f"claims[{index}]"
        claim = _obj(raw, path, errors)
        if claim is None:
            continue
        _keys(claim, CLAIM_KEYS, path, errors)
        cid = claim.get("claim_id")
        if not is_id(cid):
            errors.append(f"{path}.claim_id must be a canonical lowercase ascii id")
        elif cid in seen:
            errors.append(f"{path}.claim_id duplicate: {cid}")
        else:
            seen.add(cid)
        text = claim.get("text")
        if not _nonempty(text):
            errors.append(f"{path}.text required")
        elif isinstance(body, str) and text not in body:
            errors.append(f"{path}.text must appear verbatim in body")
        refs = claim.get("evidence_refs")
        if not isinstance(refs, list) or not refs:
            errors.append(f"{path}: unsupported claim, evidence_refs must be a non-empty list")
            continue
        for ref in refs:
            if not isinstance(ref, str) or ref not in evidence_ids:
                errors.append(f"{path}.evidence_refs cites nonexistent evidence {ref!r}")


def _validate_approvals(raw: Any, author: Any, errors: list[str]) -> None:
    if raw is None:
        return
    if not isinstance(raw, list):
        errors.append("approvals must be a list")
        return
    for index, entry in enumerate(raw):
        path = f"approvals[{index}]"
        approval = _obj(entry, path, errors)
        if approval is None:
            continue
        _keys(approval, APPROVAL_KEYS, path, errors)
        if not is_id(approval.get("reviewer")):
            errors.append(f"{path}.reviewer must be a canonical lowercase ascii id")
        elif isinstance(author, str) and alias(approval["reviewer"]) == alias(author):
            errors.append(f"{path}.reviewer must not be the author (self-approval)")
        if approval.get("decision") not in {"approved", "rejected"}:
            errors.append(f"{path}.decision must be approved or rejected")
        start, end = strict_ts(approval.get("approved_at")), strict_ts(approval.get("expires_at"))
        if not start or not end:
            errors.append(f"{path} needs timezone-aware approved_at and expires_at")
        elif end <= start or end - start > MAX_APPROVAL_TTL:
            errors.append(f"{path}.expires_at must be after approved_at and within {MAX_APPROVAL_TTL.days} days")
        digest = approval.get("content_hash")
        if not (isinstance(digest, str) and HASH_RE.fullmatch(digest)):
            errors.append(f"{path}.content_hash must be 64 lowercase hex characters")


def _scan_state_fields(node: Any, path: str, errors: list[str], state_like: bool = False) -> None:
    """Flag publication/sending words inside state-like free text.

    State-like means: disclosures values, channel, and any value under a key
    containing 'status'. Body and title text is deliberately not word-scanned.
    """
    if isinstance(node, dict):
        for key, value in node.items():
            skey = str(key)
            like = state_like or skey == "disclosures" or skey == "channel" or "status" in skey.casefold()
            _scan_state_fields(value, f"{path}.{skey}", errors, like)
    elif isinstance(node, list):
        for index, item in enumerate(node):
            _scan_state_fields(item, f"{path}[{index}]", errors, state_like)
    elif state_like and isinstance(node, str):
        hit = set(re.split(r"[^a-z0-9]+", node.casefold())) & STATE_WORDS
        if hit:
            errors.append(f"{path}: contains publication/sending word(s) {sorted(hit)}; this tool is draft-first")


def validate_proposal(doc: Any) -> list[str]:
    errors: list[str] = []
    doc = _common(doc, PROPOSAL_KEYS, errors)
    if doc is None:
        return errors
    if not is_id(doc.get("proposal_id")):
        errors.append("proposal_id must be a canonical lowercase ascii id")
    if doc.get("channel") not in CHANNELS:
        errors.append(f"channel must be one of {CHANNELS}")
    if not is_id(doc.get("author")):
        errors.append("author must be a canonical lowercase ascii id")
    if "title" in doc and not _nonempty(doc.get("title")):
        errors.append("title must be a non-empty string when present")
    if not _nonempty(doc.get("body")):
        errors.append("body required")
    disclosures = doc.get("disclosures")
    if not isinstance(disclosures, dict):
        errors.append("disclosures must be an object")
    else:
        _keys(disclosures, set(DISCLOSURE_FIELDS), "disclosures", errors)
        for key, value in disclosures.items():
            if not _nonempty(value):
                errors.append(f"disclosures.{key} must be a non-empty string")
    _scan_state_fields(doc, "$", errors)
    evidence_ids = _validate_evidence(doc.get("evidence"), errors)
    _validate_claims(doc.get("claims"), doc.get("body"), evidence_ids, errors)
    _validate_approvals(doc.get("approvals"), doc.get("author"), errors)
    return errors


def evidence_problems(doc: dict[str, Any], now: datetime) -> list[str]:
    """Freshness problems for cited evidence (future-dated or older than 90 days)."""
    problems = []
    for item in doc.get("evidence", []):
        retrieved = strict_ts(item.get("retrieved_at"))
        if retrieved is None:
            problems.append(f"evidence {item.get('evidence_id')} has no valid retrieved_at")
        elif retrieved - now > CLOCK_SKEW:
            problems.append(f"evidence {item.get('evidence_id')} retrieved_at is in the future")
        elif now - retrieved > MAX_EVIDENCE_AGE:
            problems.append(f"evidence {item.get('evidence_id')} is stale (older than {MAX_EVIDENCE_AGE.days} days)")
    return problems


def _live_rejection(doc: dict[str, Any], current: str, now: datetime) -> bool:
    for entry in doc.get("approvals") or []:
        if entry.get("content_hash") == current and entry.get("decision") == "rejected":
            end = strict_ts(entry.get("expires_at"))
            if end is not None and now < end:
                return True
    return False


def valid_approvals(doc: Any, now: datetime) -> tuple[list[dict[str, Any]], list[str]]:
    """All currently valid approvals for the current hash (earliest first), or ([], reasons).

    Expired entries never mask a valid one; an unexpired rejection of the same
    content blocks everything; an expired rejection is ignored.
    """
    require_now(now)
    errors = validate_proposal(doc)
    if errors:
        return [], ["proposal invalid: " + "; ".join(errors)]
    blocking = evidence_problems(doc, now)
    current = content_hash(doc)
    approvals = doc.get("approvals") or []
    matching = [a for a in approvals if a.get("content_hash") == current]
    if _live_rejection(doc, current, now):
        blocking.append("a reviewer rejected this exact content")
    soft: list[str] = []
    valid = []
    if not approvals:
        soft.append("no approval recorded")
    elif not matching:
        soft.append("approval is bound to a different content hash (proposal was edited)")
    for approval in matching:
        if approval["decision"] != "approved":
            continue
        start, end = strict_ts(approval["approved_at"]), strict_ts(approval["expires_at"])
        if start - now > CLOCK_SKEW:
            soft.append("approval approved_at is in the future")
        elif now >= end:
            soft.append("approval expired")
        else:
            valid.append(approval)
    if blocking:
        return [], blocking
    if not valid:
        return [], soft or ["no valid approval"]
    valid.sort(key=lambda a: (strict_ts(a["approved_at"]), a["reviewer"]))
    return valid, []


def check_approval(doc: Any, now: datetime) -> tuple[dict[str, Any] | None, list[str]]:
    """Return (earliest valid approval for the current hash, []) or (None, reasons)."""
    valid, reasons = valid_approvals(doc, now)
    return (valid[0], []) if valid else (None, reasons)


def approve(doc: Any, reviewer: str, now: datetime, ttl: timedelta = DEFAULT_APPROVAL_TTL) -> dict[str, Any]:
    """Return a copy of the proposal with a human approval bound to its current hash."""
    if not isinstance(doc, dict):
        raise ProposalError("proposal must be an object")
    require_now(now)
    if not isinstance(ttl, timedelta):
        raise ProposalError("ttl must be a timedelta")
    errors = validate_proposal(doc)
    if errors:
        raise ProposalError("proposal invalid: " + "; ".join(errors))
    if not is_id(reviewer):
        raise ProposalError("reviewer must be a canonical lowercase ascii id")
    if alias(reviewer) == alias(doc["author"]):
        raise ProposalError("reviewer must be distinct from the author")
    if not timedelta(0) < ttl <= MAX_APPROVAL_TTL:
        raise ProposalError(f"ttl must be positive and within {MAX_APPROVAL_TTL.days} days")
    problems = evidence_problems(doc, now)
    if problems:
        raise ProposalError("; ".join(problems))
    current = content_hash(doc)
    if _live_rejection(doc, current, now):
        raise ProposalError("an unexpired rejection exists for this exact content")
    result = copy.deepcopy(doc)
    result.setdefault("approvals", []).append({
        "reviewer": reviewer, "decision": "approved", "approved_at": now.isoformat(),
        "expires_at": (now + ttl).isoformat(), "content_hash": current,
    })
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("--now", help="ISO timestamp (default: current UTC)")
    args = parser.parse_args(argv)
    now = strict_ts(args.now) if args.now else datetime.now(timezone.utc)
    if now is None:
        parser.error("--now must be a strict timezone-aware ISO timestamp (Z or +hh:mm)")
    with open(args.path, encoding="utf-8") as handle:
        doc = json.load(handle)
    errors = validate_proposal(doc)
    for err in errors:
        print(f"INVALID: {err}", file=sys.stderr)
    if errors:
        return 1
    approval, reasons = check_approval(doc, now)
    print(json.dumps({"valid": True, "content_hash": content_hash(doc), "approved": approval is not None,
                      "approval_problems": reasons, "safety": SAFETY}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
