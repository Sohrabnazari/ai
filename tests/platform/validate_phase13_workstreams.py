#!/usr/bin/env python3
"""Validate Phase 13 workstream ownership, counts, and safety boundaries."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise SystemExit(f"Phase 13 reconciliation validation failed: {message}")


def check_audit_snapshot(audit):
    """The audit snapshot is a dated, frozen record; check it is self-consistent, not current."""
    require(bool(audit.get("observed_at")), "audit snapshot must record observed_at")
    for key in ("branches", "pull_requests", "open_pull_requests", "closed_pull_requests", "merged_pull_requests"):
        require(isinstance(audit.get(key), int) and audit[key] >= 0, f"audit snapshot {key} must be a non-negative integer")
    require(audit["open_pull_requests"] + audit["closed_pull_requests"] + audit["merged_pull_requests"]
            == audit["pull_requests"], "audit snapshot PR states do not sum to the PR total")


def check_roadmap_snapshot(snap):
    """The recorded roadmap snapshot must agree with itself; the live roadmap is checked separately."""
    require(sum(snap["state_counts"].values()) == snap["total_milestones"],
            "roadmap snapshot state counts do not sum to its total_milestones")


def check_live_roadmap(roadmap):
    """Invariants that stay true as the live roadmap grows (no frozen counts)."""
    tracks = roadmap["tracks"]
    require(tracks, "roadmap has no tracks")
    track_ids = [track["id"] for track in tracks]
    require(len(track_ids) == len(set(track_ids)), "duplicate roadmap track ids")
    actual = {}
    for track in tracks:
        require(track["items"], f"roadmap track {track['id']} has no items")
        for item in track["items"]:
            actual[item["state"]] = actual.get(item["state"], 0) + 1
    require(roadmap["state_counts"] == actual,
            f"roadmap state_counts {roadmap['state_counts']} do not match item states {actual}")


def main():
    data = load("registry/phase-13-workstreams.json")
    schema = load("schemas/phase-13-workstreams.schema.json")
    roadmap = load("registry/platform-roadmap.json")

    require(schema["$schema"].endswith("2020-12/schema"), "schema must use JSON Schema 2020-12")
    require(data["schema_version"] == "1.0.0", "unsupported registry version")
    require(data["phase"]["id"] == "13", "wrong phase ID")
    require(data["phase"]["canonical_work_package_count"] == 6, "Phase 13 must have six canonical work packages")

    workstreams = data["workstreams"]
    ids = [item["id"] for item in workstreams]
    require(ids == ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6"], "canonical Q1-Q6 list is incomplete or reordered")
    require(all(item["state"] == "in_progress" and item["artifact_present"] for item in workstreams),
            "all six packages should have artifacts and remain in progress")
    require(data["phase"]["accepted_complete"] == 0, "draft work must not be marked accepted complete")

    prs = data["pull_requests"]
    pr_numbers = [item["number"] for item in prs]
    require(len(pr_numbers) == len(set(pr_numbers)), "duplicate PR numbers")
    require(all(item["state"] in {"open", "closed"} for item in prs), "invalid PR state")
    require(any(item["number"] == 110 and item["state"] == "open" for item in prs),
            "Q4 source-matrix PR #110 missing")
    require(any(item["number"] == 107 and item["state"] == "open" for item in prs),
            "Q6 local discovery PR #107 missing")
    require(any(item["number"] == 114 and item["state"] == "open" for item in prs),
            "Free-tier correction PR #114 missing")
    require(any(item["number"] == 105 and item["state"] == "open" for item in prs),
            "capacity PR #105 missing")
    require(any(item["number"] == 118 and item["state"] == "open" for item in prs),
            "capacity report/freshness PR #118 missing")

    branches = data["unsubmitted_branches"]
    branch_names = [item["branch"] for item in branches]
    require(len(branch_names) == len(set(branch_names)), "duplicate unsubmitted branch refs")
    require(len(data["overlap_groups"]) >= 4, "overlap groups are missing")
    valid_ids = set(ids)
    for group in data["overlap_groups"]:
        require(set(group["workstreams"]).issubset(valid_ids), f"unknown workstream in overlap group {group['id']}")

    source = data["provider_source_status"]
    require(len(source["providers"]) == 5 and source["official_source_reviews"] == 5,
            "Q4 must report five reviewed provider products")
    require(source["supported_machine_adapters"] == 0, "do not claim unverified provider adapters")
    require(source["live_account_verifications"] == 0, "do not claim live account verification")
    require(source["unknown_quota_blocks_dispatch"] is True, "unknown quota must fail closed")

    capacity = data["capacity_subtrack"]
    require(capacity["parent_workstream"] == "Q5" and capacity["work_item_count"] == 7,
            "AC1-AC7 must remain nested under Q5")
    require(len(capacity["work_items"]) == 7 and capacity["artifact_coverage"] == 7,
            "capacity artifact coverage must be seven items")
    require(capacity["accepted_complete"] == 0 and capacity["live_account_probes"] == 0
            and capacity["runtime_capacity_verifications"] == 0,
            "capacity runtime evidence must remain unverified")
    require(capacity["global_milestone_counted"] is False,
            "nested AC work items must not inflate global milestone counts")

    check_audit_snapshot(data["audit_snapshot"])
    check_roadmap_snapshot(data["roadmap_snapshot"])
    check_live_roadmap(roadmap)
    p13 = next((track for track in roadmap["tracks"] if track["id"] == "provider-account-entitlements"), None)
    require(p13 is not None and p13["items"], "Phase 13 roadmap track missing or empty")

    safety = data["safety_boundary"]
    require(safety["real_account_records_committed"] == 0 and safety["credentials_committed"] == 0,
            "real account data or credentials must not enter the public repository")
    require(safety["provider_account_api_calls_from_ci"] == 0 and safety["live_dispatches"] == 0,
            "CI must not call provider accounts or dispatch live work")
    for key in ("automatic_identity_rotation_allowed", "quota_pooling_allowed",
                "api_fallback_allowed", "external_provider_fallback_allowed",
                "private_account_scraping_allowed"):
        require(safety[key] is False, f"unsafe setting enabled: {key}")

    print("Phase 13 workstream reconciliation: PASS")
    print("Work packages: 6/6 artifact-present; 0/6 accepted complete")
    print("Q4 source review: 5/5 providers; automatic adapters: 0/5")
    print("Capacity AC1-AC7: 7/7 artifacts; 0 live probes")
    print(f"Live roadmap: {len(roadmap['tracks'])} tracks, "
          f"{sum(len(t['items']) for t in roadmap['tracks'])} milestones; state_counts match item states")


if __name__ == "__main__":
    main()
