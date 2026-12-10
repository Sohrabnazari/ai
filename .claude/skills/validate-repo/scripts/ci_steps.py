#!/usr/bin/env python3
"""List or run the `run:` steps of a GitHub Actions workflow locally, so a session checks what CI checks.

Stdlib only. Parses the subset of YAML this repository's workflows use: `- name:` steps with an inline
`run: <command>` or a `run: |` block, and an optional `working-directory:`. Steps that need the runner
(checkout, `$GITHUB_*`, `$RUNNER_*`, docker services) are skipped and reported as skipped.

  python3 .claude/skills/validate-repo/scripts/ci_steps.py list  [workflow]
  python3 .claude/skills/validate-repo/scripts/ci_steps.py run   [workflow] [--match TEXT]... [--keep-going]

The workflow defaults to .github/workflows/validate.yml. --match keeps steps whose name or command
contains TEXT (case-insensitive); repeat it to keep several. Exit status is 1 if any step failed.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_WORKFLOW = ROOT / ".github" / "workflows" / "validate.yml"
RUNNER_ONLY = re.compile(r"git init -q \.|\$\{?GITHUB_|\$\{?RUNNER_|docker run|docker exec")


@dataclass
class Step:
    name: str
    run: str
    workdir: str = ""

    @property
    def runner_only(self) -> bool:
        return bool(RUNNER_ONLY.search(self.run))


def parse(path: Path) -> list[Step]:
    steps: list[Step] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    current: Step | None = None
    index = 0
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        name = re.match(r"^\s*-\s+name:\s*(.+)$", line)
        if name:
            current = Step(name=name.group(1).strip().strip("\"'"), run="")
            steps.append(current)
        elif current is not None and stripped.startswith("working-directory:"):
            current.workdir = stripped.split(":", 1)[1].strip()
        elif current is not None and re.match(r"^\s*run:", line):
            value = stripped.split(":", 1)[1].strip()
            if value in ("|", "|-", ">", ">-"):
                indent = len(line) - len(line.lstrip())
                body: list[str] = []
                index += 1
                while index < len(lines):
                    nxt = lines[index]
                    if nxt.strip() and len(nxt) - len(nxt.lstrip()) <= indent:
                        break
                    body.append(nxt)
                    index += 1
                width = min((len(b) - len(b.lstrip()) for b in body if b.strip()), default=0)
                current.run = "\n".join(b[width:] for b in body).strip()
                continue
            current.run = value
        index += 1
    return [s for s in steps if s.run]


def select(steps: list[Step], matches: list[str]) -> list[Step]:
    if not matches:
        return steps
    wanted = [m.lower() for m in matches]
    return [s for s in steps if any(m in s.name.lower() or m in s.run.lower() for m in wanted)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=["list", "run"])
    parser.add_argument("workflow", nargs="?", default=str(DEFAULT_WORKFLOW))
    parser.add_argument("--match", action="append", default=[])
    parser.add_argument("--keep-going", action="store_true", help="run every step even after a failure")
    args = parser.parse_args()

    steps = select(parse(Path(args.workflow)), args.match)
    if args.action == "list":
        for number, step in enumerate(steps, 1):
            flag = " [runner-only, skipped]" if step.runner_only else ""
            where = f" (in {step.workdir})" if step.workdir else ""
            print(f"{number:3}. {step.name}{where}{flag}\n     {step.run.splitlines()[0]}")
        return 0

    failed: list[str] = []
    skipped = 0
    started = time.monotonic()
    for step in steps:
        if step.runner_only:
            skipped += 1
            continue
        cwd = ROOT / step.workdir if step.workdir else ROOT
        result = subprocess.run(["bash", "-eo", "pipefail", "-c", step.run], cwd=cwd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"PASS  {step.name}")
            continue
        failed.append(step.name)
        print(f"FAIL  {step.name} (exit {result.returncode})")
        tail = (result.stdout + result.stderr).strip().splitlines()[-40:]
        print("\n".join("      " + t for t in tail))
        if not args.keep_going:
            break
    ran = len(steps) - skipped
    print(f"\n{ran - len(failed)} passed, {len(failed)} failed, {skipped} skipped (runner-only), "
          f"{time.monotonic() - started:.0f}s")
    for name in failed:
        print(f"  failed: {name}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
