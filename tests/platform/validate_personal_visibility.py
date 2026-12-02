#!/usr/bin/env python3
"""Validate Personal Visibility schemas, fixtures, and publication safety gates."""
from __future__ import annotations
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "schemas"
FIXTURES = ROOT / "tests" / "platform" / "fixtures"
sys.path.insert(0, str(ROOT))
from tools.personal_visibility_growth import evaluate_inventory  # noqa: E402


def fail(message: str) -> None:
    raise SystemExit("personal visibility validation failed: " + message)


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load {path.relative_to(ROOT)}: {error}")


def validate(value, schema, path="$"):
    expected = schema.get("type")
    checks = {
        "object": lambda x: isinstance(x, dict),
        "array": lambda x: isinstance(x, list),
        "string": lambda x: isinstance(x, str),
        "integer": lambda x: isinstance(x, int) and not isinstance(x, bool),
        "number": lambda x: isinstance(x, (int, float)) and not isinstance(x, bool),
        "boolean": lambda x: isinstance(x, bool),
    }
    if expected and not checks[expected](value):
        raise ValueError(f"{path}: expected {expected}")
    if "const" in schema and value != schema["const"]:
        raise ValueError("expected constant " + repr(schema["const"]) + " at " + path)
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{path}: invalid enum value {value!r}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", float("inf")):
            raise ValueError(f"{path}: string length out of range")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            raise ValueError(f"{path}: pattern mismatch")
        if schema.get("format") == "date-time":
            datetime.fromisoformat(value.replace("Z", "+00:00"))
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if value < schema.get("minimum", float("-inf")) or value > schema.get("maximum", float("inf")):
            raise ValueError(f"{path}: number out of range")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            raise ValueError(f"{path}: too few items")
        if schema.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in value}) != len(value):
            raise ValueError(f"{path}: duplicate items")
        for index, item in enumerate(value):
            if "items" in schema:
                validate(item, schema["items"], f"{path}[{index}]")
    if isinstance(value, dict):
        missing = set(schema.get("required", [])) - set(value)
        if missing:
            raise ValueError(f"{path}: missing {sorted(missing)}")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            extra = set(value) - set(props)
            if extra:
                raise ValueError(f"{path}: unexpected {sorted(extra)}")
        for key, item in value.items():
            if key in props:
                validate(item, props[key], f"{path}.{key}")
        for rule in schema.get("allOf", []):
            condition = rule.get("if", {})
            condition_props = condition.get("properties", {})
            condition_required = condition.get("required", [])
            matches = all(key in value for key in condition_required)
            for key, condition_schema in condition_props.items():
                if key not in value:
                    matches = False
                elif "const" in condition_schema and value[key] != condition_schema["const"]:
                    matches = False
                elif "enum" in condition_schema and value[key] not in condition_schema["enum"]:
                    matches = False
            if matches and "then" in rule:
                validate(value, rule["then"], path)


def fixture(name: str, schema_name: str):
    value = load(FIXTURES / name)
    schema = load(SCHEMAS / schema_name)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail(f"{schema_name}: expected Draft 2020-12")
    try:
        validate(value, schema, name)
    except (ValueError, TypeError, KeyError, OverflowError) as error:
        fail(f"{name}: {error}")
    reject_sensitive_keys(value, name)
    return value


