#!/usr/bin/env python3
"""Validate the Second Brain Core phase registry and progress accounting."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "registry" / "second-brain-core-roadmap.json"


def fail(message: str) -> None:
    raise SystemExit(f"Second Brain Core roadmap validation failed: {message}")


def main() -> None:
    try:
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load registry: {error}")

    phases = data.get("phases")
    if not isinstance(phases, list) or len(phases) != 7:
        fail("expected exactly seven phases (SBC-0 through SBC-6)")
    ids = [phase.get("id") for phase in phases]
    numbers = [phase.get("number") for phase in phases]
    if ids != [f"SBC-{number}" for number in range(7)]:
        fail("phase IDs must be ordered SBC-0 through SBC-6")
    if numbers != list(range(7)):
        fail("phase numbers must be ordered 0 through 6")

    states = [phase.get("state") for phase in phases]
    if states.count("design_complete") != 1 or states[0] != "design_complete":
        fail("only SBC-0 may be design_complete in this baseline")
    if states.count("planned") != 6:
        fail("the six runtime phases must remain planned until implementation evidence exists")
    if any(phase.get("runtime_completion_percent") != 0 for phase in phases):
        fail("no runtime completion is evidenced by this documentation/contract branch")

    progress = data.get("progress", {})
    if progress.get("design_phases_delivered") != 1 or progress.get("design_phases_total") != 1:
        fail("design progress must report 1/1 delivered")
    if progress.get("runtime_phases_complete") != 0 or progress.get("runtime_phases_total") != 6:
        fail("runtime progress must report 0/6 complete")
    if progress.get("runtime_completion_percent") != 0:
        fail("runtime completion must remain 0 percent")

    known = set(ids)
    for phase in phases:
        if not phase.get("deliverables") or not phase.get("acceptance"):
            fail(f"{phase['id']} needs deliverables and acceptance criteria")
        missing = set(phase.get("dependencies", [])) - known
        if missing:
            fail(f"{phase['id']} has unknown dependencies: {sorted(missing)}")

    print("Validated 7 Second Brain Core phases: 1 design baseline delivered, 6 runtime phases planned, runtime completion 0%.")


if __name__ == "__main__":
    main()
