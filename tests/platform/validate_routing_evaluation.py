#!/usr/bin/env python3
"""Validate the routing evaluation corpus and run-record safety invariants."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "schemas"
FIXTURES = ROOT / "tests" / "platform" / "fixtures"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_contracts import validate  # noqa: E402


def fail(message: str) -> None:
    raise SystemExit(f"routing evaluation validation failed: {message}")


def load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load {path.relative_to(ROOT)}: {error}")


def validate_document(instance: Any, schema_name: str, label: str) -> None:
    schema = load(SCHEMAS / schema_name)
    try:
        validate(instance, schema, "$")
    except (ValueError, KeyError, TypeError) as error:
        fail(f"{label}: {error}")


def main() -> None:
    suite = load(FIXTURES / "routing-evaluation-suite.json")
    not_run = load(FIXTURES / "routing-evaluation-run-not-run.json")

    validate_document(suite, "routing-evaluation-suite.schema.json", "starter suite")
    validate_document(not_run, "routing-evaluation-run.schema.json", "not-run record")

    tasks = suite["tasks"]
    task_ids = [task["task_id"] for task in tasks]
    if len(task_ids) != len(set(task_ids)):
        fail("task IDs must be unique")

    domains = {task["domain"] for task in tasks}
    risks = {task["risk"] for task in tasks}
    difficulty_levels = {
        value
        for task in tasks
        for value in task["difficulty"].values()
    }
    if len(domains) < 5:
        fail("starter corpus must cover at least five engineering domains")
    if not {"low", "medium", "high"}.issubset(risks):
        fail("starter corpus must include low, medium, and high risk")
    if len(difficulty_levels) < 4:
        fail("starter corpus must exercise multiple difficulty levels")
    if any(task["data_classification"] != "synthetic" for task in tasks):
        fail("public starter corpus entries must be synthetic")
    if not {"React", "Next.js", "TypeScript", "Nx", "Laravel", "Playwright"}.issubset(
        {technology for task in tasks for technology in task["technologies"]}
    ):
        fail("starter corpus must cover the documented target engineering stack")
    if not_run["status"] != "not_run" or "outcome" in not_run:
        fail("starter run fixture must not imply benchmark execution")
    if not_run["suite_id"] != suite["suite_id"] or not_run["suite_version"] != suite["version"]:
        fail("run fixture must reference the supplied suite version")
    if not_run["task_id"] not in task_ids:
        fail("run fixture task must exist in the suite")

    print(
        f"Validated 2 routing evaluation schemas, {len(tasks)} synthetic task cases, "
        "domain/risk/stack coverage, and an explicitly not-run benchmark record."
    )


if __name__ == "__main__":
    main()
