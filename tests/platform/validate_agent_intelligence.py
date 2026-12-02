#!/usr/bin/env python3
"""Validate provider-neutral agent profiles, context manifests, workflows, and evaluations."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "schemas"


def fail(message: str) -> None:
    print(f"agent intelligence validation failed: {message}", file=sys.stderr)
    raise SystemExit(1)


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
        "boolean": lambda item: isinstance(item, bool),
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
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if value < schema.get("minimum", float("-inf")) or value > schema.get("maximum", float("inf")):
            raise ValueError(f"{path}: number out of range")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            raise ValueError(f"{path}: too few items")
        if schema.get("uniqueItems") and len({json.dumps(item, sort_keys=True) for item in value}) != len(value):
            raise ValueError(f"{path}: duplicate items")
        if "items" in schema:
            for index, item in enumerate(value):
                validate(item, schema["items"], f"{path}[{index}]")
    if isinstance(value, dict):
        missing = set(schema.get("required", [])) - set(value)
        if missing:
            raise ValueError(f"{path}: missing {sorted(missing)}")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            extra = set(value) - set(properties)
            if extra:
                raise ValueError(f"{path}: unexpected properties {sorted(extra)}")
        for key, item in value.items():
            if key in properties:
                validate(item, properties[key], f"{path}.{key}")


def validate_against(instance: Any, schema_path: Path, label: str) -> None:
    schema = load(schema_path)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail(f"{schema_path.name}: expected JSON Schema Draft 2020-12")
    try:
        validate(instance, schema, label)
    except (ValueError, TypeError, KeyError, OverflowError) as error:
        fail(f"{label}: {error}")


def assert_acyclic(graph: dict[str, list[str]], label: str) -> None:
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        if node in visiting:
            raise ValueError(f"{label}: dependency cycle at {node}")
        if node in visited:
            return
        visiting.add(node)
        for dependency in graph[node]:
            if dependency not in graph:
                raise ValueError(f"{label}: unknown dependency {dependency}")
            visit(dependency)
        visiting.remove(node)
        visited.add(node)

    for node in graph:
        visit(node)


def safe_repo_path(value: str) -> Path:
    path = Path(value)
    if not value or path.is_absolute() or ".." in path.parts:
        fail(f"unsafe repository path: {value!r}")
    return ROOT / path


def main() -> None:
    agent_schema = SCHEMAS / "agent-definition.schema.json"
    workflow_schema = SCHEMAS / "agent-workflow.schema.json"
    context_schema = SCHEMAS / "agent-context.schema.json"
    evaluation_schema = SCHEMAS / "agent-evaluation.schema.json"

    registry = load(ROOT / "registry" / "agents.json")
    if registry.get("schema_version") != "1.0.0":
        fail("unsupported agent registry version")
    profiles: dict[str, dict[str, Any]] = {}
    for entry in registry.get("profiles", []):
        agent_id = entry.get("id", "")
        if agent_id in profiles:
            fail(f"duplicate agent id: {agent_id}")
        relative = safe_repo_path(entry.get("path", ""))
        profile = load(relative)
        validate_against(profile, agent_schema, str(relative.relative_to(ROOT)))
        if profile["id"] != agent_id or profile["version"] != entry["version"]:
            fail(f"registry/profile identity mismatch: {agent_id}")
        if not profile["responsibilities"] or not profile["anti_jobs"]:
            fail(f"{agent_id}: responsibilities and anti_jobs are mandatory")
        permissions = profile["permissions"]
        if permissions["git"]["push"] or permissions["git"]["merge"]:
            fail(f"{agent_id}: profiles cannot grant push or merge")
        if permissions["secrets"]["access"] != "none":
            fail(f"{agent_id}: example profiles must not grant secret access")
        if set(permissions["tools"]["allow"]) & set(permissions["tools"]["deny"]):
            fail(f"{agent_id}: tool allow/deny lists overlap")
        if profile["role"] in {"coordinator", "architect", "analyst", "test_engineer", "reviewer", "operations_monitor"}:
            if permissions["filesystem"]["mode"] not in {"none", "read_only"}:
                fail(f"{agent_id}: non-builder role must not have filesystem write access")
        if profile["role"] == "reviewer" and permissions["filesystem"]["mode"] != "read_only":
            fail(f"{agent_id}: reviewer must be read-only")
        if profile["role"] == "implementer":
            if permissions["filesystem"]["mode"] != "scoped_write" or permissions["filesystem"].get("write_scope") != "task_owner_files":
                fail(f"{agent_id}: implementer must be restricted to task owner_files")
        profiles[agent_id] = profile

    if not profiles:
        fail("agent registry is empty")

    workflow_registry = load(ROOT / "registry" / "agent-workflows.json")
    workflows = workflow_registry.get("workflows", [])
    if not workflows:
        fail("workflow registry is empty")
    for entry in workflows:
        relative = safe_repo_path(entry.get("path", ""))
        workflow = load(relative)
        validate_against(workflow, workflow_schema, str(relative.relative_to(ROOT)))
        if workflow["id"] != entry["id"]:
            fail(f"workflow registry identity mismatch: {entry['id']}")
        steps = workflow["steps"]
        step_ids = [step["id"] for step in steps]
        if len(step_ids) != len(set(step_ids)):
            fail(f"{workflow['id']}: duplicate step id")
        step_map = {step["id"]: step for step in steps}
        graph = {step["id"]: step["depends_on"] for step in steps}
        try:
            assert_acyclic(graph, workflow["id"])
        except ValueError as error:
            fail(str(error))
        for step in steps:
            if step["agent_id"] not in profiles:
                fail(f"{workflow['id']}/{step['id']}: unknown agent {step['agent_id']}")
            if step["write_scope"] == "task_owner_files" and profiles[step["agent_id"]]["role"] != "implementer":
                fail(f"{workflow['id']}/{step['id']}: only implementers may receive write scope")
            if step["action"] == "implement" and step["approval_before"] != "human_plan":
                fail(f"{workflow['id']}: implementation requires prior human plan approval")
            if step["action"] == "handoff" and step["approval_before"] != "action_bound_human":
                fail(f"{workflow['id']}: external handoff requires action-bound human approval")
            if any(dependency not in step_map for dependency in step["depends_on"]):
                fail(f"{workflow['id']}/{step['id']}: unknown dependency")

    context = load(ROOT / "tests" / "platform" / "fixtures" / "agent-context.json")
    validate_against(context, context_schema, "agent-context.json")
    if context["budget"]["estimated_tokens"] > context["budget"]["max_tokens"]:
        fail("context fixture exceeds its token budget")
    if any(section["sensitivity"] in {"confidential", "restricted"} and section["included"] for section in context["sections"]):
        fail("context fixture includes confidential or restricted material")

    evaluation_registry = load(ROOT / "registry" / "agent-evaluations.json")
    evaluations = evaluation_registry.get("evaluations", [])
    if not evaluations:
        fail("evaluation registry is empty")
    for entry in evaluations:
        evaluation = load(safe_repo_path(entry["path"]))
        validate_against(evaluation, evaluation_schema, entry["path"])
        if evaluation["evaluation_id"] != entry["id"]:
            fail("evaluation registry identity mismatch")
        if evaluation["runtime_status"] != entry["runtime_status"] or evaluation["result"] != entry["result"]:
            fail("evaluation registry status mismatch")
        if evaluation["profile_ref"] not in {item["path"] for item in registry["profiles"]}:
            fail("evaluation references an unknown profile")
        if evaluation["workflow_ref"] not in {item["path"] for item in workflow_registry["workflows"]}:
            fail("evaluation references an unknown workflow")

    runtime_matrix = load(ROOT / "registry" / "agent-runtime-compatibility.json")
    runtime_ids = {runtime["id"] for runtime in runtime_matrix["runtimes"]}
    if not {"claude", "codex", "cursor", "gemini", "grok", "opencode"}.issubset(runtime_ids):
        fail("runtime matrix must include documented providers and the OpenCode evaluation target")
    opencode = next(runtime for runtime in runtime_matrix["runtimes"] if runtime["id"] == "opencode")
    if opencode["status"] != "planned_unverified":
        fail("OpenCode must remain explicitly unverified until adapter tests pass")

    metrics = load(ROOT / "registry" / "agent-metrics.json")
    metric_ids = [metric["id"] for metric in metrics.get("metrics", [])]
    if not metric_ids or len(metric_ids) != len(set(metric_ids)):
        fail("agent metrics registry is empty or contains duplicate IDs")
    if metrics.get("source_of_truth", "").find("UsageEvent") < 0:
        fail("metrics must derive from the existing UsageEvent source of truth")

    print(f"Validated {len(profiles)} agent profiles, {len(workflows)} workflow(s), context isolation, {len(evaluations)} evaluation(s), and runtime/metrics declarations.")


if __name__ == "__main__":
    main()
