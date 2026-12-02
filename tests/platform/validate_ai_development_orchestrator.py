#!/usr/bin/env python3
"""Validate the lightweight AI development orchestrator contracts and DAG fixture."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY_PATH = ROOT / "registry" / "ai-development-orchestrator.json"
REGISTRY_SCHEMA_PATH = ROOT / "schemas" / "ai-development-orchestrator.schema.json"
PLAN_SCHEMA_PATH = ROOT / "schemas" / "agent-execution-plan.schema.json"
PLAN_FIXTURE_PATH = ROOT / "tests" / "platform" / "fixtures" / "agent-execution-plan.json"

EXPECTED_MODULES = {
    "agent-router",
    "dag-scheduler",
    "agent-runtime",
    "workspace-manager",
}


def fail(message: str) -> None:
    raise SystemExit(f"AI development orchestrator validation failed: {message}")


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"{path.relative_to(ROOT)}: {error}")


def validate_dag(plan: dict) -> None:
    tasks = plan.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        fail("execution plan must contain tasks")

    by_id = {}
    for task in tasks:
        task_id = task.get("id")
        if not task_id or task_id in by_id:
            fail(f"duplicate or missing task ID: {task_id}")
        by_id[task_id] = task

        for path in task.get("owner_files", []):
            normalized = path.replace("\\", "/")
            if normalized.startswith("/") or any(part == ".." for part in normalized.split("/")):
                fail(f"{task_id}: unsafe owner_files path {path!r}")

    for task_id, task in by_id.items():
        for dependency in task.get("depends_on", []):
            if dependency == task_id:
                fail(f"{task_id}: self dependency")
            if dependency not in by_id:
                fail(f"{task_id}: unknown dependency {dependency}")

    # Kahn's algorithm validates acyclicity and checks each simultaneously-ready batch.
    completed = set()
    remaining = set(by_id)
    while remaining:
        ready = sorted(
            task_id
            for task_id in remaining
            if set(by_id[task_id].get("depends_on", [])).issubset(completed)
        )
        if not ready:
            fail("execution plan contains a dependency cycle")

        selected = ready[: plan["max_concurrency"]]
        for index, task_id in enumerate(selected):
            current = set(by_id[task_id].get("owner_files", []))
            for other_id in selected[index + 1 :]:
                other = set(by_id[other_id].get("owner_files", []))
                if current.intersection(other):
                    fail(f"parallel tasks {task_id} and {other_id} have overlapping owner_files")

        completed.update(selected)
        remaining.difference_update(selected)


def main() -> None:
    registry = load_json(REGISTRY_PATH)
    registry_schema = load_json(REGISTRY_SCHEMA_PATH)
    plan_schema = load_json(PLAN_SCHEMA_PATH)
    plan = load_json(PLAN_FIXTURE_PATH)

    if registry_schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("registry schema must use JSON Schema Draft 2020-12")
    if plan_schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("execution-plan schema must use JSON Schema Draft 2020-12")

    if registry.get("schema_version") != "1.0.0":
        fail("unsupported registry schema version")

    defaults = registry.get("defaults", {})
    if defaults.get("advisor") != {"provider": "claude-code", "model": "opus"}:
        fail("advisor must resolve to Claude Code Opus")
    if defaults.get("worker") != {"provider": "claude-code", "model": "haiku"}:
        fail("every delegated worker must resolve to Claude Code Haiku")
    if defaults.get("max_concurrency") != 3 or defaults.get("retry_limit") != 1:
        fail("unexpected concurrency or retry defaults")
    if defaults.get("workspace_strategy") != "git-worktree":
        fail("workspace strategy must be git-worktree")
    if defaults.get("task_state_source") != "engineering-os":
        fail("Engineering OS must remain the task-state source of truth")

    modules = registry.get("modules", [])
    module_ids = [module.get("id") for module in modules]
    if len(module_ids) != len(set(module_ids)) or set(module_ids) != EXPECTED_MODULES:
        fail(f"expected exactly four unique modules: {sorted(EXPECTED_MODULES)}")
    for module in modules:
        if module.get("status") != "contract_defined":
            fail(f"{module['id']}: this repository does not implement runtime modules")
        contract = ROOT / module["contract"]
        if not contract.is_file():
            fail(f"{module['id']}: missing contract file {module['contract']}")

    phases = registry.get("phases", [])
    phase_ids = [phase.get("id") for phase in phases]
    if phase_ids != [1, 2, 3, 4, 5, 6]:
        fail("expected six ordered implementation phases")
    counts = {
        "total": len(phases),
        "complete": sum(phase.get("state") == "complete" for phase in phases),
        "in_progress": sum(phase.get("state") == "in_progress" for phase in phases),
        "planned": sum(phase.get("state") == "planned" for phase in phases),
    }
    if registry.get("phase_progress") != counts:
        fail(f"phase progress does not match phase states: {counts}")
    if registry.get("runtime_modules_implemented") != 0:
        fail("runtime implementation count must remain zero in this contract-only repository")

    if plan.get("max_concurrency", 0) > defaults["max_concurrency"]:
        fail("fixture concurrency exceeds configured default")
    if not re.fullmatch(r"[0-9a-fA-F]{7,64}", plan.get("base_revision", "")):
        fail("fixture must pin a valid base revision")
    validate_dag(plan)

    print(
        "Validated 4 module contracts, Opus/Haiku routing, "
        f"{counts['complete']}/{counts['total']} phases, and an acyclic fixture DAG."
    )


if __name__ == "__main__":
    main()
