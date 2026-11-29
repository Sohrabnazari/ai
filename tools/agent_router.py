#!/usr/bin/env python3
"""Resolve a deterministic agent role route from explicit Claude preflight evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_POLICY = ROOT / "registry" / "agent-router-profile.json"
SHA256 = set("0123456789abcdef")


class RouterInputError(ValueError):
    """An invalid policy or evidence input."""


def _load_json(path: Path) -> tuple[dict[str, Any], bytes]:
    if path.is_symlink() or not path.is_file():
        raise RouterInputError("Input must be an existing regular file, not a symlink.")
    raw = path.read_bytes()
    try:
        data = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise RouterInputError("Input is not valid UTF-8 JSON.") from error
    if not isinstance(data, dict):
        raise RouterInputError("Input JSON must be an object.")
    return data, raw


def _valid_sha256(value: Any) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(char in SHA256 for char in value)


def _evidence_matches(data: dict[str, Any], provider: str, alias: str, scenario: str) -> bool:
    return (
        data.get("evidence_kind") == "operator_preflight"
        and data.get("provider") == provider
        and data.get("model") == alias
        and data.get("scenario") == scenario
        and data.get("status") == "passed"
        and data.get("exit_code") == 0
        and isinstance(data.get("cli_version"), str)
        and bool(data["cli_version"].strip())
        and _valid_sha256(data.get("stdout_sha256"))
        and _valid_sha256(data.get("stderr_sha256"))
        and _valid_sha256(data.get("result_sha256"))
    )


def resolve_route(role: str, evidence_paths: list[Path], policy: dict[str, Any]) -> dict[str, Any]:
    provider = policy["provider"]
    expected_alias = policy["roles"].get(role)
    evidence_records: list[dict[str, Any]] = []
    matched: list[dict[str, Any]] = []
    invalid_count = 0

    for path in evidence_paths:
        try:
            data, raw = _load_json(path)
        except (OSError, RouterInputError):
            invalid_count += 1
            continue
        if data.get("evidence_kind") != "operator_preflight":
            invalid_count += 1
            continue
        summary = {
            "evidence_sha256": hashlib.sha256(raw).hexdigest(),
            "provider": data.get("provider", "unknown"),
            "model_alias": data.get("model", "unknown"),
            "scenario": data.get("scenario", "unknown"),
            "status": data.get("status", "unknown"),
            "cli_version": data.get("cli_version", "unknown"),
        }
        evidence_records.append(summary)
        if expected_alias and _evidence_matches(
            data, provider, expected_alias, policy["requirements"]["preflight_scenario"]
        ):
            matched.append(summary)

    if not expected_alias:
        status, reason_code, reason, selected = (
            "blocked", "role_not_configured", "The requested role is not configured in this profile.", None
        )
    elif matched:
        status, reason_code, reason, selected = (
            "allowed", "runtime_preflight_passed",
            "A passing preflight matches the exact provider, role alias, and required scenario.", expected_alias
        )
    elif not evidence_paths:
        status, reason_code, reason, selected = (
            "blocked", "runtime_preflight_missing",
            "No operator preflight evidence was supplied; no route is enabled.", None
        )
    elif invalid_count:
        status, reason_code, reason, selected = (
            "blocked", "invalid_preflight_evidence",
            "At least one supplied evidence file is invalid or not operator-generated.", None
        )
    else:
        status, reason_code, reason, selected = (
            "blocked", "runtime_preflight_not_passed",
            "No passing preflight matches the exact provider, role alias, and required scenario.", None
        )

    return {
        "schema_version": "1.0.0",
        "decision_id": str(uuid.uuid4()),
        "decided_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "policy_id": policy["profile_id"],
        "policy_version": policy["schema_version"],
        "role": role,
        "provider": provider,
        "requested_model_alias": expected_alias,
        "selected_model_alias": selected,
        "status": status,
        "reason_code": reason_code,
        "reason": reason,
        "runtime_evidence": matched if matched else evidence_records,
        "provider_fallback_used": False,
        "model_fallback_used": False,
        "tool_permissions_granted": False,
        "write_scope_granted": False,
    }


def load_policy(path: Path) -> dict[str, Any]:
    policy, _ = _load_json(path)
    required = {"schema_version", "profile_id", "provider", "execution_mode", "roles", "requirements", "fallback", "authority"}
    if set(policy) != required or policy.get("schema_version") != "1.0.0":
        raise RouterInputError("Router profile fields or version are invalid.")
    if policy["provider"] != "claude-code" or policy["execution_mode"] != "local-cli":
        raise RouterInputError("Only the configured Claude Code local CLI profile is supported.")
    if policy["fallback"] != {"provider_fallback": False, "model_fallback": False}:
        raise RouterInputError("Provider and model fallback must remain disabled.")
    if policy["authority"] != {
        "task_state_source": "engineering-os",
        "tools_granted_by_router": False,
        "write_scope_granted_by_router": False,
    }:
        raise RouterInputError("Router authority boundary changed.")
    if policy["requirements"].get("preflight_scenario") != "bounded_workspace_edit":
        raise RouterInputError("Unexpected preflight scenario.")
    if not policy["requirements"].get("require_operator_preflight_pass"):
        raise RouterInputError("A passing operator preflight is mandatory.")
    if not policy["roles"] or any(alias not in {"haiku", "sonnet", "opus"} for alias in policy["roles"].values()):
        raise RouterInputError("Router roles must map to supported Claude Code aliases.")
    return policy


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    resolve = subparsers.add_parser("resolve", help="Resolve a role only when matching preflight evidence passes")
    resolve.add_argument("--role", required=True)
    resolve.add_argument("--evidence", type=Path, action="append", default=[])
    resolve.add_argument("--policy", type=Path, default=DEFAULT_POLICY)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        policy = load_policy(args.policy)
        decision = resolve_route(args.role, args.evidence, policy)
    except (OSError, RouterInputError) as error:
        print(json.dumps({"status": "blocked", "reason_code": "invalid_router_input", "reason": str(error)}, indent=2))
        return 2
    print(json.dumps(decision, indent=2))
    return 0 if decision["status"] == "allowed" else 2


if __name__ == "__main__":
    raise SystemExit(main())
