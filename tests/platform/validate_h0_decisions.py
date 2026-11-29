#!/usr/bin/env python3
"""Validate the H0 deployment decision snapshot without external dependencies."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "registry" / "h0-deployment-decisions.json"
SCHEMA = ROOT / "schemas" / "h0-deployment-decisions.schema.json"

REQUIRED_UNKNOWNS = {
    "host_provider_region_os_kernel_cpu_memory_storage",
    "vpn_provider_and_private_access_configuration",
    "identity_provider_and_api_cli_authentication",
    "secret_store_and_credential_lifecycle",
    "provider_eligibility_execution_mode_and_billing_constraints",
    "worker_isolation_acceptance_and_residual_risk",
    "retention_and_deletion_policy",
    "backup_schedule_restore_test_rpo_rto",
    "host_resource_envelope_and_worker_budget",
    "infrastructure_and_provider_budget",
}


def validate(record: dict, schema: dict) -> list[str]:
    errors: list[str] = []
    if record.get("schema_version") != schema["properties"]["schema_version"]["const"]:
        errors.append("unsupported schema_version")
    if record.get("status") not in schema["properties"]["status"]["enum"]:
        errors.append("invalid status")
    try:
        datetime.fromisoformat(record["updated_at"].replace("Z", "+00:00"))
    except (KeyError, TypeError, ValueError):
        errors.append("updated_at must be an ISO-8601 timestamp")

    constraints = record.get("approved_user_constraints", {})
    expected_constraints = {
        "deployment_model": "self_hosted",
        "autonomy_mode": "semi_autonomous",
        "integration_model": "unified_orchestration_separate_boundaries",
        "runtime_repository": "separate_ai_hub",
    }
    if constraints != expected_constraints:
        errors.append("approved_user_constraints must preserve the four approved architecture decisions")

    defaults = record.get("proposed_defaults", {})
    expected_defaults = {
        "initial_user_model": "single_user_first",
        "network_access": "private_vpn_only",
        "vpn_provider": "unresolved",
        "edge_proxy": "caddy_tls_proposed",
        "worker_runtime": "docker_hardened_prototype_only",
        "max_concurrent_code_writers": 2,
        "network_egress": "default_deny_allowlist",
        "model_gateway": "litellm_candidate_unverified",
        "provider_execution_mode": "unresolved_until_h0_01_evidence",
        "secret_store": "runtime_injected_scoped_secrets_choice_unresolved",
    }
    if defaults != expected_defaults:
        errors.append("proposed_defaults changed without updating the reviewed schema and validator")

    host = record.get("host_inventory", {})
    if host.get("state") != "unknown":
        errors.append("host inventory must remain unknown until collected and manually verified")
    unresolved = record.get("unresolved_decisions", [])
    if not isinstance(unresolved, list) or len(unresolved) != len(set(unresolved)):
        errors.append("unresolved_decisions must be a unique list")
    elif not REQUIRED_UNKNOWNS.issubset(set(unresolved)):
        errors.append("required host, identity, secrets, provider, retention, recovery, and budget unknowns must remain explicit")

    if record.get("h1_authorized") is not False:
        errors.append("H1 must remain blocked until H0 runtime evidence and owner approval")
    if not isinstance(record.get("scope_note"), str) or not record["scope_note"].strip():
        errors.append("scope_note is required")

    allowed_keys = set(schema["properties"])
    if set(record) != allowed_keys:
        errors.append("record keys do not match the strict schema")
    return errors


def main() -> int:
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    errors = validate(record, schema)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("H0 deployment decision snapshot: valid (partially decided; H1 not authorized)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
