#!/usr/bin/env python3
"""Run a bounded Claude Code Haiku smoke test in a disposable Git repository.

This tool uses the operator's existing local Claude Code authentication. It
never reads, prints, or exports credentials. It does not push, open PRs, or
touch the caller's repository.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

MARKER = "CLAUDE_AGENT_PREFLIGHT_OK"


class PreflightError(RuntimeError):
    """A safe, user-actionable preflight failure."""


def run_process(
    command: list[str],
    *,
    cwd: Path | None = None,
    timeout: float = 15,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            command,
            cwd=cwd,
            env=env,
            text=True,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise PreflightError(f"Command timed out after {timeout:g} seconds.") from error
    except OSError as error:
        raise PreflightError(f"Could not start command: {error.strerror or error}") from error


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8", errors="replace")).hexdigest()


def find_claude(executable: str) -> str:
    resolved = shutil.which(executable)
    if not resolved:
        raise PreflightError(f"Claude Code executable not found: {executable}")
    return resolved


def doctor(args: argparse.Namespace) -> int:
    executable = find_claude(args.executable)
    result = run_process([executable, "--version"], timeout=args.timeout)
    if result.returncode != 0:
        raise PreflightError("Claude Code version check failed (non-zero exit).")
    version = (result.stdout or result.stderr).strip().splitlines()
    print(json.dumps({
        "check": "claude-code-doctor",
        "executable_found": True,
        "version": version[0] if version else "unknown",
        "exit_code": result.returncode,
    }, indent=2))
    return 0


def write_evidence(path: Path | None, evidence: dict[str, Any]) -> None:
    if path is None:
        return
    destination = path.expanduser().resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        descriptor = os.open(destination, flags, 0o600)
    except FileExistsError as error:
        raise PreflightError("Evidence destination already exists; refusing to overwrite it.") from error
    except OSError as error:
        raise PreflightError(f"Could not create evidence file safely: {error.strerror or error}") from error
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(json.dumps(evidence, indent=2) + "\n")
    except OSError as error:
        try:
            destination.unlink(missing_ok=True)
        except OSError:
            pass
        raise PreflightError(f"Could not write evidence safely: {error.strerror or error}") from error


def run_smoke(args: argparse.Namespace) -> int:
    executable = find_claude(args.executable)
    version_result = run_process([executable, "--version"], timeout=min(args.timeout, 20))
    if version_result.returncode != 0:
        raise PreflightError("Claude Code version check failed (non-zero exit).")
    version_lines = (version_result.stdout or version_result.stderr).strip().splitlines()
    version = version_lines[0] if version_lines else "unknown"

    with tempfile.TemporaryDirectory(prefix="claude-agent-preflight-") as temporary:
        workspace = Path(temporary)
        (workspace / "README.md").write_text(
            "# Disposable Claude Code preflight\n\nOnly edit RESULT.txt for this test.\n",
            encoding="utf-8",
        )
        (workspace / "RESULT.txt").write_text("initial\n", encoding="utf-8")

        prompt = (
            "This is a bounded runtime smoke test in a disposable temporary workspace. "
            "Read README.md. Change only RESULT.txt so its complete contents are exactly "
            f"{MARKER}. Do not run shell commands, access the network, inspect environment "
            "variables, read files outside this workspace, or modify any other file. "
            "Return a short completion message."
        )
        command = [
            executable,
            "-p",
            "--model", args.model,
            "--output-format", "json",
            "--permission-mode", "acceptEdits",
            "--max-turns", "3",
            prompt,
        ]

        started = time.monotonic()
        try:
            result = subprocess.run(
                command,
                cwd=workspace,
                text=True,
                capture_output=True,
                timeout=args.timeout,
                check=False,
                # Keep the existing local CLI auth available, but never print
                # or serialize the environment.
                env=os.environ.copy(),
            )
        except subprocess.TimeoutExpired:
            evidence = {
                "evidence_kind": "operator_preflight",
                "provider": "claude-code",
                "model": args.model,
                "scenario": "bounded_workspace_edit",
                "status": "not_run",
                "reason": "timeout",
                "timeout_seconds": args.timeout,
                "cli_version": version,
            }
            write_evidence(args.evidence, evidence)
            raise PreflightError(f"Claude Code smoke test timed out after {args.timeout:g} seconds.")
        elapsed = round(time.monotonic() - started, 3)

        try:
            payload = json.loads(result.stdout)
            if not isinstance(payload, dict):
                raise ValueError("JSON output must be an object")
        except (json.JSONDecodeError, ValueError):
            evidence = {
                "evidence_kind": "operator_preflight",
                "provider": "claude-code",
                "model": args.model,
                "scenario": "bounded_workspace_edit",
                "status": "failed",
                "reason": "malformed_json_output",
                "cli_version": version,
                "exit_code": result.returncode,
                "elapsed_seconds": elapsed,
                "stdout_sha256": sha256_text(result.stdout),
                "stderr_sha256": sha256_text(result.stderr),
            }
            write_evidence(args.evidence, evidence)
            raise PreflightError("Claude Code did not return a JSON object; raw output was not saved.")

        result_file = workspace / "RESULT.txt"
        actual = result_file.read_text(encoding="utf-8") if result_file.is_file() else ""
        passed = result.returncode == 0 and actual == MARKER + "\n"
        evidence = {
            "evidence_kind": "operator_preflight",
            "provider": "claude-code",
            "model": args.model,
            "scenario": "bounded_workspace_edit",
            "status": "passed" if passed else "failed",
            "cli_version": version,
            "exit_code": result.returncode,
            "elapsed_seconds": elapsed,
            "session_id_sha256": sha256_text(payload["session_id"]) if isinstance(payload.get("session_id"), str) and payload["session_id"] else None,
            "changed_file": "RESULT.txt" if actual else None,
            "result_sha256": sha256_text(actual) if actual else None,
            "stdout_sha256": sha256_text(result.stdout),
            "stderr_sha256": sha256_text(result.stderr),
        }
        write_evidence(args.evidence, evidence)
        print(json.dumps(evidence, indent=2))

        if not passed:
            raise PreflightError(
                "Bounded edit was not verified. Check the exit code and evidence; "
                "the disposable workspace has already been removed."
            )

    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    for name, handler in (("doctor", doctor), ("smoke", run_smoke)):
        sub = subparsers.add_parser(name)
        sub.add_argument("--executable", default="claude", help="Claude Code executable name or path")
        sub.add_argument("--timeout", type=float, default=180, help="Per-command timeout in seconds")
        if name == "smoke":
            sub.add_argument("--model", choices=("haiku", "sonnet", "opus"), default="haiku", help="Model alias to preflight")
            sub.add_argument("--evidence", type=Path, help="Optional path for sanitized JSON evidence")
        sub.set_defaults(handler=handler)

    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.timeout <= 0:
        print("preflight error: timeout must be greater than zero", file=sys.stderr)
        return 2
    try:
        return args.handler(args)
    except PreflightError as error:
        print(f"preflight error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
