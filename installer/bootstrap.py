#!/usr/bin/env python3
"""Plan and explicitly apply idempotent Git prerequisite installation.

This tool never invokes a shell, escalates privileges, updates installed packages,
or modifies project/provider configuration. Python 3.10+ is required to run it.
Claude Code installation and authentication remain an explicit, separate step.
"""
from __future__ import annotations
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from typing import Callable, Sequence


class BootstrapError(Exception):
    """A safe bootstrap plan could not be produced or applied."""


LINUX_MANAGERS = {
    "apt-get": ["apt-get", "install", "-y", "--no-install-recommends", "git"],
    "dnf": ["dnf", "install", "-y", "git"],
    "pacman": ["pacman", "-S", "--needed", "--noconfirm", "git"],
    "zypper": ["zypper", "--non-interactive", "install", "git"],
}
WINDOWS_MANAGERS = {
    "winget": ["winget", "install", "--id", "Git.Git", "--exact", "--silent",
               "--accept-package-agreements", "--accept-source-agreements", "--scope", "user"],
    "scoop": ["scoop", "install", "git"],
    "choco": ["choco", "install", "git", "--yes", "--no-progress"],
}


def _is_admin() -> bool:
    if os.name == "nt":
        try:
            import ctypes
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except (AttributeError, OSError):
            return False
    return hasattr(os, "geteuid") and os.geteuid() == 0


def _manager_for(system: str, which: Callable[[str], str | None]):
    if system == "Linux":
        candidates = [(name, command, True) for name, command in LINUX_MANAGERS.items()]
    elif system == "Darwin":
        candidates = [("brew", ["brew", "install", "git"], False)]
    elif system == "Windows":
        candidates = [(name, command, name == "choco") for name, command in WINDOWS_MANAGERS.items()]
    else:
        return None, None, False
    for name, command, needs_admin in candidates:
        if which(name):
            return name, command, needs_admin
    return None, None, False


def build_plan(system: str | None = None, which: Callable[[str], str | None] = shutil.which,
               is_admin: bool | None = None) -> dict:
    system = system or platform.system()
    admin = _is_admin() if is_admin is None else is_admin
    git_path = which("git")
    manager, command, needs_admin = _manager_for(system, which) if not git_path else (None, None, False)
    if git_path:
        action, commands = "already_satisfied", []
    elif command:
        action, commands = "install_git", [command]
    else:
        action, commands = "manual_action_required", []
    return {
        "schemaVersion": 1,
        "platform": system,
        "architecture": platform.machine().lower(),
        "pythonVersion": platform.python_version(),
        "packageManager": manager,
        "requiredTools": [{"name": "git", "available": bool(git_path), "path": git_path}],
        "optionalTools": [{"name": "claude", "available": bool(which("claude")),
                           "installation": "Install Claude Code using its official instructions; this tool never runs remote installer scripts."}],
        "action": action,
        "commands": commands,
        "requiresAdministrator": bool(command and needs_admin),
        "administratorAvailable": admin,
        "idempotent": True,
        "willUpgradeExistingPackages": False,
        "willModifyProjectFiles": False,
        "willModifyProviderSettings": False,
        "willReadCredentials": False,
        "backupRequired": False,
        "notes": [
            "Python 3.10+ is a prerequisite for running this bootstrap utility.",
            "Only Git is installed automatically; Claude Code installation and login remain separate.",
            "No shell, automatic sudo/elevation, package upgrade, or project configuration write is used.",
            "No user files are modified, so this operation creates no configuration backups."
        ],
    }


def apply_plan(plan: dict, confirmed: bool, is_admin: bool,
               runner: Callable[..., subprocess.CompletedProcess] = subprocess.run,
               which: Callable[[str], str | None] = shutil.which) -> dict:
    if not confirmed:
        raise BootstrapError("Applying packages requires the explicit --yes flag.")
    if plan.get("schemaVersion") != 1:
        raise BootstrapError("Unsupported bootstrap plan version.")
    if plan.get("action") == "already_satisfied":
        return {"applied": False, "status": "already_satisfied", "commands": []}
    commands = plan.get("commands")
    if plan.get("action") != "install_git" or not isinstance(commands, list) or len(commands) != 1:
        raise BootstrapError("No supported package installation plan is available.")
    if plan.get("requiresAdministrator") and not is_admin:
        raise BootstrapError("This package manager requires administrator privileges. Re-run explicitly from an elevated terminal; no elevation is attempted.")
    manager = plan.get("packageManager")
    allowed_managers = {
        "Linux": LINUX_MANAGERS,
        "Darwin": {"brew": ["brew", "install", "git"]},
        "Windows": WINDOWS_MANAGERS,
    }.get(plan.get("platform"), {})
    expected = allowed_managers.get(manager)
    if expected is None or commands[0] != expected:
        raise BootstrapError("Plan does not match an allowlisted platform/package-manager command.")
    expected_admin = manager in LINUX_MANAGERS or manager == "choco"
    if bool(plan.get("requiresAdministrator")) != expected_admin:
        raise BootstrapError("Plan privilege metadata does not match the selected package manager.")
    command = commands[0]
    if not isinstance(command, list) or not command or not all(isinstance(part, str) for part in command):
        raise BootstrapError("Invalid package-manager command.")
    if not which(command[0]):
        raise BootstrapError("The selected package manager is no longer available.")
    result = runner(command, check=False, shell=False, timeout=1800)
    if result.returncode != 0:
        raise BootstrapError(f"Package manager exited with status {result.returncode}.")
    git_path = which("git")
    if not git_path:
        raise BootstrapError("Package manager completed, but Git is still not discoverable on PATH. Open a new terminal and run plan again.")
    return {"applied": True, "status": "installed", "commands": [command], "gitPath": git_path}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("plan", help="Print a dry-run installation plan.")
    apply_parser = sub.add_parser("apply", help="Install Git using the detected package manager.")
    apply_parser.add_argument("--yes", action="store_true", help="Explicitly authorize the package installation.")
    args = parser.parse_args(argv)
    try:
        plan = build_plan()
        if args.command == "plan":
            print(json.dumps(plan, indent=2))
            return 0 if plan["action"] != "manual_action_required" else 2
        result = apply_plan(plan, args.yes, _is_admin())
        print(json.dumps({"plan": plan, "result": result}, indent=2))
        return 0
    except BootstrapError as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
