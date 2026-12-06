#!/usr/bin/env python3
"""Offline contract for V6: content lifecycle and channel-specific publishing rules.

State machine: draft -> in_review -> approved -> ready_to_publish. No state in this
repository means published, sent or scheduled; ready_to_publish only means a human
may publish by hand outside this repo. No channel APIs, no network, stdlib only.

Moving to approved or ready_to_publish needs a valid, unexpired human approval
bound to the proposal's current content hash (see tools/content_proposal.py), and
the actor recording either transition must be one of the approving reviewers (never
the author or an alias of the author). Editing content, or changing the approvals
block, returns the record to draft when it was past draft.

`now` is always caller-supplied (also --now on the CLI). These checks do not defend
against a hostile or wrong clock.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.content_proposal import (  # noqa: E402
    HASH_RE, alias, content_hash, is_id, require_now, strict_ts, valid_approvals, validate_proposal,
)
from tools.personal_visibility_v4_v11_v14 import (  # noqa: E402
    CLOCK_SKEW, SAFETY, _common, _keys, _obj,
)

STATES = ("draft", "in_review", "approved", "ready_to_publish")
TRANSITIONS = {
    "draft": ("in_review",),
    "in_review": ("approved", "draft"),
    "approved": ("ready_to_publish", "draft"),
    "ready_to_publish": ("draft",),
}
CHANNEL_RULES: dict[str, dict[str, Any]] = {
    "linkedin": {"max_body": 3000, "max_title": None, "title_required": False,
                 "required_disclosures": ("ai_assistance",)},
    "blog": {"max_body": 20000, "max_title": 120, "title_required": True,
             "required_disclosures": ("ai_assistance", "affiliation")},
    "newsletter": {"max_body": 10000, "max_title": 150, "title_required": True,
                   "required_disclosures": ("ai_assistance", "sender_identity", "unsubscribe_footer_text")},
}
LIFECYCLE_KEYS = {"record_id", "state", "proposal", "history"}
HISTORY_KEYS = {"from_state", "to_state", "actor", "at", "content_hash"}
GATED = ("approved", "ready_to_publish")


class LifecycleError(ValueError):
    pass


def _now(now: Any) -> None:
    require_now(now, LifecycleError)


def channel_problems(proposal: Any) -> list[str]:
    if not isinstance(proposal, dict):
        return ["proposal must be an object"]
    channel = proposal.get("channel")
    rules = CHANNEL_RULES.get(channel) if isinstance(channel, str) else None
    if rules is None:
        return [f"unknown channel {channel!r}"]
    problems = []
    body, title = proposal.get("body"), proposal.get("title")
    if isinstance(body, str) and len(body) > rules["max_body"]:
        problems.append(f"body exceeds {rules['max_body']} characters for {channel}")
    if rules["title_required"] and not (isinstance(title, str) and title.strip()):
        problems.append(f"title required for {channel}")
    if rules["max_title"] and isinstance(title, str) and len(title) > rules["max_title"]:
        problems.append(f"title exceeds {rules['max_title']} characters for {channel}")
    disclosures = proposal.get("disclosures") if isinstance(proposal.get("disclosures"), dict) else {}
    for field in rules["required_disclosures"]:
        if not (isinstance(disclosures.get(field), str) and disclosures[field].strip()):
            problems.append(f"disclosure '{field}' required for {channel}")
    return problems


def _history_errors(history: list[Any], proposal: dict[str, Any], state: Any, now: datetime, errors: list[str]) -> None:
    cursor = "draft"
    prev_hash: str | None = None
    prev_at: datetime | None = None
    author = proposal["author"]
    segment_start = 0
    parsed: list[tuple[int, dict[str, Any], datetime | None]] = []
    for index, raw in enumerate(history):
        path = f"history[{index}]"
        entry = _obj(raw, path, errors)
        if entry is None:
            continue
        _keys(entry, HISTORY_KEYS, path, errors)
        src, dst = entry.get("from_state"), entry.get("to_state")
        if not isinstance(src, str) or not isinstance(dst, str):
            errors.append(f"{path}.from_state and to_state must be strings")
        else:
            if src != cursor:
                errors.append(f"{path}.from_state {src!r} does not follow previous state {cursor!r}")
            if dst not in TRANSITIONS.get(src, ()):
                errors.append(f"{path}: illegal or skipped transition {src!r} -> {dst!r}")
            if dst == "in_review":
                segment_start = index
            cursor = dst
        actor = entry.get("actor")
        if not is_id(actor):
            errors.append(f"{path}.actor must be a canonical lowercase ascii id")
        at = strict_ts(entry.get("at"))
        if at is None:
            errors.append(f"{path}.at must be a strict timezone-aware ISO timestamp")
        else:
            if prev_at is not None and at < prev_at:
                errors.append(f"{path}.at goes backwards in time")
            if at - now > CLOCK_SKEW:
                errors.append(f"{path}.at is in the future")
            prev_at = at
        digest = entry.get("content_hash")
        if not (isinstance(digest, str) and HASH_RE.fullmatch(digest)):
            errors.append(f"{path}.content_hash must be 64 lowercase hex characters")
        else:
            if prev_hash and src != "draft" and dst != "draft" and digest != prev_hash:
                errors.append(f"{path}.content_hash differs from previous entry without returning to draft")
            prev_hash = digest
        if dst == "approved" and is_id(actor) and alias(actor) == alias(author):
            errors.append(f"{path}: author cannot approve own content")
        parsed.append((index, entry, at))
    if state in STATES and cursor != state:
        errors.append(f"state {state!r} does not match history end {cursor!r}")
    current = content_hash(proposal)
    if state in ("in_review", *GATED) and history and isinstance(history[-1], dict) \
            and history[-1].get("content_hash") != current:
        errors.append("last history content_hash does not match current proposal content (edited after transition)")
    if state in GATED:
        approvals = proposal.get("approvals") or []
        seen = False
        for index, entry, at in parsed:
            if index < segment_start or entry.get("to_state") not in GATED:
                continue
            seen = True
            actor = entry.get("actor")
            matching = [a for a in approvals if a.get("decision") == "approved"
                        and a.get("content_hash") == entry.get("content_hash") and a.get("reviewer") == actor]
            if not matching:
                errors.append(f"history[{index}]: actor is not an approving reviewer of this content hash")
            elif at is not None and all(at < strict_ts(a["approved_at"]) for a in matching):
                errors.append(f"history[{index}].at is before the approval time")
        if not seen:
            errors.append(f"state {state!r} has no approved transition in history")


def validate_lifecycle(doc: Any, now: datetime, require_valid_approval: bool = True) -> list[str]:
    _now(now)
    errors: list[str] = []
    doc = _common(doc, LIFECYCLE_KEYS, errors)
    if doc is None:
        return errors
    if not is_id(doc.get("record_id")):
        errors.append("record_id must be a canonical lowercase ascii id")
    state = doc.get("state")
    if not isinstance(state, str) or state not in STATES:
        errors.append(f"state must be exactly one of {STATES}")
    proposal = doc.get("proposal")
    if not isinstance(proposal, dict):
        errors.append("proposal must be an object")
        return errors
    perrors = validate_proposal(proposal)
    errors.extend(f"proposal: {e}" for e in perrors)
    if perrors:
        return errors
    if state != "draft":
        errors.extend(f"proposal: {p}" for p in channel_problems(proposal))
    history = doc.get("history")
    if not isinstance(history, list):
        errors.append("history must be a list")
        return errors
    _history_errors(history, proposal, state, now, errors)
    if require_valid_approval and state in GATED:
        approvals, reasons = valid_approvals(proposal, now)
        if not approvals:
            errors.extend(f"{state} without valid approval: {r}" for r in reasons)
    return errors


def transition(doc: Any, to_state: str, actor: str, now: datetime) -> dict[str, Any]:
    """Return a copy moved to to_state, or raise LifecycleError. Never publishes."""
    _now(now)
    if not isinstance(doc, dict):
        raise LifecycleError("record must be an object")
    if not isinstance(to_state, str) or to_state not in STATES:
        raise LifecycleError(f"unknown target state {to_state!r}; allowed states are {STATES}")
    if not is_id(actor):
        raise LifecycleError("actor must be a canonical lowercase ascii id")
    errors = validate_lifecycle(doc, now, require_valid_approval=to_state != "draft")
    if errors:
        raise LifecycleError("record invalid: " + "; ".join(errors))
    src = doc["state"]
    if to_state not in TRANSITIONS.get(src, ()):
        raise LifecycleError(f"illegal or skipped transition {src} -> {to_state}")
    proposal = doc["proposal"]
    if doc["history"]:
        last_at = strict_ts(doc["history"][-1]["at"])
        if now < last_at:
            raise LifecycleError("now is earlier than the last history entry")
    if to_state == "in_review":
        problems = channel_problems(proposal)
        if problems:
            raise LifecycleError("; ".join(problems))
    if to_state in GATED:
        problems = channel_problems(proposal)
        if problems:
            raise LifecycleError("; ".join(problems))
        approvals, reasons = valid_approvals(proposal, now)
        if not approvals:
            raise LifecycleError("no valid approval for current content hash: " + "; ".join(reasons))
        if alias(actor) == alias(proposal["author"]):
            raise LifecycleError("the author cannot record an approval-gated transition")
        usable = [a for a in approvals if a["reviewer"] == actor and strict_ts(a["approved_at"]) <= now]
        if not usable:
            raise LifecycleError(f"only an approving reviewer may record the {to_state} transition")
    result = copy.deepcopy(doc)
    result["state"] = to_state
    result["history"].append({"from_state": src, "to_state": to_state, "actor": actor,
                              "at": now.isoformat(), "content_hash": content_hash(proposal)})
    return result


def edit_proposal(doc: Any, new_proposal: Any, actor: str, now: datetime) -> dict[str, Any]:
    """Replace the proposal.

    A record past draft returns to draft (with a history entry) when the content
    changes, when the approvals block changes, or when an approval-gated record no
    longer has a valid approval for the new content.
    """
    _now(now)
    if not isinstance(doc, dict):
        raise LifecycleError("record must be an object")
    if not isinstance(new_proposal, dict):
        raise LifecycleError("proposal must be an object")
    if not is_id(actor):
        raise LifecycleError("actor must be a canonical lowercase ascii id")
    errors = validate_lifecycle(doc, now, require_valid_approval=False)
    if errors:
        raise LifecycleError("record invalid: " + "; ".join(errors))
    errors = validate_proposal(new_proposal)
    if errors:
        raise LifecycleError("proposal invalid: " + "; ".join(errors))
    old = doc["proposal"]
    result = copy.deepcopy(doc)
    result["proposal"] = copy.deepcopy(new_proposal)
    state = result["state"]
    if state != "draft":
        drop = content_hash(new_proposal) != content_hash(old) or new_proposal.get("approvals") != old.get("approvals")
        if not drop and state in GATED:
            drop = not valid_approvals(new_proposal, now)[0]
        if drop:
            result["history"].append({"from_state": state, "to_state": "draft", "actor": actor,
                                      "at": now.isoformat(), "content_hash": content_hash(new_proposal)})
            result["state"] = "draft"
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("--now", help="ISO timestamp, caller-supplied (default: current UTC)")
    args = parser.parse_args(argv)
    now = strict_ts(args.now) if args.now else datetime.now(timezone.utc)
    if now is None:
        parser.error("--now must be a strict timezone-aware ISO timestamp (Z or +hh:mm)")
    with open(args.path, encoding="utf-8") as handle:
        doc = json.load(handle)
    errors = validate_lifecycle(doc, now)
    for err in errors:
        print(f"INVALID: {err}", file=sys.stderr)
    if not errors:
        print(json.dumps({"valid": True, "state": doc["state"], "safety": SAFETY}))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
