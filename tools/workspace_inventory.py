#!/usr/bin/env python3
"""Read-only inventory of configured workspace roots and installed AI CLI binaries.

The default run does not execute provider commands and does not read project or Brain
file contents. It emits relative paths only. Writing an inventory requires an explicit
--output path inside Planning/agent-orchestration/.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = REPO_ROOT / "registry" / "workspace-orchestration.json"
SKIP_DIRS = {".git", "node_modules", "vendor", "dist", "build", ".next", ".venv", "venv", "__pycache__", ".turbo"}
PROVIDER_BINARIES = {
    "claude-code": "claude",
    "codex": "codex",
    "cursor": "cursor-agent",
    "gemini-cli": "gemini",
    "opencode": "opencode",
    "grok-build": "grok",
    "github-copilot": "copilot",
}


def load_policy() -> dict:
    return json.loads(POLICY_PATH.read_text(encoding="utf-8"))


def relative(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix() or "."
    except ValueError:
        return "<outside-approved-root>"


def contained(path: Path, root: Path) -> bool:
    try:
        path.resolve(strict=False).relative_to(root.resolve())
        return True
    except ValueError:
        return False


def discover_repositories(code_root: Path, workspace_root: Path) -> list[dict]:
    found = []
    if not code_root.is_dir() or not contained(code_root, workspace_root):
        return found
    for current, dirnames, filenames in os.walk(code_root, topdown=True, followlinks=False):
        current_path = Path(current)
        dirnames[:] = [
            name for name in dirnames
            if name not in SKIP_DIRS and not (current_path / name).is_symlink()
        ]
        marker = current_path / ".git"
        if marker.is_dir() or marker.is_file():
            found.append({
                "id": current_path.name,
                "relative_path": relative(current_path, workspace_root),
                "discovery": "git-directory" if marker.is_dir() else "git-worktree-file",
                "project_brain_ref": (
                    f"Memory/Project/{current_path.name}"
                    if contained(workspace_root / "Memory" / "Project" / current_path.name, workspace_root) and (workspace_root / "Memory" / "Project" / current_path.name).is_dir()
                    else None
                ),
            })
            dirnames[:] = []
    return sorted(found, key=lambda item: item["relative_path"].casefold())


def discover_roots(workspace_root: Path, names: list[str]) -> list[dict]:
    results = []
    for name in names:
        candidate = workspace_root / name
        exists = candidate.exists()
        safe = contained(candidate, workspace_root)
        is_symlink = candidate.is_symlink()
        results.append({
            "id": name,
            "relative_path": name,
            "exists": exists,
            "access": "read_only",
            "symlink": is_symlink,
            "status": "available" if exists and safe else ("blocked_external_symlink" if exists else "not_found"),
        })
    return results


def discover_providers(probe_versions: bool) -> list[dict]:
    results = []
    for provider, binary in PROVIDER_BINARIES.items():
        executable = shutil.which(binary)
        item = {"provider": provider, "binary": binary, "installed": executable is not None}
        if executable and probe_versions:
            try:
                result = subprocess.run(
                    [executable, "--version"], capture_output=True, text=True,
                    timeout=5, check=False, shell=False,
                )
                item["version"] = (result.stdout or result.stderr).strip().splitlines()[0][:160]
                item["version_exit_code"] = result.returncode
            except (OSError, subprocess.TimeoutExpired):
                item["version"] = None
                item["version_probe"] = "failed"
        results.append(item)
    return results


def build_inventory(workspace_root: Path, policy: dict, probe_versions: bool = False) -> dict:
    workspace = policy["workspace"]
    code_roots = discover_roots(workspace_root, workspace["code_roots"])
    knowledge_roots = discover_roots(workspace_root, workspace["knowledge_roots"])
    repositories = []
    for root in workspace["code_roots"]:
        candidate = workspace_root / root
        if contained(candidate, workspace_root):
            repositories.extend(discover_repositories(candidate, workspace_root))
    return {
        "schema_version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "workspace_root": "<local-only-not-persisted>",
        "code_roots": code_roots,
        "knowledge_roots": knowledge_roots,
        "repositories": repositories,
        "providers": discover_providers(probe_versions),
        "safety": {
            "file_contents_read": False,
            "credentials_read": False,
            "absolute_paths_emitted": False,
            "provider_commands_executed": probe_versions,
            "brain_access": "read_only",
        },
    }


def write_inventory(output: Path, workspace_root: Path, payload: dict) -> None:
    allowed_path = workspace_root / "Planning" / "agent-orchestration"
    if not contained(allowed_path, workspace_root):
        raise ValueError("Planning/agent-orchestration/ must not resolve outside the workspace")
    allowed = allowed_path.resolve()
    destination = output if output.is_absolute() else workspace_root / output
    resolved = destination.resolve(strict=False)
    if not contained(resolved, allowed):
        raise ValueError("output must be inside Planning/agent-orchestration/")
    resolved.parent.mkdir(parents=True, exist_ok=True)
    resolved.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="workspace root (default: current directory)")
    parser.add_argument("--probe-provider-versions", action="store_true", help="run detected CLIs with --version (5s timeout)")
    parser.add_argument("--output", type=Path, help="explicitly write under Planning/agent-orchestration/")
    args = parser.parse_args(argv)
    root = args.root.expanduser().resolve()
    if not root.is_dir():
        parser.error("--root must be an existing directory")
    payload = build_inventory(root, load_policy(), args.probe_provider_versions)
    if args.output:
        try:
            write_inventory(args.output, root, payload)
        except (OSError, ValueError) as error:
            print(f"inventory write refused: {error}", file=sys.stderr)
            return 2
        print(f"Inventory written under Planning/agent-orchestration/ ({len(payload['repositories'])} repositories).")
    else:
        print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
