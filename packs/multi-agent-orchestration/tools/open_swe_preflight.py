#!/usr/bin/env python3
"""Read-only preflight for a future Open SWE / Robin sandbox experiment.

The report checks only local prerequisites. It does not launch a sandbox, read secrets,
contact GitHub, or claim that container isolation has been verified.
"""
import argparse
import json
import platform
import shutil
import subprocess
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Repository path (default: current directory)")
    args = parser.parse_args()
    repo = Path(args.repo).expanduser().resolve()
    git = shutil.which("git")
    git_root = None
    if git:
        result = subprocess.run(
            [git, "rev-parse", "--show-toplevel"], cwd=repo,
            text=True, capture_output=True, timeout=5, check=False,
        )
        if result.returncode == 0:
            git_root = str(Path(result.stdout.strip()).resolve())

    runtimes = {name: shutil.which(name) is not None for name in ("docker", "podman")}
    report = {
        "tool": "open-swe-sandbox-preflight",
        "mode": "read-only",
        "platform": platform.system().lower(),
        "repository": git_root,
        "git_available": bool(git_root),
        "container_runtimes": runtimes,
        "container_runtime_detected": any(runtimes.values()),
        "sandbox_isolation_verified": False,
        "credentials_inspected": False,
        "network_accessed": False,
        "status": "blocked" if not git_root or not any(runtimes.values()) else "prerequisites-detected",
        "limitations": [
            "A detected Docker/Podman executable does not prove daemon health or sandbox isolation.",
            "No provider credentials, GitHub scopes, network egress, worker mounts, or runtime versions were inspected.",
            "The Open SWE runtime must be pinned and tested in a disposable environment before any pilot.",
        ],
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
