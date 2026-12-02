#!/usr/bin/env python3
"""Validate Agent Router profile, decision schema, and fail-closed example."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    profile = load(ROOT / "registry" / "agent-router-profile.json")
    profile_schema = load(ROOT / "schemas" / "agent-router-profile.schema.json")
    evidence_schema = load(ROOT / "schemas" / "agent-runtime-preflight-evidence.schema.json")
    decision_schema = load(ROOT / "schemas" / "agent-route-decision.schema.json")
    decision = load(ROOT / "tests" / "platform" / "fixtures" / "agent-route-decision.blocked.example.json")

    for schema in (profile_schema, evidence_schema, decision_schema):
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            raise SystemExit("Agent Router schemas must use JSON Schema Draft 2020-12.")
        if schema.get("additionalProperties") is not False:
            raise SystemExit("Agent Router schemas must reject additional properties.")

    expected_roles = {
        "advisor": "opus", "implementer": "haiku", "explorer": "haiku",
        "reviewer": "haiku", "verifier": "haiku", "documentation": "haiku",
    }
    if profile.get("roles") != expected_roles:
        raise SystemExit("Agent Router role mapping changed unexpectedly.")
    if profile.get("fallback") != {"provider_fallback": False, "model_fallback": False}:
        raise SystemExit("Provider/model fallback must remain disabled.")
    if profile.get("requirements", {}).get("require_operator_preflight_pass") is not True:
        raise SystemExit("Operator preflight evidence must be required.")
    if decision.get("status") != "blocked" or decision.get("selected_model_alias") is not None:
        raise SystemExit("The no-evidence example must remain blocked.")
    if decision.get("tool_permissions_granted") or decision.get("write_scope_granted"):
        raise SystemExit("Routing must not grant tools or write scope.")
    if decision.get("provider_fallback_used") or decision.get("model_fallback_used"):
        raise SystemExit("Fallback must remain disabled.")

    print("Validated Agent Router profile, 3 strict schemas, and fail-closed decision fixture.")


if __name__ == "__main__":
    main()
