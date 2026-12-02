#!/usr/bin/env python3
"""Evaluate a provider-neutral, run-scoped subscription usage gate.

Consumes sanitized evidence supplied by a local operator or documented provider source.
It does not authenticate, scrape account pages, call provider APIs, read credential
stores, or infer remaining quota from plan tier or token counts.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

PROVIDERS = {
    "openai": {"chatgpt", "codex"},
    "anthropic": {"claude", "claude-code"},
    "xai": {"grok"},
    "cursor": {"cursor"},
    "google": {"gemini-apps"},
}
SOURCES = {"official_account_api", "official_account_ui", "provider_cli", "operator_attestation", "unknown"}
CONFIDENCE = {"authoritative", "observed", "operator_attested", "estimated", "unknown"}
STATES = {"available", "near_limit", "limit_reached", "unknown", "unavailable"}
BILLING = {"subscription", "included", "api_metered", "managed_workspace", "local", "unknown"}
FORBIDDEN = {"email", "account_email", "provider_account_id", "user_id", "api_key", "access_token", "refresh_token", "oauth_token", "cookie", "session_id", "password", "raw_usage_export", "raw_account_html"}
ALIAS = re.compile(r"^[a-z0-9][a-z0-9._-]{1,63}$")


class GateError(ValueError):
    pass


def require(ok: bool, message: str) -> None:
    if not ok:
        raise GateError(message)


def parse_time(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise GateError(f"invalid timestamp: {value!r}") from exc
    require(parsed.tzinfo is not None, "timestamps must include a timezone")
    return parsed.astimezone(timezone.utc)


def reject_private(value, path="$"):
    if isinstance(value, dict):
        for key, child in value.items():
            require(key.lower() not in FORBIDDEN, f"private field prohibited: {path}.{key}")
            reject_private(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            reject_private(child, f"{path}[{index}]")


def validate_input(record: dict) -> None:
    allowed_top = {"schema_version", "decision_id", "evaluated_at", "run_id", "task_id", "attempt", "provider", "product", "account_ref", "billing_mode", "usage_signal", "decision", "reason", "policy_snapshot", "privacy"}
    require(set(record).issubset(allowed_top), "unexpected top-level field; plan tier and identity data are not usage evidence")
    require(record.get("schema_version") == "1.0.0", "unsupported schema_version")
    require(isinstance(record.get("run_id"), str) and record["run_id"], "run_id required")
    require(isinstance(record.get("task_id"), str) and record["task_id"], "task_id required")
    require(isinstance(record.get("attempt"), int) and 1 <= record["attempt"] <= 3, "attempt must be between 1 and 3")
    require(record.get("provider") in PROVIDERS, "unsupported provider")
    require(record.get("product") in PROVIDERS[record["provider"]], "product/provider mismatch")
    require(isinstance(record.get("account_ref"), str) and ALIAS.fullmatch(record["account_ref"]), "opaque account_ref required")
    require(record.get("billing_mode") in BILLING, "invalid billing_mode")
    signal = record.get("usage_signal", {})
    allowed_signal = {"state", "source", "confidence", "availability", "window", "remaining_ratio", "reset_at", "observed_at", "source_event_ref", "shared_pool_ref"}
    require(set(signal).issubset(allowed_signal), "unexpected usage_signal field")
    require(signal.get("state") in STATES, "invalid usage state")
    require(signal.get("source") in SOURCES, "invalid usage source")
    require(signal.get("confidence") in CONFIDENCE, "invalid usage confidence")
    require(signal.get("availability") in {"available", "unavailable", "not_reported"}, "invalid availability")
    require(signal.get("window") in {"five_hour", "weekly", "monthly", "daily", "feature_specific", "unknown"}, "invalid usage window")
    observed = parse_time(signal.get("observed_at"))
    if signal.get("reset_at") is not None:
        require(parse_time(signal["reset_at"]) >= observed, "reset_at cannot precede observed_at")
    ratio = signal.get("remaining_ratio")
    if ratio is not None:
        require(isinstance(ratio, (int, float)) and not isinstance(ratio, bool) and 0 <= ratio <= 1, "remaining_ratio must be between 0 and 1")
    policy = record.get("policy_snapshot", {})
    allowed_policy = {"max_observation_age_minutes", "api_fallback_allowed", "external_provider_fallback_allowed", "automatic_resume_after_limit", "human_approval_after_limit", "automatic_identity_rotation_allowed", "quota_pooling_allowed"}
    require(set(policy) == allowed_policy, "policy_snapshot fields are incomplete or unexpected")
    require(isinstance(policy.get("max_observation_age_minutes"), int) and 1 <= policy["max_observation_age_minutes"] <= 1440, "invalid observation freshness policy")
    for key in ("api_fallback_allowed", "external_provider_fallback_allowed", "automatic_resume_after_limit", "automatic_identity_rotation_allowed", "quota_pooling_allowed"):
        require(policy.get(key) is False, f"{key} must remain false")
    require(policy.get("human_approval_after_limit") is True, "human approval after limit is mandatory")
    require(record.get("privacy") == {"credentials_saved": False, "account_identifiers_saved": False, "raw_usage_exports_saved": False}, "privacy guarantees must all be false")
    reject_private(record)


def evaluate(record: dict, *, now: datetime | None = None) -> dict:
    validate_input(record)
    now = now or datetime.now(timezone.utc)
    if isinstance(now, str):
        now = parse_time(now)
    require(now.tzinfo is not None, "evaluation time must include a timezone")
    now = now.astimezone(timezone.utc)
    signal = record["usage_signal"]
    observed = parse_time(signal["observed_at"])
    age = (now - observed).total_seconds()
    max_age = record["policy_snapshot"]["max_observation_age_minutes"] * 60

    if record["billing_mode"] not in {"subscription", "included"}:
        decision, reason = "stop", "billing_not_subscription"
    elif age < 0 or age > max_age:
        decision, reason = "needs_human", "usage_observation_stale"
    elif signal["state"] == "limit_reached":
        decision, reason = "pause", "authoritative_limit_reached" if signal["confidence"] == "authoritative" else "measurement_not_authoritative"
    elif signal["state"] == "near_limit":
        decision, reason = "pause", "near_limit"
    elif signal["state"] == "available":
        authoritative_source = signal["source"] in {"official_account_api", "provider_cli"}
        authoritative = signal["confidence"] == "authoritative" and signal["availability"] == "available"
        if authoritative_source and authoritative:
            decision, reason = "continue", "authoritative_allowance_available"
        else:
            decision, reason = "needs_human", "measurement_not_authoritative"
    elif signal["state"] == "unavailable":
        decision, reason = "needs_human", "usage_signal_unavailable"
    else:
        decision, reason = "needs_human", "usage_signal_unknown"

    return {
        "schema_version": "1.0.0",
        "decision_id": record.get("decision_id") or f"usage-{record['provider']}-{record['account_ref']}-{record['run_id']}",
        "evaluated_at": now.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "run_id": record.get("run_id", "local-validation"),
        "task_id": record.get("task_id", "local-validation"),
        "attempt": record.get("attempt", 1),
        "provider": record["provider"],
        "product": record["product"],
        "account_ref": record["account_ref"],
        "billing_mode": record["billing_mode"],
        "usage_signal": signal,
        "decision": decision,
        "reason": reason,
        "policy_snapshot": record["policy_snapshot"],
        "privacy": record["privacy"],
    }


def load(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise GateError(f"cannot read {path}: {exc}") from exc


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="sanitized usage evidence JSON")
    parser.add_argument("--now", help="fixed timezone-aware ISO timestamp for deterministic evaluation")
    args = parser.parse_args(argv)
    try:
        result = evaluate(load(args.input), now=parse_time(args.now) if args.now else None)
        print(json.dumps(result, indent=2))
        return 0 if result["decision"] in {"continue", "pause"} else 1
    except (OSError, GateError) as exc:
        print(f"provider usage gate error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
