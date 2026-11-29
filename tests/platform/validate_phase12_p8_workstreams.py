#!/usr/bin/env python3
"""Validate Phase 12 P8 reconciliation ownership and safety invariants."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "registry/phase-12-p8-workstreams.json"
SCHEMA = ROOT / "schemas/phase-12-p8-workstreams.schema.json"


def fail(message):
    raise SystemExit("Phase 12 P8 reconciliation validation failed: " + message)


def main():
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("expected JSON Schema Draft 2020-12")
    if registry.get("$schema") != "../schemas/phase-12-p8-workstreams.schema.json":
        fail("registry schema reference mismatch")
    if registry.get("schema_version") != "1.0.0":
        fail("unsupported registry version")

    streams = registry.get("workstreams", [])
    ids = [item.get("id") for item in streams]
    prs = [item.get("pr") for item in streams]
    if len(ids) != len(set(ids)) or len(prs) != len(set(prs)):
        fail("workstream IDs and PR numbers must be unique")
    if set(prs) != {90, 91, 92, 93, 96, 97, 98, 100, 101, 104, 111, 112, 115}:
        fail("audited account-entitlement PR set changed; update the reconciliation")
    if len(registry.get("phase_plan", [])) != 5:
        fail("the reconciliation must retain five explicit phases")
    completed = sum(item.get("state") == "complete" for item in registry["phase_plan"])
    if completed != 2:
        fail("audit and ownership proposal are the only complete phases")

    ownership = registry["ownership"]
    if ownership["usage_authority"] != "phase12-p7-usage-recovery":
        fail("P7 must remain the authoritative usage/recovery owner")
    if ownership["routing_authority"] != "phase11-provider-routing":
        fail("do not create a competing router")
    safety = registry["safety"]
    if safety["usage_authority"] != "phase12-p7-only":
        fail("usage authority must remain P7")
    for key in ("api_billing_enabled_by_default", "account_rotation_allowed",
                "quota_pooling_allowed", "automatic_plan_upgrade_allowed",
                "real_account_data_in_public_repository"):
        if safety[key] is not False:
            fail(key + " must remain false")

    if registry["audit_snapshot"]["p8_open_draft_prs"] != [90, 91, 93, 96, 97, 101, 104, 112]:
        fail("open P8 draft list must match the audit snapshot")
    if registry["audit_snapshot"]["closed_duplicate_prs"] != [88, 92, 100, 111]:
        fail("closed duplicate list must match the audit snapshot")
    if registry["audit_snapshot"]["closed_related_prs"] != [89, 103, 106]:
        fail("closed related workstream list must match the audit snapshot")
    roadmap = registry.get("roadmap_reconciliation", {})
    if roadmap.get("canonical_p8_milestones") != 54 or roadmap.get("phase12_milestones") != 9:
        fail("canonical P8+P9 roadmap must include nine Phase 12 milestones")
    if roadmap.get("phase13_branch_reported_milestones") != 59 or roadmap.get("phase13_branch_phase12_count") != 7:
        fail("Phase 13 branch drift snapshot changed; refresh reconciliation")
    if roadmap.get("expected_combined_milestones_after_p8_p9_stack") != 61:
        fail("P8+P9 + P13 combined roadmap should reconcile to 61 milestones")
    p9 = registry.get("p9_evaluator_candidates", {})
    if p9.get("canonical_pr") != 128:
        fail("PR #128 must remain the selected P9 evaluator candidate")
    if p9.get("runtime_verified") is not False:
        fail("P9 evaluator cannot claim live runtime verification")
    if registry.get("roadmap_reconciliation", {}).get("canonical_p8_p9_total") != 55:
        fail("canonical P8+P9 milestone total must remain 55 before Phase 13")
    if registry.get("p11_provider_probe_candidates", {}).get("preferred_broader_probe_candidate", 120) != 120:
        fail("PR #120 must remain the preferred broader Phase 11 provider probe")
    if not any(item.get("pr") == 115 for item in registry.get("p8_hardening_followups", [])):
        fail("PR #115 private snapshot hardening must remain stacked on P8")
    scan = registry.get("follow_up_scan", {})
    if scan.get("branch_count") != 158 or scan.get("latest_pr_number_seen") != 128:
        fail("latest follow-up scan snapshot changed; refresh reconciliation")
    if any(item.get("runtime_verified") for item in streams):
        fail("no candidate PR is allowed to claim runtime verification from this audit")
    print("Validated P8/P9 reconciliation: 13 tracked PRs, 5 phases, 2 phases complete, P7 remains usage authority.")


if __name__ == "__main__":
    main()
