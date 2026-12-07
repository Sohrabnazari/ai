#!/usr/bin/env python3
"""Offline contract for V9: application pipeline, CV tailoring proposals, interview preparation.

The tool never submits anything. The only submission-related state is
`submitted_by_human`, which can be recorded only with a human actor and a human
attestation; a tool actor is refused, and any other submitted/sent/published
wording (including submitted_by_tool) is rejected anywhere in a document.
This contract cannot authenticate a human: it refuses tool-labelled actors and
requires an explicit attestation, nothing more.

Offline, stdlib only, synthetic fixtures. Reuses tools/content_proposal.py
(canonical ids, strict timestamps), tools/personal_visibility_v4_v11_v14.py
(strict keys, forbidden state words) and tools/career_content.py (story bank
drafts: hash, approval and draft validation).
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from functools import wraps
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import career_content  # noqa: E402
from tools.actor_ids import is_reserved_actor, same_actor  # noqa: E402
from tools.content_proposal import HASH_RE, is_id, require_now, strict_ts  # noqa: E402
from tools.personal_visibility_v4_v11_v14 import (  # noqa: E402
    CLOCK_SKEW, FORBIDDEN_VALUES, FORBIDDEN_WORDS, SAFETY, TOP_KEYS, _keys, _nonempty, _norm, _obj, _words,
)

STATES = ("draft", "ready", "submitted_by_human", "interview", "closed")
HUMAN_ONLY = {"ready", "submitted_by_human", "interview"}
STATE_TOKEN = "submitted_by_human"
STATE_WORDS = FORBIDDEN_WORDS | {"publish"}
CLOSED_REASONS = ("rejected", "withdrawn_by_human", "offer_declined", "offer_accepted", "no_response", "role_closed")
ATTEST_CHANNELS = ("manual_on_employer_site", "manual_email", "manual_other")
DATE_RE = re.compile(r"\d{4}-\d{2}(?:-\d{2})?")
TOKEN_RE = re.compile(r"[\w+#%$/.-]+")
GLUE = {"a", "an", "the", "and", "of", "in", "on", "to", "for", "with", "by", "at", "as", "from", "via", "that",
        "which", "while", "across", "over", "into", "its", "their", "our", "was", "were", "is", "are", "been", "be"}

APP_KEYS = {"record_type", "application_id", "owner", "job_ref", "company_id", "profile_sha256", "state",
            "state_history", "ready_approval", "human_attestation", "closed_reason"}
HISTORY_KEYS = {"state", "at", "actor_type", "actor"}
READY_KEYS = {"reviewer", "application_id", "approver_type", "approved_at", "content_hash"}
ATTEST_KEYS = {"attested_by", "application_id", "attested_at", "channel"}
PROFILE_KEYS = {"record_type", "profile_id", "skills", "roles", "verified"}
ROLE_KEYS = {"role_id", "title", "employer", "start", "end", "bullets"}
TAILOR_KEYS = {"record_type", "proposal_id", "created_at", "profile_sha256", "job_ref", "skills", "roles"}
TAILOR_ROLE_KEYS = {"role_id", "title", "employer", "start", "end", "bullets"}
PREP_KEYS = {"record_type", "prep_id", "application_id", "items"}
BANK_KEYS = {"record_type", "stories"}


NUMBER_WORDS = {"zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
                "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty", "thirty",
                "forty", "fifty", "sixty", "seventy", "eighty", "ninety", "hundred", "thousand", "million", "billion",
                "dozen", "half", "double", "doubled", "triple", "tripled", "quarter"}


class ApplicationError(ValueError):
    pass


def _guard_list(fn):
    """Validators return problems, never raw TypeError/AttributeError on malformed input."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except (TypeError, AttributeError) as error:
            return [f"malformed document: {type(error).__name__}"]
        except (KeyError, IndexError) as error:
            raise ApplicationError(f"internal error {type(error).__name__}: {error}") from error
    return wrapper


