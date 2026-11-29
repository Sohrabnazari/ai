#!/usr/bin/env python3
"""Create a private, sanitized account-entitlement report; never export credentials."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = "1.0.0"
TIMEOUT_SECONDS = 5
PROVIDERS = ("claude-code", "chatgpt", "codex", "grok", "cursor")
PLAN_TIERS = ("free", "pro", "max", "ultra", "team_standard", "team_premium",
              "enterprise", "supergrok", "business", "unknown")
PLAN_SOURCES = ("not-verified", "provider-account-settings", "provider-usage-settings",
                "provider-admin-settings", "operator-attestation")
AUTH_METHODS = ("claude.ai", "api_key", "api_key_helper", "third_party",
                "oauth_token", "subscription", "api_billing", "none", "unknown")


def minimal_environment() -> dict[str, str]:
    allowed = ("PATH", "HOME", "LANG", "LC_ALL", "SYSTEMROOT", "WINDIR")
    return {key: os.environ[key] for key in allowed if key in os.environ}


def normalize_claude_auth(payload: object, exit_code: int) -> tuple[str, str]:
    """Return only a whitelisted auth method and a coarse status."""
    if exit_code not in (0, 1) or not isinstance(payload, dict):
        return "unknown", "unknown"
    method = payload.get("authMethod")
    if method not in AUTH_METHODS:
        method = "unknown"
    if exit_code == 1 or method == "none":
        return "none", "unauthenticated"
    if method == "unknown":
        return "unknown", "unknown"
    return str(method), "authenticated"


def apply_claude_environment_overrides(method: str, status: str, environ: dict[str, str] | None = None) -> tuple[str, str]:
    """Detect override variable presence without reading, copying, or printing values."""
    source = os.environ if environ is None else environ
    if source.get("ANTHROPIC_API_KEY"):
        return "api_key", "authenticated"
    if source.get("ANTHROPIC_AUTH_TOKEN") or source.get("CLAUDE_CODE_OAUTH_TOKEN"):
        return "oauth_token", "authenticated"
    if source.get("ANTHROPIC_BASE_URL"):
        return "third_party", "authenticated"
    return method, status


def probe_claude_auth(executable: str = "claude") -> tuple[str, str]:
    # A non-empty API-key override takes precedence over a saved Claude
    # subscription login. Detect presence only; never pass or print its value.
    overridden = apply_claude_environment_overrides("unknown", "unknown")
    if overridden != ("unknown", "unknown"):
        return overridden
    resolved = shutil.which(executable)
    if not resolved:
        return "unknown", "unknown"
    try:
        result = subprocess.run(
            [resolved, "auth", "status", "--json"],
            check=False,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
            env=minimal_environment(),
        )
    except (OSError, subprocess.TimeoutExpired):
        return "unknown", "unknown"
    try:
        payload = json.loads(result.stdout)
    except (TypeError, json.JSONDecodeError):
        return "unknown", "unknown"
    return normalize_claude_auth(payload, result.returncode)


def resolve_capabilities(provider: str, plan_tier: str, plan_verified: bool,
                         auth_method: str, auth_status: str) -> dict[str, str]:
    capabilities = {
        "interactive_chat": "unverified",
        "subscription_coding_cli": "unverified",
        "api_billing": "unavailable",
        "remaining_quota": "unverified",
        "model_availability": "unverified",
        "parallel_sessions": "unverified",
    }
    if not plan_verified or plan_tier == "unknown":
        return capabilities

    if provider == "chatgpt":
        capabilities["interactive_chat"] = "available"
        # A ChatGPT subscription is not OpenAI API credit. Codex CLI access
        # is not inferred from this tier in this provider-neutral profile.
        return capabilities

    if provider == "claude-code":
        capabilities["interactive_chat"] = "available"
        paid_tiers = {"pro", "max", "ultra", "team_standard", "team_premium"}
        if plan_tier == "free":
            capabilities["subscription_coding_cli"] = "unavailable"
        elif plan_tier in paid_tiers and auth_status == "authenticated" and auth_method == "claude.ai":
            capabilities["subscription_coding_cli"] = "available"
        elif plan_tier in paid_tiers and auth_status == "authenticated":
            capabilities["subscription_coding_cli"] = "unavailable"
        return capabilities

    # Other providers require their own documented auth/entitlement adapters.
    # A manually declared plan name is not sufficient to enable a CLI.
    return capabilities


def build_report(provider: str, plan_tier: str, plan_verified: bool,
                 plan_source: str, auth_method: str, auth_status: str,
                 api_billing_enabled: bool = False) -> dict:
    if plan_tier != "unknown" and not plan_verified:
        raise ValueError("a non-unknown plan tier requires --confirm-plan")
    if plan_verified and plan_tier == "unknown":
        raise ValueError("cannot verify an unknown plan tier")
    if plan_verified and plan_source == "not-verified":
        raise ValueError("a verified plan requires a provider source")
    if provider not in PROVIDERS or plan_tier not in PLAN_TIERS or plan_source not in PLAN_SOURCES:
        raise ValueError("unsupported provider, plan tier, or plan source")
    if auth_method not in AUTH_METHODS or auth_status not in {"authenticated", "unauthenticated", "unknown", "not_probed"}:
        raise ValueError("unsupported authentication evidence")
    if api_billing_enabled:
        raise ValueError("API billing enablement is intentionally not supported by this preflight")

    capabilities = resolve_capabilities(provider, plan_tier, plan_verified, auth_method, auth_status)
    return {
        "schema_version": SCHEMA_VERSION,
        "provider": provider,
        "plan_tier": plan_tier,
        "plan_verified": plan_verified,
        "plan_source": plan_source,
        "auth_method": auth_method,
        "auth_status": auth_status,
        "capabilities": capabilities,
        "policy": {
            "api_billing_enabled": False,
            "account_rotation_allowed": False,
            "quota_pooling_allowed": False,
            "credential_export_allowed": False,
            "automatic_fallback_allowed": False,
        },
        "data_boundary": {
            "raw_auth_output_saved": False,
            "credentials_saved": False,
            "account_identifiers_saved": False,
            "environment_dumped": False,
        },
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
    }


def write_exclusive(path: Path, report: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    descriptor = os.open(path, flags, 0o600)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2, sort_keys=True)
            stream.write("\n")
    except Exception:
        try:
            path.unlink()
        except OSError:
            pass
        raise


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", required=True, choices=PROVIDERS)
    parser.add_argument("--plan-tier", default="unknown", choices=PLAN_TIERS)
    parser.add_argument("--plan-source", choices=PLAN_SOURCES, default="not-verified")
    parser.add_argument("--confirm-plan", action="store_true",
                        help="confirm that the plan was checked in the provider's own account settings")
    parser.add_argument("--probe-claude-auth", action="store_true",
                        help="run the read-only 'claude auth status --json' command")
    parser.add_argument("--output", type=Path, required=True,
                        help="create a new private JSON report; existing files are never overwritten")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.probe_claude_auth and args.provider != "claude-code":
        print("ERROR: only Claude Code has a documented auth-status probe in this version.", file=sys.stderr)
        return 2
    auth_method, auth_status = ("unknown", "not_probed")
    if args.probe_claude_auth:
        auth_method, auth_status = probe_claude_auth()
    try:
        report = build_report(
            args.provider, args.plan_tier, args.confirm_plan, args.plan_source,
            auth_method, auth_status,
        )
        write_exclusive(args.output, report)
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    print(json.dumps({
        "provider": report["provider"],
        "plan_tier": report["plan_tier"],
        "plan_verified": report["plan_verified"],
        "auth_method": report["auth_method"],
        "auth_status": report["auth_status"],
        "report_path": str(args.output),
        "api_billing_enabled": False,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
