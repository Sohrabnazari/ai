#!/usr/bin/env python3
"""Run documented, read-only provider CLI status probes and record verified plan labels.

Only allowlisted authentication method/status fields are persisted. Raw CLI
output, account identity, environment variables, credentials and usage data are
never stored. Plan tiers require explicit operator confirmation in the official
provider account portal; CLI login status is not plan evidence.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from provider_account_inventory import validate_inventory

ROOT = Path(__file__).resolve().parents[1]
AUTH_METHODS = {
    "claude_subscription", "oauth_token", "chatgpt_subscription",
    "api_key", "third_party", "workload_identity", "none", "unknown",
}
BILLING_MODES = {"subscription", "free", "api_metered", "enterprise_contract"}
CLAUDE_METHODS = {
    "claude.ai": "claude_subscription",
    "oauth_token": "oauth_token",
    "api_key": "api_key",
    "api_key_helper": "api_key",
    "third_party": "third_party",
    "none": "none",
}


class ProbeError(ValueError):
    """Raised when a local account probe or attestation is invalid."""


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_inventory(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.expanduser().read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ProbeError("Could not read a valid local inventory file.") from exc
    validate_inventory(data)
    return data


def find_account(data: dict[str, Any], account_ref: str) -> dict[str, Any]:
    matches = [item for item in data["accounts"] if item["account_ref"] == account_ref]
    if len(matches) != 1:
        raise ProbeError("The symbolic account reference was not found exactly once.")
    return matches[0]


def run_read_only_command(executable: str, args: list[str], runner=subprocess.run):
    command = shutil.which(executable)
    if not command:
        raise ProbeError(f"Required provider CLI was not found: {executable}.")
    try:
        result = runner(
            [command, *args],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
            shell=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ProbeError("The read-only provider status command could not complete.") from exc
    if result.returncode not in {0, 1}:
        raise ProbeError("The provider status command returned an unexpected exit code; raw output was discarded.")
    return result


def probe_auth(data: dict[str, Any], account_ref: str, client: str, *, executable: str | None = None,
               now: str | None = None, runner=subprocess.run) -> dict[str, Any]:
    account = find_account(data, account_ref)
    if client == "claude-code":
        if account["provider_id"] != "anthropic" or account["client_id"] != "claude-code":
            raise ProbeError("Claude Code probes require an Anthropic / claude-code inventory slot.")
        result = run_read_only_command(executable or "claude", ["auth", "status"], runner)
        try:
            payload = json.loads(result.stdout)
        except json.JSONDecodeError as exc:
            raise ProbeError("Claude auth status did not return JSON; raw output was discarded.") from exc
        raw_method = payload.get("authMethod", "unknown") if isinstance(payload, dict) else "unknown"
        method = CLAUDE_METHODS.get(raw_method, "unknown")
        connected = result.returncode == 0 and method not in {"none"}
    elif client == "codex-cli":
        if account["provider_id"] != "openai" or account["client_id"] != "codex-cli":
            raise ProbeError("Codex CLI probes require an OpenAI / codex-cli inventory slot.")
        result = run_read_only_command(executable or "codex", ["login", "status"], runner)
        output = result.stdout.lower()
        if "logged in using chatgpt" in output:
            method = "chatgpt_subscription"
        elif "logged in using api key" in output or "logged in using an api key" in output:
            method = "api_key"
        elif "logged in using workload identity" in output:
            method = "workload_identity"
        else:
            method = "unknown"
        connected = result.returncode == 0
    else:
        raise ProbeError("Only documented Claude Code and Codex CLI auth-status probes are supported.")

    account["auth_state"] = "connected" if connected else "disconnected"
    account["auth_method"] = method if connected else "none"
    account["auth_evidence"] = {
        "level": "observed",
        "source": "provider_cli",
        "verified_at": now or now_iso(),
    }
    data["generated_at"] = now or now_iso()
    validate_inventory(data)
    return {
        "account_ref": account_ref,
        "auth_state": account["auth_state"],
        "auth_method": account["auth_method"],
        "evidence_level": "observed",
        "plan_tier_changed": False,
        "raw_cli_output_saved": False,
    }


def attest_plan(data: dict[str, Any], account_ref: str, billing_mode: str, tier_id: str,
                tier_label: str, *, now: str | None = None) -> dict[str, Any]:
    account = find_account(data, account_ref)
    if billing_mode not in BILLING_MODES:
        raise ProbeError("Unsupported billing mode.")
    if not isinstance(tier_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", tier_id):
        raise ProbeError("tier_id must be a provider-defined non-identifying slug.")
    if tier_id == "unknown" or billing_mode == "unknown":
        raise ProbeError("Unknown plans must remain unknown; do not attest them.")
    if not isinstance(tier_label, str) or not tier_label.strip() or len(tier_label) > 100 or "@" in tier_label or "\n" in tier_label:
        raise ProbeError("tier_label must be a short provider plan label, not an account identity.")
    if billing_mode == "free" and tier_id != "free":
        raise ProbeError("Free billing mode must use tier_id=free.")
    observed = now or now_iso()
    account["plan"] = {
        "billing_mode": billing_mode,
        "tier_id": tier_id,
        "tier_label": tier_label.strip(),
        "evidence": {
            "level": "operator_verified",
            "source": "official_account_portal",
            "verified_at": observed,
        },
    }
    data["generated_at"] = observed
    validate_inventory(data)
    return {
        "account_ref": account_ref,
        "billing_mode": billing_mode,
        "tier_id": tier_id,
        "tier_label": tier_label.strip(),
        "evidence_level": "operator_verified",
        "usage_changed": False,
        "capabilities_changed": False,
    }


def confirm_account(data: dict[str, Any], account_ref: str, confirmed: bool, *, now: str | None = None) -> dict[str, Any]:
    account = find_account(data, account_ref)
    if not confirmed:
        raise ProbeError("Explicit confirmation is required after matching the local CLI session to the official account page.")
    if account["auth_state"] != "connected" or account["auth_evidence"]["level"] != "observed":
        raise ProbeError("Run a supported auth probe first; only observed connected sessions can be confirmed.")
    observed = now or now_iso()
    account["auth_evidence"] = {
        "level": "operator_verified",
        "source": "manual_entry",
        "verified_at": observed,
    }
    data["generated_at"] = observed
    validate_inventory(data)
    return {"account_ref": account_ref, "auth_state": "connected", "auth_evidence": "operator_verified"}


def save_inventory(path: Path, data: dict[str, Any]) -> None:
    target = path.expanduser()
    resolved = target.resolve()
    if resolved == ROOT or ROOT in resolved.parents:
        raise ProbeError("Real account inventories must remain outside the repository.")
    if target.is_symlink() or not target.is_file():
        raise ProbeError("Inventory must be an existing regular file, not a symlink.")
    validate_inventory(data)
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    fd, temporary = tempfile.mkstemp(prefix=".provider-account-inventory-", dir=resolved.parent)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, resolved)
        os.chmod(resolved, 0o600)
    except Exception:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    probe = sub.add_parser("probe-auth", help="observe only a supported local CLI auth status")
    probe.add_argument("--inventory", required=True, type=Path)
    probe.add_argument("--account-ref", required=True)
    probe.add_argument("--client", choices=["claude-code", "codex-cli"], required=True)
    probe.add_argument("--executable", help="optional executable name/path override")

    plan = sub.add_parser("attest-plan", help="record a plan tier you checked in the official account portal")
    plan.add_argument("--inventory", required=True, type=Path)
    plan.add_argument("--account-ref", required=True)
    plan.add_argument("--billing-mode", choices=sorted(BILLING_MODES), required=True)
    plan.add_argument("--tier-id", required=True)
    plan.add_argument("--tier-label", required=True)

    confirm = sub.add_parser("confirm-account", help="confirm the observed local CLI login matches this symbolic account")
    confirm.add_argument("--inventory", required=True, type=Path)
    confirm.add_argument("--account-ref", required=True)
    confirm.add_argument("--confirm", action="store_true", required=True)

    args = parser.parse_args(argv)
    try:
        data = load_inventory(args.inventory)
        if args.command == "probe-auth":
            summary = probe_auth(data, args.account_ref, args.client, executable=args.executable)
        elif args.command == "attest-plan":
            summary = attest_plan(data, args.account_ref, args.billing_mode, args.tier_id, args.tier_label)
        else:
            summary = confirm_account(data, args.account_ref, args.confirm)
        save_inventory(args.inventory, data)
        print(json.dumps(summary, indent=2))
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print("provider account probe error: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
