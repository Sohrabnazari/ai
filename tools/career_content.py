#!/usr/bin/env python3
"""N4 offline LinkedIn content workflow: story bank, profile optimizer, calendar, drafts. Draft-first, human-approved.

No LinkedIn access, no scraping, no posting. 'published' can only be recorded after a human approval of the exact content.
"""
from __future__ import annotations

import datetime as dt
import hashlib

KINDS = ("story_bank_entry", "profile_suggestion", "calendar_item", "post", "comment", "reply")
STATES = ("draft", "proposed", "approved", "published", "rejected")
STAR = ("situation", "task", "action", "result")
INTERVIEW_QUESTIONS = {
    "situation": "Describe the context and the problem you faced.",
    "task": "What were you responsible for delivering?",
    "action": "What did you personally do, and why?",
    "result": "What changed, with a measurable outcome or an honest unknown?",
}


class ContentError(ValueError):
    pass


def content_hash(body: str) -> str:
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def new_draft(kind: str, title: str, body: str, draft_id: str, parent_ref: str | None = None,
              evidence_refs: list[str] | None = None) -> dict:
    if kind not in KINDS:
        raise ContentError(f"unknown kind {kind}")
    if kind in ("comment", "reply") and not parent_ref:
        raise ContentError(f"{kind} drafts need a parent_ref to the post being answered")
    if not body.strip():
        raise ContentError("empty body")
    return {"schema_version": "1.0.0", "draft_id": draft_id, "kind": kind, "title": title, "body": body,
            "content_sha256": content_hash(body), "parent_ref": parent_ref, "evidence_refs": evidence_refs or [],
            "state": "draft", "approval": None, "publication": None, "auto_publish": False}


def _check_approval(d: dict) -> None:
    a = d.get("approval")
    if not a or a.get("approver_type") != "human" or not a.get("approver"):
        raise ContentError("no recorded human approval")
    if a.get("content_sha256") != content_hash(d["body"]):
        raise ContentError("approval does not match current content; re-approve after edits")


def approve(draft: dict, approver: str, approver_type: str, approved_at: str) -> dict:
    if approver_type != "human":
        raise ContentError("only a human can approve content")
    if draft.get("state") not in ("draft", "proposed"):
        raise ContentError(f"only a draft or proposed item can be approved, not {draft.get('state')!r}")
    out = dict(draft)
    out["approval"] = {"approver": approver, "approver_type": "human", "approved_at": approved_at,
                       "content_sha256": content_hash(draft["body"])}
    out["state"] = "approved"
    return out


def edit(draft: dict, body: str) -> dict:
    out = dict(draft)
    out.update(body=body, content_sha256=content_hash(body), state="draft", approval=None, publication=None)
    return out


def record_published(draft: dict, published_by: str, published_at: str) -> dict:
    """Record that the human published manually. The tool performs no publishing."""
    _check_approval(draft)
    if draft["state"] != "approved":
        raise ContentError("only an approved draft can be recorded as published")
    out = dict(draft)
    out["state"] = "published"
    out["publication"] = {"published_by": published_by, "published_at": published_at, "manual": True}
    return out


def validate_draft(d: dict) -> None:
    if d["kind"] not in KINDS or d["state"] not in STATES:
        raise ContentError("bad kind or state")
    if d["content_sha256"] != content_hash(d["body"]):
        raise ContentError("content hash mismatch")
    if d.get("auto_publish"):
        raise ContentError("auto_publish is not allowed")
    if d["state"] in ("approved", "published"):
        _check_approval(d)
    if d["state"] == "published" and not (d.get("publication") or {}).get("manual"):
        raise ContentError("published requires a manual publication record")
    if d["state"] in ("draft", "proposed", "rejected") and d.get("publication"):
        raise ContentError("unpublished draft carries a publication record")


def interview_questions() -> list[dict]:
    return [{"field": f, "question": INTERVIEW_QUESTIONS[f]} for f in STAR]


def build_story(answers: dict, draft_id: str, evidence_refs: list[str]) -> dict:
    missing = [f for f in STAR if not str(answers.get(f, "")).strip()]
    if missing:
        raise ContentError(f"story needs answers for: {', '.join(missing)}")
    body = "\n".join(f"{f.capitalize()}: {answers[f].strip()}" for f in STAR)
    return new_draft("story_bank_entry", answers.get("title", "Untitled story"), body, draft_id, evidence_refs=evidence_refs)


def optimize_profile(profile: dict, target_keywords: list[str]) -> list[dict]:
    """Deterministic checks over a synthetic profile. Returns suggestions only; never edits a profile."""
    out = []
    headline = profile.get("headline", "")
    if len(headline) > 220:
        out.append({"field": "headline", "issue": "longer than 220 characters", "suggestion": headline[:220].rstrip()})
    about = profile.get("about", "").lower()
    for kw in sorted(set(k.lower() for k in target_keywords)):
        if kw not in about and kw not in headline.lower():
            out.append({"field": "about", "issue": f"keyword '{kw}' absent",
                        "suggestion": f"Mention {kw} only where your evidence supports it."})
    return [dict(s, state="draft", applied=False) for s in out]


def build_calendar(topics: list[str], start: str, per_week: int = 2) -> list[dict]:
    if not 1 <= per_week <= 5:
        raise ContentError("per_week must be 1..5")
    day0 = dt.date.fromisoformat(start)
    items = []
    for i, topic in enumerate(topics):
        week, slot = divmod(i, per_week)
        date = day0 + dt.timedelta(days=7 * week + 2 * slot)
        items.append({"date": date.isoformat(), "topic": topic, "state": "draft", "draft_id": None})
    return items


def draft_post(topic: str, points: list[str], draft_id: str) -> dict:
    return new_draft("post", topic, topic + "\n\n" + "\n".join(f"- {p}" for p in points), draft_id)


def draft_reply(kind: str, parent_ref: str, points: list[str], draft_id: str) -> dict:
    if kind not in ("comment", "reply"):
        raise ContentError("kind must be comment or reply")
    return new_draft(kind, kind, " ".join(points), draft_id, parent_ref=parent_ref)
