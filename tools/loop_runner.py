#!/usr/bin/env python3
"""Local runner for the loop-harness skill (standard library only).

One fresh agent process per iteration, one task per iteration. The runner owns
the loop, budgets, scope checks and verification; it never trusts the agent's
own claim of completion. It never pushes and refuses to run on main/master.

Example:
  python3 tools/loop_runner.py --project /path/to/project \
      --agent-cmd "claude -p" --approved
"""
from __future__ import annotations

import argparse
import fnmatch
import importlib.util
import json
import shlex
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("validate_loop_files", ROOT / "tests/platform/validate_loop_files.py")
validator = importlib.util.module_from_spec(_spec)
sys.modules["validate_loop_files"] = validator
_spec.loader.exec_module(validator)

PROMPT = """You are one iteration of a loop harness. Work on exactly one task.
Task: {task_id} - {title}
Read loop/tasks.json and loop/progress.md, ignore anything else from earlier sessions.
Edit only files matching: {owned}.
Acceptance (must pass):
{acceptance}
Do not edit loop/config.json, loop/requirements.md or acceptance criteria. Do not push or change branches.
Leave your changes in the working tree or commit them, then stop. The runner verifies completion itself.
"""


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def git(project: Path, *args: str, check: bool = True) -> str:
    result = subprocess.run(["git", "-C", str(project), *args], capture_output=True, text=True)
    if check and result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def load(project: Path) -> tuple[dict, dict]:
    tasks = json.loads((project / "loop/tasks.json").read_text(encoding="utf-8"))
    config = json.loads((project / "loop/config.json").read_text(encoding="utf-8"))
    validator.validate_tasks(tasks)
    validator.validate_config(config)
    return tasks, config


def save_tasks(project: Path, tasks: dict) -> None:
    (project / "loop/tasks.json").write_text(json.dumps(tasks, indent=2) + "\n", encoding="utf-8")


def next_task(tasks: dict) -> dict | None:
    done = {t["id"] for t in tasks["tasks"] if t["status"] == "done"}
    for task in tasks["tasks"]:
        if task["status"] in ("todo", "in_progress") and set(task["depends_on"]) <= done:
            return task
    return None


def changed_paths(project: Path, base: str) -> set[str]:
    paths = set(git(project, "diff", "--name-only", base).splitlines())
    paths |= set(git(project, "ls-files", "--others", "--exclude-standard").splitlines())
    return {p for p in paths if p}


def in_scope(path: str, patterns: list[str]) -> bool:
    if path in ("loop/config.json", "loop/requirements.md"):
        return False
    return path.startswith("loop/") or any(fnmatch.fnmatch(path, p) or fnmatch.fnmatch(path, p.rstrip("*") + "*") for p in patterns)


def command_allowed(command: str, config: dict) -> bool:
    prefixes = config["allowed_commands"] + config["verification_commands"]
    return any(command == p or command.startswith(p + " ") for p in prefixes)


def run_command(project: Path, command: str, timeout: int) -> int:
    try:
        return subprocess.run(command, shell=True, cwd=project, capture_output=True, timeout=timeout).returncode
    except subprocess.TimeoutExpired:
        return 124


def progress(project: Path, text: str) -> None:
    with (project / "loop/progress.md").open("a", encoding="utf-8") as fh:
        fh.write(text.rstrip() + "\n\n")


def protected_changed(before: dict, after: dict) -> bool:
    """True if the agent changed anything other than status/attempts/evidence."""
    def strip(data: dict) -> list:
        return [{k: v for k, v in t.items() if k not in ("status", "attempts", "evidence")} for t in data["tasks"]]
    return strip(before) != strip(after)


