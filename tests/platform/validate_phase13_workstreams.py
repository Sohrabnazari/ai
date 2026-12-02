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

    audit = data["audit_snapshot"]
    require(audit["branches"] == 160 and audit["pull_requests"] == 126,
            "audit snapshot counts changed; refresh the documented snapshot")
    require(audit["open_pull_requests"] == 104 and audit["closed_pull_requests"] == 22,
            "audit PR state counts changed; refresh the documented snapshot")
    require(audit["open_pull_requests"] + audit["closed_pull_requests"] == audit["pull_requests"],
            "PR state counts do not sum to total")
    require(audit["merged_pull_requests"] == 0, "unexpected merged PR count in audit snapshot")

    roadmap_tracks = roadmap["tracks"]
    milestone_count = sum(len(track["items"]) for track in roadmap_tracks)
    require(len(roadmap_tracks) == 9, "top-level roadmap track count changed")
    require(milestone_count == 59, "canonical global milestone count changed")
    expected_states = {"merged": 1, "draft_pr": 6, "in_progress": 28, "planned": 24}
    require(roadmap["state_counts"] == expected_states, "roadmap state counts do not match reconciled Q4 status")
    require(data["roadmap_snapshot"]["top_level_tracks"] == 9
            and data["roadmap_snapshot"]["total_milestones"] == 59,
            "reconciliation snapshot must match the canonical roadmap track/milestone count")
    require(data["roadmap_snapshot"]["state_counts"] == expected_states,
            "reconciliation registry and platform roadmap state counts differ")
    p13 = next((track for track in roadmap_tracks if track["id"] == "provider-account-entitlements"), None)
    require(p13 is not None, "Phase 13 roadmap track missing")
    u4 = next((item for item in p13["items"] if item["id"] == "Q4"), None)
    require(u4 is not None and u4["state"] == "in_progress", "Q4 must be in progress after source-matrix PR #110")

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
    print("Roadmap: 9 tracks, 59 milestones; state counts 1/6/28/24")


if __name__ == "__main__":
    main()
