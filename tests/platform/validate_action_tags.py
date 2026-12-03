#!/usr/bin/env python3
"""Validate the action-tag catalog against the real packs and skills, using only the standard library."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def fail(message: str) -> None:
    raise SystemExit(f"action tag validation failed: {message}")


def main() -> None:
    catalog = json.loads((ROOT / "registry/action-tags.json").read_text(encoding="utf-8"))
    schema = json.loads((ROOT / "schemas/action-tag-catalog.schema.json").read_text(encoding="utf-8"))
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("schema must use JSON Schema Draft 2020-12")
    unknown = set(catalog) - set(schema["properties"])
    if unknown:
        fail(f"unexpected top-level keys {sorted(unknown)}")
    packs = json.loads((ROOT / "registry/packs.json").read_text(encoding="utf-8"))
    seen = set()
    for tag in catalog["tags"]:
        missing = set(schema["properties"]["tags"]["items"]["required"]) - set(tag)
        if missing:
            fail(f"{tag.get('id')}: missing {sorted(missing)}")
        if tag["id"] in seen:
            fail(f"duplicate tag {tag['id']}")
        seen.add(tag["id"])
        for pack in tag["packs"]:
            if pack not in packs:
                fail(f"{tag['id']}: unknown pack {pack}")
        for skill in tag["skills"]:
            if not (ROOT / "skills" / skill / "SKILL.md").is_file():
                fail(f"{tag['id']}: unknown skill {skill}")
        if tag["status"] == "available" and (not tag["packs"] or tag["gaps"]):
            fail(f"{tag['id']}: available tags need packs and no open gaps")
        if tag["status"] != "available" and not tag["gaps"]:
            fail(f"{tag['id']}: {tag['status']} tags must list their gaps")
    for language in catalog["languages"]:
        if language["status"] == "supported":
            for path in language["evidence"]:
                if not (ROOT / path).exists():
                    fail(f"{language['id']}: evidence path missing {path}")
        elif language["evidence"]:
            fail(f"{language['id']}: planned languages must not claim evidence")
    print(f"Validated {len(catalog['tags'])} action tags and {len(catalog['languages'])} language entries against packs and skills.")


if __name__ == "__main__":
    main()
