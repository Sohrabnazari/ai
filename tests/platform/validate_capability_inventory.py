#!/usr/bin/env python3
"""Validate the capability inventory and the pack catalog document."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INVENTORY = ROOT / "registry" / "capability-inventory.json"
INVENTORY_DOC = ROOT / "docs" / "capability-inventory.md"
PACKS = ROOT / "registry" / "packs.json"
PACK_DOC = ROOT / "packs" / "README.md"
STATUSES = {"complete", "partial", "missing"}
AREAS = {"brain-ingestion", "agent-workflows", "multi-language", "documentation"}
DISPOSITIONS = {"recorded", "proposal"}


def fail(message: str) -> None:
    raise SystemExit(f"capability inventory validation failed: {message}")


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot read {path.relative_to(ROOT)}: {error}")


def validate() -> None:
    inventory = read_json(INVENTORY)
    packs = read_json(PACKS)
    if inventory.get("schema_version") != "1.0.0":
        fail("unsupported inventory schema_version")
    items = inventory.get("items")
    if not isinstance(items, list) or not items:
        fail("inventory items must be a non-empty array")
    doc = INVENTORY_DOC.read_text(encoding="utf-8")
    pack_doc = PACK_DOC.read_text(encoding="utf-8")
    seen: set[str] = set()
    proposals = 0
    for item in items:
        required = {"id", "area", "name", "status", "disposition", "roadmap_ids", "summary", "evidence", "gap"}
        if not isinstance(item, dict) or not required.issubset(item):
            fail(f"item missing fields: {sorted(required - set(item or {}))}")
        item_id = item["id"]
        if item_id in seen:
            fail(f"duplicate inventory id: {item_id}")
        seen.add(item_id)
        if item["status"] not in STATUSES or item["area"] not in AREAS or item["disposition"] not in DISPOSITIONS:
            fail(f"{item_id}: invalid status, area, or disposition")
        if not item["roadmap_ids"] or not item["summary"] or not item["gap"]:
            fail(f"{item_id}: roadmap, summary, and gap are required")
        evidence = item["evidence"]
        if item["disposition"] == "proposal":
            proposals += 1
            if item["status"] != "missing" or evidence:
                fail(f"{item_id}: a proposal is missing work and has no evidence paths")
        else:
            if not evidence:
                fail(f"{item_id}: recorded items cite evidence paths")
            for relative in evidence:
                if not (ROOT / relative).exists():
                    fail(f"{item_id}: missing evidence {relative}")
        if f"`{item_id}`" not in doc:
            fail(f"capability inventory doc is missing `{item_id}`")
    if proposals < 1:
        fail("inventory must record at least one deferred proposal")
    for area in AREAS:
        if not any(item["area"] == area for item in items):
            fail(f"inventory has no {area} item")
    if "intentionally excluded from the registry" in pack_doc:
        fail("pack catalog still says production-engineering is excluded")
    for pack_id in packs:
        if f"| `{pack_id}` |" not in pack_doc:
            fail(f"pack catalog is missing {pack_id}")


def main() -> None:
    validate()
    items = json.loads(INVENTORY.read_text(encoding="utf-8"))["items"]
    print(f"Validated {len(items)} capability inventory items and the registered pack catalog.")


if __name__ == "__main__":
    main()
