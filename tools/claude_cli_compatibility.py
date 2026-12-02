#!/usr/bin/env python3
"""Create and validate privacy-safe Claude Code runtime capability evidence."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

CAPABILITIES = ("sessions", "subagents", "worktrees", "cancellation", "structured_output")
STATUSES = ("not_run", "passed", "failed", "unsupported")
MAX_EVIDENCE_BYTES = 1024 * 1024
REPO_ROOT = Path(__file__).resolve().parents[1]


class MatrixError(Exception):
    pass


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def default_output_path() -> Path:
    root = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return root / "ai-dev-kit" / "runtime-evidence" / "claude-code-capabilities.json"


def ensure_private_path(path: Path, allow_repo_output: bool = False) -> Path:
    destination = path.expanduser().absolute()
    try:
        destination.resolve().relative_to(REPO_ROOT)
    except ValueError:
        pass
    else:
        if not allow_repo_output:
            raise MatrixError("Refusing to write machine/runtime evidence inside the repository. Use a private path or pass --allow-repo-output deliberately.")
    if destination.is_symlink():
        raise MatrixError("Refusing to write through a symlinked snapshot path.")
    return destination


def create_snapshot(cli_version: str, *, os_name: str | None = None, architecture: str | None = None, captured_at: str | None = None) -> dict:
    if not cli_version.strip():
        raise MatrixError("Claude Code version is required.")
    return {
        "schema_version": "1.0.0",
        "snapshot_id": "claude-runtime-" + uuid.uuid4().hex,
        "captured_at": captured_at or utc_now(),
        "runtime": {
            "cli_version": cli_version.strip(),
            "os": (os_name or platform.system()).lower(),
            "architecture": (architecture or platform.machine()).lower(),
        },
        "capabilities": {
            capability: {
                "status": "not_run",
                "evidence_level": "none",
            }
            for capability in CAPABILITIES
        },
        "privacy": {
            "raw_prompts_saved": False,
            "raw_output_saved": False,
            "credentials_saved": False,
            "private_paths_saved": False,
        },
    }


def capture_cli_version(executable: str = "claude", *, which=shutil.which, runner=subprocess.run) -> str:
    resolved = which(executable)
    if not resolved:
        raise MatrixError(f"Claude Code executable not found: {executable}")
    try:
        result = runner([resolved, "--version"], text=True, capture_output=True, timeout=15, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise MatrixError(f"Could not read Claude Code version: {exc}") from exc
    if result.returncode != 0:
        raise MatrixError("Claude Code version command failed.")
    version = (result.stdout or result.stderr).strip().splitlines()
    if not version:
        raise MatrixError("Claude Code returned an empty version.")
    return version[0][:120]


def _valid_timestamp(value: str) -> bool:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None
    except (TypeError, ValueError):
        return False


def validate_snapshot(data: dict) -> None:
    expected_top = {"schema_version", "snapshot_id", "captured_at", "runtime", "capabilities", "privacy"}
    if not isinstance(data, dict) or set(data) != expected_top:
        raise MatrixError("Snapshot must contain exactly the documented top-level fields.")
    if data["schema_version"] != "1.0.0":
        raise MatrixError("Unsupported snapshot schema version.")
    if not isinstance(data["snapshot_id"], str) or not data["snapshot_id"]:
        raise MatrixError("snapshot_id must be a non-empty string.")
    if not _valid_timestamp(data["captured_at"]):
        raise MatrixError("captured_at must be an ISO-8601 timestamp.")
    runtime = data["runtime"]
    if not isinstance(runtime, dict) or set(runtime) != {"cli_version", "os", "architecture"}:
        raise MatrixError("runtime must contain cli_version, os, and architecture only.")
    if not all(isinstance(runtime[k], str) and runtime[k].strip() for k in runtime):
        raise MatrixError("Runtime fields must be non-empty strings.")
    if runtime["os"] not in {"linux", "darwin", "windows"}:
        raise MatrixError("runtime.os must be linux, darwin, or windows.")
    capabilities = data["capabilities"]
    if not isinstance(capabilities, dict) or set(capabilities) != set(CAPABILITIES):
        raise MatrixError("The snapshot must include each required capability exactly once.")
    for capability, record in capabilities.items():
        if not isinstance(record, dict) or set(record) - {"status", "evidence_level", "evidence_sha256", "tested_at"}:
            raise MatrixError(f"Invalid fields for capability: {capability}")
        if not {"status", "evidence_level"}.issubset(record):
            raise MatrixError(f"Missing status/evidence_level for capability: {capability}")
        status = record["status"]
        level = record["evidence_level"]
        if status not in STATUSES:
            raise MatrixError(f"Invalid status for capability: {capability}")
        if status == "not_run":
            if level != "none" or "evidence_sha256" in record or "tested_at" in record:
                raise MatrixError(f"Unrun capability must not contain test evidence: {capability}")
        else:
            digest = record.get("evidence_sha256", "")
            if level != "smoke_tested" or len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
                raise MatrixError(f"Tested capability requires smoke_tested and a lowercase SHA-256 digest: {capability}")
            if not _valid_timestamp(record.get("tested_at")):
                raise MatrixError(f"Tested capability requires a valid tested_at timestamp: {capability}")
    privacy = data["privacy"]
    expected_privacy = {"raw_prompts_saved", "raw_output_saved", "credentials_saved", "private_paths_saved"}
    if not isinstance(privacy, dict) or set(privacy) != expected_privacy or any(privacy[k] is not False for k in expected_privacy):
        raise MatrixError("Privacy flags must all be explicitly false.")


def read_snapshot(path: Path) -> dict:
    path = Path(path).expanduser()
    if path.is_symlink() or not path.is_file():
        raise MatrixError("Snapshot must be an existing regular file, not a symlink.")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise MatrixError(f"Cannot read snapshot JSON: {exc}") from exc
    validate_snapshot(data)
    return data


def create_snapshot_file(path: Path, data: dict, *, allow_repo_output: bool = False) -> Path:
    destination = ensure_private_path(path, allow_repo_output=allow_repo_output)
    if destination.exists():
        raise MatrixError("Snapshot already exists; choose a new output path.")
    return write_snapshot(destination, data, allow_repo_output=allow_repo_output)


def write_snapshot(path: Path, data: dict, *, allow_repo_output: bool = False) -> Path:
    validate_snapshot(data)
    destination = ensure_private_path(path, allow_repo_output=allow_repo_output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_symlink():
        raise MatrixError("Refusing to replace a symlinked snapshot.")
    fd, temporary = tempfile.mkstemp(prefix=".claude-runtime-", suffix=".tmp", dir=destination.parent)
    try:
        if hasattr(os, "fchmod"):
            os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
    except Exception:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise
    return destination


def record_evidence(snapshot: dict, capability: str, status: str, evidence_file: Path, *, tested_at: str | None = None) -> dict:
    validate_snapshot(snapshot)
    if capability not in CAPABILITIES:
        raise MatrixError(f"Unknown capability: {capability}")
    if status not in {"passed", "failed", "unsupported"}:
        raise MatrixError("Recorded status must be passed, failed, or unsupported.")
    evidence_file = Path(evidence_file).expanduser()
    if evidence_file.is_symlink() or not evidence_file.is_file():
        raise MatrixError("Evidence input must be an existing regular file, not a symlink.")
    if evidence_file.stat().st_size > MAX_EVIDENCE_BYTES:
        raise MatrixError("Evidence input exceeds the 1 MiB limit.")
    content = evidence_file.read_bytes()
    if not content:
        raise MatrixError("Evidence input is empty.")
    snapshot["capabilities"][capability] = {
        "status": status,
        "evidence_level": "smoke_tested",
        "evidence_sha256": hashlib.sha256(content).hexdigest(),
        "tested_at": tested_at or utc_now(),
    }
    validate_snapshot(snapshot)
    return snapshot


def report(snapshot: dict) -> dict:
    validate_snapshot(snapshot)
    counts = {status: 0 for status in STATUSES}
    for item in snapshot["capabilities"].values():
        counts[item["status"]] += 1
    return {
        "snapshot_id": snapshot["snapshot_id"],
        "cli_version": snapshot["runtime"]["cli_version"],
        "capability_count": len(CAPABILITIES),
        "status_counts": counts,
        "capabilities": {key: value["status"] for key, value in snapshot["capabilities"].items()},
        "runtime_verified": counts["passed"] == len(CAPABILITIES),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="Capture CLI version and create a private, unverified snapshot.")
    init.add_argument("--output", type=Path, default=default_output_path())
    init.add_argument("--executable", default="claude")
    init.add_argument("--allow-repo-output", action="store_true")

    record = sub.add_parser("record", help="Record a manually executed capability test using only its evidence digest.")
    record.add_argument("snapshot", type=Path)
    record.add_argument("capability", choices=CAPABILITIES)
    record.add_argument("--status", choices=("passed", "failed", "unsupported"), required=True)
    record.add_argument("--evidence-file", type=Path, required=True)
    record.add_argument("--tested-at")
    record.add_argument("--allow-repo-output", action="store_true")

    validate = sub.add_parser("validate", help="Validate a capability snapshot.")
    validate.add_argument("snapshot", type=Path)

    show = sub.add_parser("report", help="Summarize capability status without exposing evidence contents.")
    show.add_argument("snapshot", type=Path)

    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            version = capture_cli_version(args.executable)
            snapshot = create_snapshot(version)
            destination = create_snapshot_file(args.output, snapshot, allow_repo_output=args.allow_repo_output)
            print(json.dumps({"created": str(destination), "report": report(snapshot)}, indent=2))
        elif args.command == "record":
            snapshot = read_snapshot(args.snapshot)
            updated = record_evidence(snapshot, args.capability, args.status, args.evidence_file, tested_at=args.tested_at)
            destination = write_snapshot(args.snapshot, updated, allow_repo_output=args.allow_repo_output)
            print(json.dumps({"updated": str(destination), "report": report(updated)}, indent=2))
        else:
            snapshot = read_snapshot(args.snapshot)
            if args.command == "validate":
                print(json.dumps({"valid": True, "snapshot_id": snapshot["snapshot_id"]}, indent=2))
            else:
                print(json.dumps(report(snapshot), indent=2))
        return 0
    except (MatrixError, OSError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
