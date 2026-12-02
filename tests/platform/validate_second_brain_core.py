#!/usr/bin/env python3
"""Validate the Second Brain Core roadmap schema and progress accounting."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "registry" / "second-brain-core-roadmap.json"
SCHEMA = ROOT / "schemas" / "second-brain-core-roadmap.schema.json"


def fail(message: str) -> None:
    raise SystemExit(f"Second Brain Core roadmap validation failed: {message}")


def load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load {path.relative_to(ROOT)}: {error}")


def validate(value: Any, schema: dict[str, Any], path: str = "$") -> None:
    expected = schema.get("type")
    checks = {
        "object": lambda item: isinstance(item, dict),
        "array": lambda item: isinstance(item, list),
        "string": lambda item: isinstance(item, str),
        "integer": lambda item: isinstance(item, int) and not isinstance(item, bool),
        "number": lambda item: isinstance(item, (int, float)) and not isinstance(item, bool),
    }
    if expected and not checks[expected](value):
        raise ValueError(f"{path}: expected {expected}")
    if "const" in schema and value != schema["const"]:
        raise ValueError(f"{path}: expected {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{path}: invalid value {value!r}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if value < schema.get("minimum", float("-inf")) or value > schema.get("maximum", float("inf")):
            raise ValueError(f"{path}: number out of range")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", float("inf")):
            raise ValueError(f"{path}: string length out of range")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0) or len(value) > schema.get("maxItems", float("inf")):
            raise ValueError(f"{path}: array length out of range")
        for index, item in enumerate(value):
            validate(item, schema.get("items", {}), f"{path}[{index}]")
    if isinstance(value, dict):
        missing = set(schema.get("required", [])) - set(value)
        if missing:
            raise ValueError(f"{path}: missing {sorted(missing)}")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            extra = set(value) - set(properties)
            if extra:
                raise ValueError(f"{path}: unexpected {sorted(extra)}")
        for key, item in value.items():
            if key in properties:
                validate(item, properties[key], f"{path}.{key}")


def assert_acyclic(phases: list[dict[str, Any]]) -> None:
    dependencies = {phase["id"]: phase["dependencies"] for phase in phases}
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(phase_id: str) -> None:
        if phase_id in visiting:
            fail(f"phase dependency cycle includes {phase_id}")
        if phase_id in visited:
            return
        visiting.add(phase_id)
        for dependency in dependencies[phase_id]:
            visit(dependency)
        visiting.remove(phase_id)
        visited.add(phase_id)

    for phase_id in dependencies:
        visit(phase_id)


def main() -> None:
    data = load(REGISTRY)
    schema = load(SCHEMA)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("roadmap schema must declare JSON Schema Draft 2020-12")
    try:
        validate(data, schema)
    except (ValueError, TypeError, KeyError) as error:
        fail(str(error))

    phases = data["phases"]
    ids = [phase["id"] for phase in phases]
    numbers = [phase["number"] for phase in phases]
    if ids != [f"SBC-{number}" for number in range(7)] or numbers != list(range(7)):
        fail("phase IDs/numbers must be ordered SBC-0 through SBC-6")

    states = [phase["state"] for phase in phases]
    if states.count("design_complete") != 1 or states[0] != "design_complete":
        fail("only SBC-0 may be design_complete in this baseline")
    if states.count("planned") != 6:
        fail("the six runtime phases must remain planned until implementation evidence exists")
    if any(phase["runtime_completion_percent"] != 0 for phase in phases):
        fail("runtime completion must remain 0 percent in this documentation branch")

    progress = data["progress"]
    if progress["design_phases_delivered"] != 1 or progress["design_phases_total"] != 1:
        fail("design progress must report 1/1 delivered")
    if progress["runtime_phases_complete"] != 0 or progress["runtime_phases_total"] != 6:
        fail("runtime progress must report 0/6 complete")
    if progress["runtime_completion_percent"] != 0:
        fail("runtime completion must remain 0 percent")

    known = set(ids)
    allowed_platform_milestones = {f"B{number}" for number in range(1, 9)}
    for phase in phases:
        if not phase["deliverables"] or not phase["acceptance"]:
            fail(f"{phase['id']} needs deliverables and acceptance criteria")
        if set(phase["dependencies"]) - known:
            fail(f"{phase['id']} references an unknown phase dependency")
        if set(phase["maps_to"]) - allowed_platform_milestones:
            fail(f"{phase['id']} references an unknown Global Brain milestone")
    assert_acyclic(phases)

    print("Validated schema and 7 Second Brain Core phases: 1 design baseline delivered, 6 runtime phases planned, runtime completion 0%.")


if __name__ == "__main__":
    main()
