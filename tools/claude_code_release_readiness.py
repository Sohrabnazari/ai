#!/usr/bin/env python3
"""Offline Claude Code 2.1.321 readiness evaluator.

Consumes a sanitized P8 account snapshot and separate local runtime evidence.
It never logs in, reads credentials, calls provider APIs, launches Claude, changes
settings, starts sessions, enables credits, or deletes worktrees.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import account_entitlements  # noqa: E402

MAX_AUTH_AGE = timedelta(minutes=60)
MAX_PLAN_AGE = timedelta(days=7)
MAX_RUNTIME_AGE = timedelta(hours=24)
MAX_USAGE_AGE = timedelta(minutes=15)
MIN_RELEASE = (2, 1, 321)
FABLE_ALIAS = "claude-fable-5-2"
FABLE_RESET_DEADLINE = datetime(2027, 3, 9, 7, 59, tzinfo=timezone.utc)
FEATURES = {
    "cloud_environment_setup", "storage_dialog", "usage_insights",
    "idle_compaction", "queued_message_restore", "ultrathink",
    "auto_mode_setup", "block_writes_outside_working_directories",
    "cloud_session_no_repository", "model_switch_summarization",
    "incremental_conversation_requests", "cloud_routine_effort_picker",
    "ide_extension_manual_install", "fork_subagents_default",
    "background_subagent_efficiency",
}


def parse_time(value: str, field: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise ValueError(f"invalid timestamp: {field}") from exc
    if parsed.tzinfo is None:
        raise ValueError(f"timestamp must include timezone: {field}")
    return parsed.astimezone(timezone.utc)


def version_tuple(value: str) -> tuple[int, int, int]:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", value):
        raise ValueError("runtime.version must use numeric major.minor.patch")
    return tuple(int(part) for part in value.split("."))


def fresh(value: str | None, max_age: timedelta, now: datetime) -> bool:
    if not value:
        return False
    observed = parse_time(value, "evidence timestamp")
    return timedelta(0) <= now - observed <= max_age


def validate_runtime_evidence(data: dict) -> None:
    required = {"schema_version", "captured_at", "runtime", "surfaces", "commands",
                "effort_levels", "features", "model_aliases", "usage", "billing"}
    if not isinstance(data, dict) or set(data) != required:
        raise ValueError("runtime evidence fields do not match schema")
    if data["schema_version"] != "1.0.0":
        raise ValueError("unsupported runtime evidence schema")
    parse_time(data["captured_at"], "captured_at")
    runtime = data["runtime"]
    if set(runtime) != {"version", "source"}:
        raise ValueError("runtime fields do not match schema")
    version_tuple(runtime["version"])
    if runtime["source"] not in {"claude_cli_version", "desktop_about", "vscode_extension",
                                 "operator_assertion", "unknown"}:
        raise ValueError("invalid runtime source")
    allowed_surfaces = {"terminal", "desktop", "vscode", "cloud"}
    if not isinstance(data["surfaces"], list) or not set(data["surfaces"]) <= allowed_surfaces:
        raise ValueError("invalid runtime surfaces")
    allowed_commands = {"/storage", "/usage", "/auto-mode-setup", "/model", "/config"}
    if not isinstance(data["commands"], list) or not set(data["commands"]) <= allowed_commands:
        raise ValueError("invalid command list")
    if not isinstance(data["effort_levels"], list) or not set(data["effort_levels"]) <= {"low", "medium", "high", "xhigh"}:
        raise ValueError("invalid effort level")
    if not isinstance(data["features"], dict) or not set(data["features"]) <= FEATURES:
        raise ValueError("invalid feature observation")
    for name, observation in data["features"].items():
        if set(observation) != {"state", "verified_at"} or observation["state"] not in {"available", "unavailable", "unknown"}:
            raise ValueError(f"invalid feature observation: {name}")
        parse_time(observation["verified_at"], f"features.{name}.verified_at")
    if not isinstance(data["model_aliases"], list):
        raise ValueError("model_aliases must be an array")
    for model in data["model_aliases"]:
        if set(model) != {"alias", "state", "verified_at"} or model["state"] not in {"available", "unavailable", "unknown"}:
            raise ValueError("invalid model alias observation")
        if not isinstance(model["alias"], str) or not model["alias"]:
            raise ValueError("model alias is required")
        parse_time(model["verified_at"], "model_aliases.verified_at")
    usage = data["usage"]
    if set(usage) - {"state", "source", "confidence", "verified_at", "reset_at"} or not {
        "state", "source", "confidence", "verified_at"
    } <= set(usage):
        raise ValueError("usage fields do not match schema")
    if usage["state"] not in {"available", "near_limit", "limit_reached", "unknown", "unavailable"}:
        raise ValueError("invalid usage state")
    if usage["source"] not in {"provider_usage_ui", "claude_usage_command", "runtime_signal", "operator_assertion", "unknown"}:
        raise ValueError("invalid usage source")
    if usage["confidence"] not in {"authoritative", "observed", "operator_asserted", "unknown"}:
        raise ValueError("invalid usage confidence")
    if usage["verified_at"] is None:
        if (usage["state"], usage["source"], usage["confidence"]) != ("unknown", "unknown", "unknown"):
            raise ValueError("usage.verified_at may be null only for unknown usage")
    else:
        parse_time(usage["verified_at"], "usage.verified_at")
    if usage.get("reset_at"):
        parse_time(usage["reset_at"], "usage.reset_at")
    billing = data["billing"]
    required_billing = {"usage_credits", "fable_reset_eligibility", "verified_at", "source", "confidence"}
    allowed_billing = required_billing | {"fable_reset_expires_at"}
    if not required_billing <= set(billing) or not set(billing) <= allowed_billing:
        raise ValueError("billing fields do not match schema")
    if billing["usage_credits"] not in {"enabled", "disabled", "unknown"}:
        raise ValueError("invalid usage-credit state")
    if billing["fable_reset_eligibility"] not in {"eligible", "ineligible", "unknown"}:
        raise ValueError("invalid Fable reset eligibility")
    if billing["source"] not in {"provider_usage_ui", "team_admin", "operator_assertion", "unknown"}:
        raise ValueError("invalid billing evidence source")
    if billing["confidence"] not in {"authoritative", "observed", "operator_asserted", "unknown"}:
        raise ValueError("invalid billing evidence confidence")
    if billing["verified_at"] is None:
        if (billing["usage_credits"], billing["fable_reset_eligibility"], billing["source"], billing["confidence"]) != ("unknown", "unknown", "unknown", "unknown"):
            raise ValueError("billing.verified_at may be null only for unknown billing evidence")
    else:
        parse_time(billing["verified_at"], "billing.verified_at")
    if billing.get("fable_reset_expires_at"):
        parse_time(billing["fable_reset_expires_at"], "billing.fable_reset_expires_at")


def probe_cli_version() -> tuple[str, str]:
    """Read only the installed CLI version; never persist raw command output."""
    executable = shutil.which("claude")
    if not executable:
        return "0.0.0", "unknown"
    safe_env = {
        key: os.environ[key]
        for key in ("PATH", "SYSTEMROOT", "WINDIR")
        if key in os.environ
    }
    try:
        completed = subprocess.run(
            [executable, "--version"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
            env=safe_env,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "0.0.0", "unknown"
    if completed.returncode != 0:
        return "0.0.0", "unknown"
    output = (completed.stdout + chr(10) + completed.stderr)[:1000]
    match = re.search(r"(?<![0-9])([0-9]+[.][0-9]+[.][0-9]+)(?![0-9])", output)
    if not match:
        return "0.0.0", "unknown"
    return match.group(1), "claude_cli_version"


def runtime_evidence_template() -> dict:
    """Return an unknown-by-default record; only the local CLI version is probed."""
    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    version, source = probe_cli_version()
    return {
        "schema_version": "1.0.0",
        "captured_at": now,
        "runtime": {"version": version, "source": source},
        "surfaces": [],
        "commands": [],
        "effort_levels": [],
        "features": {},
        "model_aliases": [],
        "usage": {
            "state": "unknown",
            "source": "unknown",
            "confidence": "unknown",
            "verified_at": None
        },
        "billing": {
            "usage_credits": "unknown",
            "fable_reset_eligibility": "unknown",
            "verified_at": None,
            "source": "unknown",
            "confidence": "unknown"
        }
    }


def write_runtime_evidence_template(path: Path) -> Path:
    """Write an unknown-only runtime template outside the repository with private permissions."""
    target = path.expanduser()
    if target.is_symlink() or target.exists():
        raise FileExistsError(f"Refusing to overwrite existing path: {target}")
    for parent in target.parents:
        if parent.is_symlink():
            raise ValueError("Runtime evidence paths must not traverse symbolic links.")
    resolved = target.resolve()
    if resolved == ROOT or ROOT in resolved.parents:
        raise ValueError("Private runtime evidence must be stored outside this repository.")
    resolved.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if stat.S_IMODE(resolved.parent.stat().st_mode) & 0o077:
        raise ValueError("Runtime evidence directory must be private (mode 0700).")

    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor = os.open(resolved, flags, 0o600)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(runtime_evidence_template(), handle, indent=2)
            handle.write(chr(10))
            handle.flush()
            os.fsync(handle.fileno())
    except Exception:
        try:
            resolved.unlink()
        except OSError:
            pass
        raise
    return resolved


def account_gate(snapshot: dict, now: datetime) -> tuple[bool, list[str], str]:
    account_entitlements.validate_snapshot(snapshot)
    reasons = []
    if snapshot.get("provider") != "claude_code":
        reasons.append("account_provider_is_not_claude_code")
    if snapshot.get("account_state") != "available":
        reasons.append("account_not_verified_available")
    auth = snapshot.get("authentication", {})
    if auth.get("state") != "authenticated" or auth.get("confidence") not in {"authoritative", "observed"} or not fresh(auth.get("verified_at"), MAX_AUTH_AGE, now):
        reasons.append("authentication_missing_stale_or_unverified")
    plan = snapshot.get("plan", {})
    if plan.get("status") not in {"active", "trial"} or plan.get("tier") in {None, "unknown", "other", "free"}:
        reasons.append("active_paid_known_plan_required")
    if (plan.get("confidence") not in {"authoritative", "observed"}
            or plan.get("evidence_source") not in {"provider_account_api", "provider_cli", "manual_import", "team_admin"}
            or not fresh(plan.get("verified_at"), MAX_PLAN_AGE, now)):
        reasons.append("plan_evidence_missing_stale_or_unverified")
    if snapshot.get("billing_mode") != "subscription":
        reasons.append("claude_subscription_billing_required")
    return not reasons, reasons, str(plan.get("tier", "unknown"))


def usage_gate(evidence: dict, now: datetime) -> tuple[bool, str]:
    usage = evidence["usage"]
    ok = (
        usage["state"] == "available"
        and usage["confidence"] == "authoritative"
        and usage["source"] in {"provider_usage_ui", "claude_usage_command"}
        and fresh(usage.get("verified_at"), MAX_USAGE_AGE, now)
    )
    return ok, "fresh_authoritative_usage_available" if ok else "authoritative_usage_missing_stale_or_not_available"


def feature_observed(evidence: dict, name: str, now: datetime) -> bool:
    observation = evidence["features"].get(name, {})
    return observation.get("state") == "available" and fresh(observation.get("verified_at"), MAX_RUNTIME_AGE, now)


def evaluate(snapshot: dict, evidence: dict, now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    validate_runtime_evidence(evidence)
    account_ok, account_reasons, tier = account_gate(snapshot, now)
    usage_ok, usage_reason = usage_gate(evidence, now)
    runtime_ok = version_tuple(evidence["runtime"]["version"]) >= MIN_RELEASE
    runtime_fresh = fresh(evidence["captured_at"], MAX_RUNTIME_AGE, now)
    runtime_source_verified = evidence["runtime"]["source"] in {
        "claude_cli_version", "desktop_about", "vscode_extension"
    }
    features = {}

    def result(state: str, reasons: list[str], dispatch: bool = False) -> dict:
        return {"state": state, "dispatch_ready": dispatch, "reasons": reasons}

    cloud_reasons = []
    if tier not in {"pro", "max", "ultra"}:
        cloud_reasons.append("published_cloud_setup_tiers_are_pro_max_ultra")
    if not account_ok:
        cloud_reasons.extend(account_reasons)
    if not runtime_ok or not runtime_fresh or not runtime_source_verified:
        cloud_reasons.append("runtime_version_or_evidence_not_current")
    if not feature_observed(evidence, "cloud_environment_setup", now):
        cloud_reasons.append("cloud_environment_setup_not_verified_available")
    cloud_ready = not cloud_reasons and usage_ok
    if not usage_ok:
        cloud_reasons.append(usage_reason)
    features["cloud_environment_setup"] = result(
        "available" if not cloud_reasons else "needs_human_or_blocked", cloud_reasons, cloud_ready
    )

    model = next((m for m in evidence["model_aliases"] if m["alias"] == FABLE_ALIAS), None)
    fable_reasons = []
    if not account_ok:
        fable_reasons.extend(account_reasons)
    if not runtime_ok or not runtime_fresh or not runtime_source_verified:
        fable_reasons.append("runtime_version_or_evidence_not_current")
    if not model or model["state"] != "available" or not fresh(model.get("verified_at"), MAX_RUNTIME_AGE, now):
        fable_reasons.append("fable_model_alias_not_verified_in_model_picker")

    plan_label = str(snapshot.get("plan", {}).get("label", "")).strip().casefold()
    team_premium = tier == "team" and plan_label == "team premium"
    team_standard = tier == "team" and plan_label == "team standard"
    if tier == "team" and not (team_premium or team_standard):
        fable_reasons.append("exact_team_standard_or_premium_label_required")
    if tier == "enterprise":
        fable_reasons.append("enterprise_billing_requires_separate_organization_review")

    billing = evidence["billing"]
    billing_verified = (
        fresh(billing.get("verified_at"), MAX_PLAN_AGE, now)
        and billing.get("source") in {"provider_usage_ui", "team_admin"}
        and billing.get("confidence") in {"authoritative", "observed"}
    )
    if not billing_verified:
        fable_reasons.append("fable_billing_evidence_missing_stale_or_unverified")
    elif tier in {"pro"} or team_standard:
        if not billing_verified:
            fable_reasons.append("fable_billing_evidence_missing_stale_or_unverified")
        elif billing["usage_credits"] != "enabled":
            fable_reasons.append("pro_and_team_standard_require_usage_credits_after_promotion")
    elif tier not in {"max", "ultra"} and not team_premium:
        fable_reasons.append("fable_included_allowance_not_confirmed_for_plan")

    fable_dispatch = not fable_reasons and usage_ok
    if not usage_ok:
        fable_reasons.append(usage_reason)
    features["fable_5_2"] = result(
        "available" if not fable_reasons else "needs_human_or_blocked", fable_reasons, fable_dispatch
    )

    reset_tier_eligible = tier in {"max", "ultra"} or team_premium
    reset_reasons = []
    reset_state = "unknown"
    if not reset_tier_eligible:
        reset_state = "not_eligible"
        reset_reasons.append("fable_reset_offer_not_available_for_this_plan_tier")
    elif not billing_verified:
        reset_reasons.append("fable_reset_billing_evidence_missing_stale_or_unverified")
    elif billing["fable_reset_eligibility"] != "eligible":
        reset_state = "not_eligible" if billing["fable_reset_eligibility"] == "ineligible" else "unknown"
        reset_reasons.append("fable_reset_eligibility_not_confirmed")
    elif not billing.get("fable_reset_expires_at"):
        reset_reasons.append("fable_reset_expiry_not_verified")
    else:
        reset_expiry = parse_time(billing["fable_reset_expires_at"], "billing.fable_reset_expires_at")
        if now > reset_expiry or reset_expiry > FABLE_RESET_DEADLINE:
            reset_state = "expired"
            reset_reasons.append("fable_reset_expired_or_outside_offer_window")
        else:
            reset_state = "available"
    features["fable_reset"] = result(reset_state, reset_reasons)

    release_surface = runtime_ok and runtime_fresh and runtime_source_verified
    local_checks = {
        "storage_dialog": (
            release_surface and "/storage" in evidence["commands"]
            and "desktop" in evidence["surfaces"]
            and feature_observed(evidence, "storage_dialog", now),
            "current_runtime_desktop_command_and_feature_observation_required"
        ),
        "usage_insights": (
            release_surface and "/usage" in evidence["commands"]
            and "terminal" in evidence["surfaces"]
            and feature_observed(evidence, "usage_insights", now),
            "current_runtime_terminal_command_and_feature_observation_required"
        ),
        "idle_compaction": (
            release_surface and feature_observed(evidence, "idle_compaction", now),
            "current_runtime_idle_compaction_observation_required"
        ),
        "queued_message_restore": (
            release_surface and feature_observed(evidence, "queued_message_restore", now),
            "current_runtime_queued_message_restore_observation_required"
        ),
        "ultrathink": (
            release_surface and "xhigh" in evidence["effort_levels"]
            and feature_observed(evidence, "ultrathink", now),
            "current_runtime_xhigh_effort_and_ultrathink_observation_required"
        ),
        "auto_mode_setup": (
            release_surface and "/auto-mode-setup" in evidence["commands"]
            and "terminal" in evidence["surfaces"]
            and feature_observed(evidence, "auto_mode_setup", now),
            "current_runtime_terminal_command_and_feature_observation_required"
        ),
        "cloud_session_no_repository": (
            release_surface and "cloud" in evidence["surfaces"]
            and feature_observed(evidence, "cloud_session_no_repository", now),
            "current_cloud_surface_and_no_repository_feature_observation_required"
        ),
        "model_switch_summarization": (
            release_surface and feature_observed(evidence, "model_switch_summarization", now),
            "current_model_switch_summarization_observation_required"
        ),
        "incremental_conversation_requests": (
            release_surface and feature_observed(evidence, "incremental_conversation_requests", now),
            "current_incremental_request_behavior_observation_required"
        ),
        "cloud_routine_effort_picker": (
            release_surface and "cloud" in evidence["surfaces"]
            and feature_observed(evidence, "cloud_routine_effort_picker", now),
            "current_cloud_routine_effort_picker_observation_required"
        ),
        "ide_extension_manual_install": (
            release_surface and feature_observed(evidence, "ide_extension_manual_install", now),
            "current_ide_extension_install_behavior_observation_required"
        ),
        "fork_subagents_default": (
            release_surface and bool({"desktop", "vscode"} & set(evidence["surfaces"]))
            and feature_observed(evidence, "fork_subagents_default", now),
            "desktop_or_vscode_fork_subagent_behavior_observation_required"
        ),
        "background_subagent_efficiency": (
            release_surface and feature_observed(evidence, "background_subagent_efficiency", now),
            "current_background_subagent_efficiency_observation_required"
        ),
    }
    for name, (ok, reason) in local_checks.items():
        features[name] = result("available" if ok else "unknown", [] if ok else [reason])
    write_boundary_ok = (
        release_surface and "terminal" in evidence["surfaces"]
        and feature_observed(evidence, "block_writes_outside_working_directories", now)
    )
    features["block_writes_outside_working_directories"] = result(
        "available" if write_boundary_ok else "unknown",
        [] if write_boundary_ok else ["setting_not_verified_enabled_or_terminal_surface_missing"]
    )

    return {
        "schema_version": "1.0.0",
        "account_ref": snapshot["account_ref"],
        "plan_tier": tier,
        "runtime_version": evidence["runtime"]["version"],
        "account_gate": {"eligible": account_ok, "reasons": account_reasons},
        "usage_gate": {"dispatch_ready": usage_ok, "reason": usage_reason},
        "features": features,
        "safety": {
            "secrets_read": False,
            "provider_api_called": False,
            "claude_session_started": False,
            "settings_changed": False,
            "worktree_deleted": False,
            "usage_credits_enabled": False
        }
    }



def evaluate_many(snapshots: list[dict], evidences: list[dict], now: datetime | None = None) -> dict:
    if not snapshots or len(snapshots) != len(evidences):
        raise ValueError("provide one matching runtime-evidence file for every account snapshot")
    now = now or datetime.now(timezone.utc)
    accounts = [evaluate(snapshot, evidence, now) for snapshot, evidence in zip(snapshots, evidences)]
    dispatch_features = ("cloud_environment_setup", "fable_5_2")
    eligible_by_feature = {
        feature: [item["account_ref"] for item in accounts
                  if item["features"][feature]["dispatch_ready"]]
        for feature in dispatch_features
    }
    return {
        "state": "evaluated",
        "eligible_account_refs_by_feature": eligible_by_feature,
        "recommended_account_ref_by_feature": {
            feature: refs[0] if len(refs) == 1 else None
            for feature, refs in eligible_by_feature.items()
        },
        "operator_choice_required_by_feature": {
            feature: len(refs) > 1 for feature, refs in eligible_by_feature.items()
        },
        "automatic_account_selection": False,
        "automatic_rotation": False,
        "quota_pooling": False,
        "accounts": accounts,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    template = sub.add_parser("template", help="Create a private unknown-by-default runtime evidence template.")
    template.add_argument("--output", required=True, help="Private output path outside this repository.")
    validate = sub.add_parser("validate-runtime-evidence")
    validate.add_argument("path")
    report = sub.add_parser("report")
    report.add_argument("--account-snapshot", action="append", required=True,
                        help="Private P8 snapshot; repeat once per account")
    report.add_argument("--runtime-evidence", action="append", required=True,
                        help="Matching private runtime-evidence file; repeat in the same order")
    args = parser.parse_args()
    try:
        if args.command == "template":
            output = write_runtime_evidence_template(Path(args.output))
            data = json.loads(output.read_text(encoding="utf-8"))
            print(json.dumps({
                "created": True,
                "path": str(output),
                "file_mode": "0600",
                "directory_mode": "0700",
                "runtime_version": data["runtime"]["version"],
                "runtime_source": data["runtime"]["source"],
                "account_snapshot_required": True,
                "feature_and_billing_evidence": "unknown_until_operator_observation"
            }, indent=2))
        elif args.command == "validate-runtime-evidence":
            data = json.loads(Path(args.path).read_text(encoding="utf-8"))
            validate_runtime_evidence(data)
            print(json.dumps({"valid": True, "schema_version": data["schema_version"]}, indent=2))
        else:
            if len(args.account_snapshot) != len(args.runtime_evidence):
                raise ValueError("provide exactly one runtime-evidence file for each account snapshot")
            snapshots = [json.loads(Path(path).read_text(encoding="utf-8")) for path in args.account_snapshot]
            evidences = [json.loads(Path(path).read_text(encoding="utf-8")) for path in args.runtime_evidence]
            print(json.dumps(evaluate_many(snapshots, evidences), indent=2))
    except (OSError, json.JSONDecodeError, ValueError, SystemExit) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
