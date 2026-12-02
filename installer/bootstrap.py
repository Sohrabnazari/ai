#!/usr/bin/env python3
"""Plan and explicitly apply safe Claude Code workstation prerequisites.

This tool never transfers credentials, invokes a login flow, runs a remote
installer script, or changes project/native Claude settings.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

MIN_PYTHON = (3, 10)
TIMEOUT_SECONDS = 1800


def _read_os_release():
    values = {}
    try:
        for line in Path("/etc/os-release").read_text(encoding="utf-8").splitlines():
            if "=" not in line or line.startswith("#"):
                continue
            key, value = line.split("=", 1)
            values[key] = value.strip().strip('"').strip("'")
    except OSError:
        pass
    return values


def detect():
    system = platform.system().lower()
    release = _read_os_release() if system == "linux" else {}
    python_ok = sys.version_info[:2] >= MIN_PYTHON
    return {
        "os": system,
        "distribution": release.get("ID", ""),
        "architecture": platform.machine().lower(),
        "python": platform.python_version(),
        "python_ok": python_ok,
        "git": shutil.which("git"),
        "curl": shutil.which("curl"),
        "claude": shutil.which("claude"),
        "package_managers": {
            name: shutil.which(name)
            for name in ("apt-get", "dnf", "apk", "pacman", "zypper", "brew", "winget", "sudo")
        },
    }


def _linux_manager(facts):
    managers = facts["package_managers"]
    distro = facts.get("distribution", "")
    preferred = {
        "debian": "apt-get", "ubuntu": "apt-get", "linuxmint": "apt-get",
        "fedora": "dnf", "rhel": "dnf", "centos": "dnf", "rocky": "dnf", "almalinux": "dnf",
        "alpine": "apk", "arch": "pacman", "manjaro": "pacman",
        "opensuse": "zypper", "opensuse-leap": "zypper", "opensuse-tumbleweed": "zypper",
    }.get(distro)
    if preferred and managers.get(preferred):
        return preferred
    for name in ("apt-get", "dnf", "apk", "pacman", "zypper"):
        if managers.get(name):
            return name
    return None


def _system_action_command(manager, packages):
    commands = {
        "apt-get": ["apt-get", "install", "-y"] + packages,
        "dnf": ["dnf", "install", "-y"] + packages,
        "apk": ["apk", "add"] + packages,
        "pacman": ["pacman", "-S", "--needed", "--noconfirm"] + packages,
        "zypper": ["zypper", "--non-interactive", "install"] + packages,
    }
    return commands[manager]


def _system_action(manager, packages, facts):
    # Never elevate implicitly; Linux package actions require an existing root session.
    if manager in {"apt-get", "dnf", "apk", "pacman", "zypper"}:
        if os.name != "nt" and hasattr(os, "geteuid") and os.geteuid() != 0:
            return None
    return {"id": "system-prerequisites", "manager": manager, "argv": _system_action_command(manager, packages)}


def build_plan(facts):
    actions = []
    manual = []
    system = facts["os"]
    missing_system = []
    if not facts["git"]:
        missing_system.append("git")
    if not facts["curl"]:
        missing_system.append("curl")
    if not facts["python_ok"]:
        missing_system.append("python3")

    if system == "linux":
        manager = _linux_manager(facts)
        if missing_system and manager:
            action = _system_action(manager, missing_system, facts)
            if action:
                actions.append(action)
            else:
                prefix = ["sudo"] if facts["package_managers"].get("sudo") else []
                manual.append("Run in an administrator/root terminal: " + " ".join(prefix + _system_action_command(manager, missing_system)))
        elif missing_system:
            manual.append("No supported Linux package manager was detected. Install these prerequisites manually: " + ", ".join(missing_system))
        if not facts["claude"]:
            manual.append("Install Claude Code with the official native installer: curl -fsSL https://claude.ai/install.sh | bash")
    elif system == "darwin":
        brew = facts["package_managers"].get("brew")
        if brew:
            if not facts["git"]:
                actions.append({"id": "git", "manager": "brew", "argv": ["brew", "install", "git"]})
            if not facts["python_ok"]:
                actions.append({"id": "python", "manager": "brew", "argv": ["brew", "install", "python"]})
            if not facts["claude"]:
                actions.append({"id": "claude-code", "manager": "brew", "argv": ["brew", "install", "--cask", "claude-code"]})
        else:
            manual.append("Install Homebrew from https://brew.sh, then rerun this bootstrap.")
            if not facts["claude"]:
                manual.append("Alternatively install Claude Code with: curl -fsSL https://claude.ai/install.sh | bash")
    elif system == "windows":
        winget = facts["package_managers"].get("winget")
        if winget:
            if not facts["git"]:
                actions.append({"id": "git", "manager": "winget", "argv": ["winget", "install", "--id", "Git.Git", "--exact", "--accept-package-agreements", "--accept-source-agreements"]})
            if not facts["python_ok"]:
                actions.append({"id": "python", "manager": "winget", "argv": ["winget", "install", "--id", "Python.Python.3.12", "--exact", "--accept-package-agreements", "--accept-source-agreements"]})
            if not facts["claude"]:
                actions.append({"id": "claude-code", "manager": "winget", "argv": ["winget", "install", "--id", "Anthropic.ClaudeCode", "--exact", "--accept-package-agreements", "--accept-source-agreements"]})
        else:
            manual.append("Install or enable Windows Package Manager (winget), then rerun this bootstrap.")
            if not facts["claude"]:
                manual.append("Alternatively install Claude Code with the official PowerShell installer: irm https://claude.ai/install.ps1 | iex")
    else:
        manual.append("Unsupported operating system. Install Git, Python 3.10+, curl, and Claude Code manually.")

    if facts["claude"]:
        manual.append("Claude Code is present. Run 'claude' and complete /login locally if this machine is not authenticated; this tool never checks or transfers login state.")
    elif system in {"linux", "darwin"} and not any(a["id"] == "claude-code" for a in actions):
        manual.append("After installation, open a new terminal and verify with: claude --version")
    elif system == "windows" and not any(a["id"] == "claude-code" for a in actions):
        manual.append("After installation, open a new PowerShell window and verify with: claude --version")

    return {
        "schema_version": 1,
        "mode": "plan-only",
        "machine": facts,
        "actions": actions,
        "manual_steps": manual,
        "safety": {
            "remote_scripts_executed": False,
            "shell_execution": False,
            "credentials_read_or_transferred": False,
            "claude_authentication_inspected": False,
            "project_files_modified": False,
            "api_key_fallback_configured": False,
        },
    }


def apply_plan(plan, runner=None):
    runner = runner or subprocess.run
    results = []
    for action in plan["actions"]:
        argv = action["argv"]
        if not isinstance(argv, list) or not argv or any(not isinstance(x, str) for x in argv):
            raise ValueError("Invalid package-manager argument vector")
        result = runner(argv, shell=False, check=False, timeout=TIMEOUT_SECONDS)
        results.append({"id": action["id"], "argv": argv, "returncode": result.returncode})
        if result.returncode != 0:
            return {"applied": False, "results": results, "reason": "Package manager command failed; remaining actions were not run."}
    return {"applied": True, "results": results}


def upgrade_guide(facts):
    """Return update commands for the detected installation options; never execute them."""
    options = []
    if not facts["claude"]:
        return {"installed": False, "options": [], "note": "Install Claude Code first, then rerun this command."}
    if facts["os"] == "darwin" and facts["package_managers"].get("brew"):
        options.append({"method": "Homebrew cask", "argv": ["brew", "upgrade", "--cask", "claude-code"]})
    if facts["os"] == "windows" and facts["package_managers"].get("winget"):
        options.append({"method": "WinGet", "argv": ["winget", "upgrade", "--id", "Anthropic.ClaudeCode", "--exact"]})
    options.append({"method": "Claude Code native installer", "argv": ["claude", "update"]})
    return {
        "installed": True,
        "options": options,
        "note": "Choose only the command matching the installation method already used. This guide does not run update commands.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("detect", help="Show supported machine and package-manager facts.")
    sub.add_parser("plan", help="Print a dry-run installation plan; makes no changes.")
    apply_parser = sub.add_parser("apply", help="Apply only allowlisted package-manager actions from the generated plan.")
    apply_parser.add_argument("--yes", action="store_true", help="Confirm that the printed plan may be executed.")
    sub.add_parser("upgrade", help="Print safe update commands for the detected installation method; does not execute them.")
    args = parser.parse_args(argv)
    facts = detect()
    if args.command == "detect":
        print(json.dumps(facts, indent=2))
        return 0
    if args.command == "upgrade":
        print(json.dumps(upgrade_guide(facts), indent=2))
        return 0
    plan = build_plan(facts)
    if args.command == "plan":
        print(json.dumps(plan, indent=2))
        return 0
    if not plan["actions"]:
        print(json.dumps({"applied": False, "reason": "No automatic package-manager actions are available.", "plan": plan}, indent=2))
        return 2
    if not args.yes:
        print(json.dumps({"applied": False, "reason": "Nothing was run. Review the plan, then rerun with --yes to execute it.", "plan": plan}, indent=2))
        return 2
    print("Applying only the listed package-manager commands. No remote shell installer or authentication flow will run.")
    result = apply_plan(plan)
    if result["applied"] and any(a["id"] == "git" for a in plan["actions"]) and not shutil.which("git"):
        result["applied"] = False
        result["reason"] = "The commands succeeded but git is still not on PATH. Open a new shell or install git manually."
    result["machine_after"] = detect()
    result["manual_steps"] = plan["manual_steps"]
    print(json.dumps(result, indent=2))
    return 0 if result["applied"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
