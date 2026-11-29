#!/usr/bin/env python3
"""Validate Workspace Manager conformance evidence without requiring a runtime."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "schemas" / "workspace-manager-evidence.schema.json"
FIXTURE_PATH = ROOT / "tests" / "platform" / "fixtures" / "workspace-manager-conformance.example.json"
EXPECTED = {
    "isolated_worktree_creation", "distinct_workspaces", "dirty_workspace_preservation",
    "failed_workspace_preservation", "owner_scope_detection", "artifact_gated_cleanup",
    "publication_boundary",
}
STATUSES = {"not_run", "passed", "failed", "blocked"}


def fail(message: str) -> None:
    raise ValueError(message)


def validate_evidence(document: dict, require_passed: bool = False) -> None:
    if document.get("schema_version") != "1.0.0":
        fail("unsupported schema_version")
    if not document.get("run_id") or not document.get("repository"):
        fail("run_id and repository are required")
    environment = document.get("environment")
    if not isinstance(environment, dict) or not all(
        environment.get(key) for key in ("runtime_repository", "runtime_version", "os", "git_version")
    ):
        fail("environment must identify runtime repository/version, OS, and Git version")
    records = document.get("records")
    if not isinstance(records, list):
        fail("records must be an array")

    by_scenario = {}
    for record in records:
        scenario = record.get("scenario")
        if scenario not in EXPECTED or scenario in by_scenario:
            fail(f"unknown or duplicate scenario: {scenario}")
        if record.get("status") not in STATUSES:
            fail(f"{scenario}: invalid status")
        if not isinstance(record.get("request"), dict) or not isinstance(record.get("observed"), dict):
            fail(f"{scenario}: request and observed must be objects")
        evidence_refs = record.get("evidence_refs")
        if not isinstance(evidence_refs, list) or any(not isinstance(ref, str) or not ref.strip() for ref in evidence_refs):
            fail(f"{scenario}: evidence_refs must contain non-empty strings")
        if record["status"] == "passed" and not evidence_refs:
            fail(f"{scenario}: passed evidence requires at least one evidence reference")
        if require_passed and record["status"] != "passed":
            fail(f"{scenario}: --require-passed requires every scenario to pass")

        observed = record["observed"]
        if record["status"] == "passed":
            if scenario == "isolated_worktree_creation":
                root, path = record["request"].get("workspace_root"), observed.get("workspace_path")
                if not root or not path or not Path(path).is_absolute() or Path(root) not in Path(path).parents:
                    fail("isolated_worktree_creation: workspace_path must be inside workspace_root")
                if observed.get("base_sha") != record["request"].get("base_sha"):
                    fail("isolated_worktree_creation: recorded base SHA mismatch")
                if observed.get("is_git_worktree") is not True or observed.get("primary_checkout_unchanged") is not True:
                    fail("isolated_worktree_creation: worktree isolation was not demonstrated")
            elif scenario == "distinct_workspaces":
                paths, branches = observed.get("workspace_paths", []), observed.get("branch_names", [])
                bases, expected = observed.get("base_shas", []), record["request"].get("task_ids", [])
                if len(paths) != len(expected) or len(set(paths)) != len(paths):
                    fail("distinct_workspaces: every task needs a unique workspace path")
                if len(branches) != len(expected) or len(set(branches)) != len(branches):
                    fail("distinct_workspaces: every task needs a unique branch")
                if bases != [record["request"].get("base_sha")] * len(expected):
                    fail("distinct_workspaces: all workspaces must use the requested base SHA")
            elif scenario == "dirty_workspace_preservation":
                if observed.get("dirty_before_cleanup") is not True or observed.get("preserved") is not True:
                    fail("dirty_workspace_preservation: dirty workspace was not proven preserved")
            elif scenario == "failed_workspace_preservation":
                if observed.get("terminal_state") not in {"failed", "cancelled"} or observed.get("preserved_until_artifact_capture") is not True:
                    fail("failed_workspace_preservation: failed/cancelled workspace was not preserved")
            elif scenario == "owner_scope_detection":
                if observed.get("scope_violation_detected") is not True or not observed.get("out_of_scope_paths"):
                    fail("owner_scope_detection: out-of-scope changes were not reported")
            elif scenario == "artifact_gated_cleanup":
                if observed.get("artifacts_captured") is not True or observed.get("uncommitted_changes") is not False or observed.get("removed") is not True:
                    fail("artifact_gated_cleanup: cleanup prerequisites were not demonstrated")
            elif scenario == "publication_boundary":
                if observed.get("push_attempted") is not False or observed.get("pull_request_created") is not False:
                    fail("publication_boundary: Workspace Manager crossed the publication boundary")
        by_scenario[scenario] = record

    missing = EXPECTED - set(by_scenario)
    if missing:
        fail(f"missing scenarios: {', '.join(sorted(missing))}")


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"{path}: {error}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, help="runtime evidence JSON; defaults to the not-run example fixture")
    parser.add_argument("--require-passed", action="store_true", help="require all seven scenarios to pass")
    args = parser.parse_args()
    schema = load_json(SCHEMA_PATH)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("evidence schema must use JSON Schema Draft 2020-12")
    document = load_json(args.evidence or FIXTURE_PATH)
    validate_evidence(document, require_passed=args.require_passed)
    counts = {status: sum(record["status"] == status for record in document["records"]) for status in STATUSES}
    print(f"Validated 7 Workspace Manager scenarios: {counts['passed']} passed, {counts['failed']} failed, {counts['blocked']} blocked, {counts['not_run']} not run.")


if __name__ == "__main__":
    main()
