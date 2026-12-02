#!/usr/bin/env python3
"""Validate model/skill routing contracts and their cross-record invariants."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "schemas"
FIXTURES = ROOT / "tests" / "platform" / "fixtures"
REGISTRY = ROOT / "registry" / "routing-policy.example.json"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_contracts import validate  # noqa: E402


def fail(message: str) -> None:
    raise SystemExit(f"routing validation failed: {message}")


def load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load {path.relative_to(ROOT)}: {error}")


def validate_document(instance: Any, schema_name: str, label: str) -> None:
    schema = load(SCHEMAS / schema_name)
    try:
        validate(instance, schema, "$")
    except (ValueError, KeyError, TypeError) as error:
        fail(f"{label}: {error}")


def main() -> None:
    policy = load(REGISTRY)
    decision = load(FIXTURES / "routing-decision.json")
    skill_decision = load(FIXTURES / "skill-routing-decision.json")
    usage = load(FIXTURES / "model-usage-event.json")
    model_profile = load(FIXTURES / "model-capability.json")

    validate_document(policy, "routing-policy.schema.json", "policy example")
    validate_document(load(FIXTURES / "routing-policy.json"), "routing-policy.schema.json", "policy fixture")
    validate_document(decision, "routing-decision.schema.json", "routing decision")
    validate_document(skill_decision, "skill-routing-decision.schema.json", "skill routing decision")
    validate_document(usage, "model-usage-event.schema.json", "model usage event")
    validate_document(model_profile, "model-capability.schema.json", "model capability profile")

    dimensions = {item["id"]: item["weight"] for item in policy["difficulty_dimensions"]}
    expected_dimensions = {"reasoning", "scope", "uncertainty", "risk", "verification"}
    if set(dimensions) != expected_dimensions:
        fail("difficulty dimensions must be present exactly once")
    if abs(sum(dimensions.values()) - 1.0) > 0.000001:
        fail("difficulty dimension weights must sum to 1")

    candidates = {item["route_alias"]: item for item in policy["model_candidates"]}
    decision_candidates = {item["route_alias"]: item for item in decision["candidates"]}
    selected_alias = decision["selected_route"]["route_alias"]
    if selected_alias not in candidates or selected_alias not in decision_candidates:
        fail("selected route must exist in both the policy and decision candidates")
    if not candidates[selected_alias].get("enabled", False):
        fail("selected route is disabled in the policy")
    if not decision_candidates[selected_alias]["eligible"]:
        fail("selected route is marked ineligible")
    if decision["policy_id"] != policy["policy_id"] or decision["policy_version"] != policy["version"]:
        fail("decision policy reference does not match policy example")
    if decision.get("skill_decision_id") != skill_decision["decision_id"]:
        fail("routing decision does not reference the supplied skill decision")
    if decision["task_id"] != skill_decision["task_id"] or decision["project_id"] != skill_decision["project_id"]:
        fail("model and skill decisions must share task and project scope")

    model_route = candidates[selected_alias]
    if model_profile["provider"] != model_route["provider"] or model_profile["runtime"] != model_route["runtime"] or model_profile["model_alias"] != model_route["model_alias"]:
        fail("selected model capability profile does not match the policy route")

    authorized = set(skill_decision["authorized_scopes"])
    candidates_by_id = {item["skill_id"]: item for item in skill_decision["candidates"]}
    if any(item["scope"] not in authorized for item in skill_decision["candidates"]):
        fail("skill candidate escaped the authorized retrieval scopes")
    selected = set(skill_decision["selected_skill_ids"])
    if not selected.issubset(candidates_by_id):
        fail("selected skills must exist in the candidate set")
    if any(not candidates_by_id[item]["eligible"] for item in selected):
        fail("ineligible skill was selected")
    loaded = {item["skill_id"] for item in skill_decision["loaded_skills"]}
    if not loaded.issubset(selected):
        fail("loaded skills must be a subset of selected skills")

    if usage["task_id"] != decision["task_id"]:
        fail("usage event must correlate to the routing task")
    if usage["requested_model"] == "" or usage["actual_model"] == "":
        fail("requested and actual model identifiers must be recorded")
    if usage["billing_mode"] == "subscription" and usage.get("cost", {}).get("basis") == "provider_reported_api_charge":
        fail("subscription usage must not be mislabeled as an API charge")
    if usage["usage_status"] == "unavailable" and any(key in usage for key in ("input_tokens", "output_tokens")):
        fail("unavailable usage must not contain fabricated token counts")

    print("Validated 5 routing schemas, 5 fixtures, policy ranking invariants, skill scope, and usage attribution.")


if __name__ == "__main__":
    main()
