#!/usr/bin/env python3
"""Validate the language support matrix against registered skills and docs."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MATRIX = ROOT / "registry" / "language-support-matrix.json"
SCHEMA = ROOT / "schemas" / "language-support-matrix.schema.json"
SKILLS = ROOT / "registry" / "skills.json"
DOC = ROOT / "docs" / "application-technology-support-matrix.md"
TECH_MAP = ROOT / "docs" / "technology-capability-map.md"
ACTION_TAGS = ROOT / "docs" / "action-tag-driven-ai-os-composition.md"

MATURITY = {
    "documented",
    "skill_available",
    "reference_verified",
    "target_verified",
    "candidate",
    "not_implemented",
}
REQUIRED_SKILLS = (
    "python-engineering",
    "java-engineering",
    "csharp-engineering",
    "mobile-engineering",
    "data-ml-engineering",
    "devops-engineering",
    "polyglot-application-engineering",
)
CANDIDATE_IDS = ("kotlin", "rust", "ruby", "elixir")
ID_RE = re.compile(r"^[a-z][a-z0-9-]{2,63}$")


def fail(message: str) -> None:
    raise SystemExit(f"language support validation failed: {message}")


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot read {path.relative_to(ROOT)}: {error}")


def validate() -> None:
    schema = read_json(SCHEMA)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("language support schema must be Draft 2020-12")
    matrix = read_json(MATRIX)
    skills = read_json(SKILLS)
    if matrix.get("schema_version") != "1.0.0":
        fail("unsupported language support schema_version")
    profiles = matrix.get("profiles")
    if not isinstance(profiles, list) or not profiles:
        fail("profiles must be a non-empty array")

    seen: set[str] = set()
    referenced: set[str] = set()
    by_id: dict[str, dict] = {}
    for profile in profiles:
        required = {"id", "name", "maturity", "skills", "references", "gap", "roadmap_ids"}
        if not isinstance(profile, dict) or not required.issubset(profile):
            fail(f"profile missing fields: {sorted(required - set(profile or {}))}")
        profile_id = profile["id"]
        if not ID_RE.fullmatch(profile_id):
            fail(f"invalid profile id: {profile_id}")
        if profile_id in seen:
            fail(f"duplicate profile id: {profile_id}")
        seen.add(profile_id)
        by_id[profile_id] = profile
        maturity = profile["maturity"]
        if not isinstance(maturity, list) or not maturity or set(maturity) - MATURITY:
            fail(f"{profile_id}: invalid maturity")
        if len(maturity) != len(set(maturity)):
            fail(f"{profile_id}: duplicate maturity")
        if "candidate" in maturity and maturity != ["candidate"]:
            fail(f"{profile_id}: candidate cannot be combined with other maturity")
        if "target_verified" in maturity and not profile.get("target_evidence"):
            fail(f"{profile_id}: target_verified requires target_evidence")
        profile_skills = profile["skills"]
        if not isinstance(profile_skills, list):
            fail(f"{profile_id}: skills must be a list")
        if "candidate" in maturity and profile_skills:
            fail(f"{profile_id}: a candidate must not claim a skill")
        if "skill_available" in maturity and not profile_skills:
            fail(f"{profile_id}: skill_available requires a registered skill")
        for skill_id in profile_skills:
            if skill_id not in skills:
                fail(f"{profile_id}: unknown skill {skill_id}")
            if not (ROOT / skills[skill_id] / "SKILL.md").is_file():
                fail(f"{profile_id}: missing SKILL.md for {skill_id}")
            referenced.add(skill_id)
        if "reference_verified" in maturity and not profile["references"]:
            fail(f"{profile_id}: reference_verified requires a reference path")
        for relative in profile["references"]:
            if not (ROOT / relative).is_file():
                fail(f"{profile_id}: missing reference {relative}")
        if "W9" not in profile["roadmap_ids"]:
            fail(f"{profile_id}: language profiles are W9")

    missing = [skill_id for skill_id in REQUIRED_SKILLS if skill_id not in referenced]
    if missing:
        fail("matrix does not reference registered skills: " + ", ".join(missing))
    for profile_id in CANDIDATE_IDS:
        if profile_id not in by_id or by_id[profile_id]["maturity"] != ["candidate"]:
            fail(f"{profile_id} must stay an explicit candidate")
    for profile_id in ("csharp-dotnet", "swift-ios", "dart-flutter", "python", "java-jvm", "data-ml", "devops"):
        if "skill_available" not in by_id.get(profile_id, {}).get("maturity", []):
            fail(f"{profile_id} must record its registered skill")
    if "mobile-engineering" not in by_id["swift-ios"]["skills"] or "mobile-engineering" not in by_id["dart-flutter"]["skills"]:
        fail("Swift and Flutter both use mobile-engineering")
    if by_id["kotlin"]["skills"] or by_id["rust"]["skills"]:
        fail("Kotlin and Rust stay unskilled until a real project exists")

    doc = DOC.read_text(encoding="utf-8")
    tech = TECH_MAP.read_text(encoding="utf-8")
    actions = ACTION_TAGS.read_text(encoding="utf-8")
    for profile_id in seen:
        if f"`{profile_id}`" not in doc:
            fail(f"support matrix doc is missing `{profile_id}`")
    if "keep as candidates until there is demand" in doc:
        fail("support matrix still treats Python, Java and C# as one candidate bucket")
    for skill_id in ("csharp-engineering", "mobile-engineering", "data-ml-engineering", "devops-engineering"):
        if skill_id not in tech:
            fail(f"technology capability map is missing {skill_id}")
    if "C#/.NET, Rust, Ruby, Swift and other ecosystems remain candidate" in tech:
        fail("technology capability map still calls C# and Swift candidates")
    if "registry/language-support-matrix.json" not in actions:
        fail("action-tag guide must point at the language support registry")
    if "partial Python tooling" in actions:
        fail("action-tag guide still describes Python as partial tooling only")


def main() -> None:
    validate()
    count = len(json.loads(MATRIX.read_text(encoding="utf-8"))["profiles"])
    print(f"Validated {count} language support profiles against the skill registry and docs.")


if __name__ == "__main__":
    main()
