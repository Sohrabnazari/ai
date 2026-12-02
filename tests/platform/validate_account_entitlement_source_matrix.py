#!/usr/bin/env python3
"""Validate the public provider account/usage source-availability register."""
import json
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
REGISTER = ROOT / "registry/account-entitlement-source-matrix.json"
ALLOWED_DOMAINS = {
    "help.openai.com", "claude.com", "support.claude.com", "code.claude.com",
    "docs.x.ai", "x.ai", "prod.cursor.com", "cursor.com",
    "support.google.com", "ai.google.dev",
}
EXPECTED = {"openai_chatgpt", "anthropic_claude", "xai_grok", "cursor", "google_gemini"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(data):
    require(data.get("schema_version") == "1.0.0", "unsupported source matrix version")
    require(data.get("reviewed_at") == "2026-11-29", "review date must be explicit")
    interpretation = data.get("interpretation", {})
    require(interpretation.get("plan_tier_grants_model_access") is False, "plan tier must not grant model access")
    require(interpretation.get("plan_tier_grants_quota") is False, "plan tier must not grant quota")
    require(interpretation.get("credential_or_cookie_access_allowed") is False, "credential/cookie access must remain prohibited")
    require(interpretation.get("undocumented_endpoint_access_allowed") is False, "undocumented endpoints must remain prohibited")
    providers = data.get("providers")
    require(isinstance(providers, list), "providers must be an array")
    ids = {item.get("id") for item in providers}
    require(ids == EXPECTED, f"provider set mismatch: {sorted(ids)}")
    for provider in providers:
        prefix = provider["id"]
        require(provider.get("consumer_account_api_status") == "not_documented_in_reviewed_sources",
                f"{prefix}: do not claim a consumer API exists without documentation")
        require(provider.get("adapter_status") == "manual_capture_only", f"{prefix}: adapter status must remain manual")
        require(provider.get("plan_capture", {}).get("method") == "operator_ui", f"{prefix}: plan capture must be operator UI")
        require(provider.get("usage_capture", {}).get("default_state") == "unknown", f"{prefix}: quota default must be unknown")
        require(isinstance(provider.get("official_sources"), list) and provider["official_sources"],
                f"{prefix}: at least one official source is required")
        for source in provider["official_sources"]:
            parsed = urlparse(source.get("url", ""))
            require(parsed.scheme == "https" and parsed.hostname in ALLOWED_DOMAINS,
                    f"{prefix}: source URL is not on the official-domain allowlist")
            require(source.get("title") and source.get("supports"), f"{prefix}: source needs a title and supported claim")
    grok = next(x for x in providers if x["id"] == "xai_grok")
    cursor = next(x for x in providers if x["id"] == "cursor")
    require(grok.get("shared_pool_group") == cursor.get("shared_pool_group") != None,
            "Grok and Cursor must share the X Subscription pool identifier")
    gate = data.get("adapter_gate", {})
    require(gate.get("current_public_account_api_adapters") == 0, "no live public account API adapters are verified")
    require(gate.get("current_live_account_verifications") == 0, "no live account verification may be claimed")
    require(len(gate.get("minimum_requirements", [])) >= 6, "adapter gate is incomplete")
    return len(providers)


if __name__ == "__main__":
    data = json.loads(REGISTER.read_text(encoding="utf-8"))
    count = validate(data)
    print(f"validated {count} official provider source records; 0 automatic account adapters; 0 live accounts")
