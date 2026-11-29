#!/usr/bin/env python3
"""Validate R3 account-entitlement schemas, policy and synthetic evidence."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "installer"))
from entitlements import evaluate_snapshot, validate_snapshot  # noqa: E402
from validate_contracts import validate  # noqa: E402

SCHEMAS = ROOT / "schemas"
FIXTURES = ROOT / "tests" / "platform" / "fixtures"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    snapshot_schema = load(SCHEMAS / "account-entitlement-snapshot.schema.json")
    policy_schema = load(SCHEMAS / "account-entitlement-policy.schema.json")
    policy = load(ROOT / "registry" / "account-entitlement-policy.json")
    if snapshot_schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        raise SystemExit("snapshot schema must use Draft 2020-12")
    if policy_schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        raise SystemExit("policy schema must use Draft 2020-12")
    validate(policy, policy_schema, "$policy")
    if policy["account_selection"]["automatic_account_switching"] or policy["account_selection"]["quota_pooling"]:
        raise SystemExit("automatic account switching and quota pooling must remain disabled")
    if policy["billing"]["api_fallback_allowed"] or policy["billing"]["external_provider_fallback_allowed"]:
        raise SystemExit("paid fallback must remain disabled")
    enabled = [provider["provider_id"] for provider in policy["providers"] if provider["enabled"]]
    if enabled != ["claude-code"]:
        raise SystemExit("initial entitlement policy must enable Claude Code only")

    fixtures = [
        ("account-entitlement-unknown.json", "needs_human"),
        ("account-entitlement-authoritative-synthetic.json", "eligible"),
    ]
    now = datetime(2026, 11, 29, 16, 0, tzinfo=timezone.utc)
    for filename, expected in fixtures:
        snapshot = load(FIXTURES / filename)
        validate(snapshot, snapshot_schema, filename)
        validate_snapshot(snapshot)
        decision = evaluate_snapshot(snapshot, "standard", 24, now)
        if decision["decision"] != expected:
            raise SystemExit(f"{filename}: expected {expected}, got {decision['decision']}")

    print("Validated R3 entitlement policy, 2 schemas, 2 synthetic snapshots, and fail-closed eligibility decisions.")


if __name__ == "__main__":
    main()
