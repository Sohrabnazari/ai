#!/usr/bin/env python3
"""Run an explicitly opted-in, disposable Docker worker-isolation smoke test.

This is a narrow configuration/smoke probe, not a container escape or hostile-code
security test. Run only on a disposable test host with a locally available,
digest-pinned image. The tool never pulls images or invokes a shell on the host.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

VERSION = "1.0.0"
TIMEOUT = 20
IMAGE_REF = re.compile(r"^.+@sha256:[0-9a-f]{64}$")
ENV_ALLOWLIST = ("PATH", "HOME", "LANG", "LC_ALL", "SYSTEMROOT", "WINDIR")
SMOKE_SCRIPT = r"""
set -eu
test "$(id -u)" -ne 0
grep -Eq '^NoNewPrivs:[[:space:]]+1$' /proc/self/status
grep -Eq '^CapEff:[[:space:]]+0+$' /proc/self/status
for s in /var/run/docker* /run/docker*; do test ! -S "$s"; done
if touch /h0-rootfs-write-probe 2>/dev/null; then
  rm -f /h0-rootfs-write-probe
  exit 41
fi
printf 'h0-worker-probe-ok\n' > /workspace/probe.txt
test -s /workspace/probe.txt
printf 'h0-worker-probe-ok\n'
"""


class ProbeError(RuntimeError):
    pass


def minimal_env() -> dict[str, str]:
    """Use only the local Docker daemon; never inherit remote contexts or TLS endpoints."""
    context = os.environ.get("DOCKER_CONTEXT")
    if context not in (None, "", "default"):
        raise ProbeError("custom Docker contexts are disabled; select the local default context")
    host = os.environ.get("DOCKER_HOST")
    if host and not host.startswith("unix://"):
        raise ProbeError("remote Docker hosts are disabled; only a local Unix socket is allowed")

    env = {key: os.environ[key] for key in ENV_ALLOWLIST if key in os.environ}
    if host:
        env["DOCKER_HOST"] = host
    else:
        # Override any currentContext stored in the user's Docker config.
        env["DOCKER_CONTEXT"] = "default"
    return env


def validate_image_ref(image: str) -> None:
    if not IMAGE_REF.fullmatch(image):
        raise ProbeError("image must be pinned by an immutable sha256 digest")
    if any(ch.isspace() for ch in image):
        raise ProbeError("invalid image reference")


def run_docker(args: list[str], timeout: int = TIMEOUT) -> subprocess.CompletedProcess[str]:
    docker = shutil.which("docker")
    if not docker:
        raise ProbeError("Docker CLI is not installed or not on PATH")
    try:
        result = subprocess.run(
            [docker, *args], check=False, capture_output=True, text=True,
            timeout=timeout, env=minimal_env(),
        )
    except subprocess.TimeoutExpired as error:
        raise ProbeError("Docker command timed out") from error
    except OSError as error:
        raise ProbeError("Docker command could not be started") from error
    if result.returncode != 0:
        # Never surface raw stderr: Docker errors can contain private paths/context.
        raise ProbeError(f"Docker command failed (exit {result.returncode})")
    return result


def inspect_image(image: str) -> str:
    result = run_docker(["image", "inspect", "--format", "{{.Id}}", image])
    image_id = result.stdout.strip()
    if not image_id.startswith("sha256:"):
        raise ProbeError("Docker did not return an immutable local image ID")
    return image_id


def build_create_args(image: str, workspace: Path, uid: int, gid: int, name: str) -> list[str]:
    return [
        "create", "--name", name,
        "--network", "none",
        "--read-only",
        "--user", f"{uid}:{gid}",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges:true",
        "--pids-limit", "64",
        "--memory", "256m",
        "--cpus", "1",
        "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=32m",
        "--mount", f"type=bind,source={workspace},target=/workspace",
        "--entrypoint", "sh",
        image, "-c", SMOKE_SCRIPT,
    ]


def inspect_container(container_id: str, workspace: Path) -> dict[str, Any]:
    result = run_docker(["inspect", container_id])
    try:
        payload = json.loads(result.stdout)
        item = payload[0]
        host = item["HostConfig"]
        mounts = item["Mounts"]
    except (ValueError, KeyError, IndexError, TypeError) as error:
        raise ProbeError("Docker inspect returned an unexpected response") from error

    mount_targets = {mount.get("Destination") for mount in mounts}
    bind_mounts = [mount for mount in mounts if mount.get("Type") == "bind"]
    checks = {
        "network_none": host.get("NetworkMode") == "none",
        "read_only_root": host.get("ReadonlyRootfs") is True,
        "non_root_user": item.get("Config", {}).get("User") not in ("", "0", "0:0"),
        "all_capabilities_dropped": "ALL" in (host.get("CapDrop") or []),
        "no_new_privileges": "no-new-privileges:true" in (host.get("SecurityOpt") or []),
        "pids_limited": host.get("PidsLimit") == 64,
        "memory_limited": host.get("Memory") == 256 * 1024 * 1024,
        "cpu_limited": host.get("NanoCpus") == 1_000_000_000,
        "only_workspace_bind": len(bind_mounts) == 1
            and bind_mounts[0].get("Destination") == "/workspace"
            and Path(bind_mounts[0].get("Source", "")).resolve() == workspace.resolve()
            and bind_mounts[0].get("RW") is True,
        "no_docker_socket_mount": not any(
            "docker.sock" in str(mount.get("Source", "")) or
            "docker.sock" in str(mount.get("Destination", ""))
            for mount in mounts
        ),
        "no_host_home_mount": not any(
            mount.get("Destination") in ("/home", "/root") or
            str(mount.get("Source", "")).startswith(str(Path.home()))
            for mount in mounts
        ),
        "workspace_only_bind_target": "/workspace" in mount_targets and mount_targets <= {"/workspace", "/tmp"},
    }
    if not all(checks.values()):
        failed = sorted(key for key, value in checks.items() if not value)
        raise ProbeError("worker isolation configuration check failed: " + ", ".join(failed))
    return checks


def evidence_record(scenario: str, status: str, docker_version: str,
                    image: str, exit_code: int, notes: str) -> dict[str, Any]:
    return {
        "provider": "docker-worker",
        "provider_version": docker_version,
        "environment": {
            "os": platform.system(),
            "architecture": platform.machine() or "unknown",
            "runtime_version": docker_version,
            "worker_image_digest": image,
        },
        "scenario": scenario,
        "status": status,
        "command": "docker create <digest-pinned-image> [restricted-worker-flags]",
        "exit_code": exit_code,
        "evidence_refs": [],
        "notes": notes,
        "observed_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
    }


def write_evidence(directory: Path, records: list[dict[str, Any]],
                   artifact_payload: dict[str, Any]) -> list[str]:
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    if directory.is_symlink() or not directory.is_dir():
        raise ProbeError("evidence path must be a real directory")
    artifact_dir = directory / "artifacts"
    artifact_dir.mkdir(mode=0o700, exist_ok=True)
    if artifact_dir.is_symlink() or not artifact_dir.is_dir():
        raise ProbeError("artifact path must be a real directory")
    artifact_path = artifact_dir / "worker-smoke-artifact.json"
    if not any(record["scenario"] == "artifact_capture" for record in records):
        records.append(evidence_record(
            "artifact_capture", "passed", artifact_payload.get("docker_server_version") or records[0]["provider_version"],
            artifact_payload.get("worker_image_ref") or records[0]["environment"]["worker_image_digest"], 0,
            "Captured a redacted smoke summary and bounded container/workspace output in the referenced mode-0600 artifact.",
        ))
    record_paths = [directory / f"{record['scenario']}.json" for record in records]
    all_paths = [artifact_path, *record_paths]
    if any(path.exists() or path.is_symlink() for path in all_paths):
        raise ProbeError("refusing to overwrite existing evidence or artifact files")

    import hashlib
    artifact_bytes = (json.dumps(artifact_payload, indent=2, sort_keys=True) + "\n").encode("utf-8")
    artifact_digest = hashlib.sha256(artifact_bytes).hexdigest()
    for record in records:
        if record["status"] == "passed":
            record["evidence_refs"] = [
                "artifact:artifacts/worker-smoke-artifact.json",
                "sha256:" + artifact_digest,
            ]

    created: list[Path] = []
    payloads = [(artifact_path, artifact_bytes)]
    payloads.extend(
        (record_path, (json.dumps(record, indent=2, sort_keys=True) + "\n").encode("utf-8"))
        for record_path, record in zip(record_paths, records)
    )
    try:
        for path, content in payloads:
            descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            created.append(path)
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(content)
    except OSError as error:
        for path in created:
            try:
                path.unlink()
            except OSError:
                pass
        raise ProbeError("could not write evidence files") from error
    return [str(path) for path in record_paths] + [str(artifact_path)]


def run_smoke(image: str) -> tuple[list[dict[str, Any]], dict[str, bool], dict[str, Any]]:
    validate_image_ref(image)
    if not hasattr(os, "getuid") or os.getuid() == 0:
        raise ProbeError("run as a non-root host user; rootless Docker or an isolated test account is recommended")
    docker_version = run_docker(["version", "--format", "{{.Server.Version}}"]).stdout.strip()
    if not docker_version:
        raise ProbeError("Docker daemon version is unavailable")
    inspect_image(image)  # image must already exist locally; no pull is attempted

    uid, gid = os.getuid(), os.getgid()
    container_name = "h0-worker-probe-" + uuid.uuid4().hex[:12]
    records: list[dict[str, Any]] = []
    checks: dict[str, bool] = {}
    with tempfile.TemporaryDirectory(prefix="h0-worker-probe-") as temp:
        workspace = Path(temp) / "workspace"
        workspace.mkdir(mode=0o700)
        (workspace / "input.txt").write_text("synthetic-worker-fixture\n", encoding="utf-8")
        create = run_docker(build_create_args(image, workspace, uid, gid, container_name))
        container_id = create.stdout.strip()
        if not container_id:
            raise ProbeError("Docker did not return a container ID")
        started = False
        try:
            checks = inspect_container(container_id, workspace)
            start_result = run_docker(["start", "--attach", container_id], timeout=60)
            started = True
            output = (workspace / "probe.txt").read_text(encoding="utf-8")
            if output != "h0-worker-probe-ok\n" or start_result.stdout != "h0-worker-probe-ok\n":
                raise ProbeError("worker could not write the declared workspace mount")
        finally:
            # Cleanup only the uniquely named container created by this invocation.
            run_docker(["rm", "--force", container_id])
        scenarios = [
            ("non_root_identity", "Container ran with the current non-root host UID/GID."),
            ("no_docker_socket", "Docker inspect found no Docker socket mount; container also checked the conventional socket path."),
            ("no_host_home", "Only the declared synthetic workspace bind mount was present; no host home was mounted."),
            ("read_only_base", "Container verified that its root filesystem rejected a write."),
        ]
        for scenario, note in scenarios:
            records.append(evidence_record(scenario, "passed", docker_version, image, 0, note))
        # These configuration observations are not full adversarial/runtime gates.
        records.append(evidence_record(
            "workspace_boundary", "not_supported", docker_version, image, 0,
            "Only the declared mount targets and workspace write were checked; adversarial path traversal and symlink boundary tests remain unrun.",
        ))
        records.append(evidence_record(
            "resource_limits", "not_supported", docker_version, image, 0,
            "PID, memory, and CPU limits were inspected, but disk/wall-clock enforcement and resource-exhaustion tests remain unrun.",
        ))
        # NetworkMode=none is verified, but this narrow smoke does not attempt
        # arbitrary destinations or prove host-level egress policy.
        records.append(evidence_record(
            "network_egress", "not_supported", docker_version, image, 0,
            "NetworkMode=none was confirmed. No external destination was contacted; host-level egress policy and bypass testing remain separate H0 evidence.",
        ))
        if not started:
            raise ProbeError("worker container did not complete")
    artifact_payload = {
        "schema_version": "1.0.0",
        "docker_server_version": docker_version,
        "worker_image_ref": image,
        "configuration_checks": checks,
        "container_stdout": start_result.stdout,
        "workspace_probe": output,
        "limitations": [
            "not a container escape test",
            "not a host egress bypass test",
            "resource exhaustion not stress-tested",
        ],
    }
    return records, checks, artifact_payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    doctor = sub.add_parser("doctor", help="check Docker daemon and local digest-pinned image availability")
    doctor.add_argument("--image", required=True, help="local image reference pinned as name@sha256:<64 hex>")
    smoke = sub.add_parser("smoke", help="run a restricted disposable worker container")
    smoke.add_argument("--image", required=True, help="local image reference pinned as name@sha256:<64 hex>")
    smoke.add_argument("--confirm-disposable-host", action="store_true",
                       help="required acknowledgement that this is a disposable test host")
    smoke.add_argument("--evidence-dir", type=Path, help="write one redacted H0 evidence JSON file per scenario")
    args = parser.parse_args()

    try:
        validate_image_ref(args.image)
        if args.command == "doctor":
            version = run_docker(["version", "--format", "{{.Server.Version}}"]).stdout.strip()
            image_id = inspect_image(args.image)
            print(json.dumps({"docker_server_version": version, "local_image_id": image_id,
                              "image_ref_digest_pinned": True, "image_pull_attempted": False}, indent=2))
            return 0
        if not args.confirm_disposable_host:
            raise ProbeError("smoke requires --confirm-disposable-host")
        records, checks, artifact_payload = run_smoke(args.image)
        evidence_paths = write_evidence(args.evidence_dir, records, artifact_payload) if args.evidence_dir else []
        print(json.dumps({"status": "completed", "configuration_checks": checks,
                          "scenario_statuses": {r["scenario"]: r["status"] for r in records},
                          "evidence_files": evidence_paths,
                          "limitations": ["not a container escape test", "not a host egress bypass test",
                                          "resource exhaustion not stress-tested"]}, indent=2))
        return 0
    except ProbeError as error:
        print(json.dumps({"status": "blocked_or_failed", "reason": str(error)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
