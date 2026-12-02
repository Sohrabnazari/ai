#!/usr/bin/env python3
"""Validate the AI Native Control Plane map against existing repository authorities."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REGISTRY = ROOT / "registry/ai-native-control-plane-integration.json"
DEFAULT_SCHEMA = ROOT / "schemas/ai-native-control-plane-integration.schema.json"
ALLOWED_OWNERS = {
    "global_brain",
    "project_brain",
    "engineering_os",
    "ai_coding_hub",
    "worker_runtime",
    "distribution_repo",
}
ALLOWED_PHASE_STATES = {"complete", "artifact_staged", "ci_pending", "planned"}
REQUIRED_AUTHORITIES = {
    "platform_blueprint",
    "brain_architecture",
    "brain_implementation",
    "agent_intelligence",
    "engineering_orchestrator",
    "orchestrator_plan",
    "multi_agent_integrations",
    "remote_hub",
    "task_state",
    "ownership_contract",
    "claude_routing",
    "claude_release",
    "claude_mcp_v2",
    "brain_taxonomy",
}
REQUIRED_INVARIANTS = {
    "single_brain_authority",
    "single_task_authority",
    "hub_owns_run_state",
    "human_merge_and_deploy",
    "no_api_billing_requirement",
    "no_automatic_account_rotation",
    "no_unreviewed_memory_promotion",
    "no_graph_db_before_evaluation",
    "no_qdrant_before_evaluation",
    "mcp_tools_are_untrusted",
    "hooks_are_not_security_boundary",
}


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return value


def validate(registry: dict, root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    if registry.get("schema_version") != "1.0.0":
        errors.append("Unsupported schema_version")
    if registry.get("workstream") != "ai_native_control_plane_integration":
        errors.append("Unexpected workstream identifier")
    if registry.get("repository_boundary") != "reusable_contracts_and_setup_only":
        errors.append("This repository must remain a reusable distribution plane")

    authorities = registry.get("authorities", {})
    missing_keys = REQUIRED_AUTHORITIES - set(authorities)
    if missing_keys:
        errors.append("Missing authority references: " + ", ".join(sorted(missing_keys)))
    for key, relative_path in authorities.items():
        if not (root / relative_path).is_file():
            errors.append(f"Authority {key} does not exist: {relative_path}")

    components = registry.get("components", [])
    component_ids = [item.get("id") for item in components]
    if len(component_ids) < 5 or len(component_ids) != len(set(component_ids)):
        errors.append("Component IDs must be unique and at least five components must be mapped")
    for item in components:
        if item.get("owner") not in ALLOWED_OWNERS:
            errors.append(f"{item.get('id')}: invalid component owner")
        if not item.get("responsibility") or not item.get("canonical_state"):
            errors.append(f"{item.get('id')}: responsibility and canonical state are required")

    levels = registry.get("brain_maturity", [])
    level_ids = sorted(item.get("level") for item in levels)
    if level_ids != [1, 2, 3, 4, 5]:
        errors.append("Brain maturity levels must be represented exactly once from 1 through 5")
    level_map = {item.get("level"): item for item in levels}
    if level_map.get(1, {}).get("state") != "available" or level_map.get(2, {}).get("state") != "available":
        errors.append("Markdown and indexed-note foundations must remain available")
    if level_map.get(3, {}).get("state") != "architecture_defined":
        errors.append("Hybrid retrieval must remain architecture-defined until runtime evidence exists")
    if level_map.get(4, {}).get("state") != "architecture_defined":
        errors.append("Relationship graph must remain relational-first and architecture-defined")
    if level_map.get(5, {}).get("state") != "runtime_unverified":
        errors.append("Always-on memory must not be represented as runtime-verified")

    workflow = registry.get("idea_to_mvp", [])
    steps = sorted(item.get("step") for item in workflow)
    if steps != list(range(1, len(workflow) + 1)) or len(workflow) < 8:
        errors.append("Idea-to-MVP steps must be unique, contiguous and contain at least eight steps")
    for item in workflow:
        if item.get("owner") not in {"engineering_os", "ai_coding_hub", "worker_runtime", "human", "global_brain"}:
            errors.append(f"Step {item.get('step')}: invalid owner")
        if not item.get("exit_evidence"):
            errors.append(f"Step {item.get('step')}: exit evidence is required")
    if not any(item.get("owner") == "human" and "approval" in item.get("name", "").lower() for item in workflow):
        errors.append("The Idea-to-MVP flow must include a human approval step")

    phases = registry.get("delivery_phases", [])
    phase_ids = [item.get("id") for item in phases]
    if len(phases) != 6 or set(phase_ids) != {f"I{i}" for i in range(1, 7)}:
        errors.append("Exactly six unique integration phases I1-I6 are required")
    for item in phases:
        if item.get("state") not in ALLOWED_PHASE_STATES:
            errors.append(f"{item.get('id')}: invalid phase state")
        if not item.get("exit_evidence"):
            errors.append(f"{item.get('id')}: exit evidence is required")

    invariants = registry.get("safety_invariants", {})
    missing_invariants = REQUIRED_INVARIANTS - set(invariants)
    if missing_invariants:
        errors.append("Missing safety invariants: " + ", ".join(sorted(missing_invariants)))
    for key in REQUIRED_INVARIANTS:
        if invariants.get(key) is not True:
            errors.append(f"Safety invariant must remain true: {key}")

    sources = registry.get("sources", [])
    if len(sources) < 4 or any(not str(item.get("url", "")).startswith("https://") for item in sources):
        errors.append("At least four HTTPS source references are required")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    args = parser.parse_args()
    schema = load_json(args.schema)
    registry = load_json(args.registry)
    if schema.get("properties", {}).get("workstream", {}).get("const") != registry.get("workstream"):
        print("FAIL: registry workstream does not match schema")
        return 1
    errors = validate(registry)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: control-plane integration map preserves existing authorities and safety invariants.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
