#!/usr/bin/env python3
"""Validate Brain and Engineering OS JSON contracts with the Python standard library."""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "schemas"
FIXTURES = ROOT / "tests" / "platform" / "fixtures"


def fail(message: str) -> None:
    raise SystemExit(f"platform contract validation failed: {message}")


def load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load {path.relative_to(ROOT)}: {error}")


def matches(instance: Any, schema: dict[str, Any]) -> bool:
    try:
        validate(instance, schema, "$")
        return True
    except ValueError:
        return False


def validate(instance: Any, schema: dict[str, Any], path: str) -> None:
    expected_type = schema.get("type")
    type_checks = {
        "object": lambda value: isinstance(value, dict),
        "array": lambda value: isinstance(value, list),
        "string": lambda value: isinstance(value, str),
        "integer": lambda value: isinstance(value, int) and not isinstance(value, bool),
        "number": lambda value: isinstance(value, (int, float)) and not isinstance(value, bool),
        "boolean": lambda value: isinstance(value, bool),
    }
    if expected_type and not type_checks[expected_type](instance):
        raise ValueError(f"{path}: expected {expected_type}")

    if "not" in schema and matches(instance, schema["not"]):
        raise ValueError(f"{path}: matched a forbidden schema")
    if "const" in schema and instance != schema["const"]:
        raise ValueError(f"{path}: expected constant {schema['const']!r}")
    if "enum" in schema and instance not in schema["enum"]:
        raise ValueError(f"{path}: value {instance!r} is not in enum")
    if isinstance(instance, str):
        if len(instance) < schema.get("minLength", 0):
            raise ValueError(f"{path}: string shorter than minLength")
        if len(instance) > schema.get("maxLength", float("inf")):
            raise ValueError(f"{path}: string longer than maxLength")
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            raise ValueError(f"{path}: string does not match pattern")
        if schema.get("format") == "date":
            date.fromisoformat(instance)
        if schema.get("format") == "date-time":
            datetime.fromisoformat(instance.replace("Z", "+00:00"))
    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if instance < schema.get("minimum", float("-inf")):
            raise ValueError(f"{path}: below minimum")
        if instance > schema.get("maximum", float("inf")):
            raise ValueError(f"{path}: above maximum")
    if isinstance(instance, list):
        if len(instance) < schema.get("minItems", 0):
            raise ValueError(f"{path}: fewer than minItems")
        if schema.get("uniqueItems") and len(instance) != len({json.dumps(x, sort_keys=True) for x in instance}):
            raise ValueError(f"{path}: duplicate array items")
        if "items" in schema:
            for index, value in enumerate(instance):
                validate(value, schema["items"], f"{path}[{index}]")
    if isinstance(instance, dict):
        for key in schema.get("required", []):
            if key not in instance:
                raise ValueError(f"{path}: missing required property {key}")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            unknown = set(instance) - set(properties)
            if unknown:
                raise ValueError(f"{path}: unexpected properties {sorted(unknown)}")
        for key, value in instance.items():
            if key in properties:
                validate(value, properties[key], f"{path}.{key}")
    for rule in schema.get("allOf", []):
        condition = rule.get("if")
        if condition and matches(instance, condition):
            validate(instance, rule.get("then", {}), path)



def assert_acyclic(graph: dict[str, list[str]]) -> None:
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        if node in visiting:
            raise ValueError(f"dependency cycle includes {node}")
        if node in visited:
            return
        if node not in graph:
            raise ValueError(f"unknown dependency {node}")
        visiting.add(node)
        for dependency in graph[node]:
            visit(dependency)
        visiting.remove(node)
        visited.add(node)

    for node in graph:
        visit(node)


def validate_fixture(filename: str, schema_filename: str) -> dict[str, Any]:
    instance = load(FIXTURES / filename)
    schema = load(SCHEMAS / schema_filename)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail(f"{schema_filename}: expected JSON Schema Draft 2020-12")
    try:
        validate(instance, schema, filename)
    except (ValueError, TypeError, OverflowError) as error:
        fail(f"{filename}: {error}")
    return instance


