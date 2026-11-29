#!/usr/bin/env python3
"""Discover local provider CLI availability and capture account plan evidence safely.

The default doctor checks executable presence only. The opt-in Claude probe runs the
provider-documented auth-status command and retains only an allowlisted auth summary;
it never returns credential values or configuration paths. Plan details are entered
by the operator from the provider account UI and stored outside the repository.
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
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import account_entitlements as inventory_tools  # noqa: E402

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
AUTH_SOURCES = {"operator_self_report", "claude_auth_status", "unknown"}
AUTH_METHOD_DETAILS = {"none", "claude.ai", "oauth_token", "api_key", "api_key_helper", "third_party", "unknown"}
AUTH_ENV_ALLOWLIST = {"PATH", "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_CONFIG_HOME", "XDG_DATA_HOME", "CLAUDE_CONFIG_DIR", "LANG", "LC_ALL", "SYSTEMROOT", "WINDIR"}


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



def _auth_probe_result(
    *,
    status: str = "unknown",
    auth_method: str = "unknown",
    login_expires_at: str | None = None,
    reason_code: str,
    command_executed: bool = False,
) -> dict:
    return {
        "schema_version": "1.0.0",
        "provider": "anthropic",
        "source": "claude_auth_status",
        "status": status,
        "auth_method": auth_method,
        "login_expires_at": login_expires_at,
        "reason_code": reason_code,
        "command_executed": command_executed,
        "plan_tier": "not_inspected",
        "model_entitlements": "not_inspected",
        "quota": "not_inspected",
        "raw_output_retained": False,
        "config_directory_retained": False,
        "credential_values_retained": False,
        "account_enumeration": False,
    }


def probe_claude_auth(
    *,
    which: Callable[[str], str | None] = shutil.which,
    run: Callable = subprocess.run,
    environ: dict[str, str] | None = None,
    timeout_seconds: int = 8,
    now: datetime | None = None,
) -> dict:
    """Run only the documented Claude auth-status command and retain allowlisted fields."""
    if not 1 <= timeout_seconds <= 20:
        raise inventory_tools.InventoryError("timeout_seconds must be between 1 and 20.")
    executable = which("claude")
    if not executable:
        return _auth_probe_result(reason_code="cli_not_installed")
    source_env = os.environ if environ is None else environ
    safe_env = {key: source_env[key] for key in AUTH_ENV_ALLOWLIST if key in source_env}
    try:
        result = run(
            [executable, "auth", "status"],
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
            env=safe_env,
        )
    except subprocess.TimeoutExpired:
        return _auth_probe_result(reason_code="timeout", command_executed=True)
    except (OSError, subprocess.SubprocessError):
        return _auth_probe_result(reason_code="execution_error", command_executed=True)

    stdout = result.stdout if isinstance(result.stdout, str) else ""
    if len(stdout) > 32 * 1024:
        return _auth_probe_result(reason_code="invalid_output", command_executed=True)
    try:
        payload = json.loads(stdout)
    except json.JSONDecodeError:
        return _auth_probe_result(reason_code="invalid_output", command_executed=True)
    if not isinstance(payload, dict):
        return _auth_probe_result(reason_code="invalid_output", command_executed=True)

    auth_method = payload.get("authMethod")
    if not isinstance(auth_method, str) or auth_method not in AUTH_METHOD_DETAILS - {"unknown"}:
        return _auth_probe_result(reason_code="unsupported_auth_method", command_executed=True)

    login_expires_at = None
    expiry_dt = None
    expiry = payload.get("loginExpiresAt")
    if isinstance(expiry, str):
        try:
            parsed = datetime.fromisoformat(expiry.replace("Z", "+00:00"))
            if parsed.tzinfo is not None:
                expiry_dt = parsed.astimezone(timezone.utc)
                login_expires_at = expiry_dt.isoformat(timespec="seconds").replace("+00:00", "Z")
        except ValueError:
            login_expires_at = None

    if result.returncode == 0 and auth_method != "none":
        if expiry_dt is not None and expiry_dt <= (now or datetime.now(timezone.utc)):
            return _auth_probe_result(
                status="expired",
                auth_method=auth_method,
                login_expires_at=login_expires_at,
                reason_code="login_expiry_elapsed",
                command_executed=True,
            )
        return _auth_probe_result(
            status="authenticated",
            auth_method=auth_method,
            login_expires_at=login_expires_at,
            reason_code="status_reported",
            command_executed=True,
        )
    if result.returncode == 1 and auth_method == "none":
        return _auth_probe_result(
            status="unauthenticated",
            auth_method="none",
            reason_code="not_authenticated",
            command_executed=True,
        )
    return _auth_probe_result(reason_code="exit_status_inconsistent", command_executed=True)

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
    auth_source: str = "operator_self_report",
    auth_method_detail: str = "unknown",
    login_expires_at: str | None = None,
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
    if auth_source not in AUTH_SOURCES or auth_method_detail not in AUTH_METHOD_DETAILS:
        raise inventory_tools.InventoryError("Invalid authentication evidence source or method detail.")
    if login_expires_at is not None:
        inventory_tools.parse_time(login_expires_at)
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
            "source": auth_source,
            "auth_method_detail": auth_method_detail,
            "login_expires_at": login_expires_at,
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


def prompt_capture(
    provider: str,
    input_fn: Callable[[str], str] = input,
    auth_probe: dict | None = None,
) -> dict:
    if provider not in PROVIDERS:
        raise inventory_tools.InventoryError("Unsupported provider.")
    default_ref = f"{provider}-primary"
    alias = input_fn(f"Non-identifying account alias [{default_ref}]: ").strip() or default_ref
    tier = prompt_choice("Plan tier (use exact plan name below for clarity)", TIERS, input_fn)
    plan_name = input_fn("Exact plan label shown in the provider account UI (optional): ").strip()
    status = prompt_choice("Subscription status", STATUSES, input_fn)
    billing = prompt_choice("Billing mode", BILLING, input_fn)
    if auth_probe is None:
        auth_method = prompt_choice("Authentication method", AUTH_METHODS, input_fn)
        auth_status = prompt_choice("CLI/session authentication status (self-reported)", AUTH_STATUSES, input_fn)
        auth_source = "operator_self_report"
        auth_method_detail = "unknown"
        login_expires_at = None
    else:
        detail = auth_probe["auth_method"]
        auth_method_detail = detail
        auth_source = "claude_auth_status"
        login_expires_at = auth_probe["login_expires_at"]
        if auth_probe["status"] == "authenticated":
            auth_status = "verified"
            auth_method = "api_key" if detail in {"api_key", "api_key_helper"} else "provider_cli" if detail in {"claude.ai", "oauth_token"} else "unknown"
        elif auth_probe["status"] == "unauthenticated":
            auth_status = "unavailable"
            auth_method = "unknown"
        elif auth_probe["status"] == "expired":
            auth_status = "expired"
            auth_method = "api_key" if detail in {"api_key", "api_key_helper"} else "provider_cli" if detail in {"claude.ai", "oauth_token"} else "unknown"
        else:
            auth_status = "unknown"
            auth_method = "unknown"
        print(f"Claude CLI authentication probe: {auth_probe['status']} ({detail}). Plan tier and quota were not inspected.")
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
        auth_source=auth_source,
        auth_method_detail=auth_method_detail,
        login_expires_at=login_expires_at,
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
                "authentication_method": account["authentication"]["method"],
                "authentication_method_detail": account["authentication"].get("auth_method_detail", "unknown"),
                "authentication_source": account["authentication"].get("source", "unknown"),
                "login_expires_at": account["authentication"].get("login_expires_at"),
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
    capture.add_argument("--probe-auth", action="store_true", help="for Anthropic only, verify the current Claude CLI login using claude auth status")
    probe = sub.add_parser("probe-auth", help="probe only the current Anthropic CLI authentication status")
    probe.add_argument("--provider", choices=["anthropic"], default="anthropic")
    probe.add_argument("--timeout-seconds", type=int, default=8)
    report = sub.add_parser("report", help="show recorded plan tiers and account/dispatch eligibility")
    report.add_argument("--inventory", type=Path, default=default_inventory_path())
    args = parser.parse_args()
    try:
        if args.command == "doctor":
            print(json.dumps(detect_local_tools(), indent=2))
            return 0
        if args.command == "probe-auth":
            print(json.dumps(probe_claude_auth(timeout_seconds=args.timeout_seconds), indent=2))
            return 0
        if args.command == "capture":
            path = _local_path(args.inventory)
            data = load_or_create_inventory(path)
            if args.probe_auth and args.provider != "anthropic":
                raise inventory_tools.InventoryError("--probe-auth is supported only for the Anthropic/Claude CLI.")
            auth_probe = probe_claude_auth() if args.probe_auth else None
            record = prompt_capture(args.provider, auth_probe=auth_probe)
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
