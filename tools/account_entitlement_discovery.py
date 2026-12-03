#!/usr/bin/env python3
"""Discover local provider CLI availability and capture account plan evidence safely.

This tool does not log in, inspect credential stores, call provider APIs, read browser
profiles, or infer subscription tier/quota from installed commands. Plan details are
entered by the operator from the provider's own account UI and stored outside the repo.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import account_entitlement_inventory as inventory_tools  # noqa: E402

PROVIDERS = {
    "openai": {"product": "ChatGPT / Codex", "commands": ["codex"]},
    "anthropic": {"product": "Claude / Claude Code", "commands": ["claude"]},
    "xai": {"product": "Grok", "commands": ["grok", "agent"]},
    "cursor": {"product": "Cursor", "commands": ["cursor-agent"]},
    "google": {"product": "Gemini", "commands": ["gemini"]},
}
TIERS = ["free", "paid_individual", "paid_team", "enterprise", "custom", "unknown"]
STATUSES = ["active", "trial", "expired", "suspended", "not_applicable", "unknown"]
BILLING = ["subscription", "included", "api_metered", "local", "unknown"]
AUTH_METHODS = ["provider_cli", "browser_sso", "organization_sso", "api_key", "local", "unknown"]
AUTH_STATUSES = ["verified", "unverified", "expired", "unavailable", "unknown"]
ALIAS_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,63}$")
EMAIL_RE = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def default_inventory_path() -> Path:
    config_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return config_home / "ai-dev-kit" / "account-entitlements.json"


def detect_local_tools(which: Callable[[str], str | None] = shutil.which) -> dict:
    """Check only executable presence. Never execute provider commands or inspect auth."""
    rows = []
    for provider, config in PROVIDERS.items():
        commands = [
            {"name": command, "installed": which(command) is not None,
             "classification": "candidate_only" if command == "agent" else "provider_named"}
            for command in config["commands"]
        ]
        rows.append({
            "provider": provider,
            "product": config["product"],
            "commands": commands,
            "cli_available": any(item["installed"] and item["classification"] == "provider_named" for item in commands),
            "candidate_cli_available": any(item["installed"] and item["classification"] == "candidate_only" for item in commands),
            "plan_tier": "not_inspected",
            "authentication": "not_inspected",
            "quota": "not_inspected",
        })
    return {
        "captured_at": utc_now(),
        "inspection": "executable_presence_only",
        "providers": rows,
        "safety": {
            "commands_executed": False,
            "credential_stores_read": False,
            "browser_profiles_read": False,
            "provider_apis_called": False,
        },
    }


def _safe_text(value: str, field: str, *, allow_empty: bool = False) -> str | None:
    value = value.strip()
    if not value and allow_empty:
        return None
    if not value or EMAIL_RE.search(value) or len(value) > 120:
        raise inventory_tools.InventoryError(f"{field} must be non-empty, short, and contain no email/account identifier.")
    return value


def build_account_record(
    *,
    provider: str,
    account_ref: str,
    plan_tier: str,
    plan_name: str | None,
    subscription_status: str,
    billing_mode: str,
    auth_method: str,
    auth_status: str,
    models: list[str],
    captured_at: str | None = None,
) -> dict:
    captured_at = captured_at or utc_now()
    if provider not in PROVIDERS:
        raise inventory_tools.InventoryError("Unsupported provider.")
    if not ALIAS_RE.fullmatch(account_ref):
        raise inventory_tools.InventoryError("account_ref must be a non-identifying alias (2-64 lowercase characters).")
    if plan_tier not in TIERS or subscription_status not in STATUSES or billing_mode not in BILLING:
        raise inventory_tools.InventoryError("Invalid plan tier, subscription status, or billing mode.")
    if auth_method not in AUTH_METHODS or auth_status not in AUTH_STATUSES:
        raise inventory_tools.InventoryError("Invalid authentication method or status.")
    if auth_method == "api_key" and billing_mode != "api_metered":
        raise inventory_tools.InventoryError("API-key authentication must be recorded as api_metered, never as subscription access.")
    plan_name = _safe_text(plan_name or "", "plan_name", allow_empty=True)
    tier_known = plan_tier != "unknown"
    evidence = {
        "source": "provider_account_ui" if tier_known else "unknown",
        "confidence": "observed" if tier_known else "unknown",
        "observed_at": captured_at,
    }
    capabilities = []
    for raw_model in models:
        model = _safe_text(raw_model, "model capability")
        capabilities.append({
            "kind": "model",
            "name": model,
            "status": "enabled",
            "evidence": {
                "source": "provider_account_ui",
                "confidence": "observed",
                "observed_at": captured_at,
            },
        })
    return {
        "account_ref": account_ref,
        "provider": provider,
        "product": PROVIDERS[provider]["product"],
        "plan_tier": plan_tier,
        "plan_name": plan_name,
        "subscription_status": subscription_status,
        "billing_mode": billing_mode,
        "authentication": {
            "method": auth_method,
            "status": auth_status,
            "verified_at": captured_at if auth_status == "verified" else None,
        },
        "tier_evidence": evidence,
        "capabilities": capabilities,
        "quota": {
            "state": "unknown",
            "source": "unknown",
            "confidence": "unknown",
            "observed_at": captured_at,
        },
    }


def empty_inventory() -> dict:
    return {
        "schema_version": "1.0.0",
        "inventory_id": "local-account-inventory",
        "captured_at": utc_now(),
        "storage_scope": "local_private",
        "accounts": [],
        "privacy": {
            "credentials_saved": False,
            "account_identifiers_saved": False,
            "emails_saved": False,
            "cookies_saved": False,
            "raw_usage_exports_saved": False,
        },
    }


def _local_path(path: Path) -> Path:
    target = path.expanduser().absolute()
    resolved_root = ROOT.resolve()
    resolved_target = target.resolve(strict=False)
    try:
        resolved_target.relative_to(resolved_root)
    except ValueError:
        pass
    else:
        raise inventory_tools.InventoryError("Account inventory must stay outside the Git repository.")
    if target.is_symlink():
        raise inventory_tools.InventoryError("Refusing to follow a symlink for account inventory.")
    return target


def write_private_inventory(path: Path, data: dict) -> None:
    target = _local_path(path)
    inventory_tools.validate_inventory(data)
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if target.exists() and not target.is_file():
        raise inventory_tools.InventoryError("Inventory destination must be a regular file.")
    fd, temp_name = tempfile.mkstemp(prefix=".account-inventory-", dir=target.parent)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
            handle.write("\n")
        os.replace(temp_name, target)
        target.chmod(0o600)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def load_or_create_inventory(path: Path) -> dict:
    target = _local_path(path)
    if not target.exists():
        return empty_inventory()
    data = inventory_tools.load_json(target)
    inventory_tools.validate_inventory(data)
    return data


def prompt_choice(label: str, choices: list[str], input_fn: Callable[[str], str]) -> str:
    rendered = "/".join(choices)
    while True:
        value = input_fn(f"{label} ({rendered}): ").strip()
        if value in choices:
            return value
        print(f"Choose one of: {rendered}", file=sys.stderr)


def prompt_capture(provider: str, input_fn: Callable[[str], str] = input) -> dict:
    if provider not in PROVIDERS:
        raise inventory_tools.InventoryError("Unsupported provider.")
    default_ref = f"{provider}-primary"
    alias = input_fn(f"Non-identifying account alias [{default_ref}]: ").strip() or default_ref
    tier = prompt_choice("Plan tier (use exact plan name below for clarity)", TIERS, input_fn)
    plan_name = input_fn("Exact plan label shown in the provider account UI (optional): ").strip()
    status = prompt_choice("Subscription status", STATUSES, input_fn)
    billing = prompt_choice("Billing mode", BILLING, input_fn)
    auth_method = prompt_choice("Authentication method", AUTH_METHODS, input_fn)
    auth_status = prompt_choice("CLI/session authentication status (self-reported)", AUTH_STATUSES, input_fn)
    model_text = input_fn("Models explicitly shown as available in the account UI (comma-separated; blank if unknown): ")
    models = [part.strip() for part in model_text.split(",") if part.strip()]
    print("Quota is deliberately recorded as unknown. Plan tier and model access do not prove remaining quota.")
    return build_account_record(
        provider=provider,
        account_ref=alias,
        plan_tier=tier,
        plan_name=plan_name,
        subscription_status=status,
        billing_mode=billing,
        auth_method=auth_method,
        auth_status=auth_status,
        models=models,
    )


def report_inventory(data: dict) -> dict:
    rows = []
    for account in data["accounts"]:
        models = [item["name"] for item in account["capabilities"] if item["kind"] == "model"] or ["(none recorded)"]
        for model in models:
            eligibility = inventory_tools.evaluate_account(account, model)
            rows.append({
                "account_ref": account["account_ref"],
                "provider": account["provider"],
                "product": account["product"],
                "plan_tier": account["plan_tier"],
                "plan_name": account["plan_name"],
                "subscription_status": account["subscription_status"],
                "billing_mode": account["billing_mode"],
                "authentication": account["authentication"]["status"],
                "model": model,
                "quota": account["quota"]["state"],
                **eligibility,
            })
    return {"inventory_valid": True, "account_count": len(data["accounts"]), "accounts": rows}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="show installed provider CLI executables; no commands are run")
    capture = sub.add_parser("capture", help="guided local capture of a plan tier from the provider account UI")
    capture.add_argument("--provider", required=True, choices=sorted(PROVIDERS))
    capture.add_argument("--inventory", type=Path, default=default_inventory_path())
    capture.add_argument("--replace-existing", action="store_true")
    report = sub.add_parser("report", help="show recorded plan tiers and account/dispatch eligibility")
    report.add_argument("--inventory", type=Path, default=default_inventory_path())
    args = parser.parse_args()
    try:
        if args.command == "doctor":
            print(json.dumps(detect_local_tools(), indent=2))
            return 0
        if args.command == "capture":
            path = _local_path(args.inventory)
            data = load_or_create_inventory(path)
            record = prompt_capture(args.provider)
            existing = next((i for i, item in enumerate(data["accounts"]) if item["account_ref"] == record["account_ref"]), None)
            if existing is not None and not args.replace_existing:
                raise inventory_tools.InventoryError("Account alias already exists; use --replace-existing to update it.")
            if existing is None:
                data["accounts"].append(record)
            else:
                data["accounts"][existing] = record
            data["captured_at"] = utc_now()
            write_private_inventory(path, data)
            print(f"Saved {record['provider']} plan evidence to local-private inventory: {path}")
            print("No credentials, account IDs, emails, cookies, or quota values were collected.")
            return 0
        path = _local_path(args.inventory)
        data = inventory_tools.load_json(path)
        inventory_tools.validate_inventory(data)
        print(json.dumps(report_inventory(data), indent=2))
        return 0
    except inventory_tools.InventoryError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