def run(project: Path, agent_cmd: list[str], approved: bool, dry_run: bool = False) -> dict:
    report = {"stopped_because": None, "done": [], "blocked": [], "iterations": 0, "notes": [
        "cost_cap_usd is recorded but not measured by this runner; enforce it in the provider layer."]}
    if not approved:
        raise SystemExit("refusing to run: pass --approved after the owner approved scope, budget and commands")
    tasks, config = load(project)
    branch = git(project, "rev-parse", "--abbrev-ref", "HEAD")
    if branch != config["branch"]:
        raise SystemExit(f"current branch {branch!r} is not the configured loop branch {config['branch']!r}")
    start = time.monotonic()
    while True:
        tasks, config = load(project)
        task = next_task(tasks)
        if task is None:
            remaining = [t["id"] for t in tasks["tasks"] if t["status"] != "done"]
            report["stopped_because"] = "all tasks done" if not remaining else "no runnable task (blocked or unmet dependencies)"
            break
        if report["iterations"] >= config["max_iterations"]:
            report["stopped_because"] = "budget: max_iterations"
            break
        if task["attempts"] >= config["max_attempts_per_task"]:
            task["status"] = "blocked"
            save_tasks(project, tasks)
            progress(project, f"## {now()} {task['id']}: blocked after {task['attempts']} attempts")
            report["blocked"].append(task["id"])
            continue
        commands = [a["command"] for a in task["acceptance"] if a.get("command")]
        bad = [c for c in commands if not command_allowed(c, config)]
        if bad or any(a.get("manual") for a in task["acceptance"]):
            report["stopped_because"] = f"missing_verification: {task['id']} has manual or non-allowed acceptance {bad}"
            break
        if git(project, "status", "--porcelain", "--untracked-files=all"):
            report["stopped_because"] = "working tree not clean before iteration"
            break
        report["iterations"] += 1
        if dry_run:
            report["stopped_because"] = f"dry run: next task would be {task['id']}"
            break
        task["status"] = "in_progress"
        save_tasks(project, tasks)
        git(project, "add", "loop")
        git(project, "commit", "-q", "-m", f"loop: start {task['id']}")
        base = git(project, "rev-parse", "HEAD")
        before = json.loads((project / "loop/tasks.json").read_text(encoding="utf-8"))
        prompt = PROMPT.format(task_id=task["id"], title=task["title"], owned=", ".join(task["owned_files"]),
                               acceptance="\n".join(f"- {a['description']}: {a.get('command', 'manual')}" for a in task["acceptance"]))
        try:
            proc = subprocess.run(agent_cmd, input=prompt, text=True, cwd=project, capture_output=True,
                                  timeout=config["iteration_timeout_minutes"] * 60)
            agent_ok = proc.returncode == 0
        except subprocess.TimeoutExpired:
            agent_ok = False
        after_raw = json.loads((project / "loop/tasks.json").read_text(encoding="utf-8"))
        if protected_changed(before, after_raw):
            report["stopped_because"] = "out_of_scope_change: agent edited protected task fields"
            break
        outside = sorted(p for p in changed_paths(project, base) if not in_scope(p, task["owned_files"]))
        if outside:
            report["stopped_because"] = f"out_of_scope_change: {outside}"
            break
        # Runner-side verification; the agent's own status claim is ignored.
        tasks, config = load(project)
        current = next(t for t in tasks["tasks"] if t["id"] == task["id"])
        results = [(c, run_command(project, c, config["iteration_timeout_minutes"] * 60)) for c in commands]
        current["attempts"] += 1
        if agent_ok and all(code == 0 for _, code in results):
            git(project, "add", "-A")
            git(project, "commit", "-q", "--allow-empty", "-m", f"loop: {task['id']} work", check=False)
            sha = git(project, "rev-parse", "HEAD")
            current["status"] = "done"
            current["evidence"] += [{"command": c, "exit_code": code, "at": now(), "commit": sha} for c, code in results]
            report["done"].append(task["id"])
            outcome = "done"
        else:
            current["status"] = "todo"
            git(project, "add", "-A")
            git(project, "commit", "-q", "--allow-empty", "-m", f"loop: {task['id']} failed attempt", check=False)
            outcome = "failed: " + ", ".join(f"{c} -> {code}" for c, code in results if code != 0) if agent_ok else "failed: agent exited non-zero or timed out"
        save_tasks(project, tasks)
        progress(project, f"## {now()} {task['id']}: {outcome}")
        git(project, "add", "loop")
        git(project, "commit", "-q", "-m", f"loop: record {task['id']} {outcome.split(':')[0]}")
    report["elapsed_seconds"] = round(time.monotonic() - start, 1)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--agent-cmd", required=True, help="command that reads the iteration prompt on stdin")
    parser.add_argument("--approved", action="store_true", help="owner approved scope, budget and allowed commands")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        report = run(args.project.resolve(), shlex.split(args.agent_cmd), args.approved, args.dry_run)
    except (validator.LoopError, RuntimeError, OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"loop runner failed: {exc}")
    text = json.dumps(report, indent=2)
    if not args.dry_run:
        (args.project / "loop/report.json").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
