#!/usr/bin/env python3
"""Create and inspect a private, offline Personal Visibility account inventory.

No network, browser, credential, or provider login access is performed.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "social-account-inventory.schema.json"
DEFAULT_PATH = Path.home() / ".config" / "ai-native" / "personal-visibility" / "accounts.json"
ACCESS_FIELDS = ("profile_read", "analytics_read", "content_draft", "publish", "schedule", "community_actions")
PLATFORMS = ("linkedin", "x", "github", "personal_blog", "dev_to", "instagram", "youtube", "other")
ACCOUNT_TYPES = ("personal", "creator", "business", "organization", "unknown")
FORBIDDEN_KEYS = {
    "email", "handle", "account_id", "user_id", "access_token", "refresh_token",
    "token", "password", "cookie", "secret", "client_secret", "screenshot",
    "billing_screenshot", "analytics_export", "oauth_token", "session_id",
}


class InventoryError(Exception):
    pass


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise InventoryError(f"cannot read JSON inventory: {error}") from error
    if not isinstance(value, dict):
        raise InventoryError("inventory root must be a JSON object")
    return value


def validate_schema(value: Any, schema: dict[str, Any], location: str = "$") -> None:
    expected = schema.get("type")
    if expected:
        types = expected if isinstance(expected, list) else [expected]
        matches = {
            "object": lambda item: isinstance(item, dict),
            "array": lambda item: isinstance(item, list),
            "string": lambda item: isinstance(item, str),
            "integer": lambda item: isinstance(item, int) and not isinstance(item, bool),
            "number": lambda item: isinstance(item, (int, float)) and not isinstance(item, bool),
            "boolean": lambda item: isinstance(item, bool),
            "null": lambda item: item is None,
        }
        if not any(matches[kind](value) for kind in types):
            raise InventoryError(f"{location}: expected {' or '.join(types)}")
    if "const" in schema and value != schema["const"]:
        raise InventoryError(f"{location}: expected {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        raise InventoryError(f"{location}: invalid value {value!r}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", float("inf")):
            raise InventoryError(f"{location}: string length is outside schema limits")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            raise InventoryError(f"{location}: value does not match required pattern")
        if schema.get("format") == "date-time":
            try:
                datetime.fromisoformat(value.replace("Z", "+00:00"))
            except ValueError as error:
                raise InventoryError(f"{location}: invalid date-time") from error
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if value < schema.get("minimum", float("-inf")) or value > schema.get("maximum", float("inf")):
            raise InventoryError(f"{location}: number outside schema limits")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            raise InventoryError(f"{location}: too few items")
        if schema.get("uniqueItems") and len({json.dumps(item, sort_keys=True) for item in value}) != len(value):
            raise InventoryError(f"{location}: duplicate items")
        if "items" in schema:
            for index, item in enumerate(value):
                validate_schema(item, schema["items"], f"{location}[{index}]")
    if isinstance(value, dict):
        missing = set(schema.get("required", [])) - set(value)
        if missing:
            raise InventoryError(f"{location}: missing fields {sorted(missing)}")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            extra = set(value) - set(properties)
            if extra:
                raise InventoryError(f"{location}: unsupported fields {sorted(extra)}")
        for key, item in value.items():
            if key in properties:
                validate_schema(item, properties[key], f"{location}.{key}")


def reject_sensitive_keys(value: Any, location: str = "$") -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            if key.lower() in FORBIDDEN_KEYS:
                raise InventoryError(f"{location}: sensitive field {key!r} is forbidden")
            reject_sensitive_keys(item, f"{location}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            reject_sensitive_keys(item, f"{location}[{index}]")


def validate_inventory(value: dict[str, Any]) -> None:
    schema = load_json(SCHEMA_PATH)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        raise InventoryError("inventory schema must use JSON Schema Draft 2020-12")
    validate_schema(value, schema)
    reject_sensitive_keys(value)
    aliases = [account["account_ref"] for account in value["accounts"]]
    if len(aliases) != len(set(aliases)):
        raise InventoryError("account_ref values must be unique")
    for account in value["accounts"]:
        plan = account["plan"]
        if plan["verification_state"] == "verified":
            if plan["tier_class"] in {"unknown", "not_applicable"} or plan["tier_label"].strip().lower() == "unknown":
                raise InventoryError(f"{account['account_ref']}: verified plan requires a known tier")
            if not plan.get("verification_source") or not plan.get("verified_at"):
                raise InventoryError(f"{account['account_ref']}: verified plan requires source and timestamp")
        for entitlement in account["entitlements"]:
            if entitlement["verification_state"] == "verified":
                if not entitlement.get("source") or not entitlement.get("verified_at"):
                    raise InventoryError(f"{account['account_ref']}: verified entitlement requires source and timestamp")


def account_template(platform: str, account_ref: str, account_type: str) -> dict[str, Any]:
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    return {
        "account_ref": account_ref,
        "platform": platform,
        "connection_state": "unknown",
        "account_type": account_type,
        "plan": {
            "tier_label": "Unknown",
            "tier_class": "unknown",
            "verification_state": "unknown",
            "verification_source": "unknown",
        },
        "access": {field: "unknown" for field in ACCESS_FIELDS},
        "entitlements": [],
        "limitations": ["Unverified template: replace this record only after explicitly authorizing and checking the account."],
    }


def new_inventory(platform: str, account_ref: str, account_type: str) -> dict[str, Any]:
    return {
        "schema_version": "1.0.0",
        "captured_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "source_note": "Private operator-maintained inventory. Use opaque aliases; never add handles, IDs, credentials, screenshots, or raw exports.",
        "accounts": [account_template(platform, account_ref, account_type)],
    }


def is_synthetic(value: dict[str, Any]) -> bool:
    return "synthetic" in value.get("source_note", "").lower()


def require_private_location(path: Path, value: dict[str, Any], allow_synthetic_fixture: bool = False) -> None:
    resolved = path.resolve()
    fixture_root = (ROOT / "tests" / "platform" / "fixtures").resolve()
    if resolved.is_relative_to(ROOT.resolve()):
        if allow_synthetic_fixture and is_synthetic(value) and resolved.is_relative_to(fixture_root):
            return
        raise InventoryError("private account inventories must stay outside the Git repository")


def require_private_permissions(path: Path, value: dict[str, Any]) -> None:
    fixture_root = (ROOT / "tests" / "platform" / "fixtures").resolve()
    if os.name != "posix" or (is_synthetic(value) and path.resolve().is_relative_to(fixture_root)):
        return
    mode = stat.S_IMODE(path.stat().st_mode)
    if mode & 0o077:
        raise InventoryError(f"{path} is not private (mode {mode:04o}); run chmod 600 on the file")


def write_new_private(path: Path, value: dict[str, Any]) -> None:
    path = path.expanduser()
    require_private_location(path, value)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    payload = json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as error:
        raise InventoryError(f"refusing to overwrite existing inventory: {path}") from error
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        if os.name == "posix":
            os.chmod(path, 0o600)
    except Exception:
        try:
            path.unlink(missing_ok=True)
        finally:
            raise


def write_private_update(path: Path, value: dict[str, Any]) -> None:
    path = path.expanduser()
    require_private_location(path, value)
    require_private_permissions(path, load_json(path))
    payload = json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    descriptor, temp_name = tempfile.mkstemp(prefix=".accounts-", suffix=".tmp", dir=path.parent)
    temp_path = Path(temp_name)
    try:
        if os.name == "posix":
            os.chmod(temp_path, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_path, path)
        if os.name == "posix":
            os.chmod(path, 0o600)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise


def account_report(value: dict[str, Any]) -> str:
    lines = [
        "Personal Visibility account inventory",
        f"Captured: {value['captured_at']}",
        f"Accounts: {len(value['accounts'])}",
        "",
        "Alias | Platform | Connection | Plan | Tier evidence | Verified features | Operational access",
        "--- | --- | --- | --- | --- | --- | ---",
    ]
    for account in value["accounts"]:
        plan = account["plan"]
        verified = [
            item["feature_id"] for item in account["entitlements"]
            if item["verification_state"] == "verified" and item["state"] == "available"
        ]
        access = ", ".join(f"{key}={account['access'][key]}" for key in ACCESS_FIELDS)
        lines.append(
            " | ".join([
                account["account_ref"],
                account["platform"],
                account["connection_state"],
                plan["tier_label"],
                plan["verification_state"],
                ", ".join(verified) if verified else "none",
                access,
            ])
        )
    lines.extend(["", "Unknown/unverified does not mean available. Plan tier alone does not grant API scopes or feature access."])
    return "\n".join(lines)


def run_plan(value: dict[str, Any], args: argparse.Namespace) -> str:
    sys.path.insert(0, str(ROOT / "tools"))
    from personal_visibility_growth import evaluate_inventory

    result = evaluate_inventory(
        value,
        objective=args.objective,
        required_capabilities=args.require_capability or None,
        required_entitlements=args.require_entitlement or None,
    )
    return json.dumps(result, indent=2, ensure_ascii=False)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    template = sub.add_parser("template", help="Create a private unknown-by-default inventory")
    template.add_argument("--output", type=Path, default=DEFAULT_PATH)
    template.add_argument("--platform", choices=PLATFORMS, default="other")
    template.add_argument("--account-ref", default="acct_replace-me")
    template.add_argument("--account-type", choices=ACCOUNT_TYPES, default="unknown")

    add = sub.add_parser("add-account", help="Add an unknown-by-default account slot")
    add.add_argument("inventory", type=Path)
    add.add_argument("--platform", choices=PLATFORMS, required=True)
    add.add_argument("--account-ref", required=True)
    add.add_argument("--account-type", choices=ACCOUNT_TYPES, default="unknown")

    for command in ("validate", "report", "plan"):
        item = sub.add_parser(command, help=f"{command.capitalize()} a local inventory")
        item.add_argument("inventory", type=Path)
    plan = sub.choices["plan"]
    plan.add_argument("--objective", default="professional_visibility")
    plan.add_argument("--require-capability", action="append", default=[])
    plan.add_argument("--require-entitlement", action="append", default=[])

    args = parser.parse_args()
    try:
        if args.command == "template":
            if not re.fullmatch(r"acct_[a-z0-9][a-z0-9-]{2,63}", args.account_ref):
                raise InventoryError("--account-ref must be an opaque alias such as acct_linkedin_primary")
            value = new_inventory(args.platform, args.account_ref, args.account_type)
            validate_inventory(value)
            write_new_private(args.output, value)
            print(f"Created private inventory template: {args.output.expanduser()}")
            print("No account was connected or inspected. Replace Unknown values only with evidence you are authorized to record.")
            return 0

        path = args.inventory.expanduser()
        value = load_json(path)
        validate_inventory(value)
        require_private_location(path, value, allow_synthetic_fixture=args.command in {"validate", "report", "plan"})
        require_private_permissions(path, value)

        if args.command == "validate":
            print(f"Valid inventory: {len(value['accounts'])} account slot(s); no live account access was performed.")
        elif args.command == "report":
            print(account_report(value))
        elif args.command == "plan":
            print(run_plan(value, args))
        elif args.command == "add-account":
            if not re.fullmatch(r"acct_[a-z0-9][a-z0-9-]{2,63}", args.account_ref):
                raise InventoryError("--account-ref must be an opaque alias such as acct_x_creator")
            if any(item["account_ref"] == args.account_ref for item in value["accounts"]):
                raise InventoryError(f"account alias already exists: {args.account_ref}")
            value["accounts"].append(account_template(args.platform, args.account_ref, args.account_type))
            value["captured_at"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
            validate_inventory(value)
            write_private_update(path, value)
            print(f"Added unknown-by-default account slot {args.account_ref} to {path}")
        return 0
    except (InventoryError, OSError, KeyError, TypeError, ValueError) as error:
        print(f"account inventory error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
