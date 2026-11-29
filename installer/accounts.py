#!/usr/bin/env python3
"""Manage sanitized provider entitlement snapshots in a local-private inventory.

This command does not authenticate to providers, inspect browser profiles, read
credential stores, call provider APIs, or infer quota. Operators explicitly
supply a sanitized snapshot; the inventory stores it outside the repository.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_SNAPSHOT_BYTES = 256 * 1024
ACCOUNT_REF = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")
SECRET_VALUE = re.compile(
    r"(sk-ant-[A-Za-z0-9_-]{12,}|sk-[A-Za-z0-9_-]{20,}|"
    r"gh[pousr]_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{12,})"
)
FORBIDDEN_KEYS = {
    "email", "username", "user_id", "account_id", "customer_id",
    "organization_id", "org_id", "session_id", "access_token",
    "refresh_token", "oauth_token", "oauth_state", "cookie",
    "session_cookie", "api_key", "anthropic_api_key", "secret",
    "secrets", "password", "credential", "credentials", "private_key",
    "billing_address", "payment_method", "raw_output", "raw_status",
    "raw_usage", "auth_header",
}
PROVIDERS = {"claude_code", "openai", "openai_codex", "xai", "google", "cursor", "other"}
PLAN_TIERS = {
    "free", "paid", "plus", "pro", "max", "team", "business",
    "enterprise", "premium", "premium_plus", "ultra", "other", "unknown",
}
CAPABILITIES = {
    "model_access", "tool_access", "context_window", "parallel_sessions",
    "usage_window", "priority_access", "api_access", "structured_output",
    "computer_use",
}


class InventoryError(ValueError):
    """Invalid snapshot or unsafe local inventory operation."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise InventoryError(message)


def is_choice(value: object, choices: set[str]) -> bool:
    return isinstance(value, str) and value in choices


def normalized_key(value: object) -> str:
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", str(value)).lower().replace("-", "_")


