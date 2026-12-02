#!/usr/bin/env python3
"""Validate orchestration candidate metadata and Phase 3 spike artifacts."""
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
    if data.get("schema_version") != "1.1.0" or schema.get("properties", {}).get("schema_version", {}).get("const") != "1.1.0":
        fail("unsupported registry/schema version")
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("schema must use JSON Schema Draft 2020-12")
    items = data.get("integrations")
    if not isinstance(items, list):
        fail("integrations must be an array")
    ids = [item.get("id") for item in items]
    if len(ids) != len(set(ids)) or set(ids) != EXPECTED:
        fail(f"expected exactly four unique candidates: {sorted(EXPECTED)}")
    for item in items:
        candidate = item.get("id")
        if item.get("category") not in CATEGORIES:
            fail(f"{candidate}: invalid category")
        if item.get("decision") not in DECISIONS:
            fail(f"{candidate}: invalid decision")
        if item.get("status") != "spike-prepared":
            fail(f"{candidate}: expected spike-prepared; do not imply runtime validation")
        if item.get("runtime_evidence") != "not-run":
            fail(f"{candidate}: runtime evidence must remain not-run until real execution")
        if not item.get("source_url", "").startswith("https://github.com/"):
            fail(f"{candidate}: missing upstream source")
        for field in ("license_status", "platform_boundary"):
            if not item.get(field):
                fail(f"{candidate}: missing {field}")
        for field in ("capabilities", "risks", "spike_artifacts"):
            if not isinstance(item.get(field), list) or not item[field]:
                fail(f"{candidate}: {field} must be a non-empty list")
        for artifact in item["spike_artifacts"]:
            if not (ROOT / artifact).is_file():
                fail(f"{candidate}: missing spike artifact {artifact}")
    if data.get("phase_progress") != {"total": 5, "complete": 2, "in_progress": 1, "planned": 2}:
        fail("phase progress must be 2 complete, 1 in progress, 2 planned")
    if data.get("spike_progress") != {"candidates": 4, "artifacts_prepared": 4, "upstream_validated": 0}:
        fail("spike progress must distinguish prepared artifacts from runtime validation")
    print("Validated 4 candidates; Phase 3 spike artifacts prepared for all 4; upstream runtime validations: 0.")
    

if __name__ == "__main__":
    main()
