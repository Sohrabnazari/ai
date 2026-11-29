#!/usr/bin/env python3
"""Inspect offline readiness without making network calls or reading credentials."""
from __future__ import annotations

import argparse
import json
from datetime import datetime
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROFILE = ROOT / "profiles" / "offline-first-claude.json"
DEFAULT_POLICY = ROOT / "registry" / "offline-first-policy.json"
PLAN_TIERS = {"unknown", "free", "pro", "max", "team", "enterprise"}
SENSITIVE_KEYS = {
    "token", "access_token", "refresh_token", "secret", "password",
    "credential", "credentials", "api_key", "apikey", "cookie",
    "session", "session_id", "session_token", "oauth_token",
}
class OfflineError(ValueError):
    pass


def _reject_sensitive(value, path="$"):
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", str(key)).lower().replace("-", "_")
            if normalized in SENSITIVE_KEYS:
                raise OfflineError(f"Sensitive field is not allowed: {path}.{key}")
            _reject_sensitive(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_sensitive(child, f"{path}[{index}]")


def validate_profile(profile):
    required = {"schema_version", "profile_id", "provider", "account", "offline_policy", "local_inference"}
    if not isinstance(profile, dict) or set(profile) != required:
        raise OfflineError("Profile fields do not match the offline-first contract")
    if profile["schema_version"] != "1.0.0" or profile["provider"] != "claude-code":
        raise OfflineError("Unsupported profile schema or provider")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,62}", str(profile["profile_id"])):
        raise OfflineError("Invalid profile_id")

    account = profile["account"]
    account_fields = {"plan_tier", "plan_variant", "evidence_status", "observed_at", "evidence_sha256"}
    if not isinstance(account, dict) or set(account) != account_fields:
        raise OfflineError("Account fields do not match the contract")
    if not isinstance(account["plan_tier"], str) or account["plan_tier"] not in PLAN_TIERS:
        raise OfflineError("Unknown account plan tier")
    if not isinstance(account["evidence_status"], str) or account["evidence_status"] not in {"unknown", "operator_declared", "authoritative"}:
        raise OfflineError("Invalid account evidence status")
    if account["evidence_status"] == "authoritative":
        try:
            observed_at = datetime.fromisoformat(account["observed_at"].replace("Z", "+00:00"))
        except (AttributeError, TypeError, ValueError):
            observed_at = None
        if observed_at is None or observed_at.tzinfo is None or not re.fullmatch(r"[a-f0-9]{64}", account["evidence_sha256"] or ""):
            raise OfflineError("Authoritative plan evidence requires a timestamp and SHA-256 evidence digest")
    elif account["evidence_sha256"] is not None:
        raise OfflineError("Unverified plan declarations cannot carry an authoritative evidence digest")

    policy = profile["offline_policy"]
    expected_policy_fields = {"default_mode", "on_network_loss", "local_fallback", "api_billing_fallback", "external_provider_fallback"}
    if not isinstance(policy, dict) or set(policy) != expected_policy_fields:
        raise OfflineError("Offline policy fields do not match the contract")
    if policy["default_mode"] not in {"offline_preferred", "offline_only", "online"}:
        raise OfflineError("Invalid default_mode")
    if policy["on_network_loss"] not in {"pause_remote", "continue_local_only"}:
        raise OfflineError("Invalid on_network_loss behavior")
    if policy["local_fallback"] not in {"disabled", "verified_local_runtime_only"}:
        raise OfflineError("Invalid local_fallback policy")
    if policy["api_billing_fallback"] is not False or policy["external_provider_fallback"] is not False:
        raise OfflineError("API billing and external-provider fallback must remain disabled")

    local = profile["local_inference"]
    local_fields = {"runtime", "model_id", "smoke_test_status", "smoke_tested_at", "evidence_sha256"}
    if not isinstance(local, dict) or set(local) != local_fields:
        raise OfflineError("Local inference fields do not match the contract")
    if local["runtime"] not in {"none", "ollama", "llama.cpp", "lm-studio"}:
        raise OfflineError("Unsupported local runtime")
    if not isinstance(local["smoke_test_status"], str) or local["smoke_test_status"] not in {"not_run", "passed", "failed"}:
        raise OfflineError("Invalid local inference smoke-test status")
    if local["smoke_test_status"] == "passed":
        try:
            smoke_tested_at = datetime.fromisoformat(local["smoke_tested_at"].replace("Z", "+00:00"))
        except (AttributeError, TypeError, ValueError):
            smoke_tested_at = None
        if not local["model_id"] or smoke_tested_at is None or smoke_tested_at.tzinfo is None or not re.fullmatch(r"[a-f0-9]{64}", local["evidence_sha256"] or ""):
            raise OfflineError("Passed local inference requires model, timestamp, and evidence digest")
    elif local["evidence_sha256"] is not None:
        raise OfflineError("Unverified local inference cannot carry a passing evidence digest")

    _reject_sensitive(profile)
    return profile


