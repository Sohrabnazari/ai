#!/usr/bin/env python3
"""Validate provider account inventory example and privacy/entitlement invariants."""
from __future__ import annotations
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from provider_account_inventory import account_report, validate_inventory  # noqa: E402

def main() -> None:
    schema = json.loads((ROOT / "schemas" / "provider-account-inventory.schema.json").read_text(encoding="utf-8"))
    example = json.loads((ROOT / "registry" / "provider-account-inventory.example.json").read_text(encoding="utf-8"))
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        raise SystemExit("provider account schema must use Draft 2020-12")
    validate_inventory(example)
    report = account_report(example)
    if report["account_count"] != 3:
        raise SystemExit("expected three synthetic account slots")
    if report["accounts"][0]["routing_ready"]:
        raise SystemExit("unknown usage must not be considered routing-ready")
    if report["accounts"][1]["routing_ready"]:
        raise SystemExit("unknown authentication must not be considered routing-ready")
    if report["accounts"][2]["tier_id"] != "unknown":
        raise SystemExit("unverified account must retain unknown tier")
    print("Provider account inventory contract and synthetic example validated.")

if __name__ == "__main__":
    main()
