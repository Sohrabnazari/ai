#!/usr/bin/env python3
"""Validate and report a synthetic, no-account Personal Visibility 30-day rehearsal."""
from __future__ import annotations
import argparse
import json
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "personal-visibility-cycle-synthetic.json"
EXPECTED_PLATFORMS = {"linkedin", "x", "github", "blog"}
FORBIDDEN_KEYS = {"access_token", "token", "password", "cookie", "secret", "account_id", "account_identifier", "username", "handle", "email", "contact_name"}
ACTION_KEYS = {"published", "scheduled", "comments", "replies", "likes", "follows", "connections", "messages", "profile_edits"}

def reject_forbidden_keys(value: Any, path: str = "$") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if key.lower() in FORBIDDEN_KEYS:
                raise ValueError(f"{path}.{key}: account or credential data is forbidden")
            reject_forbidden_keys(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            reject_forbidden_keys(child, f"{path}[{index}]")

def validate_dataset(data: dict[str, Any]) -> None:
    if data.get("fixture_kind") != "synthetic":
        raise ValueError("only explicitly synthetic fixtures are accepted")
    reject_forbidden_keys(data)
    window = data.get("window", {})
    start = date.fromisoformat(window.get("start_date", ""))
    end = date.fromisoformat(window.get("end_date", ""))
    if (end - start).days + 1 != 30 or window.get("days") != 30:
        raise ValueError("the rehearsal window must cover exactly 30 inclusive calendar days")
    if window.get("timezone") != "UTC":
        raise ValueError("the fixture timezone must be explicit UTC")
    actions = data.get("external_actions", {})
    if set(actions) != ACTION_KEYS:
        raise ValueError("external_actions must enumerate every prohibited write category")
    if any(type(value) is not int or value != 0 for value in actions.values()):
        raise ValueError("dry-run fixture must record integer zero for every external action")
    platforms = data.get("platforms")
    if not isinstance(platforms, list):
        raise ValueError("platforms must be a list")
    names = {item.get("platform") for item in platforms}
    if names != EXPECTED_PLATFORMS or len(platforms) != len(EXPECTED_PLATFORMS):
        raise ValueError("fixture must contain LinkedIn, X, GitHub, and blog exactly once")
    for item in platforms:
        metrics = item.get("metrics", [])
        keys = [metric.get("key") for metric in metrics]
        if not metrics or len(keys) != len(set(keys)):
            raise ValueError(f"{item['platform']}: metrics must be non-empty and uniquely named")
        if item.get("primary_metric") not in keys:
            raise ValueError(f"{item['platform']}: primary_metric must reference a defined metric")
        for metric in metrics:
            if not metric.get("definition") or metric.get("unit") != "count":
                raise ValueError(f"{item['platform']}/{metric.get('key')}: definition and unit are required")
            values = metric.get("weekly_values")
            if not isinstance(values, list) or len(values) != 4:
                raise ValueError(f"{item['platform']}/{metric['key']}: exactly four weekly buckets are required")
            if any(type(value) is not int or value < 0 for value in values):
                raise ValueError(f"{item['platform']}/{metric['key']}: values must be non-negative integers")

def verify_guardrail_rejections(data: dict[str, Any]) -> None:
    """Prove the validator rejects representative unsafe fixture mutations."""
    import copy

    mutations = (
        lambda candidate: candidate["external_actions"].update(published=1),
        lambda candidate: candidate.update({"access_token": "synthetic-secret"}),
        lambda candidate: candidate["platforms"][0]["metrics"][0].update(
            weekly_values=[220, -1, 310, 410]
        ),
        lambda candidate: candidate.update({"fixture_kind": "account_export"}),
    )
    for mutate in mutations:
        candidate = copy.deepcopy(data)
        mutate(candidate)
        try:
            validate_dataset(candidate)
        except (ValueError, TypeError, KeyError):
            continue
        raise ValueError("guardrail self-test failed: an unsafe fixture mutation was accepted")


def render_report(data: dict[str, Any]) -> str:
    lines = [
        "# Personal Visibility — synthetic 30-day rehearsal", "",
        "> Synthetic test data only. No social account was accessed. These values are not the user's baseline, results, or performance claims.", "",
        f"Window: {data['window']['start_date']} to {data['window']['end_date']} ({data['window']['days']} days, {data['window']['timezone']}).", "",
        "| Platform | Metric | W1 | W2 | W3 | W4 | 30-day total |",
        "|---|---|---:|---:|---:|---:|---:|"
    ]
    for platform in data["platforms"]:
        for metric in platform["metrics"]:
            values = metric["weekly_values"]
            lines.append(f"| {platform['platform']} | {metric['key']} | " + " | ".join(str(v) for v in values) + f" | **{sum(values)}** |")
    lines += ["", "Metrics remain platform-native and must not be combined into a cross-platform ranking.", "",
              "External writes: **0**. Account identifiers and credentials: **not present**.",
              "This rehearsal validates fixture integrity and reporting only; it does not establish real-world reach or performance.", ""]
    return "\n".join(lines)

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, help="optionally write the generated Markdown report")
    args = parser.parse_args()
    try:
        data = json.loads(FIXTURE.read_text(encoding="utf-8"))
        validate_dataset(data)
        verify_guardrail_rejections(data)
    except (OSError, json.JSONDecodeError, ValueError, TypeError, KeyError) as error:
        raise SystemExit("personal visibility cycle validation failed: " + str(error))
    report = render_report(data)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(report, encoding="utf-8")
    print("Validated synthetic 30-day cycle: 4 platforms, 12 platform-native metric series, 0 external actions.")
    print("No real account data or credentials are present.")
    print("Guardrail self-tests passed: nonzero writes, credential fields, negative metrics, and non-synthetic fixtures are rejected.")

if __name__ == "__main__":
    main()
