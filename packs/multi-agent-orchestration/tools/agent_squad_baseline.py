#!/usr/bin/env python3
"""Deterministic intent-routing baseline for comparison with Agent Squad.

This is a small local baseline, not an Agent Squad implementation or an LLM classifier.
"""
import argparse
import json
import re

RULES = [
    ("review", re.compile(r"\b(review|audit|inspect|critique|security review)\b", re.I)),
    ("operations", re.compile(r"\b(ci|pipeline|dependency|release|deployment|monitor|incident)\b", re.I)),
    ("research", re.compile(r"\b(research|compare|investigate|evaluate|benchmark|look up)\b", re.I)),
    ("implementation", re.compile(r"\b(implement|build|fix|refactor|code|feature|bug)\b", re.I)),
    ("planning", re.compile(r"\b(plan|design|architecture|roadmap|break down)\b", re.I)),
]


def route(task: str) -> dict:
    matches = [name for name, pattern in RULES if pattern.search(task)]
    selected = matches[0] if matches else "general"
    return {
        "router": "deterministic-keyword-baseline",
        "route": selected,
        "matched_rules": matches,
        "confidence": 0.5 if matches else 0.0,
        "requires_human_confirmation": True,
        "note": "Baseline only. Do not dispatch tools or agents from this result.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", required=True, help="Task text to classify")
    args = parser.parse_args()
    print(json.dumps(route(args.task), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
