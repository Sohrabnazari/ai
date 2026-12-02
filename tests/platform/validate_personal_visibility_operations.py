#!/usr/bin/env python3
"""Validate Personal Visibility schedule, learning, and reporting contracts."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "packs" / "personal-visibility"

REQUIRED_FILES = {
    "SCHEDULE.md",
    "policies/learning-and-corrections.md",
    "workflows/performance-review.md",
    "templates/weekly-report.md",
    "templates/correction-record.md",
    "templates/voice-profile.md",
}

def fail(message: str) -> None:
    raise SystemExit("personal visibility operations validation failed: " + message)

def read(relative: str) -> str:
    path = PACK / relative
    try:
        return path.read_text(encoding="utf-8")
    except OSError as error:
        fail(f"missing {relative}: {error}")

def main() -> None:
    try:
        manifest = json.loads((PACK / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot read manifest: {error}")

    files = manifest.get("files", [])
    sources = [item.get("source") for item in files]
    destinations = [item.get("destination") for item in files]
    if len(sources) != len(set(sources)) or len(destinations) != len(set(destinations)):
        fail("manifest contains duplicate source or destination mappings")
    missing = REQUIRED_FILES - set(sources)
    if missing:
        fail(f"new operating artifacts are not installable: {sorted(missing)}")
    for relative in REQUIRED_FILES:
        read(relative)

    schedule = read("SCHEDULE.md")
    for required in ("IANA timezone", "pv-weekly-standup", "pv-material-sweep",
                     "pv-audience-research", "pv-draft-queue", "pv-community-review",
                     "pv-weekly-performance-review", "pv-identity-and-voice-review",
                     "user pause", "may not publish"):
        if required.lower() not in schedule.lower():
            fail(f"schedule is missing required control or routine: {required}")

    corrections = read("policies/learning-and-corrections.md").lower()
    for required in ("append-only", "explicit, current user corrections",
                     "human approval", "model fine-tuning", "privacy"):
        if required not in corrections:
            fail(f"correction policy is missing: {required}")

    review = read("workflows/performance-review.md").lower()
    for required in ("8 social posts", "3 blog articles", "3 github project milestones",
                     "unknown", "one small experiment", "never sum or rank"):
        if required not in review:
            fail(f"performance workflow is missing: {required}")

    report = read("templates/weekly-report.md")
    for channel in ("### LinkedIn", "### X", "### GitHub", "### Personal blog",
                    "Stop:", "Continue:", "One experiment:"):
        if channel not in report:
            fail(f"weekly report template is missing: {channel}")

    voice = read("templates/voice-profile.md")
    if "Status: unconfirmed" not in voice or "Last confirmed by user" not in voice:
        fail("voice profile must remain unconfirmed until user review")

    print("Validated 7 routine contracts, append-only corrections, platform-separated weekly reporting, and install manifest mappings.")

if __name__ == "__main__":
    main()
