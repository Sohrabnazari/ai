#!/usr/bin/env python3
"""Validate execution profile registry invariants using only the Python standard library."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "registry" / "execution-profiles.json"
SCHEMA = ROOT / "schemas" / "execution-profile.schema.json"
MODES = {"monitoring", "orchestration", "hybrid"}
AUTONOMY = {"supervised", "semi_autonomous", "highly_autonomous"}
APPROVALS = {
    "plan": {"human", "automatic_within_policy"},
    "review": {"human_always", "human_on_exception", "agent_with_evidence"},
    "git_push": {"deny", "approval", "automatic_within_policy"},
    "pull_request_create": {"deny", "approval", "automatic_within_policy"},
    "merge": {"deny", "approval", "automatic_within_policy"},
    "staging_deploy": {"deny", "approval", "automatic_within_policy"},
    "production_deploy": {"deny", "approval", "automatic_within_policy"},
}


def fail(message: str) -> None:
    raise SystemExit(f"execution profile validation failed: {message}")


def main() -> None:
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("schema must use JSON Schema Draft 2020-12")
    if registry.get("schema_version") != "1.0.0":
        fail("unsupported registry schema version")

    profiles = registry.get("profiles")
    if not isinstance(profiles, list) or not profiles:
        fail("profiles must be a non-empty array")

    ids: set[str] = set()
    required_approvals = set(APPROVALS)
    for profile in profiles:
        profile_id = profile.get("id", "")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", profile_id):
            fail(f"invalid profile id: {profile_id}")
        if profile_id in ids:
            fail(f"duplicate profile id: {profile_id}")
        ids.add(profile_id)

        if profile.get("schema_version") != "1.0.0":
            fail(f"{profile_id}: unsupported schema version")
        if profile.get("operating_mode") not in MODES:
            fail(f"{profile_id}: invalid operating mode")
        if profile.get("autonomy_level") not in AUTONOMY:
            fail(f"{profile_id}: invalid autonomy level")

        selection = profile.get("agent_selection", {})
        if selection.get("strategy") not in {"manual", "capability_based", "round_robin"}:
            fail(f"{profile_id}: invalid agent selection strategy")
        if not isinstance(selection.get("preferred_providers"), list):
            fail(f"{profile_id}: preferred_providers must be an array")

        limits = profile.get("limits", {})
        if limits.get("max_parallel_agents", 0) < 1:
            fail(f"{profile_id}: max_parallel_agents must be positive")
        if limits.get("max_retries", -1) < 0:
            fail(f"{profile_id}: max_retries cannot be negative")
        if limits.get("timeout_minutes", 0) < 1:
            fail(f"{profile_id}: timeout_minutes must be positive")
        if limits.get("max_cost", -1) < 0:
            fail(f"{profile_id}: max_cost cannot be negative")
        if not re.fullmatch(r"[A-Z]{3}", limits.get("currency", "")):
            fail(f"{profile_id}: currency must be an ISO-style three-letter code")

        approvals = profile.get("approvals", {})
        if set(approvals) != required_approvals:
            fail(f"{profile_id}: approval keys do not match the contract")
        for action, allowed in APPROVALS.items():
            if approvals[action] not in allowed:
                fail(f"{profile_id}: invalid approval decision for {action}")

        if profile["operating_mode"] == "monitoring":
            protected = ("git_push", "pull_request_create", "merge", "staging_deploy", "production_deploy")
            if any(approvals[action] != "deny" for action in protected):
                fail(f"{profile_id}: monitoring mode cannot publish, merge, or deploy")

    if not any(p["autonomy_level"] == "supervised" for p in profiles):
        fail("missing supervised profile")
    if not any(p["autonomy_level"] == "semi_autonomous" for p in profiles):
        fail("missing semi-autonomous profile")
    if not any(p["autonomy_level"] == "highly_autonomous" for p in profiles):
        fail("missing highly autonomous profile")

    print(f"Validated {len(profiles)} execution profiles: {', '.join(sorted(ids))}")


if __name__ == "__main__":
    main()
