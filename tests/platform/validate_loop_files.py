#!/usr/bin/env python3
"""Validate loop-harness tasks.json and config.json with the standard library only.

Usage: validate_loop_files.py [--tasks PATH] [--config PATH]
Without arguments it validates the bundled fixtures.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "tests/platform/fixtures/loop"
STATUSES = {"todo", "in_progress", "done", "blocked"}
STOP_ON = {"budget", "attempt_limit", "missing_verification", "out_of_scope_change"}


class LoopError(ValueError):
    pass


def load_schema(name: str) -> dict:
    schema = json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        raise LoopError(f"{name}: schema must use JSON Schema Draft 2020-12")
    return schema


def check_keys(obj: object, schema: dict, where: str) -> dict:
    if not isinstance(obj, dict):
        raise LoopError(f"{where}: must be an object")
    missing = set(schema.get("required", [])) - set(obj)
    if missing:
        raise LoopError(f"{where}: missing {sorted(missing)}")
    extra = set(obj) - set(schema["properties"])
    if extra:
        raise LoopError(f"{where}: unexpected keys {sorted(extra)}")
    return obj


def is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def non_empty_str_list(value: object, where: str, minimum: int = 0) -> list:
    if not isinstance(value, list) or len(value) < minimum:
        raise LoopError(f"{where}: must be a list with at least {minimum} items")
    for item in value:
        if not isinstance(item, str) or not item:
            raise LoopError(f"{where}: items must be non-empty strings")
    return value


def validate_tasks(data: object) -> None:
    schema = load_schema("loop-tasks.schema.json")
    root = check_keys(data, schema, "tasks.json")
    if root["version"] != 1:
        raise LoopError("tasks.json: version must be 1")
    tasks = root["tasks"]
    if not isinstance(tasks, list) or not tasks:
        raise LoopError("tasks.json: tasks must be a non-empty list")
    item_schema = schema["properties"]["tasks"]["items"]
    ids: set[str] = set()
    for index, task in enumerate(tasks):
        task = check_keys(task, item_schema, f"tasks[{index}]")
        tid = task["id"]
        if not isinstance(tid, str) or not tid.startswith("T-") or not tid[2:].isdigit() or len(tid) < 5:
            raise LoopError(f"tasks[{index}]: id must look like T-001")
        if tid in ids:
            raise LoopError(f"duplicate task id {tid}")
        ids.add(tid)
        if not isinstance(task["title"], str) or not task["title"]:
            raise LoopError(f"{tid}: title required")
        non_empty_str_list(task["depends_on"], f"{tid}.depends_on")
        non_empty_str_list(task["owned_files"], f"{tid}.owned_files", 1)
        if task["status"] not in STATUSES:
            raise LoopError(f"{tid}: invalid status {task['status']!r}")
        if not is_int(task["attempts"]) or task["attempts"] < 0:
            raise LoopError(f"{tid}: attempts must be a non-negative integer")
        acceptance = task["acceptance"]
        if not isinstance(acceptance, list) or not acceptance:
            raise LoopError(f"{tid}: acceptance must be a non-empty list")
        for item in acceptance:
            item = check_keys(item, item_schema["properties"]["acceptance"]["items"], f"{tid}.acceptance")
            if not isinstance(item["description"], str) or not item["description"]:
                raise LoopError(f"{tid}: acceptance description required")
            if not item.get("command") and item.get("manual") is not True:
                raise LoopError(f"{tid}: each acceptance item needs a command or manual=true")
        if not isinstance(task["evidence"], list):
            raise LoopError(f"{tid}: evidence must be a list")
        ev_schema = item_schema["properties"]["evidence"]["items"]
        for ev in task["evidence"]:
            ev = check_keys(ev, ev_schema, f"{tid}.evidence")
            if not is_int(ev["exit_code"]):
                raise LoopError(f"{tid}: evidence exit_code must be an integer")
            for key in ("command", "at", "commit"):
                if not isinstance(ev[key], str) or not ev[key]:
                    raise LoopError(f"{tid}: evidence {key} required")
        if task["status"] == "done":
            command_items = [a for a in acceptance if a.get("command")]
            passed = {e["command"] for e in task["evidence"] if e["exit_code"] == 0}
            unproven = [a["command"] for a in command_items if a["command"] not in passed]
            if unproven:
                raise LoopError(f"{tid}: done without passing evidence for {unproven}")
    graph = {t["id"]: t["depends_on"] for t in tasks}
    for tid, deps in graph.items():
        for dep in deps:
            if dep not in graph:
                raise LoopError(f"{tid}: unknown dependency {dep}")
            if dep == tid:
                raise LoopError(f"{tid}: depends on itself")
    state: dict[str, int] = {}

    def visit(node: str) -> None:
        if state.get(node) == 1:
            raise LoopError(f"dependency cycle at {node}")
        if state.get(node) == 2:
            return
        state[node] = 1
        for dep in graph[node]:
            visit(dep)
        state[node] = 2

    for node in graph:
        visit(node)
    status = {t["id"]: t["status"] for t in tasks}
    for task in tasks:
        if task["status"] == "done":
            pending = [d for d in task["depends_on"] if status[d] != "done"]
            if pending:
                raise LoopError(f"{task['id']}: done before dependencies {pending}")


def validate_config(data: object) -> None:
    schema = load_schema("loop-config.schema.json")
    cfg = check_keys(data, schema, "config.json")
    if cfg["version"] != 1:
        raise LoopError("config.json: version must be 1")
    for key in ("max_iterations", "max_attempts_per_task", "iteration_timeout_minutes"):
        if not is_int(cfg[key]) or cfg[key] < 1:
            raise LoopError(f"config.json: {key} must be an integer >= 1")
    cap = cfg["cost_cap_usd"]
    if isinstance(cap, bool) or not isinstance(cap, (int, float)) or cap <= 0:
        raise LoopError("config.json: cost_cap_usd must be a positive number")
    non_empty_str_list(cfg["allowed_commands"], "allowed_commands", 1)
    non_empty_str_list(cfg["verification_commands"], "verification_commands", 1)
    if not isinstance(cfg["branch"], str) or not cfg["branch"]:
        raise LoopError("config.json: branch required")
    if cfg["branch"] in {"main", "master"}:
        raise LoopError("config.json: loops must not run on the default branch")
    stop = cfg["stop_on"]
    if not isinstance(stop, list) or not stop or not set(stop) <= STOP_ON:
        raise LoopError(f"config.json: stop_on must be a non-empty subset of {sorted(STOP_ON)}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", type=Path, default=FIXTURES / "tasks.json")
    parser.add_argument("--config", type=Path, default=FIXTURES / "config.json")
    args = parser.parse_args()
    try:
        validate_tasks(json.loads(args.tasks.read_text(encoding="utf-8")))
        validate_config(json.loads(args.config.read_text(encoding="utf-8")))
    except (LoopError, OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"loop file validation failed: {exc}")
    print("Validated loop tasks and config.")


if __name__ == "__main__":
    main()
