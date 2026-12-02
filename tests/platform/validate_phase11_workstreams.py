#!/usr/bin/env python3
"""Validate the Phase 11 cross-PR workstream reconciliation registry."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "registry" / "phase-11-workstreams.json"
SCHEMA = ROOT / "schemas" / "phase-11-workstreams.schema.json"


def fail(message: str) -> None:
    raise SystemExit(f"Phase 11 workstream validation failed: {message}")


def main() -> None:
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    if data.get("schema_version") != "1.0.0":
        fail("unsupported registry schema version")
    if data.get("repository") != "Sohrabnazari/ai":
        fail("unexpected repository")
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("schema must declare Draft 2020-12")
    boundary = data.get("repository_boundary", {})
    if boundary.get("runtime_implemented_here") is not False:
        fail("this repository must not claim to implement the AI Hub runtime")

    workstreams = data.get("workstreams", [])
    by_id: dict[str, dict] = {}
    seen_prs: set[int] = set()
    seen_heads: set[str] = set()

    for item in workstreams:
        workstream_id = item.get("id", "")
        if not re.fullmatch(r"[a-z0-9-]+", workstream_id):
            fail(f"invalid workstream id: {workstream_id}")
        if workstream_id in by_id:
            fail(f"duplicate workstream id: {workstream_id}")
        pr = item.get("pr")
        if not isinstance(pr, int) or pr < 1 or pr in seen_prs:
            fail(f"invalid or duplicate PR reference: {pr}")
        if item.get("snapshot_state") not in {
            "open_draft", "open_ready", "closed", "merged", "unknown"
        }:
            fail(f"invalid snapshot state for {workstream_id}")
        head = item.get("head", "")
        if not head or head in seen_heads:
            fail(f"missing or duplicate head branch for {workstream_id}")
        if len(item.get("milestones", [])) != len(set(item.get("milestones", []))):
            fail(f"duplicate local milestone in {workstream_id}")
        by_id[workstream_id] = item
        seen_prs.add(pr)
        seen_heads.add(head)

    for workstream_id, item in by_id.items():
        for dependency in item.get("depends_on", []):
            if dependency not in by_id:
                fail(f"{workstream_id} depends on unknown workstream {dependency}")

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(workstream_id: str) -> None:
        if workstream_id in visiting:
            fail(f"dependency cycle includes {workstream_id}")
        if workstream_id in visited:
            return
        visiting.add(workstream_id)
        for dependency in by_id[workstream_id].get("depends_on", []):
            visit(dependency)
        visiting.remove(workstream_id)
        visited.add(workstream_id)

    for workstream_id in by_id:
        visit(workstream_id)

    for group in data.get("overlap_groups", []):
        for workstream_id in group.get("workstreams", []):
            if workstream_id not in by_id:
                fail(f"overlap group {group.get('id')} references unknown {workstream_id}")
            if by_id[workstream_id].get("overlap_group") != group.get("id"):
                fail(f"overlap group mismatch for {workstream_id}")

    action_ids = [item.get("id") for item in data.get("next_actions", [])]
    if not action_ids or len(action_ids) != len(set(action_ids)):
        fail("next_actions must have unique IDs")
    if data.get("progress_semantics", {}).get("open_draft_prs_are_merged") is not False:
        fail("draft PR work must never be counted as merged")

    print(
        f"Validated {len(by_id)} workstreams, {len(seen_prs)} PR references, "
        f"{len(data.get('overlap_groups', []))} overlap groups, and "
        f"{len(action_ids)} next actions."
    )


if __name__ == "__main__":
    main()
