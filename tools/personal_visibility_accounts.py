#!/usr/bin/env python3
"""Capture a private social-account inventory and render an offline growth report.

This tool is operator-guided and offline. It never logs in, reads browser state,
stores credentials, connects accounts, publishes, schedules, messages, or upgrades plans.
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
GROWTH_SCHEMA_PATH = ROOT / "schemas" / "social-growth-plan.schema.json"
sys.path.insert(0, str(ROOT))
from tools.personal_visibility_growth import evaluate_inventory  # noqa: E402

PLATFORMS = {"linkedin", "x", "github", "personal_blog", "dev_to", "instagram", "youtube", "other"}
CONNECTION_STATES = {"connected", "manual_only", "not_connected", "unknown"}
ACCOUNT_TYPES = {"personal", "creator", "business", "organization", "unknown"}
TIER_CLASSES = {"free", "paid", "business", "enterprise", "unknown", "not_applicable"}
VERIFICATION_STATES = {"verified", "unverified", "unknown", "not_applicable"}
PLAN_SOURCES = {"account_billing_ui", "platform_account_ui", "user_confirmed", "official_documentation", "unknown"}
ACCESS_STATES = {"granted", "denied", "unknown", "manual_only"}
ENTITLEMENT_STATES = {"available", "unavailable", "unknown"}
ENTITLEMENT_SOURCES = {"account_billing_ui", "platform_account_ui", "official_documentation", "user_confirmed", "unknown"}
ACCESS_FIELDS = ("profile_read", "analytics_read", "content_draft", "publish", "schedule", "community_actions")
FIT_FIELDS = ("objective_fit", "audience_fit", "content_fit", "measurement_fit", "effort_fit")
SENSITIVE_KEYS = {
    "email", "account_id", "user_id", "handle", "username", "phone", "phone_number",
    "token", "access_token", "refresh_token", "oauth_token", "password", "cookie",
    "secret", "client_secret", "api_key", "credentials", "session_id", "billing_address",
    "payment_method", "raw_export", "raw_output", "screenshot_data"
}
EMAIL_RE = re.compile(r"(?i)\b[^\s@]+@[^\s@]+\.[^\s@]+\b")
HANDLE_RE = re.compile(r"(?<![\w])@[A-Za-z0-9_.-]{2,}")
URL_RE = re.compile(r"(?i)(?:https?://|www\.)")
LONG_ID_RE = re.compile(r"(?<!\d)\d{8,}(?!\d)")
SECRET_RE = re.compile(r"(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{12,})")


class CaptureError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CaptureError(message)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def iso_now(now: datetime | None = None) -> str:
    return (now or utc_now()).astimezone(timezone.utc).isoformat()


def read_json(path: Path) -> Any:
    try:
        path = path.expanduser()
        require(not path.is_symlink(), f"Refusing symlinked account/schema input: {path}")
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise CaptureError(f"Cannot read JSON file {path}: {error}") from error


def validate_schema(value: Any, schema: dict, path: str = "$") -> None:
    expected = schema.get("type")
    type_checks = {
        "object": lambda item: isinstance(item, dict),
        "array": lambda item: isinstance(item, list),
        "string": lambda item: isinstance(item, str),
        "integer": lambda item: isinstance(item, int) and not isinstance(item, bool),
        "number": lambda item: isinstance(item, (int, float)) and not isinstance(item, bool),
        "boolean": lambda item: isinstance(item, bool),
    }
    if expected and not type_checks[expected](value):
        raise CaptureError(f"{path}: expected {expected}")
    if "const" in schema and value != schema["const"]:
        raise CaptureError(f"{path}: expected {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        raise CaptureError(f"{path}: unsupported value {value!r}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", float("inf")):
            raise CaptureError(f"{path}: string length is out of range")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            raise CaptureError(f"{path}: value does not match the required pattern")
        if schema.get("format") == "date-time":
            try:
                parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
                require(parsed.tzinfo is not None, f"{path}: timestamp must include a timezone")
            except ValueError as error:
                raise CaptureError(f"{path}: invalid date-time") from error
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if value < schema.get("minimum", float("-inf")) or value > schema.get("maximum", float("inf")):
            raise CaptureError(f"{path}: number is out of range")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            raise CaptureError(f"{path}: too few items")
        if schema.get("uniqueItems") and len({json.dumps(item, sort_keys=True) for item in value}) != len(value):
            raise CaptureError(f"{path}: duplicate items")
        if "items" in schema:
            for index, item in enumerate(value):
                validate_schema(item, schema["items"], f"{path}[{index}]")
    if isinstance(value, dict):
        missing = set(schema.get("required", [])) - set(value)
        if missing:
            raise CaptureError(f"{path}: missing fields {sorted(missing)}")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            extra = set(value) - set(properties)
            if extra:
                raise CaptureError(f"{path}: unexpected fields {sorted(extra)}")
        for key, item in value.items():
            if key in properties:
                validate_schema(item, properties[key], f"{path}.{key}")
        for rule in schema.get("allOf", []):
            condition = rule.get("if", {})
            condition_properties = condition.get("properties", {})
            matches = all(
                key in value and value[key] == expected.get("const")
                for key, expected in condition_properties.items()
            )
            if matches:
                validate_schema(value, rule.get("then", {}), path)


def reject_sensitive(value: Any, path: str = "$") -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            normalized = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", str(key)).lower().replace("-", "_")
            require(normalized not in SENSITIVE_KEYS, f"Sensitive field is forbidden: {path}.{key}")
            reject_sensitive(item, f"{path}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            reject_sensitive(item, f"{path}[{index}]")
    elif isinstance(value, str):
        require(not EMAIL_RE.search(value), f"Email-like values are forbidden: {path}")
        require(not HANDLE_RE.search(value), f"Handle-like values are forbidden: {path}")
        require(not URL_RE.search(value), f"Profile/credential URLs are forbidden: {path}")
        require(not LONG_ID_RE.search(value), f"Long numeric identifiers are forbidden: {path}")
        require(not SECRET_RE.search(value), f"Credential-like values are forbidden: {path}")


def validate_inventory(inventory: dict) -> None:
    schema = read_json(SCHEMA_PATH)
    validate_schema(inventory, schema)
    reject_sensitive(inventory)
    for index, account in enumerate(inventory["accounts"]):
        plan = account["plan"]
        if plan["verification_state"] == "verified":
            require(plan["tier_label"].strip().lower() not in {"unknown", "n/a", "not applicable"}
                    and plan["tier_class"] not in {"unknown", "not_applicable"},
                    f"accounts[{index}].plan: verified tier must have a concrete label and class")
            require(plan.get("verification_source") in {"account_billing_ui", "platform_account_ui"},
                    f"accounts[{index}].plan: verified tier requires account UI evidence")
            require(bool(plan.get("verified_at")), f"accounts[{index}].plan: verified tier requires verified_at")
        for ent_index, entitlement in enumerate(account["entitlements"]):
            if entitlement["verification_state"] == "verified":
                require(entitlement["state"] in {"available", "unavailable"},
                        f"accounts[{index}].entitlements[{ent_index}]: verified entitlement must be available or unavailable")
                require(entitlement.get("source") in {"account_billing_ui", "platform_account_ui"},
                        f"accounts[{index}].entitlements[{ent_index}]: verified entitlement requires account UI evidence")
                require(bool(entitlement.get("verified_at")),
                        f"accounts[{index}].entitlements[{ent_index}]: verified entitlement requires verified_at")


def ask(input_fn, label: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    value = input_fn(f"{label}{suffix}: ").strip()
    return value or default


def ask_choice(input_fn, label: str, choices: set[str], default: str) -> str:
    value = ask(input_fn, f"{label} ({', '.join(sorted(choices))})", default)
    require(value in choices, f"Invalid {label}: {value!r}")
    return value


def ask_fit(input_fn, label: str) -> int | None:
    value = ask(input_fn, f"{label} fit (0-5, blank if unknown)")
    if not value:
        return None
    require(value.isdigit() and 0 <= int(value) <= 5, f"{label} must be an integer from 0 to 5")
    return int(value)


def capture_account(input_fn=input, now: datetime | None = None) -> dict:
    captured_at = iso_now(now)
    account_ref = ask(input_fn, "Opaque local reference (example acct_linkedin-primary)")
    require(re.fullmatch(r"acct_[a-z0-9][a-z0-9-]{2,63}", account_ref) is not None,
            "Account reference must be an opaque acct_ alias; do not use a handle, email, or account ID.")
    platform = ask_choice(input_fn, "Platform", PLATFORMS, "linkedin")
    connection = ask_choice(input_fn, "Connection state", CONNECTION_STATES, "unknown")
    account_type = ask_choice(input_fn, "Account type", ACCOUNT_TYPES, "unknown")

    tier_label = ask(input_fn, "Exact plan label shown by the platform (or Unknown)", "Unknown")
    require(bool(tier_label) and not EMAIL_RE.search(tier_label), "Plan label is required and must not contain personal identifiers.")
    tier_class = ask_choice(input_fn, "Plan class", TIER_CLASSES, "unknown")
    verification_state = ask_choice(input_fn, "Plan verification state", VERIFICATION_STATES, "unknown")
    verification_source = ask_choice(input_fn, "Plan evidence source", PLAN_SOURCES, "unknown")
    plan = {
        "tier_label": tier_label,
        "tier_class": tier_class,
        "verification_state": verification_state,
    }
    if verification_source != "unknown":
        plan["verification_source"] = verification_source
    if verification_state == "verified":
        require(tier_label.strip().lower() not in {"unknown", "n/a", "not applicable"}
                and tier_class not in {"unknown", "not_applicable"},
                "A verified plan requires a concrete plan label and class.")
        require(verification_source in {"account_billing_ui", "platform_account_ui"},
                "A verified account plan requires the account's own Billing or Plan UI.")
        plan["verified_at"] = captured_at

    access = {}
    for field in ACCESS_FIELDS:
        default = "manual_only" if field in {"profile_read", "content_draft"} else "unknown"
        access[field] = ask_choice(input_fn, field, ACCESS_STATES, default)

    entitlements = []
    while ask_choice(input_fn, "Add a plan entitlement? (yes/no)", {"yes", "no"}, "no") == "yes":
        feature_id = ask(input_fn, "Entitlement feature ID (lowercase slug)")
        require(re.fullmatch(r"[a-z][a-z0-9_.-]{1,63}", feature_id) is not None,
                "Feature ID must be a lowercase slug.")
        state = ask_choice(input_fn, "Entitlement state", ENTITLEMENT_STATES, "unknown")
        verification = ask_choice(input_fn, "Entitlement verification state", {"verified", "unverified", "unknown"}, "unknown")
        source = ask_choice(input_fn, "Entitlement evidence source", ENTITLEMENT_SOURCES, "unknown")
        entitlement = {"feature_id": feature_id, "state": state, "verification_state": verification}
        if source != "unknown":
            entitlement["source"] = source
        if verification == "verified":
            require(state in {"available", "unavailable"},
                    "A verified premium feature must be explicitly available or unavailable.")
            require(source in {"account_billing_ui", "platform_account_ui"},
                    "A verified account entitlement requires the account's own Billing or Plan UI.")
            entitlement["verified_at"] = captured_at
        entitlements.append(entitlement)

    fit = {}
    for field in FIT_FIELDS:
        score = ask_fit(input_fn, field)
        if score is not None:
            fit[field] = score
    limitations_raw = ask(input_fn, "Limitations (semicolon-separated; blank if none)")
    limitations = [item.strip() for item in limitations_raw.split(";") if item.strip()]
    account = {
        "account_ref": account_ref,
        "platform": platform,
        "connection_state": connection,
        "account_type": account_type,
        "plan": plan,
        "access": access,
        "entitlements": entitlements,
    }
    if fit:
        account["fit"] = fit
    if limitations:
        account["limitations"] = limitations
    reject_sensitive(account)
    return account


def require_private_permissions(path: Path) -> None:
    """Refuse to read a real inventory that other users can read. Synthetic fixtures are exempt."""
    if os.name != "posix":
        return
    expanded = path.expanduser()
    fixtures = (ROOT / "tests" / "platform" / "fixtures").resolve()
    if expanded.resolve().is_relative_to(fixtures):
        return
    mode = stat.S_IMODE(expanded.stat().st_mode)
    require(not mode & 0o077, f"{expanded} is not private (mode {mode:04o}); run chmod 600 on the file.")


def require_private_path(path: Path) -> Path:
    expanded = path.expanduser()
    require(not expanded.is_symlink(), "Refusing symlinked private inventory/report paths.")
    resolved = expanded.resolve()
    require(resolved != ROOT and ROOT not in resolved.parents,
            "Private account inventories/reports must be stored outside this repository checkout.")
    return resolved


def write_private_json(path: Path, value: dict, overwrite: bool = False) -> None:
    path = path.expanduser()
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    payload = json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    if not overwrite:
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        descriptor = os.open(path, flags, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            os.fchmod(handle.fileno(), 0o600)
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        return
    descriptor, temporary = tempfile.mkstemp(prefix=".social-account-", dir=path.parent)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def make_inventory(account: dict, now: datetime | None = None) -> dict:
    return {
        "schema_version": "1.0.0",
        "captured_at": iso_now(now),
        "source_note": "Local operator-entered inventory. No credentials, handles, account IDs, or raw exports are stored.",
        "accounts": [account],
    }


def build_report(inventory: dict, objective: str, capabilities: list[str], entitlements: list[str], output_format: str, now: datetime | None = None) -> str:
    plan = evaluate_inventory(
        inventory,
        objective=objective,
        required_capabilities=capabilities or None,
        required_entitlements=entitlements or None,
        now=now,
    )
    validate_schema(plan, read_json(GROWTH_SCHEMA_PATH), "growth_plan")
    if output_format == "json":
        return json.dumps(plan, indent=2, ensure_ascii=False) + "\n"
    rankings = plan["account_rankings"]
    lines = [
        "# Account-aware growth preview",
        "",
        f"- Objective: `{objective}`",
        f"- Inventory captured: {inventory['captured_at']}",
        "- Plan tier is not a direct growth-score factor.",
        "- Unknown/unverified capabilities are not treated as available.",
        "- No external writes, account changes, or plan upgrades are performed.",
        "",
        "| Platform | Plan tier | Verification | Evidence | Eligibility | Fit score | Premium dependency |",
        "|---|---|---|---|---:|---|",
    ]
    for item in rankings:
        tier = item["plan_tier"]
        lines.append(
            f"| {item['platform']} | {tier['tier_label']} ({tier['tier_class']}) | "
            f"{tier['verification_state']} | {tier.get('verification_source', 'unknown')} "
            f"({tier.get('verified_at', 'no timestamp')}) | {item['eligibility']} | {item['score']:.1f} | "
            f"{item['premium_dependency']} |"
        )
    lines.extend([
        "",
        "## Verified premium entitlements",
        "",
        "| Platform | Feature | State | Evidence | Verified at |",
        "|---|---|---|---|---|",
    ])
    entitlement_rows = 0
    for item in rankings:
        for entitlement in item["verified_entitlements"]:
            lines.append(
                f"| {item['platform']} | {entitlement['feature_id']} | {entitlement['state']} | "
                f"{entitlement['source']} | {entitlement['verified_at']} |"
            )
            entitlement_rows += 1
    if entitlement_rows == 0:
        lines.append("| — | None currently verified | — | — | — |")
    labels = [item["platform"] for item in rankings]
    scores = [round(item["score"]) for item in rankings]
    lines.extend([
        "",
        "## Fit score by platform",
        "",
        "```mermaid",
        "xychart-beta",
        '  title "Account fit score (not a growth forecast)"',
        f"  x-axis {json.dumps(labels)}",
        f"  y-axis \"Fit score\" 0 --> 100",
        f"  bar {json.dumps(scores)}",
        "```",
        "",
        "A high score does not override a blocked/conditional eligibility state. Verify plan and feature evidence before selecting an experiment.",
        "",
    ])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    capture = sub.add_parser("capture", help="Guided private capture of one operator-confirmed account.")
    capture.add_argument("--output", type=Path, required=True)
    capture.add_argument("--append", action="store_true", help="Add a new account to an existing private inventory.")
    validate = sub.add_parser("validate", help="Validate a private account inventory.")
    validate.add_argument("inventory", type=Path)
    report = sub.add_parser("report", help="Render the offline growth ranking and account-tier report.")
    report.add_argument("inventory", type=Path)
    report.add_argument("--objective", default="professional_visibility")
    report.add_argument("--require-capability", action="append", default=[])
    report.add_argument("--require-entitlement", action="append", default=[])
    report.add_argument("--format", choices={"markdown", "json"}, default="markdown")
    report.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "capture":
            output = require_private_path(args.output)
            account = capture_account()
            if args.append and output.exists():
                inventory = read_json(output)
                validate_inventory(inventory)
                require(account["account_ref"] not in {item["account_ref"] for item in inventory["accounts"]},
                        "That opaque account reference already exists in the inventory.")
                inventory["accounts"].append(account)
                inventory["captured_at"] = iso_now()
                validate_inventory(inventory)
                write_private_json(output, inventory, overwrite=True)
            else:
                inventory = make_inventory(account)
                validate_inventory(inventory)
                write_private_json(output, inventory, overwrite=False)
            print(json.dumps({"saved": True, "account_ref": account["account_ref"], "account_count": len(inventory["accounts"]), "permissions": "0600"}, indent=2))
            return 0
        require_private_permissions(args.inventory)
        inventory = read_json(args.inventory)
        validate_inventory(inventory)
        if args.command == "validate":
            print(json.dumps({"valid": True, "account_count": len(inventory["accounts"]), "platforms": sorted({item["platform"] for item in inventory["accounts"]})}, indent=2))
            return 0
        rendered = build_report(inventory, args.objective, args.require_capability, args.require_entitlement, args.format)
        if args.output:
            output = require_private_path(args.output)
            output.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                handle.write(rendered)
                handle.flush()
                os.fsync(handle.fileno())
            print(json.dumps({"report_saved": str(output), "format": args.format, "permissions": "0600"}, indent=2))
        else:
            print(rendered, end="")
        return 0
    except (CaptureError, OSError, json.JSONDecodeError, KeyError, TypeError) as error:
        print("ERROR: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
