#!/usr/bin/env python3
"""Validate the machine-readable platform roadmap using only the standard library."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROADMAP_PATH = ROOT / "registry" / "platform-roadmap.json"
SCHEMA_PATH = ROOT / "schemas" / "platform-roadmap.schema.json"
ALLOWED_STATES = {"merged", "draft_pr", "planned", "blocked", "in_progress", "complete"}


def fail(message: str) -> None:
    raise SystemExit(f"platform roadmap validation failed: {message}")


def main() -> None:
    roadmap = json.loads(ROADMAP_PATH.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

    if roadmap.get("schema_version") != "1.0.0":
        fail("unsupported schema_version")
    if roadmap.get("repository") != "Sohrabnazari/ai":
        fail("repository must identify this template repository")
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("schema must use JSON Schema Draft 2020-12")

    items: dict[str, dict] = {}
    for track in roadmap.get("tracks", []):
        if not re.fullmatch(r"[a-z0-9-]+", track.get("id", "")):
            fail(f"invalid track id: {track.get('id')}")
        for item in track.get("items", []):
            item_id = item.get("id", "")
            if not re.fullmatch(r"[A-Z][0-9]+", item_id):
                fail(f"invalid milestone id: {item_id}")
            if item_id in items:
                fail(f"duplicate milestone id: {item_id}")
            if item.get("state") not in ALLOWED_STATES:
                fail(f"invalid state for {item_id}: {item.get('state')}")
            items[item_id] = item

    if not items:
        fail("roadmap must contain milestones")

    universal_track = next(
        (track for track in roadmap["tracks"] if track["id"] == "universal-ai-platform"),
        None,
    )
    expected_universal_ids = {"U1", "U2", "U3", "U4", "U5", "U6", "U7", "U8"}
    actual_universal_ids = {item["id"] for item in universal_track["items"]} if universal_track else set()
    if actual_universal_ids != expected_universal_ids:
        fail(f"universal platform track must contain U1-U8; found {sorted(actual_universal_ids)}")

    for item_id, item in items.items():
        for dependency in item.get("depends_on", []):
            if dependency not in items:
                fail(f"{item_id} depends on unknown milestone {dependency}")

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(item_id: str) -> None:
        if item_id in visiting:
            fail(f"dependency cycle includes {item_id}")
        if item_id in visited:
            return
        visiting.add(item_id)
        for dependency in items[item_id].get("depends_on", []):
            visit(dependency)
        visiting.remove(item_id)
        visited.add(item_id)

    for item_id in items:
        visit(item_id)

    actual_counts = {
        state: sum(1 for item in items.values() if item["state"] == state)
        for state in ("merged", "draft_pr", "in_progress", "planned", "complete")
    }
    if roadmap.get("state_counts") != actual_counts:
        fail(f"state_counts mismatch: expected {actual_counts}, got {roadmap.get('state_counts')}")

    print(
        f"Validated {len(items)} roadmap milestones across {len(roadmap['tracks'])} tracks "
        f"(merged={actual_counts['merged']}, draft_pr={actual_counts['draft_pr']}, "
        f"planned={actual_counts['planned']})."
    )


if __name__ == "__main__":
    main()
