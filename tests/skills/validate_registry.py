#!/usr/bin/env python3
"""Validate that the distributable skill registry matches installed skill sources."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "registry" / "skills.json"
SKILLS_ROOT = ROOT / "skills"


def fail(message: str) -> None:
    raise SystemExit(f"skill registry validation failed: {message}")


def main() -> None:
    try:
        registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot read valid registry JSON: {error}")

    if not isinstance(registry, dict) or not registry:
        fail("registry must be a non-empty object")

    registered_paths: set[str] = set()
    for skill_id, relative_path in registry.items():
        if not re.fullmatch(r"[a-z0-9-]+", skill_id):
            fail(f"invalid skill ID: {skill_id}")
        if not isinstance(relative_path, str) or not relative_path.startswith("skills/"):
            fail(f"invalid skill path for {skill_id}: {relative_path!r}")
        if relative_path in registered_paths:
            fail(f"duplicate skill path: {relative_path}")
        registered_paths.add(relative_path)

        skill_dir = (ROOT / relative_path).resolve()
        if ROOT not in skill_dir.parents:
            fail(f"skill path escapes repository: {relative_path}")
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            fail(f"registered skill is missing SKILL.md: {relative_path}")

        content = skill_file.read_text(encoding="utf-8")
        frontmatter = re.match(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", content, re.DOTALL)
        if not frontmatter:
            fail(f"missing YAML frontmatter: {relative_path}")
        metadata = frontmatter.group(1)
        name = re.search(r"^name:\s*([a-z0-9-]+)\s*$", metadata, re.MULTILINE)
        description = re.search(r"^description:\s*(\S.*)$", metadata, re.MULTILINE)
        if not name or name.group(1) != skill_id:
            fail(f"frontmatter name does not match registry ID: {skill_id}")
        if not description:
            fail(f"frontmatter description is missing: {skill_id}")

    for skill_dir in SKILLS_ROOT.iterdir():
        if skill_dir.is_dir() and (skill_dir / "SKILL.md").is_file():
            if f"skills/{skill_dir.name}" not in registered_paths:
                fail(f"skill directory is not registered: {skill_dir.name}")

    print(f"Validated {len(registry)} registered skills and their SKILL.md frontmatter.")


if __name__ == "__main__":
    main()
