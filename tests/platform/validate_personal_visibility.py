#!/usr/bin/env python3
"""Validate Personal Visibility schemas, fixtures, and publication safety gates."""
from __future__ import annotations
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "schemas"
FIXTURES = ROOT / "tests" / "platform" / "fixtures"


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
    return value


def main() -> None:
    content = fixture("social-content.json", "social-content.schema.json")
    audit = fixture("social-account-audit.json", "social-account-audit.schema.json")
    approval = fixture("social-action-approval.json", "social-action-approval.schema.json")
    adapter = fixture("social-publishing-adapter.json", "social-publishing-adapter.schema.json")
    entitlement = fixture("social-account-entitlement.json", "social-account-entitlement.schema.json")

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
    verification = entitlement["verification"]
    if verification["state"] == "verified":
        if verification["source"] not in {"official_account_ui", "official_api"}:
            fail("verified entitlement requires official account UI or API evidence")
        if not verification.get("evidence_ref") or not verification.get("verified_at"):
            fail("verified entitlement requires private evidence reference and timestamp")
    elif any(item["availability"] != "unknown" for item in entitlement["capabilities"]):
        fail("unverified entitlement cannot assert available or unavailable capabilities")
    if entitlement["access"]["mode"] == "not_connected" and entitlement["access"]["scopes"]:
        fail("not_connected entitlement cannot claim access scopes")
    write_scopes = {"content_schedule", "content_publish", "comments_write"}
    if entitlement["access"]["mode"] == "read_only" and write_scopes.intersection(entitlement["access"]["scopes"]):
        fail("read_only access cannot include write scopes")
    for capability in entitlement["capabilities"]:
        if capability["availability"] != "unknown":
            if verification["state"] != "verified" or not capability.get("evidence_ref") or not capability.get("checked_at"):
                fail("known capability state requires verified, timestamped evidence")
    for limit in entitlement["limits"]:
        if limit["state"] == "known" and ("value" not in limit or not limit.get("evidence_ref")):
            fail("known limits require a value and evidence reference")
        if limit["state"] == "unknown" and "value" in limit:
            fail("unknown limits must not contain a guessed value")
    forbidden = {"token", "access_token", "password", "cookie", "secret"}
    def has_credential_key(value):
        if isinstance(value, dict):
            return any(key.lower() in forbidden or has_credential_key(item) for key, item in value.items())
        if isinstance(value, list):
            return any(has_credential_key(item) for item in value)
        return False
    for name, value in (("content", content), ("audit", audit), ("approval", approval), ("adapter", adapter), ("entitlement", entitlement)):
        if has_credential_key(value):
            fail(f"{name} fixture must not contain credentials")
    print("Validated Personal Visibility content, account audit, publisher adapter, exact-action approval, account entitlements, provenance, and safety gates.")


if __name__ == "__main__":
    main()
