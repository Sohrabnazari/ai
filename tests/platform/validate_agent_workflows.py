#!/usr/bin/env python3
"""Validate provider-neutral agent workflow DAGs and their registry."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "registry" / "agent-workflows.json"
AGENTS = ROOT / "registry" / "agents.json"
MANIFEST = ROOT / "packs" / "agent-intelligence" / "manifest.json"
README = ROOT / "packs" / "agent-intelligence" / "README.md"

ACTIONS = {"intake", "explore", "plan", "implement", "verify", "review", "handoff", "observe"}
WRITE_SCOPE = {"none", "task_owner_files"}
APPROVAL = {"none", "human_plan", "action_bound_human"}
STEP_ID = re.compile(r"^[a-z][a-z0-9-]{1,40}$")
REQUIRED = ("feature-delivery", "incident-triage")


def fail(message: str) -> None:
    raise SystemExit(f"agent workflow validation failed: {message}")


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot read {path.relative_to(ROOT)}: {error}")


def validate_workflow(document: dict, agent_ids: set[str]) -> None:
    required = {"schema_version", "id", "version", "name", "purpose", "task_lifecycle_owner", "steps", "outputs"}
    if not required.issubset(document):
        fail(f"workflow missing fields: {sorted(required - set(document))}")
    if document["schema_version"] != "1.0.0" or document["task_lifecycle_owner"] != "engineering-os":
        fail(f"{document.get('id')}: schema version or task owner is invalid")
    if not re.fullmatch(r"(0|[1-9][0-9]*)[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)", document["version"]):
        fail(f"{document['id']}: version must be X.Y.Z")
    steps = document["steps"]
    if not isinstance(steps, list) or len(steps) < 2:
        fail(f"{document['id']}: a workflow needs at least two steps")
    seen: list[str] = []
    for step in steps:
        step_required = {"id", "agent_id", "action", "depends_on", "write_scope", "approval_before", "outputs", "max_attempts"}
        if not step_required.issubset(step):
            fail(f"{document['id']}: step missing fields")
        step_id = step["id"]
        if not STEP_ID.fullmatch(step_id) or step_id in seen:
            fail(f"{document['id']}: invalid or duplicate step {step_id}")
        if step["agent_id"] not in agent_ids:
            fail(f"{document['id']}: unknown agent {step['agent_id']}")
        if step["action"] not in ACTIONS or step["write_scope"] not in WRITE_SCOPE or step["approval_before"] not in APPROVAL:
            fail(f"{document['id']}: invalid step enum on {step_id}")
        if not isinstance(step["max_attempts"], int) or not 1 <= step["max_attempts"] <= 3:
            fail(f"{document['id']}: max_attempts out of range on {step_id}")
        if not step["outputs"] or len(step["outputs"]) != len(set(step["outputs"])):
            fail(f"{document['id']}: step outputs must be unique and non-empty")
        unknown = [item for item in step["depends_on"] if item not in seen]
        if len(step["depends_on"]) != len(set(step["depends_on"])) or unknown:
            fail(f"{document['id']}: {step_id} depends on a missing, duplicate, or later step")
        if step["action"] == "implement":
            if step["write_scope"] != "task_owner_files" or step["approval_before"] != "human_plan":
                fail(f"{document['id']}: implement requires a human-approved task write scope")
        elif step["write_scope"] != "none":
            fail(f"{document['id']}: only implement may write files")
        if step["action"] == "handoff" and step["approval_before"] != "action_bound_human":
            fail(f"{document['id']}: handoff requires action-bound human approval")
        if step["action"] == "observe" and step["agent_id"] != "operations-monitor":
            fail(f"{document['id']}: observe belongs to the operations monitor")
        seen.append(step_id)
    if not document["outputs"]:
        fail(f"{document['id']}: workflow outputs are empty")
    if document["id"] == "incident-triage":
        actions = [step["action"] for step in steps]
        if "implement" in actions or actions[0] != "observe" or actions[-1] != "handoff":
            fail("incident-triage must start at observe, stay read-only, and end at handoff")


def validate() -> None:
    registry = read_json(REGISTRY)
    agents = read_json(AGENTS)
    manifest = read_json(MANIFEST)
    agent_ids = {profile["id"] for profile in agents["profiles"]}
    entries = registry.get("workflows")
    if not isinstance(entries, list) or not entries:
        fail("workflows registry is empty")
    sources = {item["source"] for item in manifest["files"]}
    readme = README.read_text(encoding="utf-8")
    found: set[str] = set()
    for entry in entries:
        workflow_id = entry.get("id")
        relative = entry.get("path")
        if not workflow_id or not relative or entry.get("task_lifecycle_owner") != "engineering-os":
            fail(f"invalid workflow registry entry: {entry}")
        path = ROOT / relative
        document = read_json(path)
        if document["id"] != workflow_id:
            fail(f"{relative} id does not match the registry")
        validate_workflow(document, agent_ids)
        pack_relative = str(Path(relative).relative_to("packs/agent-intelligence"))
        if pack_relative not in sources:
            fail(f"{pack_relative} is not in the agent-intelligence manifest")
        if workflow_id not in readme:
            fail(f"agent-intelligence README does not mention {workflow_id}")
        found.add(workflow_id)
    missing = [workflow_id for workflow_id in REQUIRED if workflow_id not in found]
    if missing:
        fail("missing required workflows: " + ", ".join(missing))


def main() -> None:
    validate()
    count = len(json.loads(REGISTRY.read_text(encoding="utf-8"))["workflows"])
    print(f"Validated {count} agent workflows, including read-only incident triage.")


if __name__ == "__main__":
    main()
