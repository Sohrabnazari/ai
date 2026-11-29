#!/usr/bin/env python3
"""Validate and summarize a local provider account entitlement inventory.

This tool never logs in, reads credential stores, calls provider APIs, or writes account
records to this repository. Populate a local-private JSON file from verified provider UI
or supported account metadata, then validate/report it.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SENSITIVE_KEYS = {
    "account_id", "user_id", "email", "api_key", "access_token", "refresh_token",
    "oauth_token", "cookie", "cookies", "credential", "credentials", "secret",
    "session_id", "raw_session_id", "password", "private_key"
}
PROVIDERS = {"openai", "anthropic", "xai", "cursor", "google", "other"}
TIERS = {"free", "paid_individual", "paid_team", "enterprise", "custom", "unknown"}
SUBSCRIPTION_STATES = {"active", "trial", "expired", "suspended", "not_applicable", "unknown"}
BILLING_MODES = {"subscription", "included", "api_metered", "local", "unknown"}
EVIDENCE_SOURCES = {"official_account_api", "provider_account_ui", "provider_cli", "operator_attestation", "unknown"}
CONFIDENCE = {"authoritative", "observed", "operator_attested", "unknown"}
QUOTA_SOURCES = {"official_account_api", "provider_account_ui", "provider_cli", "unknown"}


class InventoryError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise InventoryError(message)


def parse_time(value: object) -> datetime:
    require(isinstance(value, str), "Timestamp must be a string.")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise InventoryError(f"Invalid timestamp: {value}") from exc
    require(parsed.tzinfo is not None, "Timestamp must include a timezone.")
    return parsed.astimezone(timezone.utc)


def reject_sensitive_keys(value: object, path: str = "$") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            require(key.lower() not in SENSITIVE_KEYS, f"Sensitive field is prohibited: {path}.{key}")
            reject_sensitive_keys(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            reject_sensitive_keys(child, f"{path}[{index}]")


def validate_inventory(data: object) -> dict:
    require(isinstance(data, dict), "Inventory must be a JSON object.")
    reject_sensitive_keys(data)
    required = {"schema_version", "inventory_id", "captured_at", "storage_scope", "accounts", "privacy"}
    require(set(data) == required, "Inventory top-level fields do not match the schema.")
    require(data["schema_version"] == "1.0.0", "Unsupported inventory schema version.")
    require(isinstance(data["inventory_id"], str) and data["inventory_id"], "inventory_id is required.")
    parse_time(data["captured_at"])
    require(data["storage_scope"] == "local_private", "Account inventory must remain local_private.")
    require(isinstance(data["accounts"], list), "accounts must be an array.")
    privacy = data["privacy"]
    privacy_keys = {"credentials_saved", "account_identifiers_saved", "emails_saved", "cookies_saved", "raw_usage_exports_saved"}
    require(isinstance(privacy, dict) and set(privacy) == privacy_keys and all(v is False for v in privacy.values()),
            "All account inventory privacy flags must be false.")

    seen_refs = set()
    for index, account in enumerate(data["accounts"]):
        prefix = f"accounts[{index}]"
        account_keys = {"account_ref", "provider", "product", "plan_tier", "plan_name", "subscription_status",
                        "billing_mode", "authentication", "tier_evidence", "capabilities", "quota"}
        require(isinstance(account, dict) and set(account) == account_keys, f"{prefix} fields do not match the schema.")
        ref = account["account_ref"]
        require(isinstance(ref, str) and re.fullmatch(r"[a-z0-9][a-z0-9._-]{1,63}", ref), f"{prefix}.account_ref is invalid.")
        require(ref not in seen_refs, f"Duplicate account_ref: {ref}")
        seen_refs.add(ref)
        require(account["provider"] in PROVIDERS, f"{prefix}.provider is invalid.")
        require(isinstance(account["product"], str) and account["product"], f"{prefix}.product is required.")
        require(account["plan_tier"] in TIERS, f"{prefix}.plan_tier is invalid.")
        require(account["plan_name"] is None or isinstance(account["plan_name"], str), f"{prefix}.plan_name must be a string or null.")
        require(account["subscription_status"] in SUBSCRIPTION_STATES, f"{prefix}.subscription_status is invalid.")
        require(account["billing_mode"] in BILLING_MODES, f"{prefix}.billing_mode is invalid.")

        auth = account["authentication"]
        require(isinstance(auth, dict) and set(auth) == {"method", "status", "verified_at"}, f"{prefix}.authentication is invalid.")
        require(auth["method"] in {"provider_cli", "browser_sso", "organization_sso", "api_key", "local", "unknown"}, f"{prefix}.authentication.method is invalid.")
        require(auth["status"] in {"verified", "unverified", "expired", "unavailable", "unknown"}, f"{prefix}.authentication.status is invalid.")
        require(auth["verified_at"] is None or isinstance(auth["verified_at"], str), f"{prefix}.authentication.verified_at is invalid.")
        if auth["verified_at"] is not None:
            parse_time(auth["verified_at"])

        tier = account["tier_evidence"]
        require(isinstance(tier, dict) and set(tier) <= {"source", "confidence", "observed_at", "evidence_ref"}
                and {"source", "confidence", "observed_at"} <= set(tier), f"{prefix}.tier_evidence is invalid.")
        require(tier["source"] in EVIDENCE_SOURCES and tier["confidence"] in CONFIDENCE, f"{prefix}.tier_evidence source/confidence is invalid.")
        parse_time(tier["observed_at"])
        if account["plan_tier"] != "unknown":
            require(tier["source"] != "unknown" and tier["confidence"] != "unknown",
                    f"{prefix}: a known plan tier requires evidence.")

        require(isinstance(account["capabilities"], list), f"{prefix}.capabilities must be an array.")
        seen_capabilities = set()
        for capability in account["capabilities"]:
            require(isinstance(capability, dict) and set(capability) == {"kind", "name", "status", "evidence"},
                    f"{prefix}.capabilities entry is invalid.")
            require(capability["kind"] in {"model", "feature", "tool", "context_band"}, f"{prefix}: invalid capability kind.")
            require(isinstance(capability["name"], str) and capability["name"], f"{prefix}: capability name is required.")
            key = (capability["kind"], capability["name"])
            require(key not in seen_capabilities, f"{prefix}: duplicate capability {key}.")
            seen_capabilities.add(key)
            require(capability["status"] in {"enabled", "disabled", "unknown"}, f"{prefix}: invalid capability status.")
            evidence = capability["evidence"]
            require(isinstance(evidence, dict) and set(evidence) <= {"source", "confidence", "observed_at", "evidence_ref"}
                    and {"source", "confidence", "observed_at"} <= set(evidence), f"{prefix}: capability evidence is invalid.")
            require(evidence["source"] in EVIDENCE_SOURCES | {"runtime_probe"} and evidence["confidence"] in CONFIDENCE,
                    f"{prefix}: invalid capability evidence source/confidence.")
            parse_time(evidence["observed_at"])
            if capability["status"] == "enabled":
                require(evidence["source"] != "unknown" and evidence["confidence"] != "unknown",
                        f"{prefix}: enabled capability requires non-unknown evidence.")

        quota = account["quota"]
        quota_keys = {"state", "source", "confidence", "observed_at", "remaining_units", "unit", "reset_at"}
        require(isinstance(quota, dict) and set(quota) <= quota_keys and {"state", "source", "confidence", "observed_at"} <= set(quota),
                f"{prefix}.quota is invalid.")
        require(quota["state"] in {"available", "near_limit", "limit_reached", "unknown", "unavailable", "not_applicable"},
                f"{prefix}.quota.state is invalid.")
        require(quota["source"] in QUOTA_SOURCES and quota["confidence"] in CONFIDENCE | {"estimated"},
                f"{prefix}.quota source/confidence is invalid.")
        parse_time(quota["observed_at"])
        if quota["state"] in {"available", "near_limit", "limit_reached"}:
            require(quota["source"] != "unknown" and quota["confidence"] in {"authoritative", "observed"},
                    f"{prefix}: quota status needs a sourced observation.")
        if "remaining_units" in quota:
            require(isinstance(quota["remaining_units"], (int, float)) and quota["remaining_units"] >= 0,
                    f"{prefix}.quota.remaining_units must be non-negative.")
        if "reset_at" in quota:
            parse_time(quota["reset_at"])

    return {"valid": True, "account_count": len(seen_refs), "providers": sorted({a["provider"] for a in data["accounts"]})}


def evaluate_account(account: dict, capability_name: str, *, now: datetime | None = None, max_age_hours: int = 24) -> dict:
    """Return separate account and dispatch eligibility; never infer quota from plan tier."""
    now = now or datetime.now(timezone.utc)
    reasons = []
    auth = account["authentication"]
    tier = account["tier_evidence"]
    capability = next((c for c in account["capabilities"] if c["kind"] == "model" and c["name"] == capability_name), None)
    quota = account["quota"]

    account_ok = True
    if account["plan_tier"] == "unknown" or tier["source"] == "unknown" or tier["confidence"] == "unknown":
        account_ok = False
        reasons.append("plan_tier_unverified")
    if auth["status"] != "verified":
        account_ok = False
        reasons.append("authentication_unverified")
    subscription_ok = account["subscription_status"] in {"active", "trial"}
    free_plan_without_subscription = (
        account["plan_tier"] == "free"
        and account["subscription_status"] == "not_applicable"
    )
    if not (subscription_ok or free_plan_without_subscription):
        account_ok = False
        reasons.append("subscription_not_active")
    if account["billing_mode"] not in {"subscription", "included"}:
        account_ok = False
        reasons.append("billing_mode_not_allowed")
    if account["billing_mode"] in {"subscription", "included"} and auth["method"] == "api_key":
        account_ok = False
        reasons.append("api_key_is_not_subscription_auth")
    if capability is None or capability["status"] != "enabled" or capability["evidence"]["confidence"] == "unknown":
        account_ok = False
        reasons.append("model_access_not_verified")

    dispatch_ok = account_ok
    if quota["state"] != "available" or quota["source"] not in {"official_account_api", "provider_account_ui"} or quota["confidence"] != "authoritative":
        dispatch_ok = False
        reasons.append("authoritative_available_quota_missing")
    else:
        observed = parse_time(quota["observed_at"])
        age = (now - observed).total_seconds() / 3600
        if age < -5 or age > max_age_hours:
            dispatch_ok = False
            reasons.append("quota_signal_stale_or_future_dated")
    return {
        "account_ref": account["account_ref"],
        "account_eligible": account_ok,
        "dispatch_eligible": dispatch_ok,
        "reasons": reasons
    }


def build_account_report(account: dict, capability_name: str, *, now: datetime | None = None) -> dict:
    """Expose plan and entitlement facts without returning identifiers or evidence payloads."""
    capability = next(
        (item for item in account["capabilities"]
         if item["kind"] == "model" and item["name"] == capability_name),
        None,
    )
    quota = account["quota"]
    result = evaluate_account(account, capability_name, now=now)
    result.update({
        "provider": account["provider"],
        "product": account["product"],
        "plan_tier": account["plan_tier"],
        "plan_name": account["plan_name"],
        "subscription_status": account["subscription_status"],
        "billing_mode": account["billing_mode"],
        "authentication_status": account["authentication"]["status"],
        "tier_evidence": {
            "source": account["tier_evidence"]["source"],
            "confidence": account["tier_evidence"]["confidence"],
            "observed_at": account["tier_evidence"]["observed_at"],
        },
        "model_capability": None if capability is None else {
            "name": capability["name"],
            "status": capability["status"],
            "evidence_source": capability["evidence"]["source"],
            "evidence_confidence": capability["evidence"]["confidence"],
            "observed_at": capability["evidence"]["observed_at"],
        },
        "quota": {
            key: quota[key] for key in ("state", "source", "confidence", "observed_at", "remaining_units", "unit", "reset_at")
            if key in quota
        },
    })
    return result


def build_report(data: dict, *, now: datetime | None = None) -> dict:
    rows = []
    for account in data["accounts"]:
        model_names = [item["name"] for item in account["capabilities"] if item["kind"] == "model"]
        for model_name in model_names or ["(no model recorded)"]:
            rows.append(build_account_report(account, model_name, now=now))
    return {"inventory_valid": True, "account_count": len(data["accounts"]), "accounts": rows}


def load_json(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise InventoryError(f"Cannot read valid JSON from {path}: {exc}") from exc


def write_template(path: Path) -> None:
    template = {
        "schema_version": "1.0.0",
        "inventory_id": "local-account-inventory",
        "captured_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "storage_scope": "local_private",
        "accounts": [],
        "privacy": {
            "credentials_saved": False,
            "account_identifiers_saved": False,
            "emails_saved": False,
            "cookies_saved": False,
            "raw_usage_exports_saved": False
        }
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8") as handle:
            handle.write(json.dumps(template, indent=2) + "\n")
    except FileExistsError as exc:
        raise InventoryError(f"Refusing to overwrite existing file: {path}") from exc
    path.chmod(0o600)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init_parser = sub.add_parser("init", help="create an empty local-private inventory; never overwrites")
    init_parser.add_argument("--output", type=Path, required=True)
    for name in ("validate", "report"):
        command = sub.add_parser(name, help=f"{name} a local account inventory")
        command.add_argument("inventory", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "init":
            write_template(args.output)
            print(f"Created local-private template: {args.output}")
            return 0
        data = load_json(args.inventory)
        summary = validate_inventory(data)
        if args.command == "validate":
            print(json.dumps(summary, indent=2))
            return 0
        print(json.dumps(build_report(data), indent=2))
        return 0
    except InventoryError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
