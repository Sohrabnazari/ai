#!/usr/bin/env python3
"""Validate Brain agent, workflow, learning, and content contracts using stdlib only."""
from __future__ import annotations
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "registry"
SCHEMAS = ROOT / "schemas"
FIXTURES = ROOT / "tests" / "platform" / "fixtures"

def fail(message: str) -> None:
    raise SystemExit(f"Brain workforce validation failed: {message}")

def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load {path.relative_to(ROOT)}: {error}")

def validate(value, schema, path="$"):
    kind = schema.get("type")
    checks = {"object": lambda x: isinstance(x, dict), "array": lambda x: isinstance(x, list),
              "string": lambda x: isinstance(x, str), "integer": lambda x: isinstance(x, int) and not isinstance(x, bool),
              "number": lambda x: isinstance(x, (int, float)) and not isinstance(x, bool),
              "boolean": lambda x: isinstance(x, bool)}
    if kind and not checks[kind](value):
        raise ValueError(f"{path}: expected {kind}")
    if "const" in schema and value != schema["const"]:
        raise ValueError(f"{path}: expected {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{path}: value {value!r} not in enum")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", float("inf")):
            raise ValueError(f"{path}: invalid string length")
        if "pattern" in schema and not re.fullmatch(schema["pattern"], value):
            raise ValueError(f"{path}: pattern mismatch")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if value < schema.get("minimum", float("-inf")) or value > schema.get("maximum", float("inf")):
            raise ValueError(f"{path}: numeric bound violation")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            raise ValueError(f"{path}: too few items")
        if schema.get("uniqueItems") and len(value) != len({json.dumps(x, sort_keys=True) for x in value}):
            raise ValueError(f"{path}: duplicate items")
        if "items" in schema:
            for i, item in enumerate(value):
                validate(item, schema["items"], f"{path}[{i}]")
    if isinstance(value, dict):
        missing = set(schema.get("required", [])) - set(value)
        if missing:
            raise ValueError(f"{path}: missing {sorted(missing)}")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False and set(value) - set(props):
            raise ValueError(f"{path}: unexpected properties {sorted(set(value)-set(props))}")
        for key, item in value.items():
            if key in props:
                validate(item, props[key], f"{path}.{key}")
    for rule in schema.get("allOf", []):
        condition = rule.get("if", {})
        try:
            validate(value, condition, path)
            matched = True
        except ValueError:
            matched = False
        if matched:
            validate(value, rule.get("then", {}), path)

def check(instance, schema_name, label):
    schema = load(SCHEMAS / schema_name)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail(f"{schema_name}: wrong JSON Schema draft")
    try:
        validate(instance, schema, label)
    except (ValueError, TypeError, KeyError) as error:
        fail(f"{label}: {error}")

def assert_acyclic(graph, label):
    visiting, visited = set(), set()
    def visit(node):
        if node in visiting:
            fail(f"{label}: dependency cycle at {node}")
        if node in visited:
            return
        if node not in graph:
            fail(f"{label}: unknown dependency {node}")
        visiting.add(node)
        for dep in graph[node]:
            visit(dep)
        visiting.remove(node)
        visited.add(node)
    for node in graph:
        visit(node)

def main():
    agents_doc = load(REGISTRY / "brain-agent-workforce.json")
    check(agents_doc, "brain-agent-workforce.schema.json", "agent registry")
    agents = {}
    for agent in agents_doc.get("agents", []):
        check(agent, "brain-agent-definition.schema.json", agent.get("id", "agent"))
        if agent["id"] in agents:
            fail(f"duplicate agent ID {agent['id']}")
        agents[agent["id"]] = agent
        if agent["autonomy"] == "approval_gated_action" and agent["approval_policy"] == "none":
            fail(f"{agent['id']}: external action requires approval policy")
        if agent["id"] == "publisher" and "publish_without_hash_approval" not in agent["prohibited_actions"]:
            fail("publisher must prohibit publication without hash-bound approval")
    if len(agents) < 10:
        fail("expected a reusable specialist workforce, not a single-agent placeholder")

    workflow_doc = load(REGISTRY / "brain-workflows.json")
    workflows = workflow_doc.get("workflows", [])
    if len(workflows) != 3:
        fail("expected the three MVP workflows")
    workflow_ids = set()
    for workflow in workflows:
        check(workflow, "brain-workflow.schema.json", workflow.get("id", "workflow"))
        if workflow["id"] in workflow_ids:
            fail(f"duplicate workflow ID {workflow['id']}")
        workflow_ids.add(workflow["id"])
        steps = {step["id"]: step for step in workflow["steps"]}
        if len(steps) != len(workflow["steps"]):
            fail(f"{workflow['id']}: duplicate step ID")
        for step in steps.values():
            if step["agent_id"] not in agents:
                fail(f"{workflow['id']}: unknown agent {step['agent_id']}")
        assert_acyclic({step_id: step["depends_on"] for step_id, step in steps.items()}, workflow["id"])
        if workflow["id"] == "research-to-knowledge" and not any(s["approval_required"] for s in steps.values()):
            fail("knowledge workflow must gate canonical writes")
        if workflow["id"] == "knowledge-to-content":
            publisher_steps = [s for s in steps.values() if s["agent_id"] == "publisher"]
            if len(publisher_steps) != 1 or not publisher_steps[0]["approval_required"]:
                fail("publishing must require explicit approval")

    check(load(FIXTURES / "learning-journey.json"), "learning-journey.schema.json", "learning journey fixture")
    check(load(FIXTURES / "content-brief.json"), "content-brief.schema.json", "content brief fixture")

    # Regression: an unknown agent and a cyclic workflow must not pass.
    broken = {"id":"bad", "name":"bad", "purpose":"bad", "trigger":"manual", "steps":[
        {"id":"a","agent_id":"missing","depends_on":["b"],"input_contract":"x","output_contract":"y","approval_required":False},
        {"id":"b","agent_id":"missing","depends_on":["a"],"input_contract":"x","output_contract":"y","approval_required":False}],
        "terminal_outputs":["x"],"human_gates":[]}
    try:
        check(broken, "brain-workflow.schema.json", "negative fixture")
        assert_acyclic({s["id"]:s["depends_on"] for s in broken["steps"]}, "negative fixture")
    except SystemExit:
        pass
    else:
        fail("negative cycle fixture was not rejected")

    print(f"Validated {len(agents)} agent roles, {len(workflows)} workflows, and 2 learning/content fixtures.")

if __name__ == "__main__":
    main()
