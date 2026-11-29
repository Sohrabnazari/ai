#!/usr/bin/env python3
"""Validate provider-routing contracts and the subscription-first example policy."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = {
    "adapter": ROOT / "schemas" / "provider-adapter.schema.json",
    "routing": ROOT / "schemas" / "model-routing-policy.schema.json",
    "usage": ROOT / "schemas" / "provider-usage-event.schema.json",
    "handoff": ROOT / "schemas" / "provider-handoff.schema.json",
}
REGISTRY = ROOT / "registry" / "provider-routing.json"
USAGE_FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "provider-usage-event.json"
HANDOFF_FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "provider-handoff.json"
EXPECTED_PROVIDERS = {"claude-code", "codex-cli", "gemini-cli", "grok-build", "cursor-agent"}


def fail(message: str) -> None:
    raise SystemExit(f"provider routing validation failed: {message}")


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot read {path.relative_to(ROOT)}: {error}")


def validate_schema_documents() -> None:
    for name, path in SCHEMAS.items():
        schema = read_json(path)
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            fail(f"{name} schema must use JSON Schema Draft 2020-12")
        if schema.get("type") != "object" or not schema.get("required"):
            fail(f"{name} schema must define a required object contract")


def validate_policy(policy: dict) -> None:
    if policy.get("schema_version") != "1.0.0":
        fail("unsupported routing policy schema_version")
    if policy.get("default_provider_id") != "claude-code":
        fail("initial default provider must be Claude Code")
    if policy.get("default_auth_mode") != "native_subscription":
        fail("Claude default must use native subscription authentication")
    if policy.get("max_external_api_spend_usd") != 0:
        fail("initial external API spend ceiling must be zero")
    if policy.get("paid_fallback_requires_approval") is not True:
        fail("paid provider fallback must require explicit approval")

    providers = policy.get("providers")
    if not isinstance(providers, list):
        fail("providers must be an array")
    ids = [provider.get("provider_id") for provider in providers]
    if len(ids) != len(set(ids)) or set(ids) != EXPECTED_PROVIDERS:
        fail("provider registry must contain each expected provider exactly once")

    enabled = [provider for provider in providers if provider.get("enabled") is True]
    if [provider.get("provider_id") for provider in enabled] != ["claude-code"]:
        fail("Claude Code must be the only enabled initial provider")

    for provider in providers:
        if provider.get("provider_id") == "claude-code":
            if provider.get("auth_mode") != "native_subscription" or provider.get("billing_mode") != "subscription":
                fail("Claude Code must retain native subscription auth and subscription billing")
        elif provider.get("enabled") is not False:
            fail(f"optional provider must remain disabled: {provider.get('provider_id')}")

    fallback = policy.get("fallback", {})
    if fallback.get("require_checkpoint") is not True:
        fail("provider switching must require a checkpoint")
    if fallback.get("require_user_approval_for_paid_provider") is not True:
        fail("paid provider fallback must require user approval")
    required_account_gates = {
        "account_slot_explicitly_selected",
        "account_entitlement_snapshot_fresh",
        "plan_tier_authoritatively_verified",
        "required_model_access_verified",
        "authoritative_subscription_usage_available",
        "provider_billing_mode_allowed",
    }
    if not required_account_gates.issubset(set(policy.get("eligibility_gates", []))):
        fail("routing policy is missing account-entitlement eligibility gates")
    selection = policy.get("account_selection", {})
    if selection.get("mode") != "explicit_slot_only":
        fail("account selection must use an explicitly assigned slot")
    if selection.get("automatic_account_switching") is not False:
        fail("automatic account switching must remain disabled")
    if selection.get("quota_pooling") is not False:
        fail("subscription quota pooling must remain disabled")
    if selection.get("select_before_run_only") is not True:
        fail("account slot selection must happen before a run starts")
    if not policy.get("eligibility_gates") or not policy.get("ranking_signals"):
        fail("routing policy must define eligibility gates and ranking signals")


def validate_usage(event: dict) -> None:
    if event.get("billing_mode") == "subscription" and event.get("cost_confidence") == "unavailable":
        if event.get("reported_cost_usd") is not None:
            fail("unavailable subscription cost must not be represented as a numeric cost")
    if event.get("cost_confidence") == "reported" and event.get("reported_cost_usd") is None:
        fail("reported cost requires a numeric reported_cost_usd")
    if event.get("usage_source") == "unavailable" and any(
        event.get(field) is not None for field in ("input_tokens", "output_tokens")
    ):
        fail("unavailable usage source cannot claim token counts")


def validate_handoff(package: dict) -> None:
    checkpoint = package.get("checkpoint", {})
    if checkpoint.get("base_sha") == checkpoint.get("head_sha"):
        fail("handoff checkpoint must identify a concrete revision change")
    if not re.fullmatch(r"[a-f0-9]{64}", checkpoint.get("patch_sha256", "")):
        fail("handoff patch must have a SHA-256 digest")
    if not checkpoint.get("ownership_fencing_token"):
        fail("handoff requires an ownership fencing token")
    if package.get("from_provider_id") == package.get("to_provider_id"):
        fail("cross-provider handoff must change provider")


def main() -> None:
    validate_schema_documents()
    policy = read_json(REGISTRY)
    usage = read_json(USAGE_FIXTURE)
    handoff = read_json(HANDOFF_FIXTURE)
    validate_policy(policy)
    validate_usage(usage)
    validate_handoff(handoff)
    print(
        f"Validated {len(SCHEMAS)} provider-routing schemas, "
        f"{len(policy['providers'])} provider registrations, usage and handoff fixtures."
    )


if __name__ == "__main__":
    main()
