#!/usr/bin/env python3
"""Validate provider manifests and referenced example files using only Python stdlib."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
EXPECTED = {"claude", "codex", "cursor", "gemini", "grok"}
# Always-loaded instruction files. Claude Code's memory docs advise under 200 lines per CLAUDE.md;
# longer files cost context in every session and lower adherence. Move detail to path-scoped rules or skills.
MAX_INSTRUCTION_LINES = 200
INSTRUCTION_GLOBS = (
    "CLAUDE.md",
    "core/instructions/AGENTS.md",
    "providers/*/instructions/*.md",
    "packs/*/CLAUDE*.md",
    ".claude/rules/**/*.md",
)


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def load_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"{path.relative_to(ROOT)}: {exc}")
    if not isinstance(value, dict):
        fail(f"{path.relative_to(ROOT)} must contain a JSON object")
    return value


def validate_manifest(path: Path) -> str:
    data = load_json(path)
    provider_id = path.parent.name
    required = {"id", "name", "version", "instruction", "projectConfiguration",
                "capabilities", "limitations", "verification", "documentation"}
    if set(data) != required:
        fail(f"{path.relative_to(ROOT)} has missing or unexpected top-level keys")
    if provider_id not in EXPECTED or data["id"] != provider_id:
        fail(f"{path.relative_to(ROOT)} id does not match a supported provider")
    if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(-[0-9A-Za-z.-]+)?", data["version"]):
        fail(f"{path.relative_to(ROOT)} has invalid semver version")
    instruction = data["instruction"]
    if set(instruction) != {"nativeFile", "sharedFile", "bridge", "example"}:
        fail(f"{path.relative_to(ROOT)} instruction fields are invalid")
    if instruction["bridge"] not in {"native-discovery", "import", "settings-context-file"}:
        fail(f"{path.relative_to(ROOT)} has unsupported instruction bridge")
    config = data["projectConfiguration"]
    if set(config) != {"directory", "files", "policy"}:
        fail(f"{path.relative_to(ROOT)} projectConfiguration fields are invalid")
    if config["policy"] not in {"review-before-install", "opt-in-trusted-project", "create-if-missing", "merge-json", "opt-in"}:
        fail(f"{path.relative_to(ROOT)} has unsupported install policy")
    for field in ("capabilities", "limitations", "verification", "documentation"):
        if not isinstance(data[field], list):
            fail(f"{path.relative_to(ROOT)} {field} must be an array")
    if not data["verification"] or not data["documentation"]:
        fail(f"{path.relative_to(ROOT)} needs verification steps and documentation links")
    for url in data["documentation"]:
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.netloc:
            fail(f"{path.relative_to(ROOT)} has invalid documentation URL: {url}")
    example = instruction["example"]
    if example is not None and not (path.parent / example).is_file():
        fail(f"{path.relative_to(ROOT)} example file does not exist: {example}")
    return provider_id


def validate_instruction_sizes() -> int:
    checked = 0
    for pattern in INSTRUCTION_GLOBS:
        for path in sorted(ROOT.glob(pattern)):
            lines = len(path.read_text(encoding="utf-8").splitlines())
            if lines > MAX_INSTRUCTION_LINES:
                fail(f"{path.relative_to(ROOT)} has {lines} lines; keep always-loaded instructions "
                     f"under {MAX_INSTRUCTION_LINES} (move detail to path-scoped rules or a skill)")
            checked += 1
    return checked


def main() -> None:
    schema = load_json(ROOT / "schemas" / "provider.schema.json")
    manifests = sorted((ROOT / "providers").glob("*/manifest.json"))
    found = {validate_manifest(path) for path in manifests}
    if found != EXPECTED:
        fail(f"provider set mismatch: expected {sorted(EXPECTED)}, found {sorted(found)}")
    if not schema.get("$schema", "").endswith("/draft/2020-12/schema"):
        fail("provider schema must use JSON Schema Draft 2020-12")
    sized = validate_instruction_sizes()
    print(f"Validated {len(found)} provider manifests: {', '.join(sorted(found))}")
    print(f"Validated {sized} instruction files are under {MAX_INSTRUCTION_LINES} lines")


if __name__ == "__main__":
    main()
