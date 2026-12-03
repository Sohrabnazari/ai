#!/usr/bin/env python3
"""Benchmark adapter that runs the loop harness (tools/loop_runner.py) inside the benchmark worktree.

It copies a fixture loop/ directory (requirements, tasks.json, config.json, progress.md) into the
detached benchmark worktree, creates the configured loop branch, runs the loop, and writes an
adapter result file. Tokens and cost are not measured here (left null); provider-level metering
must supply them. Acceptance is decided by the benchmark's own verification, not by this adapter.
"""
from __future__ import annotations

import argparse
import json
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import loop_runner  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--task-file", required=True)
    ap.add_argument("--worktree", required=True, type=Path)
    ap.add_argument("--result-file", required=True, type=Path)
    ap.add_argument("--loop-dir", required=True, type=Path, help="fixture directory containing loop/")
    ap.add_argument("--agent-cmd", required=True, help="command that reads the iteration prompt on stdin")
    args = ap.parse_args()
    wt = args.worktree
    shutil.copytree(args.loop_dir / "loop", wt / "loop", dirs_exist_ok=True)
    config = json.loads((wt / "loop/config.json").read_text(encoding="utf-8"))
    subprocess.run(["git", "-C", str(wt), "checkout", "-q", "-b", config["branch"]], check=True)
    subprocess.run(["git", "-C", str(wt), "add", "loop"], check=True)
    subprocess.run(["git", "-C", str(wt), "-c", "user.name=loop-benchmark", "-c", "user.email=loop@example.invalid",
                    "commit", "-q", "-m", "loop: fixture"], check=True)
    report = loop_runner.run(wt, shlex.split(args.agent_cmd), approved=True)
    tasks = json.loads((wt / "loop/tasks.json").read_text(encoding="utf-8"))["tasks"]
    attempts = sum(t["attempts"] for t in tasks)
    notes = (f"loop: stopped={report['stopped_because']}; iterations={report['iterations']}; "
             f"done={len(report['done'])}/{len(tasks)}; blocked={report['blocked']}; total_attempts={attempts}")
    result = {"runtime_version": "loop-runner-1", "acceptance_pass": len(report["done"]) == len(tasks), "notes": notes}
    args.result_file.write_text(json.dumps(result), encoding="utf-8")


if __name__ == "__main__":
    main()