def _has_gguf(model_dirs):
    for directory in model_dirs:
        try:
            if directory.is_dir() and any(directory.glob("*.gguf")):
                return True
        except OSError:
            continue
    return False


def detect_local_runtimes(home=None, path=None):
    """Detect local executables and shallow model-store markers; never contacts a service."""
    home = Path(home) if home is not None else Path.home()
    lookup = path if path is not None else None
    ollama = shutil.which("ollama", path=lookup)
    llama_cli = shutil.which("llama-cli", path=lookup) or shutil.which("llama-server", path=lookup)
    lm_studio = shutil.which("lms", path=lookup)
    ollama_store = (home / ".ollama" / "models" / "manifests").is_dir()
    lm_store = (home / ".lmstudio" / "models").is_dir() or (home / ".cache" / "lm-studio" / "models").is_dir()
    gguf_store = _has_gguf([home / "Models", home / ".models", home / ".cache" / "models"])
    return {
        "ollama": {"executable_present": bool(ollama), "model_store_present": ollama_store, "inference_verified": False},
        "llama.cpp": {"executable_present": bool(llama_cli), "model_artifact_present": gguf_store, "inference_verified": False},
        "lm-studio": {"executable_present": bool(lm_studio), "model_store_present": lm_store, "inference_verified": False},
    }


def load_policy(path=DEFAULT_POLICY):
    try:
        policy = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise OfflineError(f"Cannot read offline policy {path}: {exc}") from exc
    required = {"schema_version", "policy_id", "provider", "default_mode", "network_loss", "offline_allowed_operations", "network_required_operations", "local_inference", "entitlement_rules", "billing_boundary", "privacy"}
    if not isinstance(policy, dict) or set(policy) != required:
        raise OfflineError("Offline policy fields do not match the contract")
    if policy["schema_version"] != "1.0.0" or policy["provider"] != "claude-code":
        raise OfflineError("Unsupported offline policy schema or provider")
    if policy["default_mode"] not in {"offline_preferred", "offline_only", "online"}:
        raise OfflineError("Invalid default offline mode")
    offline_ops, network_ops = policy["offline_allowed_operations"], policy["network_required_operations"]
    if not isinstance(offline_ops, list) or not isinstance(network_ops, list):
        raise OfflineError("Policy operation lists must be arrays")
    if not all(isinstance(item, str) and item for item in offline_ops + network_ops):
        raise OfflineError("Policy operation identifiers must be non-empty strings")
    if len(set(offline_ops)) != len(offline_ops) or len(set(network_ops)) != len(network_ops) or set(offline_ops) & set(network_ops):
        raise OfflineError("Policy operations must be unique and belong to exactly one network class")
    if policy["billing_boundary"] != {"api_billing_fallback_allowed": False, "external_provider_fallback_allowed": False, "subscription_identity_switching_allowed": False}:
        raise OfflineError("Offline policy weakens the no-fallback billing boundary")
    if not isinstance(policy["entitlement_rules"], dict) or policy["entitlement_rules"].get("plan_name_implies_model_access") is not False or policy["entitlement_rules"].get("plan_name_implies_quota") is not False:
        raise OfflineError("Plan labels cannot imply model access or quota")
    if not isinstance(policy["local_inference"], dict) or policy["local_inference"].get("account_plan_grants_local_inference") is not False:
        raise OfflineError("Account plan cannot grant local inference")
    return policy