def main() -> None:
    taxonomy = load(ROOT / "registry" / "knowledge-taxonomy.json")
    taxonomy_schema = load(SCHEMAS / "knowledge-taxonomy.schema.json")
    validate(taxonomy, taxonomy_schema, "knowledge-taxonomy.json")

    state_machine = load(ROOT / "registry" / "task-state-machine.json")
    state_schema = load(SCHEMAS / "task-state-machine.schema.json")
    validate(state_machine, state_schema, "task-state-machine.json")

    source = validate_fixture("source-record.json", "source-record.schema.json")
    knowledge = validate_fixture("knowledge-item.json", "knowledge-item.schema.json")
    project = validate_fixture("project.json", "project.schema.json")
    initiative = validate_fixture("initiative.json", "initiative.schema.json")
    task = validate_fixture("engineering-task.json", "engineering-task.schema.json")
    transition = validate_fixture("task-transition.json", "task-transition.schema.json")
    ingest_event = validate_fixture("source-ingest-event.json", "source-ingest-event.schema.json")
    ownership_claim = validate_fixture("ownership-claim.json", "ownership-claim.schema.json")
    h0_provider = validate_fixture("h0-spike-evidence.example.json", "h0-spike-evidence.schema.json")
    h0_worker = validate_fixture("h0-worker-spike.example.json", "h0-spike-evidence.schema.json")
    for evidence in (h0_provider, h0_worker):
        if evidence["status"] == "passed" and (
            evidence.get("exit_code") != 0 or not evidence.get("evidence_refs")
        ):
            fail("passed H0 evidence requires exit_code 0 and evidence_refs")
        if evidence["status"] == "failed" and not (
            evidence.get("evidence_refs") or evidence.get("notes")
        ):
            fail("failed H0 evidence requires evidence_refs or diagnostic notes")
    if h0_provider["provider"] == "docker-worker" or h0_worker["provider"] != "docker-worker":
        fail("H0 provider and worker fixtures must use matching provider identities")

    if knowledge["scope"] == "project" and "owner_project_id" not in knowledge:
        fail("project-scoped knowledge requires owner_project_id")
    if knowledge["scope"] == "private" and "private_owner_id" not in knowledge:
        fail("private knowledge requires private_owner_id")
    if knowledge["status"] == "verified" and knowledge.get("review", {}).get("state") != "approved":
        fail("verified knowledge requires an approved review")
    if set(knowledge["source_ids"]) != {item["source_id"] for item in knowledge["provenance"]}:
        fail("knowledge source_ids must match provenance source_id values")
    if task["execution_policy"]["write_mode"] == "scoped_write" and not task["owner_files"]:
        fail("scoped_write tasks require at least one owner_file")
    if task["execution_policy"]["write_mode"] == "read_only" and task["owner_files"]:
        fail("read_only tasks cannot claim writable owner_files")
    try:
        assert_acyclic({task["id"]: task["depends_on"]})
    except ValueError as error:
        fail(str(error))
    try:
        assert_acyclic({"tsk_cycle-a": ["tsk_cycle-b"], "tsk_cycle-b": ["tsk_cycle-a"]})
    except ValueError:
        pass
    else:
        fail("dependency-cycle regression fixture was not rejected")
    if initiative["project_id"] != project["id"] or task["project_id"] != project["id"]:
        fail("initiative and task fixtures must belong to the fixture project")
    if ingest_event["source_id"] != source["id"] or ingest_event["raw_content_sha256"] != source["content_sha256"]:
        fail("ingestion event must bind to its immutable source record and raw content hash")
    if ownership_claim["project_id"] != task["project_id"] or ownership_claim["task_id"] != task["id"]:
        fail("ownership claim must belong to the task and project fixture")
    if ownership_claim["access_mode"] == "exclusive_write" and not ownership_claim["paths"]:
        fail("exclusive write claims require paths")
    if source["id"] not in knowledge["source_ids"]:
        fail("knowledge fixture must reference its source fixture")

    states = set(state_machine["states"])
    terminal = set(state_machine["terminal_states"])
    if state_machine["initial_state"] not in states or not terminal.issubset(states):
        fail("initial and terminal states must be declared")
    edges: dict[tuple[str, str], str] = {}
    for edge in state_machine["transitions"]:
        if edge["from"] not in states or edge["to"] not in states:
            fail(f"transition references unknown state: {edge}")
        if edge["from"] in terminal:
            fail(f"terminal state has an outgoing transition: {edge}")
        key = (edge["from"], edge["to"])
        if key in edges:
            fail(f"duplicate state transition: {key}")
        edges[key] = edge["action"]
    if (transition["from_state"], transition["to_state"]) not in edges:
        fail("transition fixture is not an allowed state-machine edge")
    if edges[(transition["from_state"], transition["to_state"])] != transition["action"]:
        fail("transition fixture action does not match the state-machine registry")
    if task["status"] not in states:
        fail("task fixture status is not a declared state")

    print("Validated taxonomy, state machine, 10 contract fixtures, H0 evidence rules, and cross-record invariants.")


if __name__ == "__main__":
    main()
