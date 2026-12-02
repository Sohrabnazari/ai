#!/usr/bin/env python3
"""Validate the reusable Second Brain workstation storage contract."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "schemas" / "second-brain-storage-config.schema.json"
EXAMPLE_PATH = ROOT / "examples" / "second-brain-storage-config.example.json"


def fail(message: str) -> None:
    raise SystemExit(f"Second Brain storage validation failed: {message}")


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load {path.relative_to(ROOT)}: {error}")


def validate(value, schema, path="$", root_schema=None):
    root_schema = root_schema or schema
    reference = schema.get("$ref")
    if reference:
        if not reference.startswith("#/$defs/"):
            raise ValueError(f"{path}: unsupported schema reference {reference}")
        target = root_schema
        for segment in reference[2:].split("/"):
            target = target[segment]
        return validate(value, target, path, root_schema)
    kind = schema.get("type")
    checks = {
        "object": lambda item: isinstance(item, dict),
        "array": lambda item: isinstance(item, list),
        "string": lambda item: isinstance(item, str),
        "boolean": lambda item: isinstance(item, bool),
    }
    if kind and not checks[kind](value):
        raise ValueError(f"{path}: expected {kind}")
    if "const" in schema and value != schema["const"]:
        raise ValueError(f"{path}: expected {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{path}: value {value!r} not in enum")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            raise ValueError(f"{path}: string is too short")
        if "pattern" in schema and not re.fullmatch(schema["pattern"], value):
            raise ValueError(f"{path}: pattern mismatch")
    if isinstance(value, list):
        if schema.get("uniqueItems") and len(value) != len(set(value)):
            raise ValueError(f"{path}: duplicate array entries")
        for index, item in enumerate(value):
            validate(item, schema.get("items", {}), f"{path}[{index}]", root_schema)
    if isinstance(value, dict):
        missing = set(schema.get("required", [])) - set(value)
        if missing:
            raise ValueError(f"{path}: missing {sorted(missing)}")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            extra = set(value) - set(properties)
            if extra:
                raise ValueError(f"{path}: unexpected properties {sorted(extra)}")
        for key, item in value.items():
            if key in properties:
                validate(item, properties[key], f"{path}.{key}", root_schema)
    for definition in schema.get("allOf", []):
        validate(value, definition, path, root_schema)


def is_within(child: str, parent: str) -> bool:
    return child == parent or child.startswith(parent.rstrip("/") + "/")


def main() -> None:
    schema = load(SCHEMA_PATH)
    example = load(EXAMPLE_PATH)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("schema must use JSON Schema Draft 2020-12")
    if schema.get("title") != "Second Brain Core workstation storage configuration":
        fail("unexpected schema title")

    try:
        validate(example, schema, root_schema=schema)
    except (ValueError, TypeError, KeyError) as error:
        fail(str(error))

    storage = example["storage"]
    hdd = storage["hdd"]
    ssd = storage["ssd"]
    mount = storage["mount"]
    if not is_within(hdd["root"], mount["point"]):
        fail("HDD root must be inside the configured mount point")
    if not is_within(hdd["originals"], hdd["root"]):
        fail("originals must be inside the HDD root")
    for key in ("metadata", "extracted", "indexes", "embeddings", "outbox", "cache", "postgres"):
        if not is_within(ssd[key], ssd["root"]):
            fail(f"SSD {key} path must be inside the SSD data root")
        if is_within(ssd[key], hdd["root"]):
            fail(f"SSD {key} must not be stored on the HDD")
    if not mount["require_exact_mount"] or not mount["verify_source_uuid"]:
        fail("mount identity checks must be mandatory")
    policies = example["policies"]
    required_true = ("originals_read_only_by_default", "refuse_unmounted_writes", "secret_scan_required", "encrypt_outbox")
    if any(policies[key] is not True for key in required_true):
        fail("mandatory storage security policy is disabled")
    if policies["allow_delete"] is not False or policies["cloud_upload_default"] != "deny":
        fail("destructive operations and cloud upload must default to deny")
    if example["cloud_ai"]["strategy"] != "multi_provider":
        fail("cloud AI strategy must remain provider-neutral and multi-provider")
    provider_ids = [provider["id"] for provider in example["cloud_ai"]["providers"]]
    if len(provider_ids) != len(set(provider_ids)):
        fail("provider IDs must be unique")

    # The preflight must verify mount identity and must not perform destructive setup.
    check_script = (ROOT / "examples" / "second-brain-storage-check.sh").read_text(encoding="utf-8")
    for marker in ("mountpoint -q", "findmnt", "ACTUAL_UUID", '== "ext4"', "readlink -f"):
        if marker not in check_script:
            fail(f"storage preflight is missing required guard: {marker}")
    lowered_script = check_script.lower()
    for forbidden in ("mkfs.", "wipefs", "rm -rf", "rsync --delete"):
        if forbidden in lowered_script:
            fail(f"storage preflight contains forbidden destructive command: {forbidden}")

    discover_script = (ROOT / "examples" / "second-brain-storage-discover.sh").read_text(encoding="utf-8")
    for marker in ("lsblk", "findmnt --target", "findmnt --mountpoint", "df -hT", "SHOW_UUID=false"):
        if marker not in discover_script:
            fail(f"storage discovery helper is missing required behavior: {marker}")
    for forbidden in ("mkfs.", "wipefs", "rm -rf", "rsync --delete", "sudo mount", "sudo umount"):
        if forbidden in discover_script.lower():
            fail(f"storage discovery helper contains a forbidden operation: {forbidden}")
    if "UUID visibility: redacted (default)" not in discover_script:
        fail("storage discovery must redact UUIDs by default")

    # Public examples must not encode a real host's home path, mount UUID, or credentials.
    serialized = json.dumps(example)
    if "/home/" in serialized or "/run/media/" in serialized or re.search(r"[0-9a-f]{8}-[0-9a-f-]{27,}", serialized):
        fail("example contains host-specific paths or a real-looking UUID")
    if re.search(r"(sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16})", serialized):
        fail("example contains a credential-like value")

    print("Validated workstation storage schema, example, SSD/HDD placement, mount guards, and cloud/security defaults.")


if __name__ == "__main__":
    main()
