#!/usr/bin/env python3
"""Validate distributable skill registry and static entrypoint contracts."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "registry" / "skills.json"
SKILLS_ROOT = ROOT / "skills"
MAX_SKILL_NAME_LENGTH = 64
MAX_DESCRIPTION_LENGTH = 1024
LONG_REFERENCE_LINE_LIMIT = 100
CONTENTS_HEADINGS = {"## contents", "## table of contents"}
# Claude picks a skill from its description alone; the body loads only after that choice.
# The description must therefore say when to use the skill, not only what it does.
TRIGGER_CLAUSE = re.compile(r"\bUse (when|whenever|for|before|after|during|on)\b")


def fail(message: str) -> None:
    raise SystemExit(f"skill registry validation failed: {message}")


def frontmatter_errors(skill_id: str, content: str) -> list[str]:
    """Return entrypoint metadata violations without exiting the process."""
    match = re.match(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", content, re.DOTALL)
    if not match:
        return ["missing YAML frontmatter"]

    metadata = match.group(1)
    name = re.search(r"^name:\s*([a-z0-9-]+)\s*$", metadata, re.MULTILINE)
    description = re.search(r"^description:\s*(\S.*)$", metadata, re.MULTILINE)
    errors: list[str] = []

    if not name or name.group(1) != skill_id:
        errors.append("frontmatter name does not match registry ID")
    elif len(name.group(1)) > MAX_SKILL_NAME_LENGTH:
        errors.append(f"frontmatter name exceeds {MAX_SKILL_NAME_LENGTH} characters")

    if not description:
        errors.append("frontmatter description is missing")
        return errors

    raw = description.group(1).strip()
    if raw[:1] in {">", "|"}:
        errors.append("frontmatter description uses a YAML block scalar; write it on one line")
        return errors
    quoted = len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'"
    text = raw[1:-1] if quoted else raw
    if not quoted and (": " in raw or " #" in raw):
        errors.append("frontmatter description has an unquoted ': ' or ' #', which breaks YAML; wrap it in double quotes")
    if len(text) > MAX_DESCRIPTION_LENGTH:
        errors.append(f"frontmatter description exceeds {MAX_DESCRIPTION_LENGTH} characters")
    if re.search(r"</?[A-Za-z][^>]*>", text):
        errors.append("frontmatter description contains an XML tag")
    if not TRIGGER_CLAUSE.search(text):
        errors.append("frontmatter description does not say when to use the skill (add a 'Use when ...' sentence)")

    return errors


def long_reference_errors(skill_dir: Path) -> list[str]:
    """Require a nearby contents heading for long reference documents."""
    reference_root = skill_dir / "references"
    if not reference_root.is_dir():
        return []

    errors: list[str] = []
    for path in sorted(reference_root.rglob("*.md")):
        lines = path.read_text(encoding="utf-8").splitlines()
        if len(lines) <= LONG_REFERENCE_LINE_LIMIT:
            continue
        heading_found = any(
            line.strip().lower() in CONTENTS_HEADINGS
            for line in lines[:20]
        )
        if not heading_found:
            errors.append(
                f"{path.relative_to(skill_dir)} exceeds {LONG_REFERENCE_LINE_LIMIT} lines "
                "without a contents heading in the first 20 lines"
            )
    return errors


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
        for error in frontmatter_errors(skill_id, content):
            fail(f"{relative_path}: {error}")
        for error in long_reference_errors(skill_dir):
            fail(f"{relative_path}: {error}")

    for skill_dir in SKILLS_ROOT.iterdir():
        if skill_dir.is_dir() and (skill_dir / "SKILL.md").is_file():
            if f"skills/{skill_dir.name}" not in registered_paths:
                fail(f"skill directory is not registered: {skill_dir.name}")

    print(
        f"Validated {len(registry)} registered skills, entrypoint metadata, "
        "and long-reference navigation."
    )


if __name__ == "__main__":
    main()
