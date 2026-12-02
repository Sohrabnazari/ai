#!/usr/bin/env python3
"""Validate the agent-orchestration candidate registry using only the standard library."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "registry" / "agent-orchestration-integrations.json"
SCHEMA = ROOT / "schemas" / "agent-orchestration-integrations.schema.json"
EXPECTED = {"loop-engineering", "open-swe", "agent-squad", "ruflo"}
DECISIONS = {"adopt-patterns", "prototype", "evaluate-selectively", "sandbox-only"}
CATEGORIES = {"continuous-operations", "coding-execution", "intent-routing", "agent-harness"}


def fail(message: str) -> None:
    raise SystemExit(f"agent orchestration registry validation failed: {message}")


def main() -> None:
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    if data.get("schema_version") != "1.0.0":
        fail("unsupported registry version")
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("schema must use JSON Schema Draft 2020-12")
    items = data.get("integrations")
    if not isinstance(items, list):
        fail("integrations must be an array")
    ids = [item.get("id") for item in items]
    if len(ids) != len(set(ids)) or set(ids) != EXPECTED:
        fail(f"expected exactly four unique candidates: {sorted(EXPECTED)}")
    for item in items:
        if item.get("category") not in CATEGORIES:
            fail(f"{item.get('id')}: invalid category")
        if item.get("decision") not in DECISIONS:
            fail(f"{item.get('id')}: invalid decision")
        if item.get("status") != "evaluated":
            fail(f"{item.get('id')}: runtime spike has not been run")
        if not item.get("source_url", "").startswith("https://github.com/"):
            fail(f"{item.get('id')}: missing upstream source")
        for field in ("license_status", "platform_boundary"):
            if not item.get(field):
                fail(f"{item.get('id')}: missing {field}")
        for field in ("capabilities", "risks"):
            if not isinstance(item.get(field), list) or not item[field]:
                fail(f"{item.get('id')}: {field} must be a non-empty list")
    if data.get("phase_progress") != {"total": 5, "complete": 2, "planned": 3}:
        fail("phase progress must match the five-phase roadmap")
    print("Validated 4 orchestration candidates and 5 roadmap phases (2 complete, 3 planned).")


if __name__ == "__main__":
    main()