def reject_private_fields(value: object, path: str = "$") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = normalized_key(key)
            require(normalized not in FORBIDDEN_KEYS, f"Private or credential field is forbidden: {path}.{key}")
            reject_private_fields(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            reject_private_fields(child, f"{path}[{index}]")
    elif isinstance(value, str):
        require(SECRET_VALUE.search(value) is None, f"Credential-like value is forbidden: {path}")


def parse_timestamp(value: object, field: str) -> None:
    require(isinstance(value, str) and bool(value), f"{field} must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise InventoryError(f"{field} must be an ISO-8601 timestamp") from exc
    require(parsed.tzinfo is not None, f"{field} must include a timezone")


def validate_snapshot(snapshot: object) -> dict:
    required = {
        "schema_version", "snapshot_id", "account_ref", "provider", "captured_at",
        "account_state", "authentication", "billing_mode", "plan", "capabilities", "source",
    }
    require(isinstance(snapshot, dict), "Snapshot must be a JSON object")
    allowed = required | {"usage"}
    require(required <= set(snapshot) and set(snapshot) <= allowed, "Snapshot fields must match the account entitlement schema")
    require(snapshot["schema_version"] == "1.0.0", "Unsupported snapshot schema version")
    require(isinstance(snapshot["snapshot_id"], str) and re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", snapshot["snapshot_id"]) is not None,
            "snapshot_id must be a non-empty opaque slug")
    require(isinstance(snapshot["account_ref"], str) and ACCOUNT_REF.fullmatch(snapshot["account_ref"]) is not None,
            "account_ref must be a local opaque alias, not an email or account identifier")
    require(is_choice(snapshot["provider"], PROVIDERS), "Unsupported provider")
    parse_timestamp(snapshot["captured_at"], "captured_at")
    require(is_choice(snapshot["account_state"], {"available", "unavailable", "unknown"}), "Invalid account_state")
    require(is_choice(snapshot["billing_mode"], {"subscription", "api", "managed_workspace", "local", "unknown"}),
            "Invalid billing_mode")

    auth = snapshot["authentication"]
    require(isinstance(auth, dict) and set(auth) <= {"state", "method", "confidence", "verified_at"}
            and {"state", "method", "confidence"} <= set(auth), "Invalid authentication object")
    require(is_choice(auth["state"], {"authenticated", "not_authenticated", "expired", "unknown"}), "Invalid authentication state")
    require(is_choice(auth["method"], {"native_subscription", "provider_api", "managed_workspace", "local_runtime", "unknown"}),
            "Invalid authentication method")
    require(is_choice(auth["confidence"], {"authoritative", "observed", "operator_asserted", "unknown"}),
            "Invalid authentication confidence")
    if "verified_at" in auth:
        parse_timestamp(auth["verified_at"], "authentication.verified_at")

    plan = snapshot["plan"]
    require(isinstance(plan, dict) and set(plan) <= {
        "tier", "label", "status", "evidence_source", "confidence", "verified_at", "expires_at"
    } and {"tier", "status", "evidence_source", "confidence"} <= set(plan), "Invalid plan object")
    require(is_choice(plan["tier"], PLAN_TIERS), "Invalid plan tier")
    require(is_choice(plan["status"], {"active", "trial", "expired", "cancelled", "unknown"}), "Invalid plan status")
    require(is_choice(plan["evidence_source"], {"provider_account_api", "provider_cli", "operator_assertion", "manual_import", "unknown"}),
            "Invalid plan evidence source")
    require(is_choice(plan["confidence"], {"authoritative", "observed", "operator_asserted", "unknown"}),
            "Invalid plan confidence")
    if "label" in plan:
        require(isinstance(plan["label"], str) and len(plan["label"]) <= 80, "Plan label must be at most 80 characters")
    for field in ("verified_at", "expires_at"):
        if field in plan:
            parse_timestamp(plan[field], f"plan.{field}")

    capabilities = snapshot["capabilities"]
    require(isinstance(capabilities, list), "capabilities must be an array")
    seen = set()
    for index, capability in enumerate(capabilities):
        prefix = f"capabilities[{index}]"
        require(isinstance(capability, dict) and set(capability) <= {
            "key", "value", "state", "source", "confidence", "verified_at", "reset_at"
        } and {"key", "state", "source", "confidence"} <= set(capability), f"Invalid {prefix}")
        require(is_choice(capability["key"], CAPABILITIES), f"Unsupported capability key in {prefix}")
        require(capability["key"] not in seen, f"Duplicate capability in {prefix}")
        seen.add(capability["key"])
        require(is_choice(capability["state"], {"available", "unavailable", "unknown"}), f"Invalid state in {prefix}")
        require(is_choice(capability["source"], {"provider_account_api", "provider_cli", "runtime_probe", "operator_assertion", "manual_import", "unknown"}),
                f"Invalid source in {prefix}")
        require(is_choice(capability["confidence"], {"authoritative", "observed", "operator_asserted", "unknown"}),
                f"Invalid confidence in {prefix}")
        if "value" in capability:
            require(isinstance(capability["value"], (str, int, float, bool)), f"Invalid value in {prefix}")
            if isinstance(capability["value"], str):
                require(len(capability["value"]) <= 120, f"String value too long in {prefix}")
        for field in ("verified_at", "reset_at"):
            if field in capability:
                parse_timestamp(capability[field], f"{prefix}.{field}")

    usage = snapshot.get("usage")
    if "usage" in snapshot:
        require(isinstance(usage, dict) and set(usage) <= {
            "state", "source", "confidence", "remaining_units", "reset_at", "verified_at"
        } and {"state", "source", "confidence"} <= set(usage), "Invalid usage object")
        require(is_choice(usage["state"], {"available", "near_limit", "limit_reached", "unknown", "unavailable"}),
                "Invalid usage state")
        require(is_choice(usage["source"], {"provider_account_api", "provider_cli", "runtime_signal", "operator_assertion", "unknown"}),
                "Invalid usage source")
        require(is_choice(usage["confidence"], {"authoritative", "observed", "operator_asserted", "unknown"}),
                "Invalid usage confidence")
        if usage["confidence"] != "authoritative":
            require(usage["state"] not in {"available", "near_limit", "limit_reached"},
                    "Non-authoritative usage cannot claim an available or exhausted quota state")
        if "remaining_units" in usage:
            require(isinstance(usage["remaining_units"], (int, float)) and not isinstance(usage["remaining_units"], bool)
                    and usage["remaining_units"] >= 0, "remaining_units must be a non-negative number")
        for field in ("reset_at", "verified_at"):
            if field in usage:
                parse_timestamp(usage[field], f"usage.{field}")

    source = snapshot["source"]
    require(isinstance(source, str) and 1 <= len(source) <= 160 and "\n" not in source and "\r" not in source,
            "source must be a short, single-line provenance label")
    reject_private_fields(snapshot)
    return snapshot


def load_snapshot(path: Path) -> dict:
    try:
        require(not path.is_symlink(), "Refusing a symlinked snapshot input")
        require(path.stat().st_size <= MAX_SNAPSHOT_BYTES, "Snapshot exceeds the 256 KiB limit")
        raw = path.read_text(encoding="utf-8")
        return validate_snapshot(json.loads(raw))
    except InventoryError:
        raise
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InventoryError(f"Cannot read snapshot {path}: {exc}") from exc


def default_data_dir() -> Path:
    base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")).expanduser()
    return base / "ai-dev-kit" / "accounts"


def ensure_private_directory(path: Path) -> Path:
    path = path.expanduser()
    require(not path.is_symlink(), "Refusing a symlinked account inventory directory")
    resolved = path.resolve()
    try:
        resolved.relative_to(ROOT.resolve())
    except ValueError:
        pass
    else:
        raise InventoryError("Private account inventory must be outside the repository")
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    require(path.is_dir() and not path.is_symlink(), "Account inventory path is not a safe directory")
    if os.name == "posix":
        path.chmod(0o700)
    return path


def write_exclusive(path: Path, data: bytes) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = None
    created = False
    completed = False
    try:
        fd = os.open(path, flags, 0o600)
        created = True
        if os.name == "posix":
            os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb") as handle:
            fd = None
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        completed = True
    except FileExistsError as exc:
        raise InventoryError(f"Refusing to overwrite existing file: {path.name}") from exc
    except OSError as exc:
        raise InventoryError(f"Cannot write private file {path.name}: {exc}") from exc
    finally:
        if fd is not None:
            os.close(fd)
        if created and not completed:
            path.unlink(missing_ok=True)


def canonical(snapshot: dict) -> bytes:
    return (json.dumps(snapshot, indent=2, sort_keys=True) + "\n").encode("utf-8")


def template_snapshot() -> dict:
    return {
        "schema_version": "1.0.0",
        "snapshot_id": "local-account-1",
        "account_ref": "account-1",
        "provider": "other",
        "captured_at": datetime.now().astimezone().isoformat(),
        "account_state": "unknown",
        "authentication": {"state": "unknown", "method": "unknown", "confidence": "unknown"},
        "billing_mode": "unknown",
        "plan": {
            "tier": "unknown", "status": "unknown", "evidence_source": "unknown", "confidence": "unknown"
        },
        "capabilities": [],
        "usage": {"state": "unknown", "source": "unknown", "confidence": "unknown"},
        "source": "operator-entered-unverified",
    }


def add_snapshot(snapshot_path: Path, data_dir: Path) -> dict:
    snapshot = load_snapshot(snapshot_path)
    directory = ensure_private_directory(data_dir)
    destination = directory / f"{snapshot['account_ref']}.json"
    write_exclusive(destination, canonical(snapshot))
    return {
        "stored": True,
        "account_ref": snapshot["account_ref"],
        "provider": snapshot["provider"],
        "plan_tier": snapshot["plan"]["tier"],
        "path": str(destination),
        "credentials_stored": False,
    }


def list_accounts(data_dir: Path) -> list[dict]:
    require(not data_dir.is_symlink(), "Refusing a symlinked account inventory directory")
    if not data_dir.exists():
        return []
    require(data_dir.is_dir(), "Account inventory path is not a directory")
    rows = []
    for path in sorted(data_dir.glob("*.json")):
        if path.is_symlink():
            rows.append({"account_ref": path.stem, "state": "invalid"})
            continue
        try:
            snapshot = load_snapshot(path)
            rows.append({
                "account_ref": snapshot["account_ref"],
                "provider": snapshot["provider"],
                "plan_tier": snapshot["plan"]["tier"],
                "plan_status": snapshot["plan"]["status"],
                "account_state": snapshot["account_state"],
                "billing_mode": snapshot["billing_mode"],
                "captured_at": snapshot["captured_at"],
                "state": "valid",
            })
        except InventoryError:
            rows.append({"account_ref": path.stem, "state": "invalid"})
    return rows


def show_account(account_ref: str, data_dir: Path) -> dict:
    require(ACCOUNT_REF.fullmatch(account_ref) is not None, "Invalid opaque account alias")
    require(not data_dir.is_symlink() and data_dir.is_dir(), "Account inventory directory is missing or unsafe")
    path = data_dir / f"{account_ref}.json"
    require(not path.is_symlink(), "Refusing a symlinked account snapshot")
    snapshot = load_snapshot(path)
    require(snapshot["account_ref"] == account_ref, "Account alias does not match snapshot")
    return snapshot


def doctor(data_dir: Path) -> dict:
    require(not data_dir.is_symlink(), "Refusing a symlinked account inventory directory")
    exists = data_dir.exists()
    mode = None
    if exists:
        require(data_dir.is_dir(), "Account inventory path is not a safe directory")
        if os.name == "posix":
            mode = oct(stat.S_IMODE(data_dir.stat().st_mode))
    return {
        "inventory_path": str(data_dir),
        "directory_exists": exists,
        "directory_mode": mode,
        "account_count": len(list_accounts(data_dir)) if exists else 0,
        "provider_authentication_inspected": False,
        "credentials_read": False,
        "network_access": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=default_data_dir())
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    template = sub.add_parser("template")
    template.add_argument("--output", type=Path, required=True)
    add = sub.add_parser("add")
    add.add_argument("snapshot", type=Path)
    sub.add_parser("list")
    show = sub.add_parser("show")
    show.add_argument("account_ref")
    args = parser.parse_args(argv)
    try:
        if args.command == "doctor":
            print(json.dumps(doctor(args.data_dir), indent=2))
        elif args.command == "template":
            snapshot = validate_snapshot(template_snapshot())
            output = args.output.expanduser()
            require(not output.is_symlink(), "Refusing a symlinked template output")
            resolved = output.resolve()
            try:
                resolved.relative_to(ROOT.resolve())
            except ValueError:
                pass
            else:
                raise InventoryError("Private account templates must be outside the repository")
            output.parent.mkdir(parents=True, exist_ok=True)
            write_exclusive(output, canonical(snapshot))
            print(json.dumps({"template_created": True, "path": str(output), "account_inspected": False}, indent=2))
        elif args.command == "add":
            print(json.dumps(add_snapshot(args.snapshot, args.data_dir), indent=2))
        elif args.command == "list":
            print(json.dumps({"accounts": list_accounts(args.data_dir)}, indent=2))
        else:
            print(json.dumps(show_account(args.account_ref, args.data_dir), indent=2))
        return 0
    except (InventoryError, OSError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
