#!/usr/bin/env python3
"""Offline contract for V6: content lifecycle and channel-specific publishing rules.

State machine: draft -> in_review -> approved -> ready_to_publish. No state in this
repository means published, sent or scheduled; ready_to_publish only means a human
may publish by hand outside this repo. No channel APIs, no network, stdlib only.

Moving to approved or ready_to_publish needs a valid, unexpired human approval
bound to the proposal's current content hash (see tools/content_proposal.py).
Editing content returns the record to draft and the old approval no longer matches.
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
    check_approval, content_hash, is_id, validate_proposal,
)
from tools.personal_visibility_v4_v11_v14 import (  # noqa: E402
    SAFETY, _common, _keys, _obj, _ts,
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


class LifecycleError(ValueError):
    pass


def channel_problems(proposal: dict[str, Any]) -> list[str]:
    rules = CHANNEL_RULES.get(proposal.get("channel"))
    if rules is None:
        return [f"unknown channel {proposal.get('channel')!r}"]
    problems = []
    body, title = proposal.get("body"), proposal.get("title")
    if isinstance(body, str) and len(body) > rules["max_body"]:
        problems.append(f"body exceeds {rules['max_body']} characters for {proposal['channel']}")
    if rules["title_required"] and not (isinstance(title, str) and title.strip()):
        problems.append(f"title required for {proposal['channel']}")
    if rules["max_title"] and isinstance(title, str) and len(title) > rules["max_title"]:
        problems.append(f"title exceeds {rules['max_title']} characters for {proposal['channel']}")
    disclosures = proposal.get("disclosures") if isinstance(proposal.get("disclosures"), dict) else {}
    for field in rules["required_disclosures"]:
        if not (isinstance(disclosures.get(field), str) and disclosures[field].strip()):
            problems.append(f"disclosure '{field}' required for {proposal['channel']}")
    return problems


def validate_lifecycle(doc: Any, now: datetime, require_valid_approval: bool = True) -> list[str]:
    errors: list[str] = []
    doc = _common(doc, LIFECYCLE_KEYS, errors)
    if doc is None:
        return errors
    if not is_id(doc.get("record_id")):
        errors.append("record_id must be a canonical lowercase ascii id")
    state = doc.get("state")
    if state not in STATES:
        errors.append(f"state must be exactly one of {STATES}")
    proposal = doc.get("proposal")
    if not isinstance(proposal, dict):
        errors.append("proposal must be an object")
        return errors
    perrors = validate_proposal(proposal)
    errors.extend(f"proposal: {e}" for e in perrors)
    if perrors:
        return errors
    errors.extend(f"proposal: {p}" for p in channel_problems(proposal) if state != "draft")
    history = doc.get("history")
    if not isinstance(history, list):
        errors.append("history must be a list")
        return errors
    cursor = "draft"
    current = content_hash(proposal)
    for index, raw in enumerate(history):
        path = f"history[{index}]"
        entry = _obj(raw, path, errors)
        if entry is None:
            continue
        _keys(entry, HISTORY_KEYS, path, errors)
        src, dst = entry.get("from_state"), entry.get("to_state")
        if src != cursor:
            errors.append(f"{path}.from_state {src!r} does not follow previous state {cursor!r}")
        if dst not in TRANSITIONS.get(src, ()):
            errors.append(f"{path}: illegal or skipped transition {src!r} -> {dst!r}")
        if not is_id(entry.get("actor")):
            errors.append(f"{path}.actor must be a canonical lowercase ascii id")
        if not _ts(entry.get("at")):
            errors.append(f"{path}.at must be a timezone-aware ISO timestamp")
        if dst in ("approved", "ready_to_publish") and index == len(history) - 1 and entry.get("content_hash") != current:
            errors.append(f"{path}.content_hash does not match current proposal content (edited after transition)")
        cursor = dst if isinstance(dst, str) else cursor
    if state in STATES and cursor != state:
        errors.append(f"state {state!r} does not match history end {cursor!r}")
    if require_valid_approval and state in ("approved", "ready_to_publish"):
        approval, reasons = check_approval(proposal, now)
        if approval is None:
            errors.extend(f"{state} without valid approval: {r}" for r in reasons)
    return errors


def transition(doc: Any, to_state: str, actor: str, now: datetime) -> dict[str, Any]:
    """Return a copy moved to to_state, or raise LifecycleError. Never publishes."""
    errors = validate_lifecycle(doc, now, require_valid_approval=to_state != "draft")
    if errors:
        raise LifecycleError("record invalid: " + "; ".join(errors))
    if not isinstance(to_state, str) or to_state not in STATES:
        raise LifecycleError(f"unknown target state {to_state!r}; allowed states are {STATES}")
    if not is_id(actor):
        raise LifecycleError("actor must be a canonical lowercase ascii id")
    if now.tzinfo is None:
        raise LifecycleError("now must be timezone-aware")
    src = doc["state"]
    if to_state not in TRANSITIONS.get(src, ()):
        raise LifecycleError(f"illegal or skipped transition {src} -> {to_state}")
    proposal = doc["proposal"]
    if to_state == "in_review":
        problems = channel_problems(proposal)
        if problems:
            raise LifecycleError("; ".join(problems))
    if to_state in ("approved", "ready_to_publish"):
        problems = channel_problems(proposal)
        if problems:
            raise LifecycleError("; ".join(problems))
        approval, reasons = check_approval(proposal, now)
        if approval is None:
            raise LifecycleError("no valid approval for current content hash: " + "; ".join(reasons))
        if to_state == "approved" and actor != approval["reviewer"]:
            raise LifecycleError("only the approving reviewer may record the approved transition")
        if actor == proposal["author"] and to_state == "approved":
            raise LifecycleError("author cannot approve own content")
    result = copy.deepcopy(doc)
    result["state"] = to_state
    result["history"].append({"from_state": src, "to_state": to_state, "actor": actor,
                              "at": now.isoformat(), "content_hash": content_hash(proposal)})
    return result


def edit_proposal(doc: Any, new_proposal: dict[str, Any], actor: str, now: datetime) -> dict[str, Any]:
    """Replace the proposal. A content change always returns the record to draft."""
    errors = validate_proposal(new_proposal)
    if errors:
        raise LifecycleError("proposal invalid: " + "; ".join(errors))
    if not is_id(actor) or now.tzinfo is None:
        raise LifecycleError("actor must be a canonical id and now timezone-aware")
    result = copy.deepcopy(doc)
    changed = content_hash(new_proposal) != content_hash(doc["proposal"])
    result["proposal"] = copy.deepcopy(new_proposal)
    if changed and result["state"] != "draft":
        result["history"].append({"from_state": result["state"], "to_state": "draft", "actor": actor,
                                  "at": now.isoformat(), "content_hash": content_hash(new_proposal)})
        result["state"] = "draft"
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("--now", help="ISO timestamp (default: current UTC)")
    args = parser.parse_args(argv)
    now = _ts(args.now) if args.now else datetime.now(timezone.utc)
    if now is None:
        parser.error("--now must be a timezone-aware ISO timestamp")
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