def _guard_raise(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except (TypeError, AttributeError, KeyError, IndexError) as error:
            raise ApplicationError(f"malformed input or internal error {type(error).__name__}: {error}") from error
    return wrapper


def canonical_hash(doc: Any) -> str:
    blob = json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(blob.encode("ascii")).hexdigest()


def _hidden(text: str) -> bool:
    return any(unicodedata.category(ch) in {"Cc", "Cf", "Co", "Cs"} for ch in text)


def _header(doc: Any, allowed: set[str], record_type: str, errors: list[str], scan: bool = True) -> dict[str, Any] | None:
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
    if doc.get("record_type") != record_type:
        errors.append(f"record_type must be {record_type!r}")
    if scan:
        _scan(doc, "$", errors)
    return doc


def _scan(node: Any, path: str, errors: list[str], state_like: bool = False) -> None:
    """Reject sent/published/submitted wording at any depth; only the exact token submitted_by_human passes."""
    if isinstance(node, dict):
        for key, value in node.items():
            skey = str(key)
            if skey != STATE_TOKEN and _words(skey) & STATE_WORDS:
                errors.append(f"{path}.{skey}: key names a publication/sending/submission state; this tool never submits")
            low = skey.casefold()
            _scan(value, f"{path}.{skey}", errors, state_like or "state" in low or "status" in low)
    elif isinstance(node, list):
        for index, item in enumerate(node):
            _scan(item, f"{path}[{index}]", errors, state_like)
    elif isinstance(node, str) and node != STATE_TOKEN:
        if _norm(node) in FORBIDDEN_VALUES or (state_like and set(re.split(r"[^a-z0-9]+", node.casefold())) & STATE_WORDS):
            errors.append(f"{path}: value {node!r} names a publication/sending/submission state; only '{STATE_TOKEN}' is allowed")


# ------------------------------------------------------------ verified profile

def profile_hash(profile: dict[str, Any]) -> str:
    return canonical_hash(profile)


@_guard_list
def validate_profile(doc: Any) -> list[str]:
    errors: list[str] = []
    doc = _header(doc, PROFILE_KEYS, "verified_profile", errors)
    if doc is None:
        return errors
    if not is_id(doc.get("profile_id")):
        errors.append("profile_id must be a canonical lowercase ascii id")
    verified = _obj(doc.get("verified"), "verified", errors) if "verified" in doc else None
    if verified is None:
        errors.append("verified (verified_by, verified_at) is required")
    else:
        _keys(verified, {"verified_by", "verified_at"}, "verified", errors)
        if not is_id(verified.get("verified_by")) or is_reserved_actor(verified.get("verified_by")) \
                or strict_ts(verified.get("verified_at")) is None:
            errors.append("verified needs a canonical verified_by id and a strict verified_at timestamp")
    skills = doc.get("skills")
    skill_ids: set[str] = set()
    if not isinstance(skills, list) or not skills:
        errors.append("skills must be a non-empty list")
    else:
        for index, raw in enumerate(skills):
            item = _obj(raw, f"skills[{index}]", errors)
            if item is None:
                continue
            _keys(item, {"skill_id", "name"}, f"skills[{index}]", errors)
            if not is_id(item.get("skill_id")) or item["skill_id"] in skill_ids:
                errors.append(f"skills[{index}].skill_id must be a unique canonical id")
            else:
                skill_ids.add(item["skill_id"])
            if not _nonempty(item.get("name")) or _hidden(item["name"]):
                errors.append(f"skills[{index}].name must be clean non-empty text")
    roles = doc.get("roles")
    if not isinstance(roles, list) or not roles:
        errors.append("roles must be a non-empty list")
        return errors
    role_ids: set[str] = set()
    for index, raw in enumerate(roles):
        path = f"roles[{index}]"
        role = _obj(raw, path, errors)
        if role is None:
            continue
        _keys(role, ROLE_KEYS, path, errors)
        if not is_id(role.get("role_id")) or role["role_id"] in role_ids:
            errors.append(f"{path}.role_id must be a unique canonical id")
        else:
            role_ids.add(role["role_id"])
        for key in ("title", "employer"):
            if not _nonempty(role.get(key)) or _hidden(role[key]):
                errors.append(f"{path}.{key} must be clean non-empty text")
        if not (isinstance(role.get("start"), str) and DATE_RE.fullmatch(role["start"])):
            errors.append(f"{path}.start must be YYYY-MM or YYYY-MM-DD")
        if not (isinstance(role.get("end"), str) and (role["end"] == "present" or DATE_RE.fullmatch(role["end"]))):
            errors.append(f"{path}.end must be YYYY-MM, YYYY-MM-DD or 'present'")
        bullet_ids: set[str] = set()
        bullets = role.get("bullets")
        if not isinstance(bullets, list) or not bullets:
            errors.append(f"{path}.bullets must be a non-empty list")
            continue
        for bi, braw in enumerate(bullets):
            bullet = _obj(braw, f"{path}.bullets[{bi}]", errors)
            if bullet is None:
                continue
            _keys(bullet, {"bullet_id", "text"}, f"{path}.bullets[{bi}]", errors)
            if not is_id(bullet.get("bullet_id")) or bullet["bullet_id"] in bullet_ids:
                errors.append(f"{path}.bullets[{bi}].bullet_id must be a unique canonical id")
            else:
                bullet_ids.add(bullet["bullet_id"])
            if not _nonempty(bullet.get("text")) or _hidden(bullet["text"]):
                errors.append(f"{path}.bullets[{bi}].text must be clean non-empty text")
    return errors


# ----------------------------------------------------------------- CV tailoring

def _tokens(text: str) -> list[str]:
    return [t.strip(".-/") for t in TOKEN_RE.findall(unicodedata.normalize("NFKC", text).casefold()) if t.strip(".-/")]


def _figure_pairs(tokens: list[str]) -> list[tuple[str, str]]:
    """Each figure with the next content word that follows it, in order (40 minutes -> ('40', 'minutes'))."""
    pairs = []
    for i, tok in enumerate(tokens):
        if any(c.isdigit() for c in tok):
            nxt = next((t for t in tokens[i + 1:] if t not in GLUE and not any(c.isdigit() for c in t)), "")
            pairs.append((tok, nxt))
    return pairs


def _is_subsequence(needle: list, haystack: list) -> bool:
    it = iter(haystack)
    return all(any(item == other for other in it) for item in needle)


def reword_problems(source: str, text: str) -> list[str]:
    """A rewording may reuse only words of its own source bullet (plus function words) and must keep its figures."""
    src, new = set(_tokens(source)), _tokens(text)
    problems = [f"token {t!r} is not in the source bullet" for t in sorted(set(new) - src - GLUE)]
    missing = sorted(t for t in _tokens(source) if any(c.isdigit() for c in t) and t not in new)
    problems += [f"figure {t!r} from the source bullet was dropped" for t in missing]
    if not problems and _figure_pairs(_tokens(source)) != _figure_pairs(new):
        problems.append("figures changed order or attach to different words than in the source bullet")
    return problems


def tailoring_hash(tailoring: dict[str, Any]) -> str:
    return canonical_hash(tailoring)


@_guard_list
def validate_cv_tailoring(doc: Any, profile: Any) -> list[str]:
    """Tailoring may select, reorder and reword what is in the verified profile; anything new is rejected."""
    errors: list[str] = []
    profile_errors = validate_profile(profile)
    if profile_errors:
        return ["profile invalid: " + "; ".join(profile_errors)]
    doc = _header(doc, TAILOR_KEYS, "cv_tailoring", errors)
    if doc is None:
        return errors
    for key in ("proposal_id", "job_ref"):
        if not is_id(doc.get(key)):
            errors.append(f"{key} must be a canonical lowercase ascii id")
    if strict_ts(doc.get("created_at")) is None:
        errors.append("created_at must be a strict timezone-aware timestamp")
    if doc.get("profile_sha256") != profile_hash(profile):
        errors.append("profile_sha256 does not match the supplied verified profile")
    known_skills = {s["skill_id"] for s in profile["skills"]}
    skills = doc.get("skills")
    if not isinstance(skills, list):
        errors.append("skills must be a list of profile skill ids")
    else:
        seen: set[Any] = set()
        for sid in skills:
            if not isinstance(sid, str) or sid not in known_skills:
                errors.append(f"skill {sid!r} is not in the verified profile; new skills are rejected")
            elif sid in seen:
                errors.append(f"skill {sid} listed twice")
            else:
                seen.add(sid)
    roles_src = {r["role_id"]: r for r in profile["roles"]}
    roles = doc.get("roles")
    if not isinstance(roles, list) or not roles:
        errors.append("roles must be a non-empty list")
        return errors
    seen_roles: set[Any] = set()
    for index, raw in enumerate(roles):
        path = f"roles[{index}]"
        role = _obj(raw, path, errors)
        if role is None:
            continue
        _keys(role, TAILOR_ROLE_KEYS, path, errors)
        source = roles_src.get(role.get("role_id")) if isinstance(role.get("role_id"), str) else None
        if source is None:
            errors.append(f"{path}.role_id {role.get('role_id')!r} is not in the verified profile")
            continue
        if role["role_id"] in seen_roles:
            errors.append(f"{path}.role_id listed twice")
        seen_roles.add(role["role_id"])
        for key in ("title", "employer", "start", "end"):
            if key in role and role[key] != source[key]:
                errors.append(f"{path}.{key} {role[key]!r} differs from the verified profile ({source[key]!r})")
        bullets_src = {b["bullet_id"]: b for b in source["bullets"]}
        bullets = role.get("bullets")
        if not isinstance(bullets, list) or not bullets:
            errors.append(f"{path}.bullets must be a non-empty list")
            continue
        seen_b: set[Any] = set()
        for bi, braw in enumerate(bullets):
            bpath = f"{path}.bullets[{bi}]"
            bullet = _obj(braw, bpath, errors)
            if bullet is None:
                continue
            _keys(bullet, {"bullet_id", "op", "text"}, bpath, errors)
            src = bullets_src.get(bullet.get("bullet_id")) if isinstance(bullet.get("bullet_id"), str) else None
            if src is None:
                errors.append(f"{bpath}.bullet_id {bullet.get('bullet_id')!r} is not a bullet of this role in the profile")
                continue
            if bullet["bullet_id"] in seen_b:
                errors.append(f"{bpath}.bullet_id listed twice")
            seen_b.add(bullet["bullet_id"])
            text = bullet.get("text")
            if not _nonempty(text) or _hidden(text):
                errors.append(f"{bpath}.text must be clean non-empty text")
            elif bullet.get("op") == "keep":
                if text != src["text"]:
                    errors.append(f"{bpath}: op keep requires the exact source text")
            elif bullet.get("op") == "reword":
                errors.extend(f"{bpath}: new claim rejected, {p}" for p in reword_problems(src["text"], text))
            else:
                errors.append(f"{bpath}.op must be keep or reword")
    return errors


@_guard_raise
def approve_tailoring(tailoring: dict[str, Any], profile: dict[str, Any], reviewer: str, now: datetime,
                      application_id: str) -> dict[str, Any]:
    """Build the ready_approval for one exact tailoring proposal; any later edit changes the hash."""
    require_now(now, ApplicationError)
    errors = validate_cv_tailoring(tailoring, profile)
    if errors:
        raise ApplicationError("tailoring invalid: " + "; ".join(errors))
    if not is_id(reviewer) or is_reserved_actor(reviewer):
        raise ApplicationError("reviewer must be a canonical, non-reserved human id (tool ids are reserved)")
    if not is_id(application_id):
        raise ApplicationError("application_id must be a canonical lowercase ascii id")
    return {"reviewer": reviewer, "application_id": application_id, "approver_type": "human", "approved_at": now.isoformat(),
            "content_hash": tailoring_hash(tailoring)}


# ------------------------------------------------------------------ application

def _allowed_next(current: str) -> set[str]:
    index = STATES.index(current)
    return set() if current == "closed" else {STATES[index + 1], "closed"}


@_guard_list
def validate_application(doc: Any, now: datetime | None = None, tailoring: Any = None, profile: Any = None) -> list[str]:
    """Validate an application. Pass the tailoring and profile to recheck the ready approval binding."""
    errors: list[str] = []
    doc = _header(doc, APP_KEYS, "application", errors)
    if doc is None:
        return errors
    for key in ("application_id", "owner", "job_ref", "company_id"):
        if not is_id(doc.get(key)):
            errors.append(f"{key} must be a canonical lowercase ascii id")
    if is_reserved_actor(doc.get("owner")):
        errors.append("owner is a reserved tool id; the owner must be a human")
    if not (isinstance(doc.get("profile_sha256"), str) and HASH_RE.fullmatch(doc["profile_sha256"])):
        errors.append("profile_sha256 must be 64 lowercase hex characters")
    state = doc.get("state")
    if state not in STATES:
        errors.append(f"state must be one of {STATES}")
    history = doc.get("state_history")
    if not isinstance(history, list) or not history:
        errors.append("state_history must be a non-empty list")
        return errors
    reached: list[str] = []
    entries: dict[str, dict[str, Any]] = {}
    last_at = None
    for index, raw in enumerate(history):
        path = f"state_history[{index}]"
        entry = _obj(raw, path, errors)
        if entry is None:
            continue
        _keys(entry, HISTORY_KEYS, path, errors)
        step = entry.get("state")
        if step not in STATES:
            errors.append(f"{path}.state must be one of {STATES}")
            continue
        if not reached:
            if step != "draft":
                errors.append(f"{path}: history must start at draft")
        elif step not in _allowed_next(reached[-1]):
            errors.append(f"{path}: transition {reached[-1]} -> {step} is not allowed (no skipping or going back)")
        reached.append(step)
        entries.setdefault(step, entry)
        at = strict_ts(entry.get("at"))
        if at is None:
            errors.append(f"{path}.at must be a strict timezone-aware timestamp")
        else:
            if last_at is not None and at < last_at:
                errors.append(f"{path}.at goes backwards")
            if now is not None and at - now > CLOCK_SKEW:
                errors.append(f"{path}.at is in the future")
            last_at = at
        actor_type = entry.get("actor_type")
        if actor_type not in ("human", "tool"):
            errors.append(f"{path}.actor_type must be human or tool")
        elif step in HUMAN_ONLY and actor_type != "human":
            errors.append(f"{path}: state {step} cannot be set by a tool; submission and its follow-ups are human acts")
        if not is_id(entry.get("actor")):
            errors.append(f"{path}.actor must be a canonical lowercase ascii id")
        else:
            if actor_type == "human" and is_reserved_actor(entry["actor"]):
                errors.append(f"{path}.actor {entry['actor']!r} is a reserved tool id and cannot act as a human")
            if step == STATE_TOKEN and not same_actor(entry["actor"], doc.get("owner")):
                errors.append(f"{path}: {STATE_TOKEN} must be recorded by the application owner")
    if reached and state != reached[-1]:
        errors.append("state must equal the last state_history entry")
    approval, attest = doc.get("ready_approval"), doc.get("human_attestation")
    approved_at = None
    if "ready" in reached:
        a = _obj(approval, "ready_approval", errors) if approval is not None else None
        if a is None:
            errors.append("ready_approval is required once the application is ready")
        else:
            _keys(a, READY_KEYS, "ready_approval", errors)
            reviewer = a.get("reviewer")
            if not is_id(reviewer) or a.get("approver_type") != "human":
                errors.append("ready_approval needs a canonical human reviewer id and approver_type 'human'")
            elif is_reserved_actor(reviewer):
                errors.append("ready_approval.reviewer is a reserved tool id")
            elif same_actor(reviewer, doc.get("owner")):
                errors.append("ready_approval.reviewer must differ from the application owner")
            if a.get("application_id") != doc.get("application_id"):
                errors.append("ready_approval.application_id must equal this application's application_id")
            approved_at = strict_ts(a.get("approved_at"))
            ready_at = strict_ts(entries.get("ready", {}).get("at"))
            if approved_at is None:
                errors.append("ready_approval.approved_at must be a strict timestamp")
            elif now is not None and approved_at - now > CLOCK_SKEW:
                errors.append("ready_approval.approved_at is in the future")
            elif ready_at is not None and approved_at > ready_at:
                errors.append("ready_approval.approved_at is after the ready event it should precede")
            if not (isinstance(a.get("content_hash"), str) and HASH_RE.fullmatch(a["content_hash"])):
                errors.append("ready_approval.content_hash must be 64 lowercase hex characters")
    elif approval is not None:
        errors.append("ready_approval present before the application is ready")
    if STATE_TOKEN in reached:
        t = _obj(attest, "human_attestation", errors) if attest is not None else None
        if t is None:
            errors.append("human_attestation is required: the human must attest to having submitted")
        else:
            _keys(t, ATTEST_KEYS, "human_attestation", errors)
            if not same_actor(t.get("attested_by"), doc.get("owner")) or is_reserved_actor(t.get("attested_by")):
                errors.append("human_attestation.attested_by must be the application owner")
            if t.get("application_id") != doc.get("application_id"):
                errors.append("human_attestation.application_id must equal this application's application_id")
            when = strict_ts(t.get("attested_at"))
            submitted = strict_ts(entries.get(STATE_TOKEN, {}).get("at"))
            if when is None:
                errors.append("human_attestation.attested_at must be a strict timestamp")
            elif approved_at is not None and submitted is not None and not approved_at <= when <= submitted:
                errors.append("human_attestation.attested_at is outside the window between the ready approval "
                              "and the submission event")
            if t.get("channel") not in ATTEST_CHANNELS:
                errors.append(f"human_attestation.channel must be one of {ATTEST_CHANNELS}")
    elif attest is not None:
        errors.append("human_attestation present although no human submission was recorded")
    if state == "closed":
        if doc.get("closed_reason") not in CLOSED_REASONS:
            errors.append(f"closed_reason must be one of {CLOSED_REASONS}")
    elif "closed_reason" in doc:
        errors.append("closed_reason only allowed when closed")
    if tailoring is not None and "ready" in reached:
        if profile is None:
            errors.append("profile is required to recheck the ready approval binding")
        else:
            errors.extend(check_ready_binding(doc, tailoring, profile))
    return errors


@_guard_raise
def new_application(application_id: str, owner: str, job_ref: str, company_id: str, profile: dict[str, Any],
                    now: datetime) -> dict[str, Any]:
    require_now(now, ApplicationError)
    doc = {"schema_version": "1.0", "synthetic": True, "live_evidence": False, "record_type": "application",
           "application_id": application_id, "owner": owner, "job_ref": job_ref, "company_id": company_id,
           "profile_sha256": profile_hash(profile), "state": "draft",
           "state_history": [{"state": "draft", "at": now.isoformat(), "actor_type": "tool", "actor": "pipeline-tool"}]}
    errors = validate_application(doc, now)
    if errors:
        raise ApplicationError("; ".join(errors))
    return doc


@_guard_raise
def transition(doc: dict[str, Any], to_state: str, actor_type: str, actor: str, now: datetime, *,
               profile: dict[str, Any] | None = None, tailoring: dict[str, Any] | None = None,
               approval: dict[str, Any] | None = None, attestation: dict[str, Any] | None = None,
               closed_reason: str | None = None) -> dict[str, Any]:
    """Return a new application at to_state, or raise. Tool actors can never reach a human-only state."""
    require_now(now, ApplicationError)
    errors = validate_application(doc, now)
    if errors:
        raise ApplicationError("application invalid: " + "; ".join(errors))
    if not isinstance(to_state, str) or to_state not in STATES:
        raise ApplicationError(f"unknown state {to_state!r}")
    if to_state not in _allowed_next(doc["state"]):
        raise ApplicationError(f"transition {doc['state']} -> {to_state} is not allowed")
    if not isinstance(actor_type, str) or actor_type not in ("human", "tool"):
        raise ApplicationError("actor_type must be human or tool")
    if to_state in HUMAN_ONLY and actor_type != "human":
        raise ApplicationError(f"a tool may not set {to_state}; the human submits and reports outcomes")
    if actor_type == "human" and is_reserved_actor(actor):
        raise ApplicationError(f"actor {actor!r} is a reserved tool id and cannot act as a human")
    out = copy.deepcopy(doc)
    if to_state == "ready":
        if profile is None or tailoring is None or not isinstance(approval, dict):
            raise ApplicationError("ready requires profile, tailoring and a human approval (object) of that tailoring")
        out["ready_approval"] = copy.deepcopy(approval)
    elif to_state == STATE_TOKEN:
        if not isinstance(attestation, dict):
            raise ApplicationError("human attestation (object) required")
        out["human_attestation"] = copy.deepcopy(attestation)
    elif to_state == "closed":
        out["closed_reason"] = closed_reason
    out["state"] = to_state
    out["state_history"].append({"state": to_state, "at": now.isoformat(), "actor_type": actor_type, "actor": actor})
    errors = validate_application(out, now, tailoring if to_state == "ready" else None, profile)
    if errors:
        raise ApplicationError("; ".join(errors))
    return out


@_guard_list
def check_ready_binding(doc: dict[str, Any], tailoring: dict[str, Any], profile: dict[str, Any]) -> list[str]:
    """Verify the ready approval still binds this application to this exact tailoring, job and profile."""
    problems = validate_cv_tailoring(tailoring, profile)
    if not isinstance(tailoring, dict):
        return problems
    if profile_hash(profile) != doc.get("profile_sha256"):
        problems.append("profile differs from the one this application was created with")
    if tailoring.get("job_ref") != doc.get("job_ref"):
        problems.append("tailoring job_ref does not match the application job_ref")
    if tailoring.get("profile_sha256") != doc.get("profile_sha256"):
        problems.append("tailoring profile_sha256 does not match the application profile_sha256")
    approval = doc.get("ready_approval")
    if not isinstance(approval, dict):
        return problems + ["no ready_approval recorded"]
    if approval.get("content_hash") != tailoring_hash(tailoring):
        problems.append("tailoring was edited after approval (content hash mismatch)")
    approved_at, created_at = strict_ts(approval.get("approved_at")), strict_ts(tailoring.get("created_at"))
    if approved_at is not None and created_at is not None and approved_at < created_at:
        problems.append("ready approval predates the tailoring it approves")
    return problems


# ------------------------------------------------------------ interview prep

@_guard_list
def validate_story_bank(doc: Any) -> list[str]:
    errors: list[str] = []
    doc = _header(doc, BANK_KEYS, "story_bank", errors, scan=False)
    if doc is None:
        return errors
    stories = doc.get("stories")
    if not isinstance(stories, list) or not stories:
        errors.append("stories must be a non-empty list")
        return errors
    seen: set[Any] = set()
    for index, story in enumerate(stories):
        path = f"stories[{index}]"
        try:
            career_content.validate_draft(story)
        except (career_content.ContentError, KeyError, TypeError, AttributeError) as error:
            errors.append(f"{path}: not a valid story bank draft ({error!r})")
            continue
        if story["kind"] != "story_bank_entry":
            errors.append(f"{path}.kind must be story_bank_entry")
        if story["state"] != "approved":
            errors.append(f"{path}: only approved stories can back interview prep")
        approver = (story.get("approval") or {}).get("approver")
        if is_reserved_actor(approver) or not is_id(approver):
            errors.append(f"{path}.approval.approver {approver!r} is reserved or not a canonical human id")
        if story.get("publication") is not None:
            errors.append(f"{path}: story carries a publication record")
        if not is_id(story.get("draft_id")) or story["draft_id"] in seen:
            errors.append(f"{path}.draft_id must be a unique canonical id")
        else:
            seen.add(story["draft_id"])
    return errors


@_guard_list
def validate_interview_prep(doc: Any, story_bank: Any) -> list[str]:
    errors: list[str] = []
    bank_errors = validate_story_bank(story_bank)
    if bank_errors:
        return ["story bank invalid: " + "; ".join(bank_errors)]
    bodies = {s["draft_id"]: s["body"] for s in story_bank["stories"]}
    doc = _header(doc, PREP_KEYS, "interview_prep", errors)
    if doc is None:
        return errors
    for key in ("prep_id", "application_id"):
        if not is_id(doc.get(key)):
            errors.append(f"{key} must be a canonical lowercase ascii id")
    items = doc.get("items")
    if not isinstance(items, list) or not items:
        errors.append("items must be a non-empty list")
        return errors
    seen: set[Any] = set()
    for index, raw in enumerate(items):
        path = f"items[{index}]"
        item = _obj(raw, path, errors)
        if item is None:
            continue
        _keys(item, {"item_id", "question", "story_refs", "talking_points"}, path, errors)
        if not is_id(item.get("item_id")) or item["item_id"] in seen:
            errors.append(f"{path}.item_id must be a unique canonical id")
        else:
            seen.add(item["item_id"])
        if not _nonempty(item.get("question")):
            errors.append(f"{path}.question required")
        refs = item.get("story_refs")
        if not isinstance(refs, list) or not refs:
            errors.append(f"{path}: story_refs must be a non-empty list; prep items must cite story bank entries")
            refs = []
        for ref in refs:
            if not isinstance(ref, str) or ref not in bodies:
                errors.append(f"{path}.story_refs cites unknown story {ref!r}")
        points = item.get("talking_points")
        if not isinstance(points, list) or not points:
            errors.append(f"{path}.talking_points must be a non-empty list")
            continue
        for pi, praw in enumerate(points):
            ppath = f"{path}.talking_points[{pi}]"
            point = _obj(praw, ppath, errors)
            if point is None:
                continue
            _keys(point, {"text", "story_ref"}, ppath, errors)
            ref, text = point.get("story_ref"), point.get("text")
            if not isinstance(ref, str) or ref not in refs or ref not in bodies:
                errors.append(f"{ppath}.story_ref must be one of the item's cited stories")
                continue
            if not _nonempty(text) or _hidden(text):
                errors.append(f"{ppath}.text must be clean non-empty text")
                continue
            body_tokens = set(_tokens(bodies[ref]))
            if not _is_subsequence(_figure_pairs(_tokens(text)), _figure_pairs(_tokens(bodies[ref]))):
                errors.append(f"{ppath}: figures change order or attach to different words than in story {ref}")
            for tok in sorted(set(_tokens(text)) - body_tokens - GLUE):
                if tok in NUMBER_WORDS:
                    errors.append(f"{ppath}: spelled number {tok!r} refused; use the figure as written in story {ref}")
                elif any(c.isdigit() for c in tok):
                    errors.append(f"{ppath}: figure {tok!r} is not in story {ref}")
                else:
                    errors.append(f"{ppath}: word {tok!r} is not in story {ref}; talking points may only reuse the story's own words")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("--profile", help="verified profile JSON (for cv_tailoring)")
    parser.add_argument("--tailoring", help="cv_tailoring JSON the application's ready approval refers to")
    parser.add_argument("--story-bank", help="story bank JSON (for interview_prep)")
    parser.add_argument("--now", help="strict ISO timestamp (default: current UTC)")
    args = parser.parse_args(argv)
    now = strict_ts(args.now) if args.now else datetime.now(timezone.utc)
    if now is None:
        parser.error("--now must be a strict timezone-aware ISO timestamp")
    load = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))  # noqa: E731
    doc = load(args.path)
    kind = doc.get("record_type") if isinstance(doc, dict) else None
    if kind == "application":
        bound = isinstance(doc.get("ready_approval"), dict)
        if bound and not (args.tailoring and args.profile):
            errors = ["application has a ready_approval: --tailoring and --profile are required to recheck its binding"]
        elif bound:
            errors = validate_application(doc, now, load(args.tailoring), load(args.profile))
        else:
            errors = validate_application(doc, now)
    elif kind == "verified_profile":
        errors = validate_profile(doc)
    elif kind == "story_bank":
        errors = validate_story_bank(doc)
    elif kind == "cv_tailoring" and args.profile:
        errors = validate_cv_tailoring(doc, load(args.profile))
    elif kind == "interview_prep" and args.story_bank:
        errors = validate_interview_prep(doc, load(args.story_bank))
    else:
        errors = ["unknown record_type, or missing --profile / --story-bank"]
    for err in errors:
        print(f"INVALID: {err}", file=sys.stderr)
    if errors:
        return 1
    print(json.dumps({"valid": True, "record_type": kind, "safety": SAFETY}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
