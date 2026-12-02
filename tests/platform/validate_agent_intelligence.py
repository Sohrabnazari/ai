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
SOURCE_FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "agent-research-sources.json"
PROFILE_FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "agent-profile.json"
CONTEXT_FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "context-package.json"
EXPECTED_REPOSITORIES = {
    "asgeirtj/system_prompts_leaks",
    "x1xhlol/system-prompts-and-models-of-ai-tools",
    "elder-plinius/CL4R1T4S",
    "Piebald-AI/claude-code-system-prompts",
    "Piebald-AI/tweakcc",
    "Leonxlnx/agentic-ai-prompt-research",
    "marckrenn/claude-code-changelog",
}
ROLES = {"advisor", "coordinator", "explorer", "implementer", "reviewer", "verifier", "knowledge-curator"}
ACCESS = {"read-only", "scoped-write", "verification-only", "orchestration-only"}


def fail(message: str) -> None:
    raise SystemExit(f"agent intelligence validation failed: {message}")


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot read valid JSON from {path.relative_to(ROOT)}: {error}")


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
        if not isinstance(source, dict) or not required.issubset(source):
            fail("source is missing required metadata fields")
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
        if source["priority"] not in {"high", "medium", "low"}:
            fail(f"invalid priority: {source['repository']}")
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


def validate_profile(profile: dict) -> None:
    required = {"schema_version", "agent_id", "version", "role", "description", "capabilities", "default_access", "provider_adapters"}
    if not required.issubset(profile):
        fail(f"agent profile missing fields: {sorted(required - set(profile))}")
    if profile["schema_version"] != "1.0.0" or not re.fullmatch(r"[a-z0-9-]+", profile["agent_id"]):
        fail("invalid agent profile schema version or ID")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", profile["version"]):
        fail("agent profile version must be semantic version X.Y.Z")
    if profile["role"] not in ROLES or profile["default_access"] not in ACCESS:
        fail("agent profile role or default access is invalid")
    if not isinstance(profile["provider_adapters"], list):
        fail("provider_adapters must be an array")
    for adapter in profile["provider_adapters"]:
        if adapter.get("status") not in {"supported", "partial", "experimental", "unsupported"}:
            fail("provider adapter status is invalid")
    if "model_route" in profile and profile["model_route"] == profile["role"]:
        fail("model route must not be used as the stable role identifier")


def validate_context_package(package: dict) -> None:
    required = {"schema_version", "package_id", "project_id", "agent_id", "task_ref", "scopes", "compiler_version", "created_at", "budget", "items", "omissions"}
    if not required.issubset(package):
        fail(f"context package missing fields: {sorted(required - set(package))}")
    if package["schema_version"] != "1.0.0":
        fail("unsupported context package schema version")
    scopes = set(package["scopes"])
    if not scopes or not scopes.issubset({"global", "project", "private"}):
        fail("context package scopes are invalid")
    budget = package["budget"]
    if budget.get("unit") != "tokens" or budget.get("used", 0) > budget.get("limit", -1):
        fail("context package token budget is invalid or exceeded")
    for item in package["items"]:
        if item.get("scope") not in scopes:
            fail(f"context item scope is not authorized by package: {item.get('source_id')}")
        if item.get("trust") not in {"untrusted", "reviewed", "verified"}:
            fail(f"context item trust state is invalid: {item.get('source_id')}")


def main() -> None:
    registry = read_json(SOURCES)
    source_schema = read_json(SOURCE_SCHEMA)
    profile_schema = read_json(PROFILE_SCHEMA)
    context_schema = read_json(CONTEXT_SCHEMA)
    source_fixture = read_json(SOURCE_FIXTURE)
    profile_fixture = read_json(PROFILE_FIXTURE)
    context_fixture = read_json(CONTEXT_FIXTURE)

    draft = "https://json-schema.org/draft/2020-12/schema"
    for name, schema in (("research source", source_schema), ("agent profile", profile_schema), ("context package", context_schema)):
        if schema.get("$schema") != draft or schema.get("type") != "object":
            fail(f"{name} schema must be a Draft 2020-12 object schema")
    if not {"agent_id", "role", "provider_adapters"}.issubset(profile_schema.get("properties", {})):
        fail("agent profile schema is missing core properties")
    if not {"project_id", "scopes", "budget", "items", "omissions"}.issubset(context_schema.get("properties", {})):
        fail("context package schema is missing scope/budget/provenance properties")

    validate_registry(registry, EXPECTED_REPOSITORIES)
    validate_registry(source_fixture)
    validate_profile(profile_fixture)
    validate_context_package(context_fixture)
    print(
        f"Validated {len(registry['sources'])} research sources, "
        "one agent profile fixture, one context package fixture, and three schema contracts."
    )


if __name__ == "__main__":
    main()
