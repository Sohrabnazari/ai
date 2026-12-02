#!/usr/bin/env python3
"""Validate LangGraph adoption roadmap, benchmark claims, and reusable pack wiring."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def fail(message):
    print("ERROR: " + message, file=sys.stderr)
    raise SystemExit(1)


def read_json(relative_path):
    path = ROOT / relative_path
    try:
        return json.loads(path.read_text())
    except Exception as error:
        fail(f"{relative_path}: {error}")


def validate_pack_installation():
    target_root = Path(tempfile.mkdtemp(prefix="langgraph-pack-validation-"))
    target = target_root / "target"
    target.mkdir()
    env = dict(os.environ, AI_TEMPLATE_ROOT=str(ROOT))
    cli = ROOT / "installer" / "manage.py"

    def run(*args):
        result = subprocess.run(
            ["python3", str(cli), *map(str, args)],
            env=env,
            text=True,
            capture_output=True,
        )
        if result.returncode:
            fail("installer command failed: " + " ".join(map(str, args)) + "\n" + result.stdout + result.stderr)
        return result

    try:
        plan = run("plan", target, "langgraph-orchestration")
        if "langgraph-orchestration" not in plan.stdout:
            fail("installer plan did not resolve the LangGraph pack")

        applied = run("install", target, "langgraph-orchestration", "--apply")
        if "Applied 2 file changes" not in applied.stdout:
            fail("installer did not apply both LangGraph pack files")

        installed = target / ".ai" / "vendor" / "packs" / "langgraph-orchestration"
        guidance = installed / "ORCHESTRATION.md"
        contract = installed / "workflow-contract.json"
        if not guidance.is_file() or not contract.is_file():
            fail("installer did not create both managed LangGraph pack files")
        if json.loads(contract.read_text()).get("default_executor") != "claude-code-cli":
            fail("installed workflow contract lost the Claude Code CLI executor boundary")

        status = json.loads(run("status", target).stdout)
        if "langgraph-orchestration" not in status.get("packs", {}):
            fail("installer status does not record the LangGraph pack")

        run("rollback", target)
        if guidance.exists() or contract.exists():
            fail("installer rollback did not remove the new LangGraph pack files")
        if (target / ".ai" / "lock.json").exists():
            fail("installer rollback did not remove the first-install lockfile")
    finally:
        import shutil
        shutil.rmtree(target_root, ignore_errors=True)


def main():
    roadmap = read_json("registry/langgraph-adoption-roadmap.json")
    schema = read_json("schemas/langgraph-adoption-roadmap.schema.json")
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("adoption roadmap schema must use Draft 2020-12")

    phases = roadmap.get("phases", [])
    if len(phases) != 6:
        fail("the LangGraph adoption workstream must contain exactly six phases")
    ids = [phase.get("id") for phase in phases]
    if ids != [f"LG{number}" for number in range(1, 7)]:
        fail("phase IDs must be ordered LG1 through LG6")
    allowed_states = {"complete", "in_progress", "planned", "blocked"}
    counts = {state: 0 for state in allowed_states}
    for phase in phases:
        state = phase.get("state")
        if state not in allowed_states:
            fail(f"{phase.get('id')}: invalid state {state}")
        counts[state] += 1
        if not phase.get("evidence"):
            fail(f"{phase.get('id')}: missing evidence or explicit implementation boundary")

    if counts != roadmap.get("state_counts"):
        fail(f"phase state counts mismatch: expected {counts}")
    progress = roadmap.get("progress", {})
    completed = counts["complete"]
    expected_percent = round(completed / len(phases) * 100, 1)
    if progress.get("completed_phases") != completed:
        fail("completed_phases does not match phase states")
    if progress.get("total_phases") != len(phases):
        fail("total_phases does not match phase count")
    if progress.get("phase_progress_percent") != expected_percent:
        fail("phase_progress_percent does not match phase states")
    if progress.get("runtime_implementation_percent") != 0:
        fail("runtime implementation must remain 0 until a runtime spike is evidenced")

    workloads = roadmap.get("workloads", [])
    expected_workloads = {"api-integration", "frontend-feature", "complex-debugging"}
    if {workload.get("id") for workload in workloads} != expected_workloads:
        fail("benchmark must cover API integration, frontend feature, and complex debugging")
    if any(workload.get("required_runs_per_engine") != 5 for workload in workloads):
        fail("each workload must require five valid runs per engine")

    benchmark = roadmap.get("benchmark", {})
    if benchmark.get("engines") != ["sqlite-workflow", "langgraph-js-adapter"]:
        fail("benchmark engines must compare the existing SQLite engine with the LangGraph.js adapter")
    if benchmark.get("required_valid_runs") != 30:
        fail("benchmark sample size must be 30 valid runs")
    if benchmark.get("completed_valid_runs") != progress.get("completed_benchmark_runs"):
        fail("benchmark completed-run counts disagree")
    if benchmark.get("completed_valid_runs") != 0 and benchmark.get("status") == "not_started":
        fail("benchmark has completed runs but is marked not_started")
    if benchmark.get("runtime_implemented") is False and benchmark.get("completed_valid_runs") != 0:
        fail("benchmark runs cannot be claimed before a runtime exists")

    pack_registry = read_json("registry/packs.json")
    skill_registry = read_json("registry/skills.json")
    if pack_registry.get("langgraph-orchestration") != "packs/langgraph-orchestration":
        fail("langgraph-orchestration pack is not registered")
    if skill_registry.get("langgraph-orchestration") != "skills/langgraph-orchestration":
        fail("langgraph-orchestration skill is not registered")

    manifest = read_json("packs/langgraph-orchestration/manifest.json")
    if manifest.get("id") != "langgraph-orchestration":
        fail("pack manifest ID mismatch")
    if "langgraph-orchestration" not in manifest.get("dependencies", {}).get("skills", []):
        fail("pack manifest must declare its companion skill")
    for mapping in manifest.get("files", []):
        source = ROOT / "packs/langgraph-orchestration" / mapping.get("source", "")
        if not source.is_file():
            fail(f"pack source does not exist: {mapping.get('source')}")
        if not mapping.get("destination", "").startswith(".ai/vendor/packs/langgraph-orchestration/"):
            fail("pack destination escapes its owned vendor directory")

    skill_file = ROOT / "skills/langgraph-orchestration/SKILL.md"
    if not skill_file.is_file():
        fail("companion skill file is missing")
    workflow = read_json("packs/langgraph-orchestration/workflow-contract.json")
    if workflow.get("task_state_owner") != "engineering-os":
        fail("Engineering OS must remain the task-state owner")
    if workflow.get("provider_router_owner") != "custom-orchestrator":
        fail("the custom orchestrator must remain the provider-routing owner")
    if workflow.get("default_executor") != "claude-code-cli":
        fail("the existing Claude Code CLI must remain the default executor")
    if workflow.get("api_model_calls_default") is not False:
        fail("API-backed model calls must not become the default execution path")
    if workflow.get("merge_enabled_in_initial_pilot") is not False:
        fail("merge must remain disabled in the initial pilot")

    validate_pack_installation()
    print(
        "Validated LangGraph adoption workstream: "
        f"{completed}/{len(phases)} phases complete; "
        f"{benchmark.get('completed_valid_runs')}/{benchmark.get('required_valid_runs')} benchmark runs; "
        "pack install/status/rollback passed."
    )


if __name__ == "__main__":
    main()
