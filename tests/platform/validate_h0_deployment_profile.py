#!/usr/bin/env python3
"""Validate the proposed Remote AI Hub deployment profile without approving it."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "platform"))
from validate_contracts import validate as validate_json_schema

PROFILE = ROOT / "registry" / "hub-deployment-profile.json"
SCHEMA = ROOT / "schemas" / "hub-deployment-profile.schema.json"

REQUIRED_DECISIONS = {
    "deployment_topology", "user_model", "network_exposure", "identity",
    "authorization", "secret_storage", "worker_secret_access", "workload_trust",
    "worker_isolation", "multi_tenant_execution", "network_egress",
    "workspace_storage", "artifact_storage", "retention_and_deletion",
    "concurrency", "resource_envelope", "backup_and_recovery", "provider_eligibility",
}
SENSITIVE_KEYS = {
    "api_key", "access_token", "refresh_token", "password", "credential_value",
    "secret_value", "private_key", "oauth_token", "cookie",
}


def fail(message: str) -> None:
    raise SystemExit(f"H0 deployment profile validation failed: {message}")


def load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load {path.relative_to(ROOT)}: {error}")


def _reject_sensitive_keys(value: Any, path: str = "$") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if key.lower() in SENSITIVE_KEYS:
                raise ValueError(f"{path}: sensitive field {key!r} is forbidden")
            _reject_sensitive_keys(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_sensitive_keys(child, f"{path}[{index}]")


def validate_profile(profile: dict[str, Any], schema: dict[str, Any]) -> None:
    _reject_sensitive_keys(profile)
    required = set(schema.get("required", []))
    properties = schema.get("properties", {})
    if set(profile) != set(properties):
        raise ValueError("profile keys do not match the declared schema properties")
    if not required.issubset(profile):
        raise ValueError(f"missing required profile fields: {sorted(required - set(profile))}")
    if profile.get("schema_version") != "1.0.0" or profile.get("status") != "proposed":
        raise ValueError("profile must remain at schema 1.0.0 and status proposed")

    approval = profile.get("approval", {})
    if approval != {"owner_approved": False, "h1_authorized": False}:
        raise ValueError("deployment profile approval and H1 authorization must remain false")

    expected_owner_constraints = {
        "deployment_model": {"value": "self_hosted", "status": "owner_confirmed"},
        "autonomy_mode": {"value": "semi_autonomous", "status": "owner_confirmed"},
        "integration_model": {
            "value": "unified_orchestration_separate_boundaries",
            "status": "owner_confirmed",
        },
    }
    if profile.get("owner_constraints") != expected_owner_constraints:
        raise ValueError("owner-confirmed deployment, autonomy, and integration constraints must not drift")

    inventory = profile.get("host_inventory", {})
    if inventory.get("state") != "unknown" or inventory.get("evidence") != []:
        raise ValueError("target host facts cannot be marked verified without inspected evidence")

    decisions = profile.get("decisions", {})
    if set(decisions) != REQUIRED_DECISIONS:
        raise ValueError("deployment decision set is incomplete or contains unknown decisions")
    for decision_id, decision in decisions.items():
        if set(decision) != {"status", "recommendation", "rationale", "owner_confirmation_required"}:
            raise ValueError(f"{decision_id}: unexpected or missing decision fields")
        if decision["status"] not in {"proposed", "owner_input_required"}:
            raise ValueError(f"{decision_id}: decision must remain proposed or require owner input")
        if not decision["owner_confirmation_required"]:
            raise ValueError(f"{decision_id}: owner confirmation cannot be skipped")
        if not decision["recommendation"] or not decision["rationale"]:
            raise ValueError(f"{decision_id}: recommendation and rationale are required")

    if decisions["network_exposure"]["recommendation"] != "vpn_only_no_public_ingress":
        raise ValueError("initial profile must not expose a public ingress")
    if decisions["user_model"]["recommendation"] != "single_user_initial_release":
        raise ValueError("initial profile must remain single-user")
    if decisions["multi_tenant_execution"]["recommendation"] != "blocked_until_gvisor_or_firecracker_evaluated":
        raise ValueError("multi-tenant execution must remain blocked pending stronger isolation evidence")
    if decisions["provider_eligibility"]["recommendation"] != "no_provider_approved_until_h0_01_runtime_evidence":
        raise ValueError("Provider approval requires H0-01 runtime evidence")
    if decisions["identity"]["status"] != "owner_input_required":
        raise ValueError("an OIDC provider must be explicitly selected by the owner")
    if len(profile.get("owner_inputs_required", [])) < 5:
        raise ValueError("owner input checklist is incomplete")



def main() -> None:
    profile = load(PROFILE)
    schema = load(SCHEMA)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("expected JSON Schema Draft 2020-12")
    if schema.get("additionalProperties") is not False:
        fail("schema must reject undeclared top-level fields")
    try:
        validate_json_schema(profile, schema, "$")
        validate_profile(profile, schema)
    except (KeyError, TypeError, ValueError) as error:
        fail(str(error))
    print(f"Validated {len(profile['decisions'])} proposed H0 deployment decisions; owner approval and H1 authorization remain false.")


if __name__ == "__main__":
    main()
