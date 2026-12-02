#!/usr/bin/env python3
"""Standard-library checks for the model-routing policy and usage-event fixtures."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load_json(relative_path: str):
    with (ROOT / relative_path).open(encoding="utf-8") as handle:
        return json.load(handle)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"FAIL: {message}")


def main() -> None:
    policy = load_json("registry/model-routing-policy.json")
    usage = load_json("tests/platform/fixtures/usage-event.json")
    usage_schema = load_json("schemas/usage-event.schema.json")
    policy_schema = load_json("schemas/model-routing-policy.schema.json")

    require(policy["schema_version"] == "1.0.0", "unsupported policy schema version")
    require(policy["advisor"]["provider"] == "anthropic", "advisor provider must remain Anthropic")
    require(policy["advisor"]["model"] == "claude-opus-5-5", "Opus advisor default changed")
    require(policy["advisor"]["read_only"] is True, "advisor must be read-only")

    defaults = policy["defaults"]
    require(1 <= defaults["max_parallel_workers"] <= 3, "parallel worker cap must be 1..3")
    require(defaults["max_worker_correction_attempts"] <= 2, "worker correction cap exceeds policy")
    require(defaults["max_escalation_steps"] <= 1, "escalation cap exceeds policy")
    require(defaults["allow_silent_model_escalation"] is False, "silent escalation must remain disabled")

    budget = policy["monthly_budget_usd"]
    allocated = sum(budget[key] for key in ("routine_workers", "advisor", "escalation", "buffer"))
    require(allocated == budget["total"], "monthly budget allocations do not sum to total")

    roles = [route["role"] for route in policy["routes"]]
    require(len(roles) == len(set(roles)), "duplicate role route")
    require({"explorer", "implementer", "reviewer", "verifier", "independent_second_opinion"} <= set(roles),
            "required role route missing")

    required_usage = usage_schema["required"]
    require(set(required_usage) <= set(usage), "usage fixture is missing required properties")
    require(usage["schema_version"] == "1.0.0", "unsupported usage-event schema version")
    require(usage["transport"] in {"api", "cli_subscription", "cli_api", "local"}, "invalid transport")
    require(usage["cost"]["basis"] in {
        "provider_reported", "pricing_estimate", "subscription_allocated", "unknown"
    }, "invalid cost basis")
    require(all(value is None or (isinstance(value, int) and value >= 0)
                for value in usage["tokens"].values()), "token counts must be non-negative integers or null")
    require(usage["cost"]["currency"] == "USD", "fixture currency mismatch")
    require(set(policy_schema["required"]) <= set(policy), "policy fixture is missing required properties")
    require(policy_schema["properties"]["schema_version"]["const"] == policy["schema_version"],
            "policy schema version mismatch")

    print("PASS: model routing policy and usage-event fixtures")
    print("PASS: " + str(len(roles)) + " unique role routes; monthly budget allocation reconciles")


if __name__ == "__main__":
    main()
