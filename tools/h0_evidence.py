#!/usr/bin/env python3
"""Validate and summarize redacted H0 provider/worker evidence bundles.

This tool reads only explicitly supplied JSON evidence files. It never launches
provider CLIs, reads credentials, accesses account stores, or makes network calls.
"""
from __future__ import annotations

import argparse
import json
import hashlib
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "h0-spike-evidence.schema.json"
sys.path.insert(0, str(ROOT / "tests" / "platform"))
from validate_contracts import validate as validate_json_schema  # noqa: E402

PROVIDER_GATE = {
    "read_only_exploration",
    "bounded_file_edit",
    "denied_action",
    "structured_output",
    "cancellation",
    "timeout",
    "credential_isolation",
}
WORKER_IMAGE_DIGEST = re.compile(r"^.+@sha256:[0-9a-f]{64}$")
SHA256_REFERENCE = re.compile(r"^sha256:[0-9a-f]{64}$")
WORKER_GATE = {
    "non_root_identity",
    "no_docker_socket",
    "no_host_home",
    "workspace_boundary",
    "read_only_base",
    "resource_limits",
    "network_egress",
    "worktree_lifecycle",
    "artifact_capture",
    "crash_recovery",
}
SECRET_PATTERNS = (
    re.compile(r"(?i)\b(?:sk-[a-z0-9_-]{16,}|gh[pousr]_[a-z0-9]{20,}|xox[baprs]-[a-z0-9-]{10,})\b"),
    re.compile(r"(?i)\bBearer\s+[a-z0-9._~+/=-]{12,}"),
    re.compile(r"(?i)\b(?:api[_-]?key|access[_-]?token|refresh[_-]?token|password|secret)\s*[:=]\s*[^\s,;]+"),
    re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"),
    re.compile(r"(?i)(?:/home/[^/\s]+|/Users/[^/\s]+|[A-Z]:\\Users\\[^\\\s]+)"),
    re.compile(r"(?i)\b(?:ANTHROPIC_API_KEY|OPENAI_API_KEY|GEMINI_API_KEY|XAI_API_KEY|CURSOR_API_KEY|GITHUB_TOKEN|GH_TOKEN)\s*=\s*[^\s]+"),
)


class EvidenceError(ValueError):
    """An evidence bundle is invalid or fails a requested gate."""


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise EvidenceError(f"{path.name}: cannot read valid JSON ({error})") from error


