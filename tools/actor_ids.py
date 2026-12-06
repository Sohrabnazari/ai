"""Reserved tool/automation actor ids that may never stand in for a human actor or approver.

This is a denylist of whole ids, not identity verification: an id that is not listed can still be
a tool, and nothing here proves a listed-free id belongs to a person. Ids that merely contain a
reserved word as one part (travel-agent, javascript-dev) are not blocked.
"""
from __future__ import annotations

import re
from typing import Any

RESERVED_EXACT = {"pipeline-tool", "pipelinetool", "new-application", "new-draft", "build-fit-score",
                  "service-account", "svc-account", "serviceaccount", "github-actions", "githubactions", "ci-runner",
                  "ci-bot"}
RESERVED_BASES = {"tool", "bot", "agent", "system", "automation", "assistant", "claude", "llm", "cron"}


def _alias(value: str) -> str:
    return re.sub(r"[._\s-]+", "-", value.strip().casefold()).strip("-")


def is_reserved_actor(value: Any) -> bool:
    """True when the whole id (after case/separator folding) is a listed tool id or a base word with s/digits."""
    if not isinstance(value, str):
        return False
    key = _alias(value)
    if key in RESERVED_EXACT:
        return True
    return re.sub(r"s?\d*$", "", key) in RESERVED_BASES or key in RESERVED_BASES


def same_actor(a: Any, b: Any) -> bool:
    return isinstance(a, str) and isinstance(b, str) and _alias(a) == _alias(b)
