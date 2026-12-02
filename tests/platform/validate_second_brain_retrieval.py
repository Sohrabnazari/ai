#!/usr/bin/env python3
"""Validate Second Brain Core retrieval contracts and synthetic evaluation fixtures."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "schemas"
CONFIG = ROOT / "registry" / "retrieval-config.json"
FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "retrieval-evaluation.json"
SCHEMA_FILES = ("retrieval-request.schema.json", "retrieval-result.schema.json", "retrieval-config.schema.json", "context-capsule.schema.json", "retrieval-evaluation.schema.json")

def fail(message: str) -> None:
    raise SystemExit(f"Second Brain retrieval validation failed: {message}")

def load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load {path.relative_to(ROOT)}: {error}")

def main() -> None:
    schemas = {name: load(SCHEMAS / name) for name in SCHEMA_FILES}
    for name, schema in schemas.items():
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema" or schema.get("type") != "object" or not schema.get("required"):
            fail(f"{name} must declare Draft 2020-12 and an object contract")
    config, fixture = load(CONFIG), load(FIXTURE)
    if config.get("version") != "v1" or config["lexical"]["provider"] != "postgresql_fts":
        fail("starter profile must use v1 and PostgreSQL full-text search")
    if config["vector"]["enabled"] and config["vector"]["provider"] == "none":
        fail("enabled vector search must declare a provider")
    if not config["vector"]["enabled"] and config["vector"]["candidate_limit"] != 0:
        fail("disabled vector search must use a zero candidate limit")
    if config["fusion"]["method"] != "reciprocal_rank_fusion":
        fail("fusion method must be reciprocal_rank_fusion")
    if config["context"]["default_token_budget"] > config["context"]["max_token_budget"]:
        fail("default token budget cannot exceed hard maximum")
    if fixture.get("dataset_version") != "synthetic-v1":
        fail("public evaluation fixture must remain explicitly synthetic")
    cases = fixture.get("cases")
    if not isinstance(cases, list) or len(cases) < 4:
        fail("evaluation fixture must contain at least four coverage cases")
    ids, observed = set(), " ".join(c.get("purpose", "").lower() for c in cases)
    for case in cases:
        cid = case.get("case_id")
        if not cid or cid in ids:
            fail(f"missing or duplicate evaluation case id: {cid}")
        ids.add(cid)
        if not case.get("query", "").strip() or not case.get("scope", {}).get("workspace_id"):
            fail(f"{cid} needs a query and explicit workspace")
        if "include_global" not in case["scope"] or not case.get("expected_relevant_ids"):
            fail(f"{cid} needs explicit scope and expected relevant IDs")
        if set(case.get("expected_relevant_ids", [])) & set(case.get("forbidden_ids", [])):
            fail(f"{cid} marks an item both relevant and forbidden")
    for phrase in ("project-only", "project-plus-global", "exact-identifier", "private"):
        if phrase not in observed:
            fail(f"fixture does not cover {phrase}")
    forbidden = {item for case in cases for item in case.get("forbidden_ids", [])}
    if not any("private" in item for item in forbidden) or not any("other-project" in item for item in forbidden):
        fail("fixture must include private and other-project forbidden records")
    print(f"Validated {len(SCHEMA_FILES)} retrieval schemas, v1 starter profile, and {len(cases)} synthetic evaluation cases.")

if __name__ == "__main__":
    main()
