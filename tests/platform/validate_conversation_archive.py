#!/usr/bin/env python3
"""Validate conversation archive contracts and roadmap using only Python stdlib."""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "schemas"
FIXTURES = ROOT / "tests" / "platform" / "fixtures"


def load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"conversation archive validation failed: {path}: {error}") from error


def validate(value: Any, schema: dict[str, Any], path: str = "$") -> None:
    checks = {
        "object": lambda x: isinstance(x, dict),
        "array": lambda x: isinstance(x, list),
        "string": lambda x: isinstance(x, str),
        "integer": lambda x: isinstance(x, int) and not isinstance(x, bool),
        "number": lambda x: isinstance(x, (int, float)) and not isinstance(x, bool),
        "boolean": lambda x: isinstance(x, bool),
    }
    expected = schema.get("type")
    if expected and not checks[expected](value):
        raise ValueError(f"{path}: expected {expected}")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{path}: value {value!r} not in enum")
    if "const" in schema and value != schema["const"]:
        raise ValueError(f"{path}: expected {schema['const']!r}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", float("inf")):
            raise ValueError(f"{path}: string length outside limits")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            raise ValueError(f"{path}: pattern mismatch")
        if schema.get("format") == "date-time":
            datetime.fromisoformat(value.replace("Z", "+00:00"))
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if value < schema.get("minimum", float("-inf")) or value > schema.get("maximum", float("inf")):
            raise ValueError(f"{path}: number outside limits")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            raise ValueError(f"{path}: too few items")
        if schema.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in value}) != len(value):
            raise ValueError(f"{path}: duplicate items")
        if "items" in schema:
            for index, item in enumerate(value):
                validate(item, schema["items"], f"{path}[{index}]")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                raise ValueError(f"{path}: missing {key}")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            extra = set(value) - set(props)
            if extra:
                raise ValueError(f"{path}: unexpected keys {sorted(extra)}")
        for key, item in value.items():
            if key in props:
                validate(item, props[key], f"{path}.{key}")
    for rule in schema.get("allOf", []):
        condition = rule.get("if", {})
        try:
            validate(value, condition, path)
        except (ValueError, TypeError, KeyError):
            continue
        validate(value, rule.get("then", {}), path)


def check_fixture(name: str, schema_name: str) -> dict[str, Any]:
    schema = load(SCHEMAS / schema_name)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        raise SystemExit(f"{schema_name}: unsupported JSON Schema draft")
    value = load(FIXTURES / name)
    try:
        validate(value, schema, name)
    except (ValueError, TypeError, KeyError) as error:
        raise SystemExit(f"{name}: {error}") from error
    return value


def main() -> None:
    conversation = check_fixture("conversation.json", "conversation.schema.json")
    message = check_fixture("conversation-message.json", "conversation-message.schema.json")
    if message["conversation_id"] != conversation["id"]:
        raise SystemExit("message fixture must reference its conversation")

    for schema_name in ("conversation.schema.json", "conversation-message.schema.json", "conversation-capture-event.schema.json"):
        schema = load(SCHEMAS / schema_name)
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            raise SystemExit(f"{schema_name}: expected Draft 2020-12")

    providers = load(ROOT / "registry" / "conversation-providers.json")
    seen: set[tuple[str, str]] = set()
    for provider in providers["providers"]:
        key = (provider["provider_id"], provider["client_id"])
        if key in seen:
            raise SystemExit(f"duplicate provider/client: {key}")
        seen.add(key)
        if provider["adapter_state"] not in {"planned", "in_progress", "verified", "deprecated"}:
            raise SystemExit(f"invalid adapter state: {key}")
        if provider["adapter_state"] == "verified" and provider["verification_required"]:
            raise SystemExit(f"verified adapter still requires verification: {key}")

    roadmap = load(ROOT / "registry" / "conversation-archive-roadmap.json")
    phases = roadmap["phases"]
    if len(phases) != roadmap["phase_count"] or [item["number"] for item in phases] != list(range(1, roadmap["phase_count"] + 1)):
        raise SystemExit("roadmap phases must be contiguous and match phase_count")
    counts = {state: sum(1 for item in phases if item["state"] == state) for state in ("complete", "in_progress", "planned")}
    if counts != roadmap["state_counts"]:
        raise SystemExit(f"roadmap state_counts mismatch: expected {counts}")
    print(f"Conversation archive contracts valid: {len(phases)} phases, {len(providers['providers'])} provider clients.")


if __name__ == "__main__":
    main()
