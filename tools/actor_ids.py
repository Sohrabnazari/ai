"""Reserved tool/automation actor ids that may never stand in for a human actor or approver."""
from __future__ import annotations

import re
from typing import Any

RESERVED_EXACT = {"pipeline-tool", "new-application", "new-draft", "build-fit-score", "system", "tool"}
RESERVED_TOKENS = {"tool", "bot", "automation", "automated", "system", "agent", "assistant", "claude", "llm", "script",
                   "pipeline", "cron"}


def _alias(value: str) -> str:
    return re.sub(r"[._\s-]+", "-", value.strip().casefold()).strip("-")


def is_reserved_actor(value: Any) -> bool:
    """True for ids that name a tool or automation, after case, separator and whitespace folding."""
    if not isinstance(value, str):
        return False
    key = _alias(value)
    return key in RESERVED_EXACT or bool(set(key.split("-")) & RESERVED_TOKENS)


def same_actor(a: Any, b: Any) -> bool:
    return isinstance(a, str) and isinstance(b, str) and _alias(a) == _alias(b)
