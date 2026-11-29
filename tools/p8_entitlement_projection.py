#!/usr/bin/env python3
"""Project canonical private account evidence into the provider-neutral P8 contract.

This is an offline, read-only adapter. It does not log in, call provider APIs,
read credentials, change account state, or copy usage values. P7 remains the
sole usage/recovery authority.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import account_entitlements
import claude_entitlements
import provider_account_inventory

ROOT = Path(__file__).resolve().parents[1]
MAX_INPUT_BYTES = 2 * 1024 * 1024
ACCOUNT_REF_RE = re.compile(r"^acct_[a-z0-9][a-z0-9-]{1,48}$")
P8_TIERS = {
    "free", "paid", "plus", "pro", "max", "team", "business",
    "enterprise", "premium", "premium_plus", "ultra", "other", "unknown",
}
BILLING_MODES = {
    "subscription": "subscription",
    "free": "free",
    "api_metered": "api",
    "enterprise_contract": "managed_workspace",
    "unknown": "unknown",
}
PROVIDERS = {
    "anthropic": "claude_code",
    "openai": "openai",
    "xai": "xai",
    "google": "google",
    "cursor": "cursor",
}
INVENTORY_EVIDENCE_SOURCES = {
    "official_account_portal": "operator_assertion",
    "official_provider_api": "provider_account_api",
    "provider_cli": "provider_cli",
    "manual_entry": "manual_import",
    "unknown": "unknown",
}
CLAUDE_EVIDENCE_SOURCES = {
    "claude_account_settings": "operator_assertion",
    "claude_code_status": "provider_cli",
    "organization_admin": "operator_assertion",
    "runtime_probe": "runtime_probe",
    "operator_attestation": "operator_assertion",
    "unknown": "unknown",
}
CLAUDE_FEATURE_MAP = {
    "cloud_sessions": ("tool_access", "cloud_sessions"),
    "computer_use": ("computer_use", None),
    "agent_teams": ("tool_access", "agent_teams"),
    "fable": ("tool_access", "fable"),
    "claude_code": ("tool_access", "claude_code"),
    "context_window": ("context_window", None),
    "parallel_sessions": ("parallel_sessions", None),
    "structured_output": ("structured_output", None),
    "priority_access": ("priority_access", None),
    "api_access": ("api_access", None),
}
INVENTORY_FEATURE_MAP = {
    "computer_use": ("computer_use", None),
    "context_window": ("context_window", None),
    "parallel_sessions": ("parallel_sessions", None),
    "usage_window": ("usage_window", None),
    "priority_access": ("priority_access", None),
    "api.access": ("api_access", None),
    "api_access": ("api_access", None),
    "structured_output": ("structured_output", None),
    "coding_agent.cli": ("tool_access", "coding_agent.cli"),
    "claude_code": ("tool_access", "claude_code"),
    "cloud_sessions": ("tool_access", "cloud_sessions"),
    "agent_teams": ("tool_access", "agent_teams"),
    "fable": ("tool_access", "fable"),
    "chatgpt.web": ("tool_access", "chatgpt.web"),
}
CONFIDENCE_RANK = {"unknown": 0, "operator_asserted": 1, "observed": 2, "authoritative": 3}


class ProjectionError(ValueError):
    """Invalid or conflicting source evidence, or unsafe output path."""


def account_ref_digest(account_ref: str) -> str:
    if not isinstance(account_ref, str) or ACCOUNT_REF_RE.fullmatch(account_ref) is None:
        raise ProjectionError("account_ref must be an opaque acct_ alias")
    return hashlib.sha256(account_ref.encode("utf-8")).hexdigest()


def load_json(path: Path) -> Any:
    try:
        if path.is_symlink():
            raise ProjectionError("Refusing symlinked input files")
        if path.stat().st_size > MAX_INPUT_BYTES:
            raise ProjectionError("Input exceeds the 2 MiB size limit")
        return json.loads(path.read_text(encoding="utf-8"))
    except ProjectionError:
        raise
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ProjectionError(f"Cannot read JSON input {path.name}: {exc}") from exc


def _map_evidence_level(level: str, *, capability: bool = False) -> str:
    if level == "authoritative":
        return "authoritative"
    if level == "operator_verified":
        return "observed" if capability else "operator_asserted"
    if level == "observed":
        return "observed"
    return "unknown"


def _map_inventory_state(state: str, level: str) -> str:
    if level == "unknown":
        return "unknown"
    if state == "available" and level in {"authoritative", "operator_verified"}:
        return "available"
    if state == "unavailable" and level in {"authoritative", "operator_verified", "observed"}:
        return "unavailable"
    return "unknown"


def _add_capability(
    output: list[dict],
    *,
    key: str,
    state: str,
    source: str,
    confidence: str,
    value: str | None = None,
    verified_at: str | None = None,
) -> None:
    item = {"key": key, "state": state, "source": source, "confidence": confidence}
    if value is not None:
        item["value"] = value
    if verified_at is not None and confidence != "unknown":
        item["verified_at"] = verified_at
    output.append(item)


def _merge_capabilities(items: list[dict]) -> list[dict]:
    merged: dict[tuple[str, str | None], dict] = {}
    for item in items:
        identity = (item["key"], item.get("value"))
        current = merged.get(identity)
        if current is None:
            merged[identity] = item
            continue
        left_state, right_state = current["state"], item["state"]
        if left_state != right_state and left_state != "unknown" and right_state != "unknown":
            conflict = {
                "key": item["key"],
                "state": "unknown",
                "source": "unknown",
                "confidence": "unknown",
            }
            if item.get("value") is not None:
                conflict["value"] = item["value"]
            merged[identity] = conflict
            continue
        if left_state == "unknown" and right_state != "unknown":
            merged[identity] = item
            continue
        if right_state == "unknown" and left_state != "unknown":
            continue
        left_rank = CONFIDENCE_RANK[current["confidence"]]
        right_rank = CONFIDENCE_RANK[item["confidence"]]
        if right_rank > left_rank:
            merged[identity] = item
        elif right_rank == left_rank and item.get("verified_at", "") > current.get("verified_at", ""):
            merged[identity] = item
    return sorted(merged.values(), key=lambda item: (item["key"], item.get("value", "")))


def _inventory_capabilities(account: dict) -> list[dict]:
    output = []
    for capability in account["capabilities"]:
        capability_id = capability["capability_id"]
        evidence = capability["evidence"]
        level = evidence["level"]
        state = _map_inventory_state(capability["state"], level)
        confidence = _map_evidence_level(level, capability=True)
        source = INVENTORY_EVIDENCE_SOURCES[evidence["source"]]
        verified_at = evidence["verified_at"]
        mapped = INVENTORY_FEATURE_MAP.get(capability_id)
        if mapped is None and capability_id.startswith("tool."):
            mapped = ("tool_access", capability_id)
        if mapped is None and capability_id.startswith("model."):
            for model in capability.get("models", []):
                _add_capability(
                    output,
                    key="model_access",
                    value=model,
                    state=state,
                    source=source,
                    confidence=confidence,
                    verified_at=verified_at,
                )
            continue
        if mapped is None:
            continue
        key, value = mapped
        _add_capability(
            output,
            key=key,
            value=value,
            state=state,
            source=source,
            confidence=confidence,
            verified_at=verified_at,
        )
    return output


def _claude_capabilities(evidence: dict, now: datetime) -> list[dict]:
    output = []
    for capability in evidence["capabilities"]:
        mapped = CLAUDE_FEATURE_MAP.get(capability["name"])
        if mapped is None:
            continue
        key, value = mapped
        verified = capability["verified"]
        state = {
            "eligible": "available",
            "ineligible": "unavailable",
            "unknown": "unknown",
        }[capability["state"]]
        confidence = "observed" if verified else "unknown"
        if not verified:
            state = "unknown"
        expires_at = capability.get("expires_at")
        if expires_at is not None:
            expiry = datetime.fromisoformat(expires_at.replace("Z", "+00:00"))
            if expiry.astimezone(timezone.utc) <= now:
                state = "unknown"
                confidence = "unknown"
        source = CLAUDE_EVIDENCE_SOURCES[capability["evidence_source"]]
        _add_capability(
            output,
            key=key,
            value=value,
            state=state,
            source=source,
            confidence=confidence,
            verified_at=capability["observed_at"] if verified and state != "unknown" else None,
        )
    return output


def _provider_name(provider_id: str, client_id: str) -> str:
    if provider_id == "openai" and client_id in {"codex", "codex-cli"}:
        return "openai_codex"
    return PROVIDERS.get(provider_id, "other")


def _plan_tier(tier_id: str) -> str:
    aliases = {
        "paid_individual": "paid",
        "claude_pro": "pro",
        "claude_max": "max",
        "claude_ultra": "ultra",
        "free_tier": "free",
    }
    tier = aliases.get(tier_id, tier_id)
    return tier if tier in P8_TIERS else ("unknown" if tier in {"unknown", "unverified"} else "other")


def _validate_claude_join(account: dict, evidence: dict) -> None:
    if account["provider_id"] != "anthropic":
        raise ProjectionError("Claude-specific evidence can only be joined to an Anthropic inventory account")
    expected_digest = account_ref_digest(account["account_ref"])
    if evidence.get("account_ref_sha256") != expected_digest:
        raise ProjectionError("Claude evidence account_ref_sha256 does not match the selected opaque inventory alias")
    billing_mode = account["plan"]["billing_mode"]
    account_mode = evidence["account_mode"]
    compatible = {
        "claude_subscription": {"subscription", "free"},
        "api_key": {"api_metered"},
        "third_party_provider": {"enterprise_contract", "unknown"},
        "unknown": {"subscription", "free", "api_metered", "enterprise_contract", "unknown"},
    }
    if billing_mode not in compatible[account_mode]:
        raise ProjectionError("Claude account mode conflicts with canonical inventory billing mode")
    inventory_tier = _plan_tier(account["plan"]["tier_id"])
    claude_tier = _plan_tier(evidence["plan_tier"])
    if evidence["plan_verified"] and claude_tier != "unknown" and inventory_tier != "unknown" and claude_tier != inventory_tier:
        raise ProjectionError("Claude plan evidence conflicts with the canonical inventory tier")


def project_snapshot(
    inventory_data: dict,
    account_ref: str,
    claude_evidence: dict | None = None,
    *,
    now: datetime | None = None,
) -> dict:
    try:
        provider_account_inventory.validate_inventory(inventory_data)
    except (ValueError, SystemExit) as exc:
        raise ProjectionError(f"Provider inventory validation failed: {exc}") from exc
    if ACCOUNT_REF_RE.fullmatch(account_ref) is None:
        raise ProjectionError("account_ref must be an opaque acct_ alias")
    matches = [account for account in inventory_data["accounts"] if account["account_ref"] == account_ref]
    if len(matches) != 1:
        raise ProjectionError("Selected account_ref is not present exactly once in the private inventory")
    account = matches[0]

    if claude_evidence is not None:
        try:
            claude_entitlements.validate(claude_evidence)
        except (ValueError, SystemExit) as exc:
            raise ProjectionError(f"Claude feature evidence validation failed: {exc}") from exc
        _validate_claude_join(account, claude_evidence)

    auth_state = {
        "connected": "authenticated",
        "disconnected": "not_authenticated",
        "expired": "expired",
        "unknown": "unknown",
    }[account["auth_state"]]
    auth_level = account["auth_evidence"]["level"]
    auth_confidence = _map_evidence_level(auth_level)
    auth_method = "unknown"
    if claude_evidence is not None:
        auth_method = {
            "claude_subscription": "native_subscription",
            "api_key": "provider_api",
            "third_party_provider": "managed_workspace",
            "unknown": "unknown",
        }[claude_evidence["account_mode"]]

    plan = account["plan"]
    plan_evidence = plan["evidence"]
    plan_confidence = _map_evidence_level(plan_evidence["level"])
    plan_source = INVENTORY_EVIDENCE_SOURCES[plan_evidence["source"]]
    plan_record = {
        "tier": _plan_tier(plan["tier_id"]),
        "status": "unknown",
        "evidence_source": plan_source,
        "confidence": plan_confidence,
    }
    if plan["tier_label"]:
        plan_record["label"] = plan["tier_label"][:80]
    if plan_evidence["verified_at"] is not None:
        plan_record["verified_at"] = plan_evidence["verified_at"]

    authentication = {
        "state": auth_state,
        "method": auth_method,
        "confidence": auth_confidence,
    }
    if account["auth_evidence"]["verified_at"] is not None:
        authentication["verified_at"] = account["auth_evidence"]["verified_at"]

    now_utc = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    capabilities = _inventory_capabilities(account)
    if claude_evidence is not None:
        capabilities.extend(_claude_capabilities(claude_evidence, now_utc))
    capabilities = _merge_capabilities(capabilities)

    snapshot = {
        "schema_version": "1.0.0",
        "snapshot_id": f"p8-projection-{inventory_data['inventory_id']}-{account_ref}",
        "account_ref": account_ref,
        "provider": _provider_name(account["provider_id"], account["client_id"]),
        "captured_at": inventory_data["generated_at"],
        "account_state": "available" if auth_state == "authenticated" else "unavailable" if auth_state in {"not_authenticated", "expired"} else "unknown",
        "authentication": authentication,
        "billing_mode": BILLING_MODES[plan["billing_mode"]],
        "plan": plan_record,
        "capabilities": capabilities,
        # P7 remains the sole usage authority. Never copy the inventory's usage summary.
        "usage": {"state": "unknown", "source": "unknown", "confidence": "unknown"},
        "source": "canonical_projection_from_provider_inventory"
        + ("_and_claude_feature_evidence" if claude_evidence is not None else ""),
    }
    try:
        account_entitlements.validate_snapshot(snapshot)
    except SystemExit as exc:
        raise ProjectionError(f"Projected P8 snapshot failed contract validation: {exc}") from exc
    return snapshot


def ensure_private_output(path: Path) -> Path:
    path = path.expanduser()
    if path.is_symlink():
        raise ProjectionError("Refusing a symlinked output path")
    resolved = path.resolve()
    try:
        resolved.relative_to(ROOT.resolve())
    except ValueError:
        pass
    else:
        raise ProjectionError("Private P8 snapshots must be written outside the repository")
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if os.name == "posix":
        path.parent.chmod(0o700)
    return path


def write_private_snapshot(path: Path, snapshot: dict) -> None:
    path = ensure_private_output(path)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = None
    created = False
    completed = False
    try:
        fd = os.open(path, flags, 0o600)
        created = True
        if os.name == "posix":
            os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            fd = None
            json.dump(snapshot, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        completed = True
    except FileExistsError as exc:
        raise ProjectionError(f"Refusing to overwrite existing snapshot: {path.name}") from exc
    except OSError as exc:
        raise ProjectionError(f"Cannot write private P8 snapshot: {exc}") from exc
    finally:
        if fd is not None:
            os.close(fd)
        if created and not completed:
            path.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    hash_ref = sub.add_parser("hash-ref", help="print the SHA-256 digest of an opaque local account alias")
    hash_ref.add_argument("--account-ref", required=True)
    project = sub.add_parser("project", help="project one private inventory account into the P8 entitlement contract")
    project.add_argument("--inventory", type=Path, required=True)
    project.add_argument("--account-ref", required=True)
    project.add_argument("--claude-evidence", type=Path)
    project.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "hash-ref":
            print(account_ref_digest(args.account_ref))
            return 0
        inventory = load_json(args.inventory)
        evidence = load_json(args.claude_evidence) if args.claude_evidence else None
        snapshot = project_snapshot(inventory, args.account_ref, evidence)
        write_private_snapshot(args.output, snapshot)
        print(json.dumps({
            "written": True,
            "account_ref": snapshot["account_ref"],
            "provider": snapshot["provider"],
            "plan_tier": snapshot["plan"]["tier"],
            "billing_mode": snapshot["billing_mode"],
            "capability_count": len(snapshot["capabilities"]),
            "usage_copied": False,
            "output": str(args.output.expanduser()),
        }, indent=2))
        return 0
    except (ProjectionError, OSError, ValueError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
