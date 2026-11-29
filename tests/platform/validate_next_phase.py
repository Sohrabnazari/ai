#!/usr/bin/env python3
"""Validate Phase 9 ingestion, ownership, and provider experiment contracts."""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "schemas"
FIXTURES = ROOT / "tests" / "platform" / "fixtures"


def fail(message: str) -> None:
    raise SystemExit(f"phase 9 validation failed: {message}")


def load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load {path.relative_to(ROOT)}: {error}")


def validate(value: Any, schema: dict[str, Any], path: str = "$") -> None:
    expected = schema.get("type")
    checks = {
        "object": lambda x: isinstance(x, dict),
        "array": lambda x: isinstance(x, list),
        "string": lambda x: isinstance(x, str),
        "integer": lambda x: isinstance(x, int) and not isinstance(x, bool),
        "number": lambda x: isinstance(x, (int, float)) and not isinstance(x, bool),
        "boolean": lambda x: isinstance(x, bool),
    }
    if expected and not checks[expected](value):
        raise ValueError(f"{path}: expected {expected}")
    if "const" in schema and value != schema["const"]:
        raise ValueError(f"{path}: expected {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{path}: invalid enum value {value!r}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", float("inf")):
            raise ValueError(f"{path}: string length out of range")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            raise ValueError(f"{path}: pattern mismatch")
        if schema.get("format") == "date-time":
            datetime.fromisoformat(value.replace("Z", "+00:00"))
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if value < schema.get("minimum", float("-inf")) or value > schema.get("maximum", float("inf")):
            raise ValueError(f"{path}: number out of range")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            raise ValueError(f"{path}: too few items")
        if schema.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in value}) != len(value):
            raise ValueError(f"{path}: duplicate items")
        for index, item in enumerate(value):
            if "items" in schema:
                validate(item, schema["items"], f"{path}[{index}]")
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
    for rule in schema.get("allOf", []):
        condition = rule.get("if", {})
        try:
            validate(value, condition, path)
        except (ValueError, TypeError, KeyError):
            continue
        validate(value, rule.get("then", {}), path)


def load_fixture(name: str, schema_name: str) -> dict[str, Any]:
    instance = load(FIXTURES / name)
    schema = load(SCHEMAS / schema_name)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail(f"{schema_name}: expected Draft 2020-12")
    try:
        validate(instance, schema, name)
    except (ValueError, TypeError, KeyError, OverflowError) as error:
        fail(f"{name}: {error}")
    return instance


def normalize_path(path: str) -> str:
    if not path or path.startswith("/") or "\\" in path:
        raise ValueError(f"unsafe path: {path!r}")
    parts = path.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise ValueError(f"unsafe path: {path!r}")
    return "/".join(parts)


def overlaps(left: str, right: str) -> bool:
    return left == right or left.startswith(right + "/") or right.startswith(left + "/")


def assert_no_write_conflicts(claims: list[dict[str, Any]]) -> None:
    active = [claim for claim in claims if claim["status"] == "active"]
    for index, left in enumerate(active):
        for right in active[index + 1:]:
            if left["project_id"] != right["project_id"]:
                continue
            for left_path in left["paths"]:
                for right_path in right["paths"]:
                    if overlaps(normalize_path(left_path), normalize_path(right_path)) and (
                        left["access"] == "write" or right["access"] == "write"
                    ):
                        raise ValueError(f"overlapping active claims: {left['claim_id']} / {right['claim_id']}")


def main() -> None:
    event = load_fixture("ingestion-event.json", "ingestion-event.schema.json")
    receipt = load_fixture("ingestion-receipt.json", "ingestion-receipt.schema.json")
    claim = load_fixture("ownership-claim.json", "ownership-claim.schema.json")
    experiment = load_fixture("provider-experiment.json", "provider-experiment.schema.json")

    if event["scope"] == "project" and not event.get("owner_project_id"):
        fail("project ingestion requires owner_project_id")
    if event["scope"] == "private" and not event.get("private_owner_id"):
        fail("private ingestion requires private_owner_id")
    if receipt["event_id"] != event["id"] or receipt["content_sha256"] != event["content_sha256"]:
        fail("receipt must refer to the matching immutable event and digest")
    if receipt["outcome"] == "duplicate" and not receipt.get("duplicate_of_event_id"):
        fail("duplicate receipt must identify its canonical event")
    if claim["expires_at"] <= claim["acquired_at"]:
        fail("claim lease must expire after acquisition")
    if claim["access"] == "read" and claim["fencing_token"] < 1:
        fail("claim fencing token must be positive")
    try:
        for path in claim["paths"]:
            normalize_path(path)
        assert_no_write_conflicts([claim])
    except ValueError as error:
        fail(str(error))

    scenario_ids = {item["id"] for item in experiment["scenarios"]}
    required = {
        "readonly_exploration", "bounded_edit", "denied_action", "structured_output",
        "session_resume", "cancellation_timeout", "usage_capture",
        "credential_isolation", "network_egress", "worker_recovery",
    }
    if scenario_ids != required:
        fail("provider experiment must contain exactly the ten required H0 scenarios")
    if experiment["outcome"] == "candidate" and any(item["status"] != "passed" for item in experiment["scenarios"]):
        fail("candidate provider requires all ten H0 scenarios to pass")
    if experiment["outcome"] == "not_run" and any(item["status"] == "passed" for item in experiment["scenarios"]):
        fail("not_run experiment cannot contain passed scenarios")

    conflict = [
        claim,
        {
            **claim,
            "claim_id": "clm_phase9-conflict",
            "task_id": "tsk_phase9-conflict",
            "paths": ["src"],
        },
    ]
    try:
        assert_no_write_conflicts(conflict)
    except ValueError:
        pass
    else:
        fail("parent/child write conflict regression was not rejected")

    print("Validated 4 Phase 9 fixtures, scope/digest linkage, path safety, conflict detection, and H0 evidence gates.")


if __name__ == "__main__":
    main()
