#!/usr/bin/env python3
"""Validate the illustrative Express-to-Hono migration roadmap."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROADMAP = ROOT / "packs/production-engineering/roadmaps/reservation-express-to-hono.json"
VALID_STATUSES = {"complete", "blocked", "planned"}


def main():
    data = json.loads(ROADMAP.read_text())
    phases = data["phases"]
    progress = data["progress"]

    assert data["schema_version"] == 1
    assert data["baseline"]["runtime"] == "Node.js"
    assert data["baseline"]["framework"] == "Hono"
    assert data["baseline"]["legacy_source_available"] is False
    assert data["baseline"]["database"].startswith("Undecided")

    ids = [phase["id"] for phase in phases]
    assert len(ids) == len(set(ids)), "phase IDs must be unique"
    assert len(phases) == 8, f"expected 8 phases, got {len(phases)}"
    assert all(phase["status"] in VALID_STATUSES for phase in phases)

    counts = {status: sum(p["status"] == status for p in phases) for status in VALID_STATUSES}
    assert counts["complete"] == progress["completed_phases"]
    assert counts["blocked"] == progress["blocked_phases"]
    assert counts["planned"] == progress["planned_phases"]
    assert sum(counts.values()) == progress["total_phases"] == len(phases)

    calculated = round(100 * counts["complete"] / len(phases), 1)
    assert calculated == progress["documentation_progress_percent"]
    assert progress["application_migration_percent"] == 0

    for relative in (
        "packs/production-engineering/guides/backend-architecture-fundamentals.md",
        "packs/production-engineering/guides/express-to-hono-reservation-case-study.md",
        "packs/production-engineering/templates/backend-module-migration.md",
        "packs/production-engineering/templates/domain-rules-catalog.md",
    ):
        assert (ROOT / relative).is_file(), f"missing reference artifact: {relative}"

    print(
        "Validated reservation migration roadmap: "
        f"{counts['complete']} complete, {counts['blocked']} blocked, "
        f"{counts['planned']} planned ({calculated}% documentation progress; "
        "0% application code migrated)"
    )


if __name__ == "__main__":
    main()
