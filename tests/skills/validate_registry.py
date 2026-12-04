#!/usr/bin/env python3
"""Validate that the distributable skill registry matches skill sources."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def fail(message: str) -> None:
    raise SystemExit(f"skill registry validation failed: {message}")


def validate_reference_docs(skill_id: str, skill_dir: Path) -> int:
    """Validate direct reference links and progressive-disclosure navigation."""
    skill_dir = skill_dir.resolve()
    skill_file = skill_dir / "SKILL.md"
    references_dir = skill_dir / "references"
    content = skill_file.read_text(encoding="utf-8")
    linked_references = set(re.findall(r"references/([A-Za-z0-9._/-]+\\.md)", content))
    if not references_dir.exists():
        if linked_references:
            fail(f"referenced file does not exist: {skill_id}/references/{sorted(linked_references)[0]}")
        return 0
    if not references_dir.is_dir():
        fail(f"references path is not a directory: {skill_id}")
    resolved_references = references_dir.resolve()
    if not resolved_references.is_relative_to(skill_dir):
        fail(f"references directory escapes skill package: {skill_id}")

    reference_files = sorted(references_dir.rglob("*.md"))
    for reference_file in reference_files:
        resolved_file = reference_file.resolve()
        if not resolved_file.is_relative_to(resolved_references):
            fail(f"reference file escapes references directory: {skill_id}/{reference_file.name}")
        relative = reference_file.relative_to(references_dir)
        if len(relative.parts) != 1:
            fail(f"nested reference Markdown is not supported; keep references one level deep: {skill_id}/{relative}")

    content = skill_file.read_text(encoding="utf-8")
    linked_references = set(re.findall(r"references/([A-Za-z0-9._/-]+\.md)", content))
    for relative in sorted(linked_references):
        if "/" in relative:
            fail(f"nested reference link is not supported: {skill_id}/references/{relative}")
        target = (references_dir / relative).resolve()
        if not target.is_relative_to(resolved_references):
            fail(f"reference link escapes skill package: {skill_id}/references/{relative}")
        if not target.is_file():
            fail(f"referenced file does not exist: {skill_id}/references/{relative}")

    for reference_file in reference_files:
        lines = reference_file.read_text(encoding="utf-8").splitlines()
        if len(lines) > 100:
            preview = "\n".join(lines[:30])
            has_contents = re.search(
                r"^#{1,3}\s+(?:contents|table of contents)\s*$",
                preview,
                re.IGNORECASE | re.MULTILINE,
            )
            if not has_contents:
                relative = reference_file.relative_to(skill_dir)
                fail(f"reference over 100 lines needs a contents heading near the top: {skill_id}/{relative}")

    return len(reference_files)


def validate_registry(root: Path = ROOT) -> tuple[int, int]:
    registry_path = root / "registry" / "skills.json"
    skills_root = root / "skills"
    try:
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot read valid registry JSON: {error}")

    if not isinstance(registry, dict) or not registry:
        fail("registry must be a non-empty object")

    registered_paths: set[str] = set()
    reference_count = 0
    for skill_id, relative_path in registry.items():
        if not isinstance(skill_id, str) or not re.fullmatch(r"[a-z0-9-]+", skill_id):
            fail(f"invalid skill ID: {skill_id}")
        if not isinstance(relative_path, str) or not relative_path.startswith("skills/"):
            fail(f"invalid skill path for {skill_id}: {relative_path!r}")
        if relative_path in registered_paths:
            fail(f"duplicate skill path: {relative_path}")
        registered_paths.add(relative_path)

        skill_dir = (root / relative_path).resolve()
        if not skill_dir.is_relative_to(root.resolve()):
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

        reference_count += validate_reference_docs(skill_id, skill_dir)

    for skill_dir in skills_root.iterdir():
        if skill_dir.is_dir() and (skill_dir / "SKILL.md").is_file():
            if f"skills/{skill_dir.name}" not in registered_paths:
                fail(f"skill directory is not registered: {skill_dir.name}")

    return len(registry), reference_count


def main() -> None:
    skill_count, reference_count = validate_registry()
    print(
        f"Validated {skill_count} registered skills, their SKILL.md frontmatter, "
        f"and {reference_count} reference Markdown files."
    )


if __name__ == "__main__":
    main()
