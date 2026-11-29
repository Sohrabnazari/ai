#!/usr/bin/env python3
"""Validate the Claude Code release capability catalog without provider access."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "registry/claude-code-release-capabilities.json"
SCHEMA = ROOT / "schemas/claude-code-release-capability.schema.json"
EXPECTED_CONTROLS = {
    "cloud_environment_setup": {"show_environment_diff_before_apply", "explicit_domain_approval", "collect_secrets_in_provider_form", "never_expose_secret_to_model", "identify_missing_dependency_network_and_api_key", "open_running_app_in_preview_after_health_check", "persist_approved_environment_for_next_session"},
    "storage_worktree_inventory_and_cleanup": {"preview_disk_usage_and_age", "warn_uncommitted_changes", "require_explicit_removal", "support_storage_command_and_settings_dialog", "list_inactive_tasks_for_explicit_removal", "dirty_worktree_requires_separate_confirmation"},
    "usage_diagnostics_and_fix_suggestions": {"show_usage_contributors", "preview_recommended_changes", "require_confirmation_before_file_edits", "f_key_submits_usage_repair_prompt", "show_claude_md_diff_before_edit"},
    "one_turn_ultrathink_effort": {"scope_xhigh_to_current_turn", "do_not_change_session_default_effort"},
    "idle_compaction_and_incremental_prompt_updates": {"idle_threshold_about_one_hour_after_cache_expiry", "allow_disable_in_config", "summarize_before_model_switch_when_context_exceeds_target"},
    "auto_mode_trust_setup": {"generate_trust_proposal_only", "operator_approval_before_settings_write"},
    "fable_5_2_model": {"require_exact_model_alias_in_model_list", "require_separate_fable_usage_signal", "do_not_infer_from_plan_tier", "team_and_enterprise_require_organization_enablement", "enterprise_seat_must_include_fable"},
    "ide_extension_manual_install": {"do_not_auto_install_ide_extension_from_ide_terminal", "install_or_update_via_ide_or_slash_ide_from_external_terminal"},
    "idle_compaction": {"compact_idle_200k_plus_conversations_after_prompt_cache_expiry", "show_compaction_notice", "do_not_treat_compaction_as_usage_entitlement"},
    "fable_reset_for_eligible_legacy_subscribers": {"paid_billing_before_2026_11_09T10_00_00-08_00_required", "resets_expire_2027_03_08T23_59_00-08_00", "verify_reset_in_settings_usage"},
}
ALLOWED_PLANS = {"pro", "max", "ultra", "team_standard", "team_premium", "enterprise", "unknown"}
ALLOWED_AREAS = {"cloud_sessions", "storage", "usage", "model_effort", "trust", "permissions", "session_efficiency", "desktop"}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit("FAIL: " + message)


def load(path: Path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def version_tuple(value: str):
    require(isinstance(value, str) and re.fullmatch(r"\d+\.\d+\.\d+", value) is not None, "invalid semantic CLI version")
    return tuple(int(part) for part in value.split("."))


def validate(catalog: dict, schema: dict) -> None:
    require(catalog.get("schema_version") == schema["properties"]["schema_version"]["const"], "schema version mismatch")
    require(catalog.get("product") == "claude_code", "wrong product")
    version_tuple(catalog.get("release", {}).get("version"))
    require(catalog["release"].get("model_alias") == "claude-fable-5-2", "Fable model alias mismatch")
    datetime.fromisoformat(catalog["captured_at"].replace("Z", "+00:00"))
    source = catalog.get("source", {})
    require(source.get("kind") in {"official_changelog", "official_documentation", "operator_supplied_release_note", "runtime_probe"}, "invalid source kind")
    require(source.get("verified") is False or source.get("kind") in {"official_changelog", "official_documentation", "runtime_probe"}, "operator notes cannot be marked verified")
    require(isinstance(source.get("reference"), str) and source["reference"].strip(), "source reference required")

    ids = set()
    for item in catalog.get("capabilities", []):
        capability_id = item.get("id")
        require(isinstance(capability_id, str) and capability_id not in ids, "missing or duplicate capability id")
        ids.add(capability_id)
        require(item.get("area") in ALLOWED_AREAS, capability_id + ": invalid area")
        require(item.get("runtime_owner") in {"claude_code_cli", "claude_code_desktop", "claude_cloud", "local_operator", "ai_coding_hub"}, capability_id + ": invalid runtime owner")
        require(item.get("evidence_state") in {"documented_unverified", "documented_verified", "runtime_verified", "not_available", "expired_promotion", "unknown"}, capability_id + ": invalid evidence state")
        require(set(item.get("availability", [])) <= ALLOWED_PLANS, capability_id + ": invalid plan")
        version_tuple(item.get("minimum_cli_version"))
        require(bool(item.get("safety_controls")), capability_id + ": safety controls are mandatory")
        if item.get("evidence_state") == "documented_verified":
            reference = item.get("evidence_reference", "")
            require(reference.startswith("https://") and any(host in reference for host in ("code.claude.com", "support.claude.com", "anthropic.com")), capability_id + ": documented_verified requires an official evidence reference")
        ids.add(capability_id)
    for capability_id, controls in EXPECTED_CONTROLS.items():
        item = next((entry for entry in catalog["capabilities"] if entry["id"] == capability_id), None)
        require(item is not None and controls <= set(item["safety_controls"]), capability_id + ": missing required safety controls")

    policy = catalog.get("account_policy", {})
    require(policy.get("plan_label_is_not_capability_proof") is True, "plan label must not prove capability")
    require(policy.get("require_exact_model_evidence") is True, "exact model evidence is mandatory")
    require(policy.get("require_current_usage_evidence") is True, "current usage evidence is mandatory")
    require(policy.get("allow_account_rotation") is False, "account rotation must remain disabled")
    require(policy.get("allow_quota_pooling") is False, "quota pooling must remain disabled")
    require(policy.get("allow_api_fallback_without_approval") is False, "API fallback requires approval")

    promotions = [entry for entry in catalog["capabilities"] if entry["id"] == "fable_pro_team_standard_promotion"]
    require(len(promotions) == 1 and promotions[0]["evidence_state"] == "expired_promotion", "expired Fable promotion must not be counted as current allowance")
    require("promotion_ended_2026_11_16" in promotions[0]["safety_controls"], "promotion end date must be explicit")
    require(promotions[0].get("evidence_reference", "").startswith("https://support.claude.com/"), "Fable promotion expiry must cite official launch-offer terms")
    if source.get("kind") == "operator_supplied_release_note":
        require(source.get("verified") is False, "operator-supplied release notes must remain unverified until cross-checked")
    else:
        require(source.get("verified") is True, "official documentation or runtime evidence must be explicitly verified")


def main() -> None:
    catalog = load(CATALOG)
    schema = load(SCHEMA)
    validate(catalog, schema)
    print("PASS: Claude Code release catalog is internally consistent; per-capability source evidence gates account eligibility.")


if __name__ == "__main__":
    main()
