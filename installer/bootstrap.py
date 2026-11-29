#!/usr/bin/env python3
"""Plan and explicitly apply a cross-platform Claude Code workstation bootstrap.

Mutating commands are dry-run by default. Authentication is never read or
transferred, shell startup files are never edited, and package commands do not
run through a shell interpreter.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

STATE_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "ai-dev-kit"
STATE_PATH = STATE_DIR / "bootstrap.json"
INSTALL_URLS = {"linux": "https://claude.ai/install.sh", "darwin": "https://claude.ai/install.sh"}
WINDOWS_INSTALL_COMMAND = "Invoke-RestMethod https://claude.ai/install.ps1 | Invoke-Expression"
MAX_INSTALLER_BYTES = 2 * 1024 * 1024


class BootstrapError(Exception):
    """A safe bootstrap precondition or execution failure."""


def _which(name: str) -> str | None:
    return shutil.which(name)


def _is_root() -> bool:
    return hasattr(os, "geteuid") and os.geteuid() == 0


def load_state(path: Path | None = None) -> dict | None:
    path = path or STATE_PATH
    if path.is_symlink():
        raise BootstrapError(f"Refusing symlinked bootstrap state: {path}")
    if not path.exists():
        return None
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise BootstrapError(f"Cannot read bootstrap state {path}: {exc}") from exc
    claude = state.get("claude") if isinstance(state, dict) else None
    if not isinstance(state, dict) or state.get("schemaVersion") != 1 or not isinstance(claude, dict) or claude.get("method") not in {"native", "homebrew", "winget"}:
        raise BootstrapError("Unsupported or malformed bootstrap state; inspect it before continuing")
    return state


def save_state(method: str, executable: str, version: str, path: Path | None = None) -> Path:
    path = path or STATE_PATH
    if path.is_symlink() or path.parent.is_symlink():
        raise BootstrapError(f"Refusing symlinked bootstrap state path: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        shutil.copy2(path, path.with_name(f"{path.name}.{stamp}.bak"))
    state = {
        "schemaVersion": 1,
        "claude": {
            "method": method,
            "executable": executable,
            "version": version,
            "updatedAt": datetime.now(timezone.utc).isoformat(),
        },
    }
    fd, temporary = tempfile.mkstemp(prefix=".bootstrap-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(state, stream, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return path


def _linux_git_commands(which: Callable[[str], str | None], root: bool) -> list[list[str]]:
    prefix = [] if root else (["sudo"] if which("sudo") else None)
    if prefix is None:
        raise BootstrapError("Git is missing; install it manually or make sudo available, then rerun with --allow-system-packages")
    if which("apt-get"):
        return [prefix + ["apt-get", "update"], prefix + ["apt-get", "install", "-y", "git"]]
    if which("dnf"):
        return [prefix + ["dnf", "install", "-y", "git"]]
    if which("apk"):
        return [prefix + ["apk", "add", "git"]]
    raise BootstrapError("Git is missing and no supported apt-get, dnf, or apk package manager was found")


def git_install_commands(system: str, which: Callable[[str], str | None] = _which, root: bool | None = None) -> list[list[str]]:
    if system == "linux":
        return _linux_git_commands(which, _is_root() if root is None else root)
    if system == "darwin":
        if not which("brew"):
            raise BootstrapError("Git is missing. Install Xcode Command Line Tools or Homebrew manually; bootstrap will not install either implicitly")
        return [["brew", "install", "git"]]
    if system == "windows":
        if not which("winget"):
            raise BootstrapError("Git is missing and winget is unavailable. Install Git for Windows manually")
        return [["winget", "install", "--id", "Git.Git", "--exact", "--scope", "user", "--accept-package-agreements", "--accept-source-agreements"]]
    raise BootstrapError(f"Unsupported operating system: {system}")


def claude_path(which: Callable[[str], str | None] = _which, system: str | None = None) -> str | None:
    found = which("claude")
    if found:
        return found
    system = system or platform.system().lower()
    candidate = Path.home() / ".local" / "bin" / ("claude.exe" if system == "windows" else "claude")
    return str(candidate) if candidate.is_file() else None


def normalize_system(system: str) -> str:
    value = system.lower()
    if value.startswith("win"):
        return "windows"
    if value.startswith("darwin") or value == "macos":
        return "darwin"
    if value.startswith("linux"):
        return "linux"
    raise BootstrapError(f"Unsupported operating system: {system}")


def select_method(system: str, method: str | None) -> str:
    selected = method or "native"
    if selected not in {"native", "homebrew", "winget"}:
        raise BootstrapError(f"Unsupported installation method: {selected}")
    if selected == "homebrew" and system != "darwin":
        raise BootstrapError("Homebrew Claude installation is supported only on macOS")
    if selected == "winget" and system != "windows":
        raise BootstrapError("WinGet Claude installation is supported only on Windows")
    return selected


def claude_install_step(system: str, method: str) -> dict:
    if method == "native" and system in {"linux", "darwin"}:
        return {"kind": "download-and-run", "description": "Download the official Anthropic installer to a temporary file and execute it with bash", "url": INSTALL_URLS[system], "runner": "bash"}
    if method == "native" and system == "windows":
        return {"kind": "command", "description": "Run the official Anthropic PowerShell installer", "command": ["powershell.exe", "-NoProfile", "-Command", WINDOWS_INSTALL_COMMAND]}
    if method == "homebrew":
        return {"kind": "command", "description": "Install Claude Code using the Homebrew cask", "command": ["brew", "install", "--cask", "claude-code"]}
    if method == "winget":
        return {"kind": "command", "description": "Install Claude Code for the current Windows user using WinGet", "command": ["winget", "install", "--id", "Anthropic.ClaudeCode", "--exact", "--scope", "user", "--accept-package-agreements", "--accept-source-agreements"]}
    raise BootstrapError(f"No Claude installer for {system}/{method}")


def claude_upgrade_step(method: str, executable: str) -> dict:
    if method == "native":
        return {"kind": "command", "description": "Update the native Claude Code installation", "command": [executable, "update"]}
    if method == "homebrew":
        return {"kind": "command", "description": "Upgrade the Homebrew Claude Code cask", "command": ["brew", "upgrade", "--cask", "claude-code"]}
    if method == "winget":
        return {"kind": "command", "description": "Upgrade the current-user Claude Code WinGet package", "command": ["winget", "upgrade", "--id", "Anthropic.ClaudeCode", "--exact", "--scope", "user", "--accept-package-agreements", "--accept-source-agreements"]}
    raise BootstrapError(f"No Claude upgrade method for {method}")


def build_plan(operation: str, *, system: str | None = None, method: str | None = None,
               allow_system_packages: bool = False, which: Callable[[str], str | None] = _which,
               state_path: Path | None = None, root: bool | None = None) -> dict:
    system = normalize_system(system or platform.system())
    if operation not in {"install", "upgrade"}:
        raise BootstrapError(f"Unsupported operation: {operation}")
    steps: list[dict] = []
    notes: list[str] = []
    blockers: list[str] = []

    if not which("git"):
        if not allow_system_packages:
            blockers.append("Git is missing. Re-run with --allow-system-packages to include a package-manager install step.")
        else:
            for command in git_install_commands(system, which, root):
                steps.append({"kind": "command", "description": "Install the Git prerequisite using the detected system package manager", "command": command, "requiresSystemPackagePermission": True})

    executable = claude_path(which, system)
    if operation == "install":
        if executable:
            notes.append(f"Claude Code already exists at {executable}; install is an idempotent no-op.")
            return {"operation": operation, "system": system, "steps": steps, "notes": notes, "blockers": blockers}
        selected = select_method(system, method)
        if selected == "homebrew" and not which("brew"):
            raise BootstrapError("Homebrew is not installed; install it manually before selecting --method homebrew")
        if selected == "winget" and not which("winget"):
            raise BootstrapError("WinGet is not available on this Windows machine")
        steps.append(claude_install_step(system, selected))
        selected_method = selected
    else:
        if not executable:
            raise BootstrapError("Claude Code is not installed; use the install operation first")
        state = load_state(state_path)
        recorded = state["claude"]["method"] if state else None
        if not method and not recorded:
            raise BootstrapError("Installation method is unknown. Pass --method native, --method homebrew, or --method winget explicitly")
        selected_method = select_method(system, method or recorded)
        if selected_method == "homebrew" and not which("brew"):
            raise BootstrapError("Homebrew is not available for the selected installation method")
        if selected_method == "winget" and not which("winget"):
            raise BootstrapError("WinGet is not available for the selected installation method")
        steps.append(claude_upgrade_step(selected_method, executable))

    return {"operation": operation, "system": system, "method": selected_method, "steps": steps, "notes": notes,
            "blockers": blockers, "statePath": str(state_path or STATE_PATH),
            "authentication": "not-inspected; authenticate locally with Claude Code"}


def download_and_run(url: str, runner: str) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "ai-dev-kit-bootstrap/1"})
    with urllib.request.urlopen(request, timeout=30) as response:
        data = response.read(MAX_INSTALLER_BYTES + 1)
    if not data or len(data) > MAX_INSTALLER_BYTES:
        raise BootstrapError("Official installer download was empty or exceeded the 2 MiB safety limit")
    fd, path = tempfile.mkstemp(prefix="claude-code-installer-", suffix=".sh")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        result = subprocess.run([runner, path], check=False)
        if result.returncode:
            raise BootstrapError(f"Official installer exited with status {result.returncode}")
    finally:
        try:
            os.unlink(path)
        except FileNotFoundError:
            pass


def run_command(command: list[str]) -> None:
    result = subprocess.run(command, check=False)
    if result.returncode:
        raise BootstrapError(f"Command failed with exit status {result.returncode}: {command[0]}")


def verify_claude(system: str) -> tuple[str, str]:
    executable = claude_path(system=system)
    if not executable:
        raise BootstrapError("Installer completed but Claude Code is not discoverable; open a new terminal and rerun doctor")
    result = subprocess.run([executable, "--version"], capture_output=True, text=True, timeout=20, check=False)
    if result.returncode:
        raise BootstrapError("Claude Code was found but its version check failed")
    output = (result.stdout or result.stderr).strip()
    version = output.splitlines()[0] if output else "unknown"
    return executable, version


def execute_plan(plan: dict, *, state_path: Path | None = None) -> dict:
    if plan.get("blockers"):
        raise BootstrapError("Bootstrap blocked: " + " ".join(plan["blockers"]))
    for step in plan["steps"]:
        if step["kind"] == "download-and-run":
            download_and_run(step["url"], step["runner"])
        elif step["kind"] == "command":
            run_command(step["command"])
        else:
            raise BootstrapError(f"Unknown bootstrap step: {step['kind']}")

    method = plan.get("method")
    claude_step = any("Claude Code" in step["description"] or "Anthropic" in step["description"] for step in plan["steps"])
    if method and claude_step:
        executable, version = verify_claude(plan["system"])
        saved = save_state(method, executable, version, state_path)
        return {"status": "applied", "claude": {"method": method, "executable": executable, "version": version}, "state": str(saved)}
    return {"status": "applied", "steps": len(plan["steps"]), "notes": plan.get("notes", [])}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="operation", required=True)
    for operation in ("plan", "install", "upgrade"):
        command = sub.add_parser(operation)
        command.add_argument("--method", choices=("native", "homebrew", "winget"))
        command.add_argument("--allow-system-packages", action="store_true")
        command.add_argument("--apply", action="store_true", help="execute the displayed plan; without this flag the command is dry-run only")
        command.add_argument("--state", type=Path, help="override the local, non-secret bootstrap state path")
    args = parser.parse_args(argv)
    operation = "install" if args.operation == "plan" else args.operation
    try:
        plan = build_plan(operation, method=args.method, allow_system_packages=args.allow_system_packages, state_path=args.state)
        print(json.dumps(plan, indent=2))
        if args.operation == "plan" or not args.apply:
            return 1 if plan.get("blockers") else 0
        print(json.dumps(execute_plan(plan, state_path=args.state), indent=2))
        return 0
    except (BootstrapError, OSError, subprocess.SubprocessError, urllib.error.URLError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
