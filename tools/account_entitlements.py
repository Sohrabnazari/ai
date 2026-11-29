#!/usr/bin/env python3
"""Validate offline-first account entitlements and make deterministic, non-executing route decisions."""
from __future__ import annotations
import argparse, json, re, sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

EMAIL = re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")
SENSITIVE_KEYS = ("email", "user_id", "account_id", "access_token", "refresh_token", "api_key", "secret", "password", "cookie", "oauth", "session_id", "credential", "private_path", "home_directory")
PROVIDERS = {"claude-code", "chatgpt", "codex", "cursor", "gemini", "grok", "opencode"}
TRUSTED_SOURCES = {"official_account_api", "provider_cli"}

class ContractError(ValueError):
    pass

def timestamp(value: str) -> datetime:
    if not isinstance(value, str):
        raise ContractError("timestamp must be a string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ContractError(f"invalid timestamp: {value}") from exc
    if parsed.tzinfo is None:
        raise ContractError("timestamps must include a timezone")
    return parsed.astimezone(timezone.utc)

def reject_sensitive(value: Any, path: str = "$") -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            normalized = key.lower().replace("-", "_")
            if any(fragment in normalized for fragment in SENSITIVE_KEYS):
                raise ContractError(f"sensitive field is prohibited at {path}.{key}")
            reject_sensitive(item, f"{path}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            reject_sensitive(item, f"{path}[{index}]")
    elif isinstance(value, str) and EMAIL.search(value):
        raise ContractError(f"email-like value is prohibited at {path}")

def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(message)

def _observation(item: dict[str, Any], label: str) -> None:
    _require(item.get("source") in {"official_account_api", "provider_cli", "operator_declared", "cached_snapshot", "unknown", "session_telemetry", "manual_import"}, f"{label}: invalid source")
    _require(item.get("confidence") in {"authoritative", "observed", "operator_asserted", "estimated", "unknown"}, f"{label}: invalid confidence")
    timestamp(item.get("observed_at"))

def validate_snapshot(snapshot: dict[str, Any]) -> None:
    reject_sensitive(snapshot)
    _require(snapshot.get("schema_version") == "1.0.0", "unsupported snapshot schema version")
    _require(bool(re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,80}", snapshot.get("snapshot_id", ""))), "invalid snapshot_id")
    timestamp(snapshot.get("generated_at"))
    freshness = snapshot.get("freshness_policy", {})
    planning_age, execution_age = freshness.get("planning_max_age_seconds"), freshness.get("execution_max_age_seconds")
    _require(isinstance(planning_age, int) and 60 <= planning_age <= 604800, "planning freshness must be 60..604800 seconds")
    _require(isinstance(execution_age, int) and 30 <= execution_age <= 3600, "execution freshness must be 30..3600 seconds")
    accounts = snapshot.get("accounts")
    _require(isinstance(accounts, list) and accounts, "snapshot must contain at least one account")
    aliases: set[str] = set()
    for account in accounts:
        alias = account.get("account_alias", "")
        _require(bool(re.fullmatch(r"[a-z][a-z0-9-]{2,63}", alias)), f"invalid account alias: {alias!r}")
        _require(alias not in aliases, f"duplicate account alias: {alias}")
        aliases.add(alias)
        _require(account.get("provider") in PROVIDERS, f"{alias}: unsupported provider")
        transport, billing = account.get("transport"), account.get("billing_mode")
        _require(transport in {"subscription_cli", "first_party_app", "api"}, f"{alias}: invalid transport")
        _require(billing in {"subscription", "api"} and ((transport == "api") == (billing == "api")), f"{alias}: API transport and billing mode must agree")
        plan = account.get("plan", {})
        _require(plan.get("tier_class") in {"free", "standard", "premium", "max", "enterprise", "unknown"}, f"{alias}: invalid plan tier class")
        _require(isinstance(plan.get("tier_rank"), int) and 0 <= plan["tier_rank"] <= 100, f"{alias}: invalid provider-local tier rank")
        _observation(plan, f"{alias}.plan")
        if plan["tier_class"] == "unknown":
            _require(plan["tier_rank"] == 0, f"{alias}: unknown plan must have tier_rank 0")
        connection = account.get("connection", {})
        _require(connection.get("state") in {"available", "unavailable", "unknown"}, f"{alias}: invalid connection state")
        _require(connection.get("auth_state") in {"authenticated", "unauthenticated", "unknown"}, f"{alias}: invalid auth state")
        _observation(connection, f"{alias}.connection")
        if connection.get("state") == "available":
            _require(connection.get("auth_state") == "authenticated" and connection.get("source") in TRUSTED_SOURCES and connection.get("confidence") in {"authoritative", "observed"}, f"{alias}: available connection requires trusted live evidence")
        capabilities = account.get("capabilities")
        _require(isinstance(capabilities, list), f"{alias}: capabilities must be an array")
        capability_ids: set[str] = set()
        for capability in capabilities:
            cid = capability.get("id", "")
            _require(bool(re.fullmatch(r"[a-z][a-z0-9:._-]{1,100}", cid)), f"{alias}: invalid capability ID")
            _require(cid not in capability_ids, f"{alias}: duplicate capability {cid}")
            capability_ids.add(cid)
            _require(capability.get("state") in {"available", "unavailable", "unknown"}, f"{alias}: invalid capability state")
            _observation(capability, f"{alias}.capability")
        usage = account.get("usage", {})
        _require(usage.get("state") in {"available", "near_limit", "limit_reached", "unknown", "unavailable"}, f"{alias}: invalid usage state")
        _observation(usage, f"{alias}.usage")
        if usage.get("state") in {"available", "near_limit", "limit_reached"}:
            _require(usage.get("source") == "official_account_api" and usage.get("confidence") == "authoritative", f"{alias}: subscription usage state requires authoritative account usage evidence")

def _age_seconds(observed_at: str, now: datetime) -> float:
    return (now - timestamp(observed_at)).total_seconds()

def _candidate_accounts(snapshot: dict[str, Any], task: dict[str, Any], now: datetime) -> list[dict[str, Any]]:
    validate_snapshot(snapshot)
    _require(bool(task.get("task_id")), "task_id is required")
    provider_order = task.get("provider_order", [])
    _require(isinstance(provider_order, list) and provider_order and len(provider_order) == len(set(provider_order)), "provider_order must be a non-empty unique list")
    _require(set(provider_order).issubset(PROVIDERS), "provider_order contains an unsupported provider")
    required = task.get("required_capabilities", [])
    _require(isinstance(required, list) and len(required) == len(set(required)), "required_capabilities must be a unique list")
    strategy = task.get("tier_strategy")
    _require(strategy in {"lowest_sufficient", "highest_available"}, "invalid tier_strategy")
    _require(0 <= _age_seconds(snapshot["generated_at"], now) <= snapshot["freshness_policy"]["planning_max_age_seconds"], "snapshot is stale or has a future timestamp; refresh before planning")
    candidates = []
    for account in snapshot["accounts"]:
        if account["provider"] not in provider_order or account["connection"]["state"] == "unavailable":
            continue
        if account["plan"]["tier_class"] == "unknown" or _age_seconds(account["plan"]["observed_at"], now) > snapshot["freshness_policy"]["planning_max_age_seconds"]:
            continue
        by_id = {cap["id"]: cap for cap in account["capabilities"]}
        if any(by_id.get(cap, {}).get("state") != "available" or _age_seconds(by_id.get(cap, {}).get("observed_at", ""), now) > snapshot["freshness_policy"]["planning_max_age_seconds"] for cap in required):
            continue
        candidates.append(account)
    provider_index = {provider: index for index, provider in enumerate(provider_order)}
    if strategy == "lowest_sufficient":
        candidates.sort(key=lambda a: (provider_index[a["provider"]], a["plan"]["tier_rank"], a["account_alias"]))
    else:
        candidates.sort(key=lambda a: (provider_index[a["provider"]], -a["plan"]["tier_rank"], a["account_alias"]))
    return candidates

def _validate_live_preflight(preflight: dict[str, Any], account: dict[str, Any], task: dict[str, Any], snapshot: dict[str, Any], now: datetime) -> None:
    reject_sensitive(preflight)
    _require(preflight.get("schema_version") == "1.0.0", "unsupported live preflight schema version")
    _require(preflight.get("account_alias") == account["account_alias"] and preflight.get("provider") == account["provider"], "live preflight account/provider mismatch")
    checked = timestamp(preflight.get("checked_at"))
    _require(0 <= (now - checked).total_seconds() <= snapshot["freshness_policy"]["execution_max_age_seconds"], "live preflight is stale or has a future timestamp")
    connection = preflight.get("connection", {})
    _require(connection.get("state") == "available" and connection.get("auth_state") == "authenticated", "live account connection/authentication is not verified")
    _require(connection.get("source") in TRUSTED_SOURCES and connection.get("confidence") in {"authoritative", "observed"}, "live connection requires trusted evidence")
    _require(0 <= _age_seconds(connection.get("observed_at"), now) <= snapshot["freshness_policy"]["execution_max_age_seconds"], "connection evidence is stale")
    available = {c["id"] for c in preflight.get("capabilities", []) if c.get("state") == "available" and c.get("source") in TRUSTED_SOURCES and c.get("confidence") in {"authoritative", "observed"} and 0 <= _age_seconds(c.get("observed_at"), now) <= snapshot["freshness_policy"]["execution_max_age_seconds"]}
    _require(set(task.get("required_capabilities", [])).issubset(available), "required capabilities lack fresh runtime evidence")
    usage = preflight.get("usage", {})
    usage_age = _age_seconds(usage.get("observed_at"), now)
    _require(0 <= usage_age <= snapshot["freshness_policy"]["execution_max_age_seconds"], "authoritative usage evidence is stale")
    if usage.get("state") == "limit_reached":
        _require(usage.get("source") == "official_account_api" and usage.get("confidence") == "authoritative", "limit state requires authoritative account usage evidence")
        raise ContractError("authoritative usage limit reached; pause run")
    _require(usage.get("state") == "available" and usage.get("source") == "official_account_api" and usage.get("confidence") == "authoritative", "execution requires authoritative available account usage; unknown usage cannot authorize execution")

def evaluate(snapshot: dict[str, Any], task: dict[str, Any], mode: str = "planning", live_preflight: dict[str, Any] | None = None, now: datetime | None = None) -> dict[str, Any]:
    now = now or datetime.now(timezone.utc)
    candidates = _candidate_accounts(snapshot, task, now)
    if not candidates:
        return {"task_id": task.get("task_id"), "mode": mode, "selected_account_alias": None, "execution_allowed": False, "decision": "no_eligible_account", "candidates": []}
    selected = candidates[0]
    result = {"task_id": task["task_id"], "mode": mode, "selected_account_alias": selected["account_alias"], "provider": selected["provider"], "plan_tier": selected["plan"]["tier_class"], "plan_label": selected["plan"]["label"], "tier_rank": selected["plan"]["tier_rank"], "execution_allowed": False, "decision": "planning_candidate_only", "candidates": [item["account_alias"] for item in candidates], "account_binding": "fixed_for_run"}
    if mode == "planning":
        result["reason"] = "cached entitlement snapshot is for planning only; provider execution requires a fresh live preflight"
        return result
    _require(mode == "execution", "mode must be planning or execution")
    if live_preflight is None:
        result["decision"] = "needs_live_preflight"
        result["reason"] = "offline snapshot cannot authorize a provider execution"
        return result
    try:
        _validate_live_preflight(live_preflight, selected, task, snapshot, now)
    except ContractError as exc:
        result["decision"] = "pause" if str(exc).startswith("authoritative usage limit reached") else "needs_human"
        result["reason"] = str(exc)
        return result
    result["execution_allowed"] = True
    result["decision"] = "eligible_for_dispatch"
    result["reason"] = "fresh authenticated connection, required capabilities, and authoritative available usage were verified"
    return result

def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    validate_parser = sub.add_parser("validate", help="validate a local entitlement snapshot")
    validate_parser.add_argument("snapshot", type=Path)
    eval_parser = sub.add_parser("evaluate", help="make a local, non-executing account selection decision")
    eval_parser.add_argument("--snapshot", type=Path, required=True)
    eval_parser.add_argument("--task", type=Path, required=True)
    eval_parser.add_argument("--mode", choices=("planning", "execution"), default="planning")
    eval_parser.add_argument("--live-preflight", type=Path)
    args = parser.parse_args(argv)
    try:
        snapshot = load_json(args.snapshot)
        validate_snapshot(snapshot)
        if args.command == "validate":
            print(json.dumps({"valid": True, "account_count": len(snapshot["accounts"]), "snapshot_id": snapshot["snapshot_id"]}, indent=2))
        else:
            task = load_json(args.task)
            preflight = load_json(args.live_preflight) if args.live_preflight else None
            result = evaluate(snapshot, task, args.mode, preflight)
            print(json.dumps(result, indent=2))
            if args.mode == "execution" and not result["execution_allowed"]:
                return 3
        return 0
    except (OSError, json.JSONDecodeError, ContractError, KeyError, TypeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
