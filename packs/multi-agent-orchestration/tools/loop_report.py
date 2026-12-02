#!/usr/bin/env python3
"""Read-only repository health report inspired by Loop Engineering patterns.

This tool never edits files, creates branches, calls network services, or starts agents.
It reports repository state to stdout so a scheduler or human can decide what to do next.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=repo, text=True, capture_output=True,
        timeout=10, check=False,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Repository path (default: current directory)")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args()
    repo = Path(args.repo).expanduser().resolve()

    root = git(repo, "rev-parse", "--show-toplevel")
    if root.returncode:
        print(root.stderr.strip() or "not a Git repository", file=sys.stderr)
        return 1
    repo_root = Path(root.stdout.strip()).resolve()

    commands = {
        "branch": ("rev-parse", "--abbrev-ref", "HEAD"),
        "head": ("rev-parse", "HEAD"),
        "status": ("status", "--short", "--branch", "--untracked-files=normal"),
        "diff_check": ("diff", "--check"),
        "staged_diff_check": ("diff", "--cached", "--check"),
        "diff_stat": ("diff", "--stat"),
        "staged_diff_stat": ("diff", "--cached", "--stat"),
    }
    results = {}
    for name, command in commands.items():
        result = git(repo_root, *command)
        results[name] = {
            "exit_code": result.returncode,
            "output": result.stdout.strip(),
            "error": result.stderr.strip(),
        }

    status_lines = results["status"]["output"].splitlines()
    changes = [line for line in status_lines[1:] if line.strip()]
    report = {
        "tool": "loop-engineering-report-only",
        "mode": "read-only",
        "repository": str(repo_root),
        "branch": results["branch"]["output"],
        "head": results["head"]["output"],
        "working_tree": {
            "clean": len(changes) == 0,
            "change_count": len(changes),
            "entries": changes,
        },
        "checks": {
            "unstaged_diff_check_passed": results["diff_check"]["exit_code"] == 0,
            "staged_diff_check_passed": results["staged_diff_check"]["exit_code"] == 0,
        },
        "diff_stat": results["diff_stat"]["output"],
        "staged_diff_stat": results["staged_diff_stat"]["output"],
        "automation_permissions": {
            "file_writes": False,
            "git_writes": False,
            "network": False,
            "agent_execution": False,
        },
    }
    if args.format == "json":
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(f"Repository: {report['repository']}")
        print(f"Branch: {report['branch']} ({report['head'][:12]})")
        print(f"Working tree: {'clean' if report['working_tree']['clean'] else str(len(changes)) + ' change(s)'}")
        print(f"Diff checks: {'PASS' if all(report['checks'].values()) else 'FAIL'}")
        print("Mode: read-only; no file writes, git writes, network, or agent execution")
        if changes:
            print("\n".join(changes))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
