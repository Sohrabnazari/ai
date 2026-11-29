#!/usr/bin/env python3
"""Validate the public account-entitlement example and privacy invariants."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
schema = json.loads((ROOT / "schemas/account-entitlements-registry.schema.json").read_text(encoding="utf-8"))
example = json.loads((ROOT / "registry/account-entitlements.example.json").read_text(encoding="utf-8"))

assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
assert example["$schema"] == "../schemas/account-entitlements-registry.schema.json"
assert schema["title"] == "Sanitized provider account entitlement registry"
assert example["schema_version"] == "1.0.0"
assert len(example["accounts"]) == 5
providers = [item["provider"] for item in example["accounts"]]
assert len(set(providers)) == len(providers)
assert set(providers) == {"claude-code", "chatgpt", "codex", "grok", "cursor"}
assert all(item["plan_tier"] == "unknown" and not item["plan_verified"] for item in example["accounts"])
assert all(item["auth_method"] == "unknown" and item["auth_status"] == "not_probed" for item in example["accounts"])
assert example["policy_defaults"]["unknown_plan_disables_paid_capabilities"] is True
assert example["policy_defaults"]["api_billing_enabled"] is False
assert example["policy_defaults"]["account_rotation_allowed"] is False
assert example["policy_defaults"]["quota_pooling_allowed"] is False
assert example["policy_defaults"]["automatic_fallback_allowed"] is False
print("Validated sanitized account-entitlement example: five providers, no assumed plan or paid capability.")
