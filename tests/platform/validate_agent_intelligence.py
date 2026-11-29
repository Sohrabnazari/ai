#!/usr/bin/env python3
"""Validate Agent Intelligence research metadata and provider-independent contracts."""

from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / "registry" / "agent-research-sources.json"
SOURCE_SCHEMA = ROOT / "schemas" / "agent-research-source.schema.json"
PROFILE_SCHEMA = ROOT / "schemas" / "agent-profile.schema.json"
CONTEXT_SCHEMA = ROOT / "schemas" / "context-package.schema.json"
FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "agent-research-sources.json"
EXPECTED_REPOSITORIES = {
    "asgeirtj/system_prompts_leaks",
    "x1xhlol/system-prompts-and-models-of-ai-tools",
    "elder-plinius/CL4R1T4S",
    "Piebald-AI/claude-code-system-prompts",
    "Piebald-AI/tweakcc",
    "Leonxlnx/agentic-ai-prompt-research",
    "marckrenn/claude-code-changelog",
}


def fail(message: str) -> None:
    raise SystemExit(f"agent intelligence validation failed: {message}")


def validate_registry(document: dict, expected: set[str] | None = None) -> None:
    if document.get("schema_version") != "1.0.0":
        fail("unsupported research registry schema_version")
    sources = document.get("sources")
    if not isinstance(sources, list) or not sources:
        fail("sources must be a non-empty array")
    ids: set[str] = set()
    repositories: set[str] = set()
    for source in sources:
        required = {
            "id", "repository", "url", "category", "priority", "research_use",
            "trust", "review_state", "license_status", "intake_mode", "runtime_dependency",
        }
        if not required.issubset(source):
            fail(f"source is missing fields: {sorted(required - set(source))}")
        if not re.fullmatch(r"[a-z0-9-]+", source["id"]):
            fail(f"invalid source id: {source['id']}")
        if source["id"] in ids:
            fail(f"duplicate source id: {source['id']}")
        ids.add(source["id"])
        if source["repository"] in repositories:
            fail(f"duplicate repository: {source['repository']}")
        repositories.add(source["repository"])
        parsed = urlparse(source["url"])
        if parsed.scheme != "https" or parsed.netloc != "github.com":
            fail(f"source URL must be an HTTPS GitHub URL: {source['url']}")
        if source["trust"] != "untrusted":
            fail(f"new research source must remain untrusted: {source['repository']}")
        if source["review_state"] != "unreviewed":
            fail(f"initial source registry must not claim review: {source['repository']}")
        if source["license_status"] not in {"unknown", "verified", "restricted", "not_applicable"}:
            fail(f"invalid license status: {source['repository']}")
        if source["runtime_dependency"] is not False:
            fail(f"research sources cannot become runtime dependencies: {source['repository']}")
        if source["intake_mode"] not in {"metadata-only", "manual-experiment-only"}:
            fail(f"invalid intake mode: {source['repository']}")
    if expected is not None and repositories != expected:
        fail(f"repository set mismatch: expected {sorted(expected)}, got {sorted(repositories)}")


def main() -> None:
    registry = json.loads(SOURCES.read_text(encoding="utf-8"))
    schema = json.loads(SOURCE_SCHEMA.read_text(encoding="utf-8"))
    profile_schema = json.loads(PROFILE_SCHEMA.read_text(encoding="utf-8"))
    context_schema = json.loads(CONTEXT_SCHEMA.read_text(encoding="utf-8"))
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))

    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("research source schema must use JSON Schema Draft 2020-12")
    for name, document in (("agent profile", profile_schema), ("context package", context_schema)):
        if document.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            fail(f"{name} schema must use JSON Schema Draft 2020-12")
    validate_registry(registry, EXPECTED_REPOSITORIES)
    validate_registry(fixture)
    print(f"Validated {len(registry['sources'])} research sources and agent profile/context package schema contracts.")


if __name__ == "__main__":
    main()
