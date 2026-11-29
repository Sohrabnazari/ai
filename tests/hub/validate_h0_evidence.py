#!/usr/bin/env python3
"""Validate H0 spike evidence records without third-party dependencies."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "schemas" / "hub-spike-evidence.schema.json"
FIXTURES = ROOT / "tests" / "hub" / "fixtures"
EXPECTED = {
    "provider": {
        "read_only_exploration", "bounded_workspace_write", "denied_action",
        "structured_output", "session_resume", "cancellation_timeout",
        "nonzero_exit", "credential_isolation", "usage_accounting", "network_egress",
    },
    "worker": {
        "non_root_identity", "no_docker_socket", "no_host_home", "workspace_boundary",
        "read_only_base", "resource_limits", "network_egress", "worktree_lifecycle",
        "artifact_capture", "crash_recovery",
    },
}


def fail(message: str) -> None:
    raise SystemExit(f"H0 evidence validation failed: {message}")


def validate(path: Path, schema: dict) -> None:
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"{path.relative_to(ROOT)} is not valid JSON: {exc}")

    required = set(schema["required"])
    if set(record) - set(schema["properties"]) or not required <= set(record):
        fail(f"{path.name}: unexpected or missing top-level fields")
    if record["schema_version"] != "1.0.0":
        fail(f"{path.name}: unsupported schema version")
    if record["category"] not in EXPECTED:
        fail(f"{path.name}: invalid category")
    if record["status"] not in {"not_run", "in_progress", "passed", "failed", "blocked"}:
        fail(f"{path.name}: invalid overall status")
    if not re.fullmatch(r"H0-(PROVIDER|WORKER)-[A-Z0-9-]+", record["spike_id"]):
        fail(f"{path.name}: invalid spike_id")

    subject = record["subject"]
    if not all(isinstance(subject.get(key), str) and subject[key] for key in
               ("name", "version", "execution_mode", "authentication_mode")):
        fail(f"{path.name}: incomplete subject")
    environment = record["environment"]
    if not all(isinstance(environment.get(key), str) and environment[key] for key in
               ("os", "architecture", "tested_at", "fixture_revision")):
        fail(f"{path.name}: incomplete environment")

    scenarios = record["scenarios"]
    if not isinstance(scenarios, list) or not scenarios:
        fail(f"{path.name}: scenarios must be a non-empty list")
    ids = [scenario.get("id") for scenario in scenarios]
    if len(ids) != len(set(ids)):
        fail(f"{path.name}: duplicate scenario IDs")
    if set(ids) != EXPECTED[record["category"]]:
        missing = sorted(EXPECTED[record["category"]] - set(ids))
        extra = sorted(set(ids) - EXPECTED[record["category"]])
        fail(f"{path.name}: scenario mismatch; missing={missing}, extra={extra}")

    for scenario in scenarios:
        if scenario.get("status") not in {"not_run", "passed", "failed", "blocked", "not_applicable"}:
            fail(f"{path.name}: invalid status for {scenario.get('id')}")
        if not isinstance(scenario.get("evidence"), list):
            fail(f"{path.name}: evidence must be a list")
        if scenario["status"] == "passed":
            if scenario.get("exit_code") != 0 or not scenario["evidence"]:
                fail(f"{path.name}: passed scenario {scenario['id']} needs exit_code 0 and evidence")
        if scenario["status"] == "failed" and not scenario["evidence"]:
            fail(f"{path.name}: failed scenario {scenario['id']} needs evidence")
        if "redacted_command" in scenario and re.search(r"(sk-[A-Za-z0-9]{12,}|xox[baprs]-[A-Za-z0-9-]{12,})",
                                                         scenario["redacted_command"]):
            fail(f"{path.name}: possible credential in command field")

    if record["status"] == "passed" and any(s["status"] not in {"passed", "not_applicable"} for s in scenarios):
        fail(f"{path.name}: overall passed requires every scenario passed or not_applicable")
    if record["status"] == "not_run" and any(s["status"] != "not_run" for s in scenarios):
        fail(f"{path.name}: not_run record cannot contain executed scenarios")


def main() -> None:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("schema must use JSON Schema Draft 2020-12")
    files = sorted(FIXTURES.glob("*.json"))
    if not files:
        fail("no H0 evidence fixtures found")
    for path in files:
        validate(path, schema)
    print(f"Validated {len(files)} H0 evidence fixture(s) against the H0 evidence contract.")


if __name__ == "__main__":
    main()
