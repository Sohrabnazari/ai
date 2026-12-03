#!/usr/bin/env python3
"""Dependency-free structural checks for routing and handoff contracts."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(relative: str):
    with (ROOT / relative).open(encoding="utf-8") as handle:
        return json.load(handle)


def main() -> int:
    policy = load("registry/capability-routing-policy.json")
    assert policy["defaultExecution"]["provider"] == "claude-code"
    assert policy["defaultExecution"]["billingMode"] == "subscription"
    assert policy["defaultExecution"]["allowExternalProviders"] is False
    assert policy["defaultExecution"]["allowUnapprovedFallback"] is False
    assert policy["executionLimits"]["initialMaxConcurrentWorkers"] == 2
    assert policy["executionLimits"]["maxRetriesPerTask"] == 2

    models = {model["id"]: model for model in policy["models"]}
    assert {"haiku", "sonnet", "opus", "fable"} <= models.keys()
    assert models["fable"]["enabled"] is False

    usage = load("schemas/ai-usage-event.schema.json")
    assert set(usage["required"]) >= {"eventId", "eventType", "taskId", "runId", "metrics"}
    metrics = usage["properties"]["metrics"]["properties"]
    assert {"inputTokens", "outputTokens", "cacheReadTokens", "apiEquivalentEstimate", "subscriptionAllowanceUsed"} <= metrics.keys()

    routing = load("schemas/model-routing-decision.schema.json")
    assert routing["properties"]["fallbackAllowed"] == {"const": False}
    assert "confidence" in routing["required"]

    handoff = load("schemas/provider-handoff-package.schema.json")
    assert {"source", "destination", "artifacts", "scope", "redaction", "approval"} <= set(handoff["required"])

    print("Routing policy and telemetry/handoff contract checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
