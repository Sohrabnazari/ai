#!/usr/bin/env python3
"""Collect a redacted, local Codex CLI authentication observation.

Only the documented codex --version and codex login status commands are run.
Raw command output is never printed or persisted. A CLI login observation does not
prove a ChatGPT plan tier, model entitlement, or remaining usage.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

ACCOUNT_REF_PATTERN = re.compile(r"acct_[a-z0-9][a-z0-9-]{1,48}")
VERSION_PATTERN = re.compile(r"\b(?:codex(?:-cli)?\s+)?v?(\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?)\b", re.IGNORECASE)


def iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def classify_auth(returncode: int, output: str) -> tuple[str, str]:
    """Parse only allowlisted status concepts; never return raw provider output."""
    text = output.casefold()
    negative = ("not logged in", "not authenticated", "not signed in", "logged out", "no active login")
    positive = ("logged in", "authenticated", "signed in")
    if any(phrase in text for phrase in negative):
        state = "disconnected"
    elif returncode == 0 and any(phrase in text for phrase in positive):
        state = "connected"
    else:
        state = "unknown"

    if "workload identity" in text or "federation" in text:
        auth_mode = "workload_identity"
    elif "api key" in text or "api_key" in text:
        auth_mode = "api_key"
    elif "chatgpt" in text:
        auth_mode = "chatgpt_account"
    else:
        auth_mode = "unknown"
    return state, auth_mode


def run_command(argv: list[str], *, timeout_seconds: float, runner: Callable = subprocess.run) -> tuple[int | None, str]:
    try:
        result = runner(argv, capture_output=True, text=True, timeout=timeout_seconds, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None, ""
    return result.returncode, (result.stdout or "") + "\n" + (result.stderr or "")


def build_account_record(account_ref: str, auth_state: str, observed_at: str, version: str | None, auth_mode: str) -> dict:
    observed = auth_state in {"connected", "disconnected"}
    evidence = {
        "level": "observed" if observed else "unknown",
        "source": "provider_cli" if observed else "unknown",
        "verified_at": observed_at if observed else None,
    }
    if version:
        note = f"Codex CLI {version}; auth state observed through codex login status."
    else:
        note = "Codex CLI version unavailable; authentication state was not inferred."
    if auth_mode != "unknown":
        note += f" Reported auth mode: {auth_mode}."
    note += " Plan tier, model capabilities, and remaining usage remain unknown."
    return {
        "account_ref": account_ref,
        "provider_id": "openai",
        "client_id": "codex",
        "auth_state": auth_state,
        "auth_evidence": evidence,
        "plan": {
            "billing_mode": "unknown",
            "tier_id": "unknown",
            "tier_label": "unknown",
            "evidence": {"level": "unknown", "source": "unknown", "verified_at": None},
        },
        "capabilities": [],
        "usage": {"state": "unknown", "confidence": "unknown", "source": "unknown", "observed_at": None},
        "notes": note,
    }


def probe_codex(
    *,
    executable: str = "codex",
    account_ref: str = "acct_codex-cli",
    timeout_seconds: float = 10,
    which: Callable = shutil.which,
    runner: Callable = subprocess.run,
    observed_at: str | None = None,
) -> dict:
    if not ACCOUNT_REF_PATTERN.fullmatch(account_ref):
        raise ValueError("account_ref must be a non-identifying acct_ alias.")
    if timeout_seconds <= 0 or timeout_seconds > 60:
        raise ValueError("timeout_seconds must be between 0 and 60.")

    timestamp = observed_at or iso_now()
    resolved = which(executable)
    if not resolved:
        account = build_account_record(account_ref, "unknown", timestamp, None, "unknown")
        return {
            "schema_version": "1.0.0",
            "probe_status": "cli_not_found",
            "cli_installed": False,
            "cli_version": None,
            "login_status_command": "codex login status",
            "account": account,
        }

    version_code, version_output = run_command([resolved, "--version"], timeout_seconds=timeout_seconds, runner=runner)
    version = None
    if version_code == 0:
        match = VERSION_PATTERN.search(version_output)
        version = match.group(1) if match else None

    status_code, status_output = run_command(
        [resolved, "login", "status"], timeout_seconds=timeout_seconds, runner=runner
    )
    if status_code is None:
        auth_state, auth_mode = "unknown", "unknown"
        probe_status = "login_status_unavailable"
    else:
        auth_state, auth_mode = classify_auth(status_code, status_output)
        probe_status = "observed" if auth_state != "unknown" else "login_status_unrecognized"

    account = build_account_record(account_ref, auth_state, timestamp, version, auth_mode)
    return {
        "schema_version": "1.0.0",
        "probe_status": probe_status,
        "cli_installed": True,
        "cli_version": version,
        "login_status_command": "codex login status",
        "account": account,
    }


def write_private_json(path: Path, payload: dict) -> None:
    resolved = path.expanduser().resolve()
    repository_root = Path(__file__).resolve().parents[1]
    if resolved == repository_root or repository_root in resolved.parents:
        raise ValueError("Refusing to write account observations inside the public repository.")
    path = resolved
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8") as stream:
            json.dump(payload, stream, indent=2, sort_keys=True)
            stream.write("\n")
    except FileExistsError as exc:
        raise FileExistsError(f"Refusing to overwrite existing output: {path}") from exc
    path.chmod(0o600)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-bin", default="codex", help="Codex executable name or absolute path.")
    parser.add_argument("--account-ref", default="acct_codex-cli", help="Local alias; never an email or account ID.")
    parser.add_argument("--timeout-seconds", type=float, default=10)
    parser.add_argument("--output", type=Path, help="Optional local-private JSON output; refuses overwrite.")
    args = parser.parse_args()
    try:
        result = probe_codex(
            executable=args.codex_bin,
            account_ref=args.account_ref,
            timeout_seconds=args.timeout_seconds,
        )
        if args.output:
            write_private_json(args.output, result)
            print(f"Saved redacted Codex auth observation to {args.output} (mode 0600).")
        else:
            print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except (ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
