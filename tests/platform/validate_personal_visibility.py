#!/usr/bin/env python3
"""Validate the Personal Visibility OS reusable pack and privacy boundaries."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK_ID = "personal-visibility-os"

def fail(message: str) -> None:
    raise SystemExit(f"personal visibility validation failed: {message}")

def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as error:
        fail(f"{path.relative_to(ROOT)}: {error}")

def main() -> None:
    packs = load(ROOT / "registry" / "packs.json")
    skills = load(ROOT / "registry" / "skills.json")
    if packs.get(PACK_ID) != f"packs/{PACK_ID}":
        fail("pack is not registered at its canonical path")
    if skills.get(PACK_ID) != f"skills/{PACK_ID}":
        fail("skill is not registered at its canonical path")
    folder = ROOT / packs[PACK_ID]
    manifest = load(folder / "manifest.json")
    if manifest.get("id") != PACK_ID:
        fail("manifest ID mismatch")
    if PACK_ID not in manifest.get("dependencies", {}).get("skills", []):
        fail("pack must declare its matching skill dependency")
    destinations = set()
    for mapping in manifest.get("files", []):
        source = folder / mapping["source"]
        if not source.is_file():
            fail(f"missing pack source: {mapping['source']}")
        destination = mapping["destination"]
        if not destination.startswith(f".ai/vendor/packs/{PACK_ID}/"):
            fail(f"unsafe install destination: {destination}")
        if destination in destinations:
            fail(f"duplicate destination: {destination}")
        destinations.add(destination)
    if not (ROOT / skills[PACK_ID] / "SKILL.md").is_file():
        fail("registered skill has no SKILL.md")
    schemas = sorted((folder / "schemas").glob("*.schema.json"))
    if len(schemas) != 5:
        fail("expected five JSON schemas")
    for schema_path in schemas:
        schema = load(schema_path)
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            fail(f"wrong JSON Schema draft: {schema_path.name}")
    profile = load(folder / "templates" / "identity-profile.example.json")
    if profile["privacy"]["default_visibility"] != "private":
        fail("example profile must default to private")
    if profile["privacy"]["journal_private_by_default"] is not True:
        fail("journal must be private by default")
    if profile["privacy"]["public_profile_approved"] is not False:
        fail("public profile must require approval")
    required_agents = {
        "identity-steward.md", "brand-strategist.md", "content-editor.md",
        "career-opportunity-analyst.md", "relationship-researcher.md",
        "community-discovery.md", "privacy-reviewer.md",
    }
    actual_agents = {path.name for path in (folder / "agents").glob("*.md")}
    if not required_agents <= actual_agents:
        fail(f"missing agents: {sorted(required_agents - actual_agents)}")
    workflows = "\n".join(path.read_text(encoding="utf-8") for path in (folder / "workflows").glob("*.md")).lower()
    for safeguard in ("approval", "source", "privacy"):
        if safeguard not in workflows:
            fail(f"workflow contract missing safeguard: {safeguard}")
    print(f"Validated {PACK_ID}: {len(manifest['files'])} install mappings, {len(schemas)} schemas, {len(actual_agents)} agents.")

if __name__ == "__main__":
    main()
