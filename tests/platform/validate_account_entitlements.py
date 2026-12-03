#!/usr/bin/env python3
"""Validate account entitlement policy and synthetic snapshots."""
from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import account_entitlement_eligibility as contracts


def main() -> None:
    schema = json.loads((ROOT / "schemas/account-entitlement-snapshot.schema.json").read_text(encoding="utf-8"))
    policy = json.loads((ROOT / "registry/account-entitlement-policy.json").read_text(encoding="utf-8"))
    provider_policy = json.loads((ROOT / "registry/claude-routing-policy.json").read_text(encoding="utf-8"))
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema" or schema.get("additionalProperties") is not False:
        raise SystemExit("account entitlement schema must be strict JSON Schema Draft 2020-12")
    if policy["eligibility"]["plan_tier_alone_grants_capabilities"] is not False:
        raise SystemExit("plan tier must never grant capabilities by itself")
    if policy["account_selection"]["automatic_account_switching_allowed"] is not False:
        raise SystemExit("automatic account switching must remain disabled")
    fixture_dir = ROOT / "tests/platform/fixtures"
    names = ("account-entitlement-premium.example.json", "account-entitlement-unknown.example.json")
    for name in names:
        snapshot = json.loads((fixture_dir / name).read_text(encoding="utf-8"))
        contracts.validate_snapshot(snapshot)
    premium = json.loads((fixture_dir / names[0]).read_text(encoding="utf-8"))
    unknown = json.loads((fixture_dir / names[1]).read_text(encoding="utf-8"))
    if contracts.eligible_capabilities(premium, policy, provider_policy):
        raise SystemExit("Synthetic premium fixture must not be treated as live runtime evidence.")
    if contracts.eligible_capabilities(unknown, policy, provider_policy):
        raise SystemExit("Unknown fixture must not produce eligible capabilities.")
    print("Validated account entitlement schema, policy, privacy, and two synthetic snapshots.")


if __name__ == "__main__":
    main()
