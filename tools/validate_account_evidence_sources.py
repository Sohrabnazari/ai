#!/usr/bin/env python3
"""Validate the provider account/usage evidence-source catalog.

This validates public documentation references only. It never queries provider accounts,
runs CLIs, reads credentials, or captures private usage data.
"""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas" / "provider-account-evidence-source.schema.json"
REGISTRY = ROOT / "registry" / "provider-account-evidence-sources.json"
OFFICIAL_HOSTS = {
    "help.openai.com", "support.claude.com", "claude.com", "code.claude.com",
    "docs.x.ai", "x.ai", "cursor.com", "prod.cursor.com", "support.google.com",
}
EXPECTED_PROVIDERS = {"openai", "anthropic", "xai", "cursor", "google"}
SENSITIVE_KEYS = {
    "account_id", "user_id", "email", "api_key", "access_token", "refresh_token",
    "oauth_token", "cookie", "cookies", "password", "private_key", "session_id",
    "raw_session_id", "secret", "credential", "credentials",
}


class CatalogError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CatalogError(message)


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise CatalogError(f"Cannot read {path.relative_to(ROOT)}: {error}") from error


def reject_sensitive_keys(value: object, path: str = "$") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            require(key.lower() not in SENSITIVE_KEYS, f"Sensitive field is prohibited: {path}.{key}")
            reject_sensitive_keys(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            reject_sensitive_keys(child, f"{path}[{index}]")


def validate_url(url: str, label: str) -> None:
    parsed = urlsplit(url)
    require(parsed.scheme == "https", f"{label} must use HTTPS")
    require(parsed.hostname in OFFICIAL_HOSTS, f"{label} is not on an approved provider documentation host: {parsed.hostname}")
    require("/api/" not in parsed.path.lower(), f"{label} must not point to an API endpoint")


def validate_catalog(data: object) -> dict:
    require(isinstance(data, dict), "Catalog must be an object")
    reject_sensitive_keys(data)
    require(data.get("schema_version") == "1.0.0", "Unsupported catalog schema version")
    require(data.get("catalog_id") == "provider-account-evidence-sources-v1", "Unexpected catalog ID")
    principles = data.get("principles", {})
    expected_principles = {
        "manual_ui_is_valid_evidence", "undocumented_apis_are_disabled",
        "plan_does_not_prove_capability", "unknown_usage_blocks_dispatch",
        "no_credential_or_cookie_access",
    }
    require(set(principles) == expected_principles and all(value is True for value in principles.values()),
            "All conservative evidence principles must be enabled")

    providers = data.get("providers")
    require(isinstance(providers, list), "providers must be an array")
    provider_ids = [item.get("provider_id") for item in providers if isinstance(item, dict)]
    require(len(provider_ids) == len(set(provider_ids)), "Provider IDs must be unique")
    require(set(provider_ids) == EXPECTED_PROVIDERS, "Catalog must cover exactly the five reviewed providers")

    for provider in providers:
        provider_id = provider["provider_id"]
        for key in ("plan_source", "usage_source"):
            source = provider.get(key)
            require(isinstance(source, dict) and source.get("kind") == "provider_ui",
                    f"{provider_id}.{key} must be an explicit provider UI source")
            require(source.get("surface") and isinstance(source.get("evidence_fields"), list) and source["evidence_fields"],
                    f"{provider_id}.{key} must identify a surface and evidence fields")
            require(isinstance(source.get("urls"), list) and source["urls"],
                    f"{provider_id}.{key} must cite official documentation")
            for url in source["urls"]:
                validate_url(url, f"{provider_id}.{key}")

        machine = provider.get("machine_readable", {})
        status = machine.get("status")
        require(status in {"documented_auth_only", "documented_account_data", "not_documented", "unknown"},
                f"{provider_id} machine-readable status is invalid")
        if status == "documented_auth_only":
            require(provider_id == "anthropic", "Only the documented Claude auth-status probe is currently catalogued")
            require(machine.get("command") == "claude auth status", "Unexpected Claude auth-status command")
            require(set(machine.get("captures", [])) == {"authentication_method", "coarse_authenticated_status"},
                    "Claude auth probe may capture only allowlisted authentication status")
            forbidden_proofs = {"subscription_plan", "model_entitlements", "remaining_quota", "usage_reset"}
            require(not forbidden_proofs.intersection(machine.get("captures", [])),
                    "An auth probe must not be represented as plan or quota evidence")
        else:
            require(machine.get("command") is None and not machine.get("captures"),
                    f"{provider_id} cannot claim an undocumented machine-readable account probe")

        require(provider.get("billing_relationship") in {"separate", "shared_pool", "mixed", "unknown"},
                f"{provider_id} billing_relationship is invalid")
        require(isinstance(provider.get("limitations"), list) and provider["limitations"],
                f"{provider_id} must declare evidence limitations")

    return {
        "valid": True,
        "provider_count": len(provider_ids),
        "ui_plan_sources": len(providers),
        "ui_usage_sources": len(providers),
        "documented_auth_only_probes": sum(item["machine_readable"]["status"] == "documented_auth_only" for item in providers),
        "documented_account_data_apis": sum(item["machine_readable"]["status"] == "documented_account_data" for item in providers),
    }


def main() -> int:
    try:
        schema = read_json(SCHEMA)
        catalog = read_json(REGISTRY)
        require(schema.get("$schema") == "https://json-schema.org/draft/2020-12/schema",
                "Schema must use JSON Schema Draft 2020-12")
        require(schema.get("type") == "object" and schema.get("additionalProperties") is False,
                "Schema must be a strict object")
        print(json.dumps(validate_catalog(catalog), indent=2))
        return 0
    except CatalogError as error:
        raise SystemExit(f"account evidence source validation failed: {error}") from error


if __name__ == "__main__":
    raise SystemExit(main())
