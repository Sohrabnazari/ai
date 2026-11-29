#!/usr/bin/env python3
"""Validate the capability-pack registry and dependency contracts (stdlib only)."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(-[0-9A-Za-z.-]+)?$")
EXPECTED_PROVIDERS = {"claude", "codex", "cursor", "gemini", "grok"}


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"{path.relative_to(ROOT)}: {exc}")


def main() -> None:
    schema = read_json(ROOT / "schemas/pack.schema.json")
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("pack schema must use JSON Schema Draft 2020-12")

    registry = read_json(ROOT / "registry/packs.json")
    providers = read_json(ROOT / "registry/providers.json")
    skills = read_json(ROOT / "registry/skills.json")
    if not isinstance(registry, dict) or not registry:
        fail("registry/packs.json must be a non-empty object")

    provider_ids = set(providers)
    if provider_ids != EXPECTED_PROVIDERS:
        fail(f"provider registry mismatch: {sorted(provider_ids)}")

    manifests = {}
    for pack_id, relative_path in registry.items():
        if not PACK_ID.fullmatch(pack_id):
            fail(f"invalid pack id: {pack_id}")
        pack_dir = ROOT / relative_path
        if not pack_dir.is_dir() or pack_dir.parent != ROOT / "packs":
            fail(f"{pack_id}: registry path must point to a direct child of packs/")
        manifest_path = pack_dir / "manifest.json"
        if not manifest_path.is_file():
            fail(f"{pack_id}: missing manifest.json")
        data = read_json(manifest_path)

        required = {"id", "name", "version", "description", "dependencies", "providers", "install"}
        if set(data) - (required | {"readsFromFrontend"}) or not required <= set(data):
            fail(f"{pack_id}: manifest has missing or unexpected fields")
        if data["id"] != pack_id or not PACK_ID.fullmatch(data["id"]):
            fail(f"{pack_id}: manifest id must match registry key")
        if not SEMVER.fullmatch(data["version"]):
            fail(f"{pack_id}: invalid semantic version")
        if not isinstance(data["name"], str) or not data["name"].strip():
            fail(f"{pack_id}: name is required")
        if not isinstance(data["description"], str) or not data["description"].strip():
            fail(f"{pack_id}: description is required")
        if not isinstance(data["install"], str) or not data["install"].strip():
            fail(f"{pack_id}: install command is required")

        deps = data["dependencies"]
        if not isinstance(deps, dict) or set(deps) - {"core", "packs", "skills"} or "core" not in deps:
            fail(f"{pack_id}: dependencies must declare core and only known dependency types")
        if not SEMVER.fullmatch(deps["core"]):
            fail(f"{pack_id}: invalid core dependency version")
        for dep in deps.get("packs", []):
            if dep not in registry:
                fail(f"{pack_id}: unknown pack dependency {dep}")
        for skill in deps.get("skills", []):
            if skill not in skills:
                fail(f"{pack_id}: unknown skill dependency {skill}")
            skill_dir = ROOT / skills[skill]
            if not (skill_dir / "SKILL.md").is_file():
                fail(f"{pack_id}: skill {skill} has no SKILL.md")
        if len(set(deps.get("packs", []))) != len(deps.get("packs", [])):
            fail(f"{pack_id}: duplicate pack dependencies")
        if len(set(deps.get("skills", []))) != len(deps.get("skills", [])):
            fail(f"{pack_id}: duplicate skill dependencies")

        pack_providers = data["providers"]
        if not isinstance(pack_providers, list) or not pack_providers:
            fail(f"{pack_id}: providers must be a non-empty array")
        if len(set(pack_providers)) != len(pack_providers) or not set(pack_providers) <= provider_ids:
            fail(f"{pack_id}: providers must be unique registered provider IDs")

        if "readsFromFrontend" in data:
            if "frontend" not in deps.get("packs", []):
                fail(f"{pack_id}: readsFromFrontend requires frontend in dependencies.packs")
            frontend_dir = ROOT / registry["frontend"]
            for pattern in data["readsFromFrontend"]:
                if not list(frontend_dir.glob(pattern)):
                    fail(f"{pack_id}: frontend dependency path does not exist: {pattern}")

        manifests[pack_id] = data

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(pack_id: str) -> None:
        if pack_id in visiting:
            fail(f"pack dependency cycle detected at {pack_id}")
        if pack_id in visited:
            return
        visiting.add(pack_id)
        for dependency in manifests[pack_id]["dependencies"].get("packs", []):
            visit(dependency)
        visiting.remove(pack_id)
        visited.add(pack_id)

    for pack_id in manifests:
        visit(pack_id)

    if "production-engineering" in registry:
        prod = ROOT / registry["production-engineering"]
        if not (prod / "manifest.json").is_file():
            fail("production-engineering is registered without an implementation manifest")

    print(f"Validated {len(manifests)} capability packs: {', '.join(sorted(manifests))}")


if __name__ == "__main__":
    main()
