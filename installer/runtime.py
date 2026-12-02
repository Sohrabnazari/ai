#!/usr/bin/env python3
"""Create and validate sanitized Claude Code runtime compatibility snapshots.

This imports evidence from the separate local Claude Code preflight harness.
It never launches Claude, reads credentials, stores raw prompts/output, or
treats session token telemetry as proof of subscription allowance.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import platform
import re
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

CAPABILITIES = (
    "modelSelection", "headlessJson", "boundedEdit", "sessionIdObserved",
    "subagents", "worktreeIsolation", "cancellation", "sessionResume",
    "permissionDenial", "structuredOutput",
)
HASH = re.compile(r"^[a-f0-9]{64}$")


class RuntimeEvidenceError(Exception):
    pass


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def default_snapshot():
    os_name = platform.system().lower()
    if os_name not in {"linux", "darwin", "windows"}:
        os_name = "unknown"
    return {
        "schemaVersion": 1,
        "snapshotId": str(uuid.uuid4()),
        "capturedAt": now(),
        "provider": "claude-code",
        "billingMode": "subscription",
        "authentication": {
            "status": "not_tested",
            "method": "local_interactive",
            "apiKeyFallbackAllowed": False,
        },
        "host": {
            "os": os_name,
            "architecture": platform.machine().lower() or "unknown",
            "cliVersion": "not-captured",
        },
        "capabilities": {name: {"status": "not_run"} for name in CAPABILITIES},
        "evidence": [],
        "source": "unverified-example",
    }


def validate_snapshot(snapshot):
    if not isinstance(snapshot, dict) or snapshot.get("schemaVersion") != 1:
        raise RuntimeEvidenceError("Unsupported runtime snapshot schema")
    required = {"snapshotId", "capturedAt", "provider", "billingMode", "authentication", "host", "capabilities", "evidence", "source"}
    if not required.issubset(snapshot):
        raise RuntimeEvidenceError("Runtime snapshot is missing required fields")
    try:
        datetime.fromisoformat(snapshot["capturedAt"].replace("Z", "+00:00"))
    except (TypeError, ValueError):
        raise RuntimeEvidenceError("Invalid snapshot timestamp")
    if snapshot["source"] not in {"unverified-example", "local-evidence-import", "manual-update"}:
        raise RuntimeEvidenceError("Invalid snapshot source")
    if snapshot["provider"] != "claude-code" or snapshot["billingMode"] != "subscription":
        raise RuntimeEvidenceError("Only Claude Code subscription snapshots are supported")
    auth = snapshot["authentication"]
    if not isinstance(auth, dict):
        raise RuntimeEvidenceError("Invalid authentication policy")
    if auth != {"status": auth.get("status"), "method": "local_interactive", "apiKeyFallbackAllowed": False}:
        raise RuntimeEvidenceError("Authentication must remain local-interactive with API-key fallback disabled")
    if auth["status"] not in {"not_tested", "locally_confirmed"}:
        raise RuntimeEvidenceError("Invalid local authentication status")
    if not isinstance(snapshot["host"], dict) or not isinstance(snapshot["host"].get("cliVersion"), str):
        raise RuntimeEvidenceError("Invalid host/CLI version data")
    if snapshot["host"].get("os") not in {"linux", "darwin", "windows", "unknown"} or not snapshot["host"].get("architecture"):
        raise RuntimeEvidenceError("Invalid host operating system or architecture")
    capabilities = snapshot["capabilities"]
    if set(capabilities) != set(CAPABILITIES):
        raise RuntimeEvidenceError("Runtime capability matrix must contain the complete required set")
    for name, item in capabilities.items():
        if not isinstance(item, dict) or item.get("status") not in {"passed", "failed", "not_run", "unsupported"}:
            raise RuntimeEvidenceError("Invalid capability status: " + name)
        if set(item) - {"status", "evidenceId", "note"}:
            raise RuntimeEvidenceError("Unexpected capability fields: " + name)
        if "note" in item and len(item["note"]) > 300:
            raise RuntimeEvidenceError("Capability note too long: " + name)
    if not isinstance(snapshot["evidence"], list):
        raise RuntimeEvidenceError("Evidence must be an array")
    for item in snapshot["evidence"]:
        if not isinstance(item, dict) or not HASH.fullmatch(item.get("evidenceId", "")):
            raise RuntimeEvidenceError("Invalid evidence identifier")
        allowed = {"evidenceId", "source", "scenario", "status", "cliVersion", "model", "exitCode", "elapsedSeconds", "sessionIdObserved", "hashes"}
        if set(item) != allowed:
            raise RuntimeEvidenceError("Evidence contains unapproved fields")
        if item["source"] not in {"claude-code-preflight", "manual-operator-check"}:
            raise RuntimeEvidenceError("Unsupported evidence source")
        if item["status"] not in {"passed", "failed"}:
            raise RuntimeEvidenceError("Invalid evidence status")
        if not isinstance(item["sessionIdObserved"], bool) or not isinstance(item["elapsedSeconds"], (int, float)) or item["elapsedSeconds"] < 0:
            raise RuntimeEvidenceError("Invalid evidence duration or session observation")
        hashes = item["hashes"]
        if not isinstance(hashes, dict) or set(hashes) != {"result", "stdout", "stderr"}:
            raise RuntimeEvidenceError("Invalid evidence hashes")
        for key in ("stdout", "stderr"):
            if not HASH.fullmatch(hashes.get(key, "")):
                raise RuntimeEvidenceError("Invalid " + key + " hash")
        if hashes["result"] is not None and not HASH.fullmatch(hashes["result"]):
            raise RuntimeEvidenceError("Invalid result hash")
    forbidden = {"apikey", "token", "secret", "oauth", "rawoutput", "prompt", "stderrtext", "stdouttext", "sessionid"}
    def scan(value):
        if isinstance(value, dict):
            for key, child in value.items():
                normalized = key.lower().replace("-", "").replace("_", "")
                if normalized in forbidden:
                    raise RuntimeEvidenceError("Sensitive field is not permitted: " + key)
                scan(child)
        elif isinstance(value, list):
            for child in value:
                scan(child)
    scan(snapshot)
    return snapshot


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeEvidenceError("Cannot read JSON file: " + str(exc)) from exc


def write_json(path, data, overwrite=False):
    destination = Path(path).expanduser()
    if destination.is_symlink():
        raise RuntimeEvidenceError("Refusing symlinked output file")
    if destination.exists() and not overwrite:
        raise RuntimeEvidenceError("Output already exists: " + str(destination) + "; pass --overwrite explicitly")
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".claude-runtime-", dir=destination.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return destination


def import_preflight(snapshot, evidence):
    validate_snapshot(snapshot)
    if evidence.get("provider") != "claude-code" or evidence.get("scenario") != "bounded_workspace_edit":
        raise RuntimeEvidenceError("Evidence is not a Claude Code bounded-workspace preflight")
    if evidence.get("model") != "haiku" or evidence.get("status") not in {"passed", "failed"}:
        raise RuntimeEvidenceError("Preflight evidence must describe a Haiku run with a terminal status")
    if not isinstance(evidence.get("exit_code"), int) or not isinstance(evidence.get("elapsed_seconds"), (int, float)):
        raise RuntimeEvidenceError("Preflight evidence has invalid process metrics")
    version = evidence.get("cli_version")
    if not isinstance(version, str) or not version:
        raise RuntimeEvidenceError("Preflight evidence is missing Claude Code CLI version")
    hashes = {
        "result": evidence.get("result_sha256"),
        "stdout": evidence.get("stdout_sha256"),
        "stderr": evidence.get("stderr_sha256"),
    }
    for key in ("stdout", "stderr"):
        if not isinstance(hashes[key], str) or not HASH.fullmatch(hashes[key]):
            raise RuntimeEvidenceError("Preflight evidence has invalid " + key + " digest")
    if hashes["result"] is not None and (not isinstance(hashes["result"], str) or not HASH.fullmatch(hashes["result"])):
        raise RuntimeEvidenceError("Preflight evidence has invalid result digest")
    passed = evidence["status"] == "passed" and evidence["exit_code"] == 0
    evidence_payload = {k: evidence.get(k) for k in ("provider", "model", "scenario", "status", "cli_version", "exit_code", "elapsed_seconds", "result_sha256", "stdout_sha256", "stderr_sha256")}
    record = {
        "evidenceId": sha(json.dumps(evidence_payload, sort_keys=True)),
        "source": "claude-code-preflight",
        "scenario": "bounded_workspace_edit",
        "status": "passed" if passed else "failed",
        "cliVersion": version,
        "model": "haiku",
        "exitCode": evidence["exit_code"],
        "elapsedSeconds": float(evidence["elapsed_seconds"]),
        "sessionIdObserved": bool(evidence.get("session_id")),
        "hashes": hashes,
    }
    snapshot["host"]["cliVersion"] = version
    snapshot["capturedAt"] = now()
    snapshot["source"] = "local-evidence-import"
    snapshot["evidence"] = [item for item in snapshot["evidence"] if item["evidenceId"] != record["evidenceId"]]
    snapshot["evidence"].append(record)
    updates = {
        "modelSelection": passed,
        "headlessJson": passed,
        "boundedEdit": passed and hashes["result"] is not None,
        "sessionIdObserved": passed and record["sessionIdObserved"],
        "structuredOutput": passed,
    }
    for name, ok in updates.items():
        status = "passed" if ok else "failed"
        if name == "sessionIdObserved" and passed and not record["sessionIdObserved"]:
            status = "not_run"
        snapshot["capabilities"][name] = {
            "status": status,
            "evidenceId": record["evidenceId"],
            "note": "Haiku was the requested alias; resolved model attestation is not included. Other runtime capabilities remain unverified.",
        }
    snapshot["authentication"]["status"] = "not_tested"
    return validate_snapshot(snapshot)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="Create an unverified compatibility snapshot.")
    init.add_argument("--output", type=Path, required=True)
    init.add_argument("--overwrite", action="store_true")
    validate = sub.add_parser("validate", help="Validate a compatibility snapshot.")
    validate.add_argument("snapshot", type=Path)
    record = sub.add_parser("record-preflight", help="Import sanitized evidence from the existing Claude Code preflight harness.")
    record.add_argument("--snapshot", type=Path, required=True)
    record.add_argument("--evidence", type=Path, required=True)
    record.add_argument("--output", type=Path, required=True)
    record.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            path = write_json(args.output, validate_snapshot(default_snapshot()), args.overwrite)
            print(json.dumps({"snapshot": str(path), "verifiedCapabilities": 0}, indent=2))
            return 0
        if args.command == "validate":
            snapshot = validate_snapshot(read_json(args.snapshot))
            verified = sum(1 for item in snapshot["capabilities"].values() if item["status"] == "passed")
            print(json.dumps({"valid": True, "snapshotId": snapshot["snapshotId"], "verifiedCapabilities": verified, "totalCapabilities": len(CAPABILITIES)}, indent=2))
            return 0
        snapshot = import_preflight(read_json(args.snapshot), read_json(args.evidence))
        path = write_json(args.output, snapshot, args.overwrite)
        verified = sum(1 for item in snapshot["capabilities"].values() if item["status"] == "passed")
        print(json.dumps({"snapshot": str(path), "verifiedCapabilities": verified, "totalCapabilities": len(CAPABILITIES), "authentication": "not_tested"}, indent=2))
        return 0
    except RuntimeEvidenceError as exc:
        print("runtime evidence error: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
