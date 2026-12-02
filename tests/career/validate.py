#!/usr/bin/env python3
"""Validate Career Intelligence schemas, fixtures, pack registration, and privacy-safe templates."""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "schemas"
FIXTURES = ROOT / "tests" / "career" / "fixtures"


def fail(message: str) -> None:
    raise SystemExit(f"career contract validation failed: {message}")


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load {path.relative_to(ROOT)}: {error}")


def validate(value, schema, path="$"):
    expected = schema.get("type")
    if expected:
        allowed = expected if isinstance(expected, list) else [expected]
        checks = {
            "object": lambda x: isinstance(x, dict),
            "array": lambda x: isinstance(x, list),
            "string": lambda x: isinstance(x, str),
            "integer": lambda x: isinstance(x, int) and not isinstance(x, bool),
            "number": lambda x: isinstance(x, (int, float)) and not isinstance(x, bool),
            "boolean": lambda x: isinstance(x, bool),
            "null": lambda x: x is None,
        }
        if not any(kind in checks and checks[kind](value) for kind in allowed):
            fail(f"{path}: expected {allowed}")
    if "const" in schema and value != schema["const"]:
        fail(f"{path}: expected constant {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        fail(f"{path}: value {value!r} is not allowed")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", float("inf")):
            fail(f"{path}: string length outside bounds")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            fail(f"{path}: pattern mismatch")
        if schema.get("format") == "date":
            date.fromisoformat(value)
        elif schema.get("format") == "date-time":
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        elif schema.get("format") == "uri":
            parsed = urlparse(value)
            if not parsed.scheme or not parsed.netloc:
                fail(f"{path}: invalid URI")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if value < schema.get("minimum", float("-inf")) or value > schema.get("maximum", float("inf")):
            fail(f"{path}: number outside bounds")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            fail(f"{path}: too few items")
        if schema.get("uniqueItems") and len({json.dumps(item, sort_keys=True) for item in value}) != len(value):
            fail(f"{path}: duplicate items")
        if "items" in schema:
            for index, item in enumerate(value):
                validate(item, schema["items"], f"{path}[{index}]")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                fail(f"{path}: missing {key}")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            extra = set(value) - set(properties)
            if extra:
                fail(f"{path}: unexpected keys {sorted(extra)}")
        for key, item in value.items():
            if key in properties:
                validate(item, properties[key], f"{path}.{key}")


def main():
    schema_files = [
        "career-profile.schema.json",
        "career-achievement.schema.json",
        "career-opportunity.schema.json",
        "career-application.schema.json",
        "career-record-envelope.schema.json",
        "career-resume-variant.schema.json",
    ]
    schemas = {}
    for filename in schema_files:
        schema = load(SCHEMAS / filename)
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            fail(f"{filename}: wrong JSON Schema draft")
        schemas[filename] = schema

    templates = ROOT / "packs/career-intelligence/templates"
    fixtures = [
        (templates / "career-profile.template.json", "career-profile.schema.json"),
        (templates / "application-record.template.json", "career-application.schema.json"),
        (templates / "resume-variant.template.json", "career-resume-variant.schema.json"),
        (FIXTURES / "career-achievement.json", "career-achievement.schema.json"),
        (FIXTURES / "career-opportunity.json", "career-opportunity.schema.json"),
        (FIXTURES / "career-record-envelope.json", "career-record-envelope.schema.json"),
        (FIXTURES / "career-resume-variant.json", "career-resume-variant.schema.json"),
    ]
    for path, schema_name in fixtures:
        validate(load(path), schemas[schema_name], path.name)

    packs = load(ROOT / "registry/packs.json")
    skills = load(ROOT / "registry/skills.json")
    if packs.get("career-intelligence") != "packs/career-intelligence":
        fail("career-intelligence pack is not registered")
    if skills.get("career-intelligence") != "skills/career-intelligence":
        fail("career-intelligence skill is not registered")

    pack_root = ROOT / packs["career-intelligence"]
    manifest = load(pack_root / "manifest.json")
    if manifest.get("id") != "career-intelligence" or "career-intelligence" not in manifest.get("dependencies", {}).get("skills", []):
        fail("career-intelligence manifest is inconsistent")
    skill_path = ROOT / skills["career-intelligence"] / "SKILL.md"
    if not skill_path.is_file() or "name: career-intelligence" not in skill_path.read_text(encoding="utf-8"):
        fail("career-intelligence skill file is missing or misnamed")
    for mapping in manifest.get("files", []):
        source = Path(mapping["source"])
        if source.is_absolute() or ".." in source.parts or not (pack_root / source).is_file():
            fail(f"unsafe or missing pack source: {mapping['source']}")
        destination = Path(mapping["destination"])
        if destination.is_absolute() or ".." in destination.parts or not str(destination).startswith(".ai/vendor/"):
            fail(f"unsafe pack destination: {mapping['destination']}")

    record_schema = schemas["career-record-envelope.schema.json"]
    if record_schema["properties"]["scope"].get("const") != "private" or record_schema["properties"]["sensitivity"].get("const") != "restricted":
        fail("career record schema must enforce private scope and restricted sensitivity")
    if "private_owner_id" not in record_schema.get("required", []):
        fail("career record schema must require private owner binding")
    taxonomy = load(ROOT / "registry/knowledge-taxonomy.json")
    brain_schema = load(SCHEMAS / "knowledge-item.schema.json")
    for career_type in ("career_profile", "career_achievement", "career_resume_variant", "career_interview_story"):
        if career_type not in taxonomy.get("types", []) or career_type not in brain_schema["properties"]["type"]["enum"]:
            fail(f"career knowledge type is missing from Brain taxonomy: {career_type}")

    envelope = load(FIXTURES / "career-record-envelope.json")
    resume = load(FIXTURES / "career-resume-variant.json")
    if envelope["scope"] != "private" or envelope["sensitivity"] != "restricted" or not envelope.get("private_owner_id"):
        fail("career record envelope must be private, restricted, and owner-bound")
    if any(not claim.get("evidence_refs") for claim in resume["claims"]):
        fail("every resume claim must reference evidence")
    if any(claim.get("review_state") == "approved" and not claim.get("evidence_refs") for claim in resume["claims"]):
        fail("approved resume claims require evidence")

    print("Validated 6 Career Intelligence schemas, 7 fixtures/templates, private scope and owner invariants, Brain taxonomy mapping, evidence-linked resume claims, pack registration, and skill registration.")


if __name__ == "__main__":
    main()
