#!/usr/bin/env python3
"""Validate the sanitized personal AI toolchain profile using Python stdlib only."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "registry" / "personal-ai-toolchain-profile.example.json"
SCHEMA = ROOT / "schemas" / "personal-ai-toolchain-profile.schema.json"


def fail(message: str) -> None:
    raise SystemExit(f"Personal AI toolchain validation failed: {message}")


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load {path.relative_to(ROOT)}: {error}")


def validate(value, schema, path="$"):
    kind = schema.get("type")
    checks = {
        "object": lambda x: isinstance(x, dict),
        "array": lambda x: isinstance(x, list),
        "string": lambda x: isinstance(x, str),
        "integer": lambda x: isinstance(x, int) and not isinstance(x, bool),
        "boolean": lambda x: isinstance(x, bool),
    }
    if kind and not checks[kind](value):
        raise ValueError(f"{path}: expected {kind}")
    if "const" in schema and value != schema["const"]:
        raise ValueError(f"{path}: expected {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{path}: unsupported value {value!r}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", float("inf")):
            raise ValueError(f"{path}: invalid string length")
        if "pattern" in schema and not re.fullmatch(schema["pattern"], value):
            raise ValueError(f"{path}: pattern mismatch")
    if isinstance(value, int) and not isinstance(value, bool):
        if value < schema.get("minimum", float("-inf")):
            raise ValueError(f"{path}: below minimum")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0) or len(value) > schema.get("maxItems", float("inf")):
            raise ValueError(f"{path}: invalid item count")
        if schema.get("uniqueItems") and len(value) != len({json.dumps(x, sort_keys=True) for x in value}):
            raise ValueError(f"{path}: duplicate items")
        if "items" in schema:
            for index, item in enumerate(value):
                validate(item, schema["items"], f"{path}[{index}]")
    if isinstance(value, dict):
        missing = set(schema.get("required", [])) - set(value)
        if missing:
            raise ValueError(f"{path}: missing {sorted(missing)}")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False and set(value) - set(props):
            raise ValueError(f"{path}: unexpected properties {sorted(set(value) - set(props))}")
        for key, item in value.items():
            if key in props:
                validate(item, props[key], f"{path}.{key}")


def main():
    profile = load(PROFILE)
    schema = load(SCHEMA)
    try:
        validate(profile, schema, "profile")
    except (ValueError, TypeError, KeyError) as error:
        fail(str(error))

    providers = {item["id"]: item for item in profile["providers"] if item["enabled"]}
    if set(providers) != {"claude", "grok"}:
        fail("only Claude Code and Grok may be enabled in this example")
    if len(providers["claude"]["account_slots"]) != 2 or len(providers["grok"]["account_slots"]) != 1:
        fail("expected two isolated Claude slots and one Grok slot")

    slot_ids = {
        slot["id"]
        for provider in providers.values()
        for slot in provider["account_slots"]
    }
    if len(slot_ids) != 3:
        fail("provider account slot IDs must be unique")
    if any(slot["concurrency_policy"] != "probe_required"
           for provider in providers.values() for slot in provider["account_slots"]):
        fail("subscription concurrency must remain unverified until probed")

    roles = {role["id"]: role for role in profile["roles"]}
    if roles["coordinator"]["provider_slots"] or roles["coordinator"]["approval_authority"]:
        fail("coordinator must be deterministic and cannot approve its own actions")
    if any(role["approval_authority"] for role in roles.values()):
        fail("model roles must not hold approval authority")
    for role in roles.values():
        if set(role["provider_slots"]) - slot_ids:
            fail(f"{role['id']}: unknown provider slot")

    if profile["skills"]["expected_discovery_count"] != 26:
        fail("the supplied inventory expects 26 skill directories")
    if profile["skills"]["selection_policy"] != "task_relevance":
        fail("skills must be selected by task relevance, not loaded wholesale")

    servers = profile["mcp"]["servers"]
    server_ids = [server["id"] for server in servers]
    expected = {
        "docs-manager", "graphify", "nx-mcp", "playwright", "chrome-devtools",
        "next-devtools", "antd", "context7", "breaking-changes"
    }
    if set(server_ids) != expected or len(server_ids) != len(expected):
        fail("MCP inventory must contain the nine declared servers exactly once")
    if profile["mcp"]["unknown_server_policy"] != "deny":
        fail("unknown MCP servers must be denied pending review")

    if profile["configuration_precedence"] != ["global", "repository", "worktree", "workflow", "task"]:
        fail("configuration precedence must be deterministic")
    if profile["autonomy"]["default_mode"] != "semi_autonomous":
        fail("semi-autonomous must remain the default")
    required_gates = {"git_push", "merge", "deploy", "secret_access", "destructive_git"}
    if not required_gates.issubset(set(profile["autonomy"]["protected_actions_require_approval"])):
        fail("protected actions are missing mandatory approval gates")
    if profile["security"]["secrets_committed"] is not False:
        fail("secrets must never be committed")
    if not profile["worktrees"]["one_writer_per_worktree"] or not profile["worktrees"]["reject_overlapping_write_claims"]:
        fail("worktree write isolation must be enforced")

    print(f"Validated {len(providers)} providers, {len(slot_ids)} account slots, "
          f"{len(roles)} roles, {len(servers)} MCP servers, and {profile['skills']['expected_discovery_count']} skills.")
    

if __name__ == "__main__":
    main()