def _walk_strings(value: Any, path: str = "$"):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from _walk_strings(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _walk_strings(child, f"{path}[{index}]")
    elif isinstance(value, str):
        yield path, value


def _check_redaction(record: dict[str, Any], source: str) -> None:
    for field_path, value in _walk_strings(record):
        for pattern in SECRET_PATTERNS:
            if pattern.search(value):
                raise EvidenceError(f"{source}:{field_path}: possible secret, account identity, or private path; redact it")
    for reference in record.get("evidence_refs", []):
        if reference.startswith(("file://", "/", "~/" , "\\\\")):
            raise EvidenceError(f"{source}: evidence_refs must use opaque IDs or content hashes, not local paths")


def validate_record(record: Any, schema: dict[str, Any], source: str) -> dict[str, Any]:
    if not isinstance(record, dict):
        raise EvidenceError(f"{source}: each evidence record must be a JSON object")
    try:
        validate_json_schema(record, schema, "$")
    except (ValueError, TypeError, KeyError, OverflowError) as error:
        raise EvidenceError(f"{source}: schema validation failed ({error})") from error

    try:
        observed = datetime.fromisoformat(record["observed_at"].replace("Z", "+00:00"))
    except (TypeError, ValueError) as error:
        raise EvidenceError(f"{source}: observed_at must be ISO-8601 date-time") from error
    if observed.tzinfo is None:
        raise EvidenceError(f"{source}: observed_at must include a timezone")

    status = record["status"]
    if status == "passed":
        if record.get("exit_code") != 0 or not record.get("evidence_refs"):
            raise EvidenceError(f"{source}: passed evidence requires exit_code 0 and at least one evidence_ref")
        if record["provider_version"] in {"NOT_RUN", "UNKNOWN", "TBD"}:
            raise EvidenceError(f"{source}: passed evidence requires an observed provider/runtime version")
        environment = record["environment"]
        if environment["os"] in {"NOT_RUN", "UNKNOWN", "TBD"} or environment["architecture"] in {"NOT_RUN", "UNKNOWN", "TBD"}:
            raise EvidenceError(f"{source}: passed evidence requires observed OS and architecture")
        if record["provider"] == "docker-worker":
            worker_environment = record["environment"]
            if worker_environment.get("runtime_version") in {None, "", "NOT_RUN", "UNKNOWN", "TBD"}:
                raise EvidenceError(f"{source}: passed worker evidence requires an observed container runtime version")
            image_digest = worker_environment.get("worker_image_digest")
            if not isinstance(image_digest, str) or not WORKER_IMAGE_DIGEST.fullmatch(image_digest):
                raise EvidenceError(f"{source}: passed worker evidence requires a name@sha256:<64 lowercase hex> image reference")
            references = record.get("evidence_refs", [])
            if not any(item.startswith("artifact:") for item in references) or not any(item.startswith("sha256:") for item in references):
                raise EvidenceError(f"{source}: passed worker evidence requires a local artifact reference and SHA-256 digest")
    elif status == "failed":
        if not record.get("evidence_refs") and not record.get("notes"):
            raise EvidenceError(f"{source}: failed evidence requires a reference or diagnostic notes")
    elif status in {"blocked", "not_supported"} and not record.get("notes"):
        raise EvidenceError(f"{source}: {status} evidence requires a reason in notes")
    elif status == "not_run":
        if record.get("evidence_refs") or "exit_code" in record:
            raise EvidenceError(f"{source}: not_run records cannot contain execution evidence or an exit code")

    _check_redaction(record, source)
    return record


def collect_files(files: list[str] | None, input_dir: str | None) -> list[Path]:
    if bool(files) == bool(input_dir):
        raise EvidenceError("provide exactly one of --files or --input-dir")
    if files:
        paths = [Path(item).expanduser() for item in files]
    else:
        directory = Path(input_dir).expanduser()  # type: ignore[arg-type]
        if directory.is_symlink() or not directory.is_dir():
            raise EvidenceError(f"input directory must be a real directory, not a symlink: {directory}")
        paths = sorted(directory.glob("*.json"))
    if not paths:
        raise EvidenceError("no JSON evidence files were found")
    for path in paths:
        if path.is_symlink() or not path.is_file():
            raise EvidenceError(f"evidence input must be a regular non-symlink file: {path.name}")
    return paths


def validate_artifact_references(record: dict[str, Any], source_path: Path) -> None:
    artifact_digests: set[str] = set()
    hash_references = []
    for reference in record.get("evidence_refs", []):
        if reference.startswith("sha256:"):
            if not SHA256_REFERENCE.fullmatch(reference):
                raise EvidenceError(f"{source_path.name}: malformed SHA-256 evidence reference")
            hash_references.append(reference)
        elif reference.startswith("artifact:"):
            relative_text = reference[len("artifact:"):]
            relative = Path(relative_text)
            if not relative_text or relative.is_absolute() or ".." in relative.parts:
                raise EvidenceError(f"{source_path.name}: artifact reference must stay inside the evidence directory")
            candidate = source_path.parent / relative
            current = source_path.parent
            for part in relative.parts:
                current = current / part
                if current.is_symlink():
                    raise EvidenceError(f"{source_path.name}: artifact references cannot traverse symlinks")
            try:
                resolved = candidate.resolve(strict=True)
            except OSError as error:
                raise EvidenceError(f"{source_path.name}: referenced artifact is missing") from error
            if not resolved.is_relative_to(source_path.parent.resolve()) or not resolved.is_file():
                raise EvidenceError(f"{source_path.name}: referenced artifact must be a regular file inside the evidence directory")
            try:
                raw = resolved.read_bytes()
                text_value = raw.decode("utf-8")
            except (OSError, UnicodeDecodeError) as error:
                raise EvidenceError(f"{source_path.name}: referenced artifact must be readable UTF-8") from error
            for pattern in SECRET_PATTERNS:
                if pattern.search(text_value):
                    raise EvidenceError(f"{source_path.name}: referenced artifact contains a possible secret or private identity")
            artifact_digests.add("sha256:" + hashlib.sha256(raw).hexdigest())

    if hash_references and artifact_digests and any(item not in artifact_digests for item in hash_references):
        raise EvidenceError(f"{source_path.name}: SHA-256 reference does not match a referenced local artifact")


def group_identity(record: dict[str, Any]) -> tuple[Any, ...]:
    environment = record["environment"]
    return (
        record["provider"],
        record["provider_version"],
        environment["os"],
        environment["architecture"],
        environment.get("runtime_version"),
        environment.get("worker_image_digest"),
    )


def build_report(records: list[dict[str, Any]]) -> dict[str, Any]:
    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        groups[group_identity(record)].append(record)

    providers: list[dict[str, Any]] = []
    provider_gate_passed = False
    worker_gate_passed = False
    for (provider, version, os_name, architecture, runtime_version, image_digest), items in sorted(groups.items(), key=lambda item: tuple(str(part or "") for part in item[0])):
        statuses = Counter(item["status"] for item in items)
        passed = {item["scenario"] for item in items if item["status"] == "passed"}
        required = WORKER_GATE if provider == "docker-worker" else PROVIDER_GATE
        missing = sorted(required - passed)
        gate_passed = not missing
        if provider == "docker-worker":
            worker_gate_passed = worker_gate_passed or gate_passed
        else:
            provider_gate_passed = provider_gate_passed or gate_passed
        providers.append({
            "provider": provider,
            "version": version,
            "os": os_name,
            "architecture": architecture,
            "runtime_version": runtime_version,
            "worker_image_digest": image_digest,
            "records": len(items),
            "status_counts": dict(sorted(statuses.items())),
            "passed_scenarios": sorted(passed),
            "missing_gate_scenarios": missing,
            "minimum_gate_passed": gate_passed,
        })

    return {
        "schema_version": "1.0.0",
        "record_count": len(records),
        "provider_groups": providers,
        "gates": {
            "at_least_one_provider_minimum_gate": provider_gate_passed,
            "complete_worker_isolation_gate": worker_gate_passed,
        },
        "note": "A passing evidence bundle validates recorded evidence only; it is not a security certification or production approval.",
    }


def validate_bundle(paths: list[Path], require_provider_gate: bool = False,
                    require_worker_gate: bool = False) -> dict[str, Any]:
    schema = load_json(SCHEMA_PATH)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        raise EvidenceError("H0 evidence schema must use JSON Schema Draft 2020-12")

    records: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    for path in paths:
        record = validate_record(load_json(path), schema, path.name)
        validate_artifact_references(record, path)
        identity = group_identity(record) + (record["scenario"],)
        if identity in seen:
            raise EvidenceError(
                f"{path.name}: duplicate scenario {identity[-1]} for {identity[0]} {identity[1]}"
            )
        seen.add(identity)
        records.append(record)

    report = build_report(records)
    if require_provider_gate and not report["gates"]["at_least_one_provider_minimum_gate"]:
        raise EvidenceError("no provider/version has passed every H0-01 minimum-gate scenario")
    if require_worker_gate and not report["gates"]["complete_worker_isolation_gate"]:
        raise EvidenceError("no docker-worker version has passed every H0-02 isolation scenario")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate redacted Remote AI Hub H0 evidence.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("validate", "report"):
        sub = subparsers.add_parser(command)
        source = sub.add_mutually_exclusive_group(required=True)
        source.add_argument("--files", nargs="+", help="Explicit JSON evidence files")
        source.add_argument("--input-dir", help="Directory containing one JSON evidence record per file")
        if command == "validate":
            sub.add_argument("--require-provider-gate", action="store_true")
            sub.add_argument("--require-worker-gate", action="store_true")
    args = parser.parse_args()
    try:
        paths = collect_files(args.files, args.input_dir)
        report = validate_bundle(
            paths,
            getattr(args, "require_provider_gate", False),
            getattr(args, "require_worker_gate", False),
        )
    except EvidenceError as error:
        print(f"H0 evidence validation failed: {error}", file=sys.stderr)
        return 1

    if args.command == "report":
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(f"Validated {report['record_count']} redacted H0 evidence records.")
        print(json.dumps(report["gates"], sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