def known_operations():
    policy = load_policy()
    return set(policy["offline_allowed_operations"]) | set(policy["network_required_operations"])


def classify_operation(operation, mode="offline_preferred", network_available=False):
    policy = load_policy()
    if mode not in {"offline_preferred", "offline_only", "online"}:
        raise OfflineError(f"Unknown mode: {mode}")
    if operation in policy["offline_allowed_operations"]:
        classification = "offline"
    elif operation in policy["network_required_operations"]:
        classification = "network_required"
    else:
        raise OfflineError(f"Unknown operation: {operation}")
    allowed = classification == "offline" or (classification == "network_required" and (mode == "online" or (mode == "offline_preferred" and network_available)))
    if mode == "offline_only" and classification == "network_required":
        allowed = False
    return {
        "operation": operation,
        "classification": classification,
        "mode": mode,
        "allowed_without_network": classification == "offline",
        "network_available": bool(network_available),
        "allowed_now": allowed,
        "reason": "local operation" if classification == "offline" else "requires network and explicit online mode",
    }


def build_report(profile, home=None, path=None):
    validate_profile(profile)
    policy = load_policy()
    runtimes = detect_local_runtimes(home=home, path=path)
    local = profile["local_inference"]
    local_smoke_passed = local["smoke_test_status"] == "passed"
    runtime = local["runtime"]
    runtime_found = runtimes.get(runtime, {}).get("executable_present", False) if runtime != "none" else False
    model_found = False
    if runtime == "ollama":
        model_found = runtimes[runtime]["model_store_present"]
    elif runtime == "llama.cpp":
        model_found = runtimes[runtime]["model_artifact_present"]
    elif runtime == "lm-studio":
        model_found = runtimes[runtime]["model_store_present"]
    local_ready = bool(profile["offline_policy"]["local_fallback"] == "verified_local_runtime_only" and runtime_found and model_found and local_smoke_passed)
    return {
        "profile_id": profile["profile_id"],
        "policy_id": policy["policy_id"],
        "mode": profile["offline_policy"]["default_mode"],
        "account_plan": {
            "tier": profile["account"]["plan_tier"],
            "evidence_status": profile["account"]["evidence_status"],
            "entitlements_inferred": False,
        },
        "network_required_for_claude_subscription_inference": True,
        "local_runtimes": runtimes,
        "selected_local_runtime": runtime,
        "local_inference": {
            "runtime_present": bool(runtime_found),
            "model_artifact_present": bool(model_found),
            "smoke_test_status": local["smoke_test_status"],
            "ready_for_fallback": local_ready,
        },
        "billing": {"api_fallback_allowed": False, "external_provider_fallback_allowed": False},
        "network_calls_performed": False,
    }


def load_profile(path):
    try:
        return validate_profile(json.loads(Path(path).read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError) as exc:
        raise OfflineError(f"Cannot read profile {path}: {exc}") from exc


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    status = sub.add_parser("status", help="Inspect local offline readiness without network access")
    status.add_argument("--profile", type=Path, default=DEFAULT_PROFILE)
    status.add_argument("--home", type=Path, default=None)
    classify = sub.add_parser("classify", help="Classify one operation for offline execution")
    classify.add_argument("operation", choices=sorted(known_operations()))
    classify.add_argument("--mode", choices=["offline_preferred", "offline_only", "online"], default="offline_preferred")
    classify.add_argument("--network-available", action="store_true", help="Operator-confirmed network availability; no connectivity probe is performed")
    validate = sub.add_parser("validate", help="Validate an offline-first profile")
    validate.add_argument("profile", type=Path, nargs="?", default=DEFAULT_PROFILE)
    args = parser.parse_args(argv)
    try:
        if args.command == "status":
            print(json.dumps(build_report(load_profile(args.profile), home=args.home), indent=2))
        elif args.command == "classify":
            result = classify_operation(args.operation, args.mode, network_available=args.network_available)
            print(json.dumps(result, indent=2))
            return 0 if result["allowed_now"] else 3
        else:
            profile = load_profile(args.profile)
            policy = load_policy()
            print(json.dumps({"valid": True, "profile_id": profile["profile_id"], "policy_id": policy["policy_id"]}, indent=2))
        return 0
    except OfflineError as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
