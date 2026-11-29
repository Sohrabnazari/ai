#!/usr/bin/env python3
"""Collect a redacted, read-only H0 host inventory without reading credentials."""
from __future__ import annotations
import argparse, json, os, platform, re, shutil, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

VERSION = "1.0.0"
TIMEOUT = 3
SAFE_MOUNTS = {"/", "/boot", "/boot/efi", "/var", "/srv", "/opt", "/mnt", "/workspace", "/home"}
PROBES = {
    "claude": ("claude", ["claude", "--version"]),
    "codex": ("codex", ["codex", "--version"]),
    # The generic "agent" alias is ambiguous; it may point to another provider.
    "cursor": ("cursor-agent", ["cursor-agent", "--version"]),
    "gemini": ("gemini", ["gemini", "--version"]),
    "grok": ("grok", ["grok", "--version"]),
}
ENV_ALLOWLIST = ("PATH", "LANG", "LC_ALL", "SYSTEMROOT", "WINDIR")

def minimal_env() -> dict[str, str]:
    return {key: os.environ[key] for key in ENV_ALLOWLIST if key in os.environ}

def redact(value: str) -> str:
    value = re.sub(r"(?i)(token|secret|password|api[_-]?key)\s*[:=]\s*\S+", r"\1=[REDACTED]", value)
    value = re.sub(r"https?://\S+", "[URL REDACTED]", value)
    value = re.sub(r"[/\\](?:home|Users)[/\\][^ ]+", "[USER PATH REDACTED]", value)
    return value[:120]

def run_probe(argv: list[str]) -> tuple[int | None, str]:
    try:
        result = subprocess.run(argv, check=False, capture_output=True, text=True,
                                timeout=TIMEOUT, env=minimal_env())
    except (FileNotFoundError, PermissionError, subprocess.TimeoutExpired, OSError):
        return None, ""
    lines = (result.stdout or result.stderr or "").splitlines()
    return result.returncode, redact(lines[0]) if lines else ""

def os_details() -> tuple[str, str]:
    values: dict[str, str] = {}
    try:
        for line in Path("/etc/os-release").read_text(encoding="utf-8").splitlines():
            if "=" in line:
                key, value = line.split("=", 1)
                if key in {"PRETTY_NAME", "ID", "VERSION_ID"}:
                    values[key] = value.strip().strip('"').strip("'")
    except OSError:
        pass
    return (values.get("PRETTY_NAME") or values.get("ID") or platform.system() or "unknown")[:120], values.get("VERSION_ID", "unknown")[:40]

def memory_bytes() -> int | None:
    try:
        for line in Path("/proc/meminfo").read_text(encoding="ascii").splitlines():
            if line.startswith("MemTotal:"):
                return int(line.split()[1]) * 1024
    except (OSError, ValueError, IndexError):
        pass
    return None

def storage_inventory() -> list[dict[str, Any]]:
    filesystems: dict[str, str] = {"/": "unknown"}
    try:
        for line in Path("/proc/mounts").read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) >= 3:
                mount = parts[1].replace("\\040", " ")
                if mount in SAFE_MOUNTS:
                    filesystems[mount] = parts[2]
    except OSError:
        pass
    result = []
    for mount, filesystem in sorted(filesystems.items()):
        try:
            usage = shutil.disk_usage(mount)
        except OSError:
            continue
        result.append({"mount_point": mount, "filesystem": filesystem[:40],
                       "total_bytes": usage.total, "available_bytes": usage.free})
    return result

def docker_inventory() -> dict[str, Any]:
    if not shutil.which("docker"):
        return {"available": False, "cli_version": None, "server_version": None, "status": "not_installed"}
    code, cli = run_probe(["docker", "--version"])
    if code != 0:
        return {"available": True, "cli_version": None, "server_version": None, "status": "cli_unavailable"}
    server_code, server = run_probe(["docker", "info", "--format", "{{.ServerVersion}}"])
    if server_code == 0 and server:
        return {"available": True, "cli_version": cli or None, "server_version": server, "status": "available"}
    return {"available": True, "cli_version": cli or None, "server_version": None, "status": "daemon_unavailable"}

def provider_inventory() -> dict[str, dict[str, Any]]:
    result = {}
    for provider, (executable, command) in PROBES.items():
        if not shutil.which(executable):
            result[provider] = {"available": False, "version": None, "status": "not_installed"}
            continue
        code, version = run_probe(command)
        result[provider] = {"available": True, "version": version or None,
                            "status": "version_detected" if code == 0 and version else "version_unavailable"}
    return result

def collect_inventory() -> dict[str, Any]:
    name, version = os_details()
    return {
        "schema_version": "1.0.0",
        "collected_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "collector": {"name": "h0-inventory", "version": VERSION},
        "system": {"os_name": name, "os_version": version, "kernel": platform.release()[:120] or "unknown",
                   "architecture": platform.machine()[:40] or "unknown", "logical_cpu_count": os.cpu_count(),
                   "physical_memory_bytes": memory_bytes()},
        "storage": storage_inventory(),
        "container_runtime": docker_inventory(),
        "provider_clis": provider_inventory(),
        "collection_boundary": {"read_only": True, "credentials_read": False, "environment_dumped": False,
                                "network_requests_made": False, "provider_tasks_executed": False,
                                "worker_isolation_tests_executed": False},
    }

def write_exclusive(path: Path, payload: str) -> None:
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
        stream.write(payload + "\n")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="create a new JSON file with owner-only permissions")
    args = parser.parse_args()
    payload = json.dumps(collect_inventory(), indent=2, sort_keys=True)
    if args.output:
        try:
            write_exclusive(args.output, payload)
        except FileExistsError:
            parser.error(f"refusing to overwrite existing file: {args.output}")
        except OSError as error:
            parser.error(f"cannot write output file: {error}")
    else:
        print(payload)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
