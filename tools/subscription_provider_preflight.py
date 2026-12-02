#!/usr/bin/env python3
"""Non-invasive CLI discovery for the Claude Pro + Grok subscription profile.

This tool deliberately does not inspect credential stores, browser cookies, tokens,
environment variables, API keys, or private account files. A successful version
probe is not proof of subscription authentication or entitlement.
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

DEFAULT_COMMANDS = {"claude": "claude", "grok": "agent"}
ALLOWED_PROVIDERS = tuple(DEFAULT_COMMANDS)


def discover(provider: str, command_override: str | None = None, timeout: int = 8) -> dict:
    command = command_override or os.environ.get(
        "CLAUDE_CODE_CLI" if provider == "claude" else "GROK_CLI",
        DEFAULT_COMMANDS[provider],
    )
    executable = shutil.which(command)
    result = {
        "provider": provider,
        "subscription_profile": "claude-pro-20-usd-plus-grok-30-usd",
        "command_name": Path(command).name,
        "installed": executable is not None,
        "version": None,
        "authentication": "unknown",
        "subscription_entitlement": "unknown",
        "model_discovery": "not_run",
        "api_billing_used": False,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "notes": [],
    }
    if executable is None:
        result["status"] = "unavailable"
        result["notes"].append("CLI executable not found; install or configure it locally.")
        return result

    try:
        completed = subprocess.run(
            [executable, "--version"],
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False,
            env={"PATH": os.environ.get("PATH", "")},
        )
        version_text = (completed.stdout or completed.stderr).strip().splitlines()
        result["version"] = version_text[0][:160] if version_text else None
        result["version_exit_code"] = completed.returncode
        result["status"] = "version_detected" if completed.returncode == 0 else "version_probe_failed"
        result["notes"].append(
            "Version discovery does not verify login, Pro/paid entitlement, model access, quota, or coding-agent features."
        )
    except subprocess.TimeoutExpired:
        result["status"] = "probe_timeout"
        result["notes"].append("Version probe exceeded the configured timeout.")
    except OSError as exc:
        result["status"] = "probe_error"
        result["notes"].append(f"Could not execute CLI ({type(exc).__name__}).")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("doctor",))
    parser.add_argument("--provider", choices=ALLOWED_PROVIDERS, action="append")
    parser.add_argument("--claude-command", help="Override the Claude Code executable name/path.")
    parser.add_argument("--grok-command", help="Override the Grok CLI executable name/path.")
    parser.add_argument("--timeout", type=int, default=8)
    parser.add_argument("--evidence", type=Path, help="Write sanitized JSON evidence to a local path.")
    args = parser.parse_args()

    if not 1 <= args.timeout <= 30:
        parser.error("--timeout must be between 1 and 30 seconds")

    providers = args.provider or list(ALLOWED_PROVIDERS)
    results = []
    for provider in providers:
        override = args.claude_command if provider == "claude" else args.grok_command
        results.append(discover(provider, override, args.timeout))

    report = {
        "schema_version": "1.0.0",
        "profile": "claude-pro-plus-grok-subscription",
        "policy": {
            "allowed_providers": ["claude", "grok"],
            "external_api_fallback": False,
            "api_keys_or_tokens_read": False,
            "credential_store_access": False,
            "authentication_claimed_from_version_probe": False,
        },
        "providers": results,
        "summary": {
            "installed": sum(item["installed"] for item in results),
            "authentication_verified": 0,
            "subscription_entitlement_verified": 0,
            "live_smoke_tests": 0,
        },
    }
    rendered = json.dumps(report, indent=2, sort_keys=True)
    print(rendered)
    if args.evidence:
        args.evidence.parent.mkdir(parents=True, exist_ok=True)
        args.evidence.write_text(rendered + "\n", encoding="utf-8")
    return 0 if all(item["status"] == "version_detected" for item in results) else 1


if __name__ == "__main__":
    sys.exit(main())
