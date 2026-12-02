#!/usr/bin/env python3
"""Validate Claude Code MCP v2 compatibility policy without provider access."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REGISTRY = ROOT / "registry/claude-mcp-compatibility.json"
DEFAULT_CONFIG = ROOT / "skills/frontend-workflow/template/mcp.json"
ALLOWED_STATUSES = {
    "supported_by_runtime",
    "conditional",
    "not_available_in_baseline",
    "not_verified_for_claude_code",
    "incompatible_on_new_revision",
}
EXPECTED_SERVERS = {
    "docs-manager",
    "graphify",
    "playwright",
    "chrome-devtools",
    "next-devtools",
    "antd",
    "context7",
    "breaking-changes",
}
SECRET_MARKERS = ("TOKEN", "SECRET", "PASSWORD", "API_KEY", "ACCESS_KEY", "PRIVATE_KEY")


def version_tuple(value: str) -> tuple[int, int, int]:
    if not isinstance(value, str) or re.fullmatch(r"\d+\.\d+\.\d+", value) is None:
        raise ValueError(f"Invalid semantic version: {value!r}")
    return tuple(int(part) for part in value.split("."))


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value


def validate(registry: dict, config: dict) -> list[str]:
    errors: list[str] = []
    if registry.get("schema_version") != "1.0.0":
        errors.append("Unsupported schema_version")
    if registry.get("workstream") != "claude_mcp_v2_runtime_readiness":
        errors.append("Unexpected workstream identifier")
    if registry.get("mcp_sdk_generation") != "2.0":
        errors.append("MCP SDK generation must be 2.0")
    if registry.get("protocol_revision") != "2026-07-28":
        errors.append("Protocol revision must be 2026-07-28")

    try:
        baseline = version_tuple(registry.get("claude_code_baseline"))
        runtime = registry["runtime_selection"]
        flag_min = version_tuple(runtime.get("feature_flag_sessions_min_cli"))
        default_min = version_tuple(runtime.get("no_feature_flag_default_min_cli"))
        if flag_min > default_min:
            errors.append("Feature-flag runtime threshold cannot exceed the no-feature-flag default threshold")
        if baseline < default_min:
            errors.append("Baseline is below the documented v2 default threshold")
        if runtime.get("automatic_negotiation") is not True:
            errors.append("Automatic protocol negotiation must remain enabled")
        if runtime.get("requires_local_runtime_probe") is not True:
            errors.append("Runtime probe requirement must remain enabled")
    except (KeyError, TypeError, ValueError) as exc:
        errors.append(f"Invalid runtime selection: {exc}")
        baseline = (0, 0, 0)

    overrides = registry.get("legacy_overrides", {})
    if overrides.get("global_legacy_override_enabled") is not False:
        errors.append("Global legacy negotiation must remain disabled")
    if overrides.get("MCP_SDK_GENERATION") != "v1" or overrides.get("MCP_PROTOCOL_NEGOTIATION") != "legacy":
        errors.append("Legacy override names/values drifted from documented controls")

    transport = registry.get("transport_policy", {})
    if transport.get("local_default") != "stdio" or transport.get("remote_preferred") != "streamable_http":
        errors.append("Transport policy must retain stdio locally and prefer Streamable HTTP remotely")
    if transport.get("legacy_sse") != "deprecated" or transport.get("keep_existing_stdio_servers") is not True:
        errors.append("Legacy SSE and existing stdio compatibility policy is invalid")

    features = registry.get("features")
    if not isinstance(features, list) or not features:
        errors.append("At least one feature is required")
        features = []
    feature_map: dict[str, dict] = {}
    for feature in features:
        feature_id = feature.get("id")
        if not isinstance(feature_id, str) or feature_id in feature_map:
            errors.append("Feature IDs must be unique non-empty strings")
            continue
        feature_map[feature_id] = feature
        if feature.get("status") not in ALLOWED_STATUSES:
            errors.append(f"{feature_id}: invalid status")
        minimum = feature.get("minimum_cli_version")
        if minimum is not None:
            try:
                version_tuple(minimum)
            except ValueError as exc:
                errors.append(f"{feature_id}: {exc}")

    tasks = feature_map.get("server_side_tasks_extension", {})
    try:
        tasks_min = version_tuple(tasks.get("minimum_cli_version"))
        if tasks.get("status") != "conditional" or tasks_min < (2, 1, 304):
            errors.append("Server-side MCP Tasks must remain conditional and require 2.1.304+")
    except ValueError:
        errors.append("Server-side MCP Tasks must declare a valid minimum CLI version")

    skills = feature_map.get("skills_over_mcp", {})
    try:
        skills_min = version_tuple(skills.get("minimum_cli_version"))
        if skills.get("status") != "not_available_in_baseline" or skills_min <= baseline:
            errors.append("Skills over MCP must remain unavailable for the 2.1.321 baseline")
    except ValueError:
        errors.append("Skills over MCP must declare a valid future minimum CLI version")

    channels = feature_map.get("channels_on_new_protocol_revision", {})
    if channels.get("status") != "incompatible_on_new_revision":
        errors.append("MCP channels must not be marked compatible with protocol 2026-07-28")

    apps = feature_map.get("mcp_apps_in_claude_code", {})
    if apps.get("status") != "not_verified_for_claude_code":
        errors.append("MCP Apps support in Claude Code must remain unverified")

    configured = registry.get("configured_servers", [])
    configured_names = {item.get("name") for item in configured}
    config_servers = config.get("mcpServers", {})
    if configured_names != EXPECTED_SERVERS:
        errors.append("Registry server inventory does not match the reviewed template inventory")
    if set(config_servers) != EXPECTED_SERVERS:
        errors.append("MCP template server names changed; update the reviewed compatibility inventory")
    for server in configured:
        if server.get("transport") != "stdio":
            errors.append(f"{server.get('name')}: current template transport must remain stdio")
        if server.get("protocol_revision_observed") != "unknown":
            errors.append(f"{server.get('name')}: protocol cannot be runtime-verified by static config")
        if server.get("version_policy") not in {"floating_latest", "unpinned", "repository_local"}:
            errors.append(f"{server.get('name')}: invalid package version policy")

    for name, server in config_servers.items():
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
            errors.append(f"{name}: unsafe MCP server key")
        if not isinstance(server, dict) or not isinstance(server.get("command"), str):
            errors.append(f"{name}: expected a stdio command")
            continue
        if "url" in server:
            errors.append(f"{name}: stdio template must not also declare a remote URL")
        for env_name, env_value in server.get("env", {}).items():
            if any(marker in env_name.upper() for marker in SECRET_MARKERS):
                errors.append(f"{name}: secret-like environment variable name is not allowed in the shared template")
            if not isinstance(env_value, str):
                errors.append(f"{name}: environment values must be strings")

    safety = registry.get("safety_policy", {})
    for key in (
        "no_global_legacy_override",
        "no_credentials_in_repository",
        "project_scope_requires_review",
        "pin_server_versions_before_team_rollout",
        "mcp_tools_are_untrusted_inputs",
    ):
        if safety.get(key) is not True:
            errors.append(f"Safety policy {key} must be true")

    sources = registry.get("sources", [])
    if len(sources) < 2 or any(not str(item.get("url", "")).startswith("https://") for item in sources):
        errors.append("At least two HTTPS source references are required")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    args = parser.parse_args()
    errors = validate(load_json(args.registry), load_json(args.config))
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: Claude MCP v2 compatibility policy matches the current setup template; live negotiation remains unverified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