def reject_sensitive_keys(value, path="$"):
    forbidden_keys = {"token", "access_token", "refresh_token", "password", "cookie", "secret", "client_secret"}
    if isinstance(value, dict):
        for key, item in value.items():
            if key.lower() in forbidden_keys:
                fail(f"{path}: credential-like key {key!r} is forbidden")
            reject_sensitive_keys(item, f"{path}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            reject_sensitive_keys(item, f"{path}[{index}]")


def main() -> None:
    content = fixture("social-content.json", "social-content.schema.json")
    audit = fixture("social-account-audit.json", "social-account-audit.schema.json")
    approval = fixture("social-action-approval.json", "social-action-approval.schema.json")
    adapter = fixture("social-publishing-adapter.json", "social-publishing-adapter.schema.json")
    runtime = fixture("personal-visibility-employee-runtime.json", "personal-visibility-employee-runtime.schema.json")
    inventory = fixture("social-account-inventory.synthetic.json", "social-account-inventory.schema.json")

    if content["status"] in {"approved", "scheduled", "published"} and content["review"]["state"] != "approved":
        fail("approved/scheduled/published content requires approved review")
    if content["status"] == "published" and not (content.get("published_at") and content.get("platform_post_ref")):
        fail("published content requires published_at and platform_post_ref")
    if content["review"]["state"] == "approved" and not content["review"].get("approved_payload_sha256"):
        fail("approved content requires immutable payload hash")
    if audit["baseline_state"] == "not_connected" and audit["metrics"]:
        fail("not_connected audit cannot claim measured metrics")
    if audit["baseline_state"] == "captured" and not audit.get("source"):
        fail("captured audit requires source")
    if approval["state"] == "approved" and not all(approval.get(key) for key in ("approved_by", "approved_at", "expires_at")):
        fail("approved external action requires reviewer, timestamp, and expiry")
    if adapter["capabilities"]["publish"]:
        required = adapter["approval"]
        if not all(required.get(key) is True for key in ("approval_required", "payload_bound", "fail_closed")):
            fail("publishing adapter must require fail-closed, payload-bound human approval")
    if approval["state"] == "approved":
        approved_at = datetime.fromisoformat(approval["approved_at"].replace("Z", "+00:00"))
        expires_at = datetime.fromisoformat(approval["expires_at"].replace("Z", "+00:00"))
        if expires_at <= approved_at:
            fail("approval expiry must be later than approval time")
    if runtime["runtime_id"] == "opencompany":
        if runtime["memory"]["canonical_system_of_record"] != "brainsystem":
            fail("OpenCompany memory must not replace BrainSystem")
        if runtime["scheduling"]["schedule_owner"] != "engineering_os":
            fail("Engineering OS must own schedule intent")
        boundary = runtime["approval_boundary"]
        if not all(boundary.get(key) is True for key in ("human_approval_required_for_external_writes", "exact_payload_binding_required", "fail_closed")):
            fail("OpenCompany external writes require fail-closed exact-payload human approval")
        if boundary["direct_publishing_tool_enabled"]:
            fail("initial OpenCompany pilot must not expose direct publishing")
        if runtime["browser"]["approved_for_social_publishing"]:
            fail("browser automation must not be a social publishing path")
        if runtime["social_connectors"]["linkedin_publish"] or runtime["social_connectors"]["instagram_publish"]:
            fail("fixture must not claim native LinkedIn or Instagram publishing")
        if any(runtime["operational_state"][key] for key in ("installed", "account_connected", "published")):
            fail("source-review fixture must not claim installation, account connection, or publication")
    inventory_time = datetime.fromisoformat(inventory["captured_at"].replace("Z", "+00:00"))
    plan = evaluate_inventory(
        inventory,
        required_capabilities=["profile_read", "analytics_read"],
        required_entitlements=["advanced_audience_insights"],
        now=inventory_time,
    )
    try:
        validate(plan, load(SCHEMAS / "social-growth-plan.schema.json"), "growth_plan")
    except (ValueError, TypeError, KeyError, OverflowError) as error:
        fail(f"generated growth plan: {error}")
    if not plan["safety"]["no_upgrade_assumption"] or not plan["safety"]["no_external_writes"]:
        fail("growth planner must never upsell or perform external writes")
    by_platform = {item["platform"]: item for item in plan["account_rankings"]}
    if by_platform["linkedin"]["eligibility"] != "eligible":
        fail("synthetic verified account should be eligible")
    if by_platform["github"]["premium_dependency"] != "unavailable":
        fail("verified unavailable entitlement must not be treated as available")
    if by_platform["x"]["eligibility"] != "blocked":
        fail("unconnected account must remain blocked")
    forbidden = {"token", "access_token", "password", "cookie", "secret"}
    for name, value in (("content", content), ("audit", audit), ("approval", approval), ("adapter", adapter), ("runtime", runtime), ("inventory", inventory)):
        if forbidden.intersection(key.lower() for key in value):
            fail(f"{name} fixture must not contain credentials")
    print("Validated Personal Visibility content, account audit, publisher adapter, exact-action approval, OpenCompany runtime boundaries, account inventory, verified entitlements, and growth ranking.")


if __name__ == "__main__":
    main()
