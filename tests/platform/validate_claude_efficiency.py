#!/usr/bin/env python3
"""Validate Claude Ultra efficiency contracts and synthetic fixtures."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
USAGE_SCHEMA = ROOT / "schemas" / "usage-event.schema.json"
BENCHMARK_SCHEMA = ROOT / "schemas" / "efficiency-benchmark.schema.json"
USAGE_FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "usage-event.json"
BENCHMARK_FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "efficiency-benchmark.json"
ROADMAP = ROOT / "registry" / "platform-roadmap.json"
EXPECTED_PHASES = {f"C{i}" for i in range(1, 9)}


def fail(message: str) -> None:
    raise SystemExit(f"Claude efficiency validation failed: {message}")


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot read {path.relative_to(ROOT)}: {error}")


def validate_usage(event: dict) -> None:
    required = {
        "schema_version", "event_id", "occurred_at", "source", "provider", "product",
        "billing_mode", "session_id", "model", "agent", "tokens", "execution", "outcome",
    }
    if not required.issubset(event):
        fail(f"usage event missing fields: {sorted(required - set(event))}")
    if event["schema_version"] != "1.0.0":
        fail("unsupported usage-event schema version")
    if event["provider"] != "anthropic" or event["product"] != "claude-code":
        fail("this workstream accepts Claude Code / Anthropic events only")
    if event["billing_mode"] not in {"subscription", "api", "unknown"}:
        fail("billing_mode must distinguish subscription from API and unknown")
    if event["billing_mode"] == "subscription" and event.get("subscription_plan") not in {"pro", "max", "ultra", "unknown"}:
        fail("subscription events must carry a known plan tier or unknown")
    token_fields = {"input", "output", "cache_creation_input", "cache_read_input"}
    if set(event["tokens"]) != token_fields:
        fail("token usage must separate input, output, cache creation, and cache reads")
    if any(not isinstance(value, int) or value < 0 for value in event["tokens"].values()):
        fail("token counts must be non-negative integers")
    if event["agent"].get("role") not in {
        "advisor", "coordinator", "explorer", "implementer", "reviewer", "verifier", "knowledge-curator"
    }:
        fail("agent role is not part of the canonical role model")
    if any(key in event for key in ("prompt", "response", "transcript", "content")):
        fail("usage events must not contain prompt, response, transcript, or source content")
    if any(key in event for key in ("api_cost_usd", "subscription_cost_usd")):
        fail("do not mix API-equivalent estimates or subscription charges into usage events")
    observation = event.get("allowance_observation")
    if observation is not None:
        if observation.get("source") == "unavailable" and observation.get("remaining_percent") is not None:
            fail("unavailable allowance source cannot report a remaining percentage")
        if observation.get("source") != "unavailable" and not observation.get("observed_at"):
            fail("allowance observations require timestamped provenance")


def cohort_totals(cohort: dict) -> tuple[int, int]:
    runs = cohort.get("runs", [])
    successful = [run for run in runs if run.get("status") == "succeeded" and run.get("verification") == "passed"]
    total = sum(sum(run["tokens"].values()) for run in successful)
    return total, len(successful)


def validate_benchmark(document: dict) -> None:
    if document.get("schema_version") != "1.0.0":
        fail("unsupported benchmark schema version")
    if not isinstance(document.get("synthetic"), bool):
        fail("benchmark must declare whether data is synthetic")
    baseline = document["baseline"]
    optimized = document["optimized"]
    for name, cohort in (("baseline", baseline), ("optimized", optimized)):
        if not cohort.get("runs"):
            fail(f"{name} cohort must contain runs")
        refs = [run.get("task_ref") for run in cohort["runs"]]
        if len(refs) != len(set(refs)):
            fail(f"{name} cohort has duplicate task references")
    baseline_refs = {run["task_ref"] for run in baseline["runs"]}
    optimized_refs = {run["task_ref"] for run in optimized["runs"]}
    if baseline_refs != optimized_refs:
        fail("baseline and optimized cohorts must use the same task references")
    baseline_tokens, baseline_success = cohort_totals(baseline)
    optimized_tokens, optimized_success = cohort_totals(optimized)
    if baseline_success == 0 or optimized_success == 0:
        fail("both cohorts need at least one verified successful task")
    if document["synthetic"] and not any("synthetic" in note.lower() for note in document.get("notes", [])):
        fail("synthetic benchmarks must be clearly labeled in notes")
    document["_derived"] = {
        "baseline_tokens_per_success": baseline_tokens / baseline_success,
        "optimized_tokens_per_success": optimized_tokens / optimized_success,
        "task_refs": sorted(baseline_refs),
    }


def validate_release_capabilities(schema: dict, catalog: dict, fixture: dict) -> None:
    draft = 'https://json-schema.org/draft/2020-12/schema'
    if schema.get('$schema') != draft:
        fail('release capability schema must use JSON Schema Draft 2020-12')
    if catalog.get('schema_version') != '1.0.0':
        fail('unsupported Claude release capability registry version')
    if catalog.get('release', {}).get('minimum_cli_version_for_fable_5_2') != '2.1.321':
        fail('Fable 5.2 must require Claude Code 2.1.321 or later')
    policy = catalog.get('account_policy', {})
    if policy.get('tier_alone_grants_model_access') is not False or policy.get('token_counts_are_subscription_quota') is not False:
        fail('plan tier and token telemetry must never substitute for exact model/allowance evidence')
    if policy.get('api_billing_fallback_allowed') is not False or policy.get('account_rotation_or_quota_pooling_allowed') is not False:
        fail('release policy must not enable API fallback, account rotation, or quota pooling')
    features = catalog.get('features', [])
    ids = [item.get('id') for item in features]
    expected = {'fable-5-2', 'cloud-environment-setup', 'storage-cleanup', 'usage-advisor', 'idle-compaction', 'model-switch-summary', 'queued-message-recovery', 'ultrathink-one-turn', 'auto-mode-setup', 'cloud-session-no-repository', 'cloud-routine-effort-picker', 'working-directory-write-boundary', 'ide-extension-install-behavior', 'fork-subagents-default', 'background-subagent-usage-efficiency', 'incremental-message-transmission'}
    if len(ids) != len(set(ids)) or set(ids) != expected:
        fail(f'release catalog must contain exactly sixteen expected unique features; found {ids}')
    by_id = {item['id']: item for item in features}
    fable = by_id['fable-5-2']
    if fable.get('model_alias') != 'claude-fable-5-2' or fable.get('entitlement_alias') != 'fable' or not {'exact_model_alias_observed', 'separate_fable_usage_observed'}.issubset(fable.get('required_evidence', [])):
        fail('Fable requires the exact alias and separate feature-usage evidence')
    windows = fable.get('details', {}).get('promotional_windows', {})
    if windows.get('pro', {}).get('ends_on') != '2026-11-16' or windows.get('max', {}).get('reset_available_through') != '2027-03-08':
        fail('Fable promotional/reset windows must remain date-bounded')
    cloud = by_id['cloud-environment-setup']
    if set(cloud.get('plan_tiers', [])) != {'pro', 'max', 'ultra'} or cloud.get('details', {}).get('model_can_read_secret_value') is not False:
        fail('cloud setup must be plan-scoped and keep API key values out of model context')
    storage = by_id['storage-cleanup']
    if 'explicit_user_confirmation' not in storage.get('required_evidence', []) or storage.get('details', {}).get('dirty_worktree_changes_survive_deletion') is not False:
        fail('/storage must warn about dirty worktree deletion and require confirmation')
    if by_id['usage-advisor'].get('details', {}).get('auto_edit_without_approval') is not False:
        fail('/usage fixes must preview and approve CLAUDE.md edits')
    if by_id['idle-compaction'].get('details', {}).get('minimum_context_tokens') != 200000:
        fail('idle compaction threshold must match the documented 200K-token behavior')
    if by_id['queued-message-recovery'].get('details', {}).get('idempotent_replay_required') is not True:
        fail('queued-message recovery must prevent duplicate execution')
    effort = by_id['ultrathink-one-turn'].get('details', {})
    if effort.get('effort_level') != 'xhigh' or effort.get('persistent_session_setting_changed') is not False:
        fail('ultrathink must be a non-persistent one-turn xhigh override')
    auto = by_id['auto-mode-setup']
    if auto.get('details', {}).get('wildcard_allowlist_allowed') is not False or auto.get('approval_required') is not True:
        fail('auto-mode setup must require approval and reject wildcard trust')
    no_repo = by_id['cloud-session-no-repository']
    if no_repo.get('minimum_cli_version') != '2.1.318' or no_repo.get('details', {}).get('no_repository_option') is not True:
        fail('no-repository cloud sessions must be version-gated at 2.1.318')
    if by_id['cloud-routine-effort-picker'].get('minimum_cli_version') != '2.1.312':
        fail('cloud routine effort selection must be version-gated at 2.1.312')
    write_boundary = by_id['working-directory-write-boundary'].get('details', {})
    if write_boundary.get('setting') != 'permissions.blockWritesOutsideWorkingDirectories' or set(write_boundary.get('does_not_block', [])) != {'shell commands', 'MCP tools', 'hooks'}:
        fail('working-directory write protection must document its shell/MCP/hook limitations')
    if by_id['ide-extension-install-behavior'].get('minimum_cli_version') != '2.1.318':
        fail('IDE extension install behavior must be version-gated at 2.1.318')
    if by_id['fork-subagents-default'].get('minimum_cli_version') != '2.1.302':
        fail('desktop/VS Code fork-subagent default must be version-gated at 2.1.302')
    if by_id['background-subagent-usage-efficiency'].get('details', {}).get('guaranteed_savings') is not False:
        fail('background-subagent usage claim must not be presented as guaranteed savings')
    if by_id['incremental-message-transmission'].get('details', {}).get('full_conversation_resent_each_request') is not False:
        fail('incremental message transmission must document reduced full-history resends')
    if fixture.get('synthetic') is not True or fixture.get('account_evidence') != 'not_observed' or set(fixture.get('feature_ids', [])) != expected:
        fail('release fixture must be synthetic, account-free, and cover all sixteen features')

def main() -> None:
    usage_schema = read_json(USAGE_SCHEMA)
    benchmark_schema = read_json(BENCHMARK_SCHEMA)
    usage = read_json(USAGE_FIXTURE)
    benchmark = read_json(BENCHMARK_FIXTURE)
    roadmap = read_json(ROADMAP)
    release_schema = read_json(ROOT / 'schemas' / 'claude-code-release-capabilities.schema.json')
    release_catalog = read_json(ROOT / 'registry' / 'claude-code-release-capabilities.json')
    release_fixture = read_json(ROOT / 'tests' / 'platform' / 'fixtures' / 'claude-code-release-capabilities.example.json')

    draft = "https://json-schema.org/draft/2020-12/schema"
    if usage_schema.get("$schema") != draft or benchmark_schema.get("$schema") != draft:
        fail("schemas must use JSON Schema Draft 2020-12")
    validate_usage(usage)
    validate_benchmark(benchmark)
    validate_release_capabilities(release_schema, release_catalog, release_fixture)

    phases = {
        item["id"]
        for track in roadmap.get("tracks", [])
        for item in track.get("items", [])
        if item["id"] in EXPECTED_PHASES
    }
    if phases != EXPECTED_PHASES:
        fail(f"roadmap must include all eight C1-C8 milestones; found {sorted(phases)}")

    print(
        "Validated Claude Code usage-event contract, efficiency-benchmark contract, "
        "synthetic fixtures, the sixteen-feature Claude Code release catalog, and all eight C1-C8 roadmap milestones."
    )


if __name__ == "__main__":
    main()
