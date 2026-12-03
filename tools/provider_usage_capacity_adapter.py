#!/usr/bin/env python3
"""Join P8 account entitlement, Q5 provider-neutral usage and P13 capacity evidence.

This is an offline evaluator. It never logs in, reads credentials, contacts providers,
switches accounts, authorizes dispatch, or treats a plan label as remaining quota.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from account_entitlements import validate_snapshot as validate_p8_snapshot
from provider_usage_gate import evaluate as evaluate_usage_gate
from provider_usage_gate import load as load_usage
from subscription_account_capacity import (
    ContractError,
    evaluate_account,
    load,
    timestamp,
    validate_decision,
    validate_policy,
    write_private_json,
)

# A provider account can represent more than one product (for example OpenAI/ChatGPT
# and OpenAI/Codex). The usage product determines the P13 execution slot.
PRODUCT_SLOTS = {
    ("claude_code", "anthropic", "claude-code"): "claude-code",
    ("openai", "openai", "chatgpt"): "openai-chatgpt",
    ("openai_codex", "openai", "codex"): "codex",
    ("xai", "xai", "grok"): "grok-cli",
    ("cursor", "cursor", "cursor"): "cursor",
    ("google", "google", "gemini-apps"): "gemini-apps",
}
ALLOWED_SLOTS = set(PRODUCT_SLOTS.values())


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(message)


def validate_capacity_evidence(evidence: dict) -> None:
    require(evidence.get("schema_version") == "1.0.0", "unsupported P13 capacity evidence schema")
    require(isinstance(evidence.get("capacity_evidence_id"), str) and evidence["capacity_evidence_id"],
            "capacity_evidence_id is required")
    require(evidence.get("provider") in ALLOWED_SLOTS, "unsupported P13 provider slot")
    require(isinstance(evidence.get("account_ref"), str) and evidence["account_ref"],
            "opaque account_ref is required")
    require(isinstance(evidence.get("operator_enabled"), bool), "operator_enabled must be boolean")
    timestamp(evidence.get("observed_at"))

    runtime = evidence.get("runtime", {})
    require(runtime.get("probe_state") in {"passed", "failed", "not_run"}, "invalid runtime probe state")
    cap = runtime.get("tested_max_concurrent_sessions")
    require(isinstance(cap, int) and not isinstance(cap, bool) and 0 <= cap <= 8,
            "runtime tested concurrency must be an integer from 0 to 8")
    timestamp(runtime.get("observed_at"))

    provider_cap = evidence.get("provider_concurrency", {})
    require(provider_cap.get("state") in {"verified", "not_published", "unknown"},
            "invalid provider concurrency evidence state")
    provider_max = provider_cap.get("max_sessions")
    require(isinstance(provider_max, int) and not isinstance(provider_max, bool) and 0 <= provider_max <= 8,
            "provider concurrency must be an integer from 0 to 8")
    timestamp(provider_cap.get("observed_at"))
    if provider_cap["state"] == "verified":
        require(provider_max >= 1 and provider_cap.get("source") in {
            "official_provider_documentation", "official_entitlement_source"
        }, "verified provider concurrency requires official evidence")
    else:
        require(provider_max == 0 and provider_cap.get("source") == provider_cap["state"],
                "unknown/unpublished provider concurrency must remain zero")

    operator_cap = evidence.get("operator_max_sessions")
    require(isinstance(operator_cap, int) and not isinstance(operator_cap, bool) and 1 <= operator_cap <= 8,
            "operator_max_sessions must be an integer from 1 to 8")
    require(evidence.get("privacy") == {
        "credentials_exported": False,
        "account_identifiers_exported": False,
        "raw_runtime_output_saved": False,
    }, "P13 privacy guarantees must all be false")

    forbidden = {
        "email", "account_email", "provider_account_id", "user_id", "api_key",
        "access_token", "refresh_token", "cookie", "session_id",
    }

    def scan(value):
        if isinstance(value, dict):
            for key, child in value.items():
                require(key.lower() not in forbidden, f"private field prohibited: {key}")
                scan(child)
        elif isinstance(value, list):
            for child in value:
                scan(child)

    scan(evidence)


def map_plan_source(source: str) -> str:
    return {
        "provider_account_api": "official_entitlement_source",
        "provider_cli": "provider_cli",
        "operator_assertion": "operator_attestation",
        "manual_import": "operator_attestation",
        "unknown": "unknown",
    }.get(source, "unknown")


def map_auth_source(method: str, confidence: str) -> str:
    if confidence == "operator_asserted":
        return "operator_attestation"
    return {
        "native_subscription": "native_cli_status",
        "provider_api": "official_account_source",
        "managed_workspace": "official_account_source",
        "local_runtime": "native_cli_status",
        "unknown": "unknown",
    }.get(method, "unknown")


def map_usage_signal(gate: dict, source_verified: bool) -> dict:
    signal = gate["usage_signal"]
    decision = gate["decision"]
    if not source_verified or decision in {"needs_human", "stop"}:
        return {
            "state": "unavailable" if signal["state"] == "unavailable" else "unknown",
            "source": "unknown",
            "confidence": "unknown",
            "availability": "unavailable" if signal["availability"] == "unavailable" else "not_reported",
            "observed_at": signal["observed_at"],
        }

    source = {
        "official_account_api": "account_usage_source",
        "provider_cli": "provider_cli",
        "official_account_ui": "unknown",
        "operator_attestation": "unknown",
        "unknown": "unknown",
    }[signal["source"]]
    return {
        "state": signal["state"],
        "source": source,
        "confidence": signal["confidence"] if source != "unknown" else "unknown",
        "availability": "available" if signal["availability"] == "available" else "not_reported",
        "observed_at": signal["observed_at"],
        **({"remaining_ratio": signal["remaining_ratio"]} if "remaining_ratio" in signal else {}),
    }


def usage_source_is_verified(gate: dict, source_matrix: dict) -> bool:
    """Require a source-registry approval before trusting automated usage."""
    source_ids = {
        "openai": "openai_chatgpt" if gate["product"] == "chatgpt" else "openai_codex",
        "anthropic": "anthropic_claude",
        "xai": "xai_grok",
        "cursor": "cursor",
        "google": "google_gemini",
    }
    source_id = source_ids.get(gate["provider"])
    provider_record = next(
        (item for item in source_matrix.get("providers", []) if item.get("id") == source_id),
        None,
    )
    if not provider_record:
        return False
    capture = provider_record.get("usage_capture", {})
    expected_source = {
        "official_api_verified": "official_account_api",
        "provider_cli_verified": "provider_cli",
    }.get(provider_record.get("adapter_status"))
    expected_method = {
        "official_api_verified": "official_api",
        "provider_cli_verified": "provider_cli",
    }.get(provider_record.get("adapter_status"))
    return bool(
        expected_source
        and capture.get("method") == expected_method
        and capture.get("confidence") == "authoritative"
        and gate["usage_signal"]["source"] == expected_source
        and gate["usage_signal"]["confidence"] == "authoritative"
    )


def build_ephemeral_snapshot(p8: dict, evidence: dict, gate: dict,
                             source_matrix: dict | None = None) -> tuple[dict, bool, bool]:
    validate_p8_snapshot(p8)
    validate_capacity_evidence(evidence)

    slot = PRODUCT_SLOTS.get((p8["provider"], gate["provider"], gate["product"]))
    require(slot is not None, "P8 provider and Q5 provider/product do not identify a supported matching product")
    require(evidence["provider"] == slot, "P13 provider slot does not match the P8/Q5 product")
    require(p8["account_ref"] == evidence["account_ref"] == gate["account_ref"],
            "P8, Q5 and P13 account_ref values must match")
    require(p8["billing_mode"] == "subscription", "P13 subscription capacity cannot use API/managed/local billing")
    require(gate["billing_mode"] in {"subscription", "included"},
            "API-metered, managed-workspace and local usage cannot authorize subscription capacity")

    plan = p8["plan"]
    auth = p8["authentication"]
    source_matrix = source_matrix or load(ROOT / "registry/account-entitlement-source-matrix.json")
    usage_source_verified = usage_source_is_verified(gate, source_matrix)
    plan_source = map_plan_source(plan["evidence_source"])
    plan_verified = (
        plan["confidence"] in {"authoritative", "observed"}
        and plan_source in {"official_entitlement_source", "provider_cli"}
        and plan["status"] in {"active", "trial"}
        and plan["tier"] not in {"free", "unknown", "other", "paid"}
    )
    plan_verification = "verified" if plan_verified else (
        "operator_attested" if plan["confidence"] == "operator_asserted" else "unknown"
    )

    # A plan name is not a parallel-session entitlement. Require a separately evidenced
    # P8 parallel_sessions capability, then intersect it with the P13 provider/runtime caps.
    parallel = next((item for item in p8.get("capabilities", [])
                     if item.get("key") == "parallel_sessions"), None)
    parallel_verified = bool(
        parallel
        and parallel.get("state") == "available"
        and parallel.get("source") in {"provider_account_api", "provider_cli"}
        and parallel.get("confidence") in {"authoritative", "observed"}
        and isinstance(parallel.get("value"), int)
        and not isinstance(parallel.get("value"), bool)
        and 1 <= parallel["value"] <= 8
    )

    auth_state = auth["state"]
    if auth_state == "not_authenticated":
        auth_state = "unauthenticated"
    subscription_state = {
        "active": "active", "trial": "active", "expired": "expired",
        "cancelled": "suspended", "unknown": "unknown",
    }.get(plan["status"], "unknown")

    provider_cap = evidence["provider_concurrency"]
    provider_cap_verified = provider_cap["state"] == "verified"
    account_parallel_cap = parallel["value"] if parallel_verified else 0
    if provider_cap_verified:
        account_parallel_cap = min(account_parallel_cap, provider_cap["max_sessions"])
        cap_source = provider_cap["source"]
    else:
        cap_source = parallel["source"] if parallel_verified else "unknown"

    plan_time = plan.get("verified_at") or p8["captured_at"]
    auth_time = auth.get("verified_at") or p8["captured_at"]
    stamps = [
        p8["captured_at"], evidence["observed_at"], evidence["runtime"]["observed_at"],
        provider_cap["observed_at"], gate["evaluated_at"], gate["usage_signal"]["observed_at"],
        plan_time, auth_time,
    ]
    observed = min(stamps, key=timestamp)

    account = {
        "account_ref": p8["account_ref"],
        "provider": slot,
        "enabled": (
            evidence["operator_enabled"]
            and p8["account_state"] == "available"
            and parallel_verified
            and usage_source_verified
        ),
        "authentication": {
            "state": auth_state,
            "source": map_auth_source(auth["method"], auth["confidence"]),
            "observed_at": auth_time,
        },
        "subscription": {
            "state": subscription_state,
            "billing_mode": "subscription",
            "observed_at": plan_time,
        },
        "plan": {
            "tier_id": plan["tier"],
            "tier_label": plan.get("label", plan["tier"]),
            "verification": plan_verification,
            "source": plan_source if plan_verified else "unknown",
            "catalog_version": "p8-1.0.0",
            "observed_at": plan_time,
        },
        "usage": map_usage_signal(gate, usage_source_verified),
        "runtime": evidence["runtime"],
        "limits": {
            "provider_tier_max_sessions": account_parallel_cap,
            "provider_tier_cap_verified": parallel_verified,
            "provider_tier_cap_source": cap_source,
            "operator_max_sessions": evidence["operator_max_sessions"],
        },
    }
    snapshot = {
        "schema_version": "1.0.0",
        "snapshot_id": p8["snapshot_id"],
        "observed_at": observed,
        "discovery_status": "complete",
        "accounts": [account],
        "privacy": {
            "credentials_exported": False,
            "account_identifiers_exported": False,
            "raw_usage_exports_saved": False,
        },
    }
    return snapshot, parallel_verified, usage_source_verified


def evaluate_provider_capacity(p8: dict, evidence: dict, usage_evidence: dict, policy: dict,
                               *, now=None, source_matrix=None, previous_cap=1,
                               consecutive_authoritative_observations=0,
                               canary_successes=0, operator_approved=False) -> dict:
    validate_policy(policy)
    now = timestamp(now) if isinstance(now, str) else (now or datetime.now(timezone.utc))
    gate = evaluate_usage_gate(usage_evidence, now=now)
    snapshot, parallel_verified, usage_source_verified = build_ephemeral_snapshot(p8, evidence, gate, source_matrix)
    result = evaluate_account(
        snapshot, p8["account_ref"], policy, now=now, previous_cap=previous_cap,
        consecutive_authoritative_observations=consecutive_authoritative_observations,
        canary_successes=canary_successes, operator_approved=operator_approved,
    )
    if not parallel_verified:
        result["reason_codes"] = sorted(set(result["reason_codes"]) | {"parallel_sessions_entitlement_unverified"})
    if not usage_source_verified:
        result["reason_codes"] = sorted(set(result["reason_codes"]) | {"provider_usage_adapter_not_verified"})
    result.update({
        "provider_usage_source_verified": usage_source_verified,
        "decision_id": f"capacity-{p8['snapshot_id']}-{evidence['capacity_evidence_id']}-{gate['decision_id']}",
        "p8_snapshot_id": p8["snapshot_id"],
        "p13_capacity_evidence_id": evidence["capacity_evidence_id"],
        "usage_gate_decision_id": gate["decision_id"],
        "run_id": gate["run_id"],
        "task_id": gate["task_id"],
        "attempt": gate["attempt"],
        "dispatch_authorized": False,
        "dispatch_gate_owner": "phase12-p9-entitlement-dispatch",
    })
    validate_decision(result)
    return {"usage_gate": gate, "capacity_decision": result,
            "provider_usage_source_verified": usage_source_verified}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--p8-snapshot", type=Path, required=True)
    parser.add_argument("--capacity-evidence", type=Path, required=True)
    parser.add_argument("--usage-evidence", type=Path, required=True)
    parser.add_argument("--policy", type=Path, default=ROOT / "registry/subscription-account-capacity-policy.example.json")
    parser.add_argument("--now", help="fixed timezone-aware ISO timestamp for deterministic evaluation")
    parser.add_argument("--previous-cap", type=int, default=1)
    parser.add_argument("--consecutive-authoritative-observations", type=int, default=0)
    parser.add_argument("--canary-successes", type=int, default=0)
    parser.add_argument("--operator-approved", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        p8 = load(args.p8_snapshot)
        evidence = load(args.capacity_evidence)
        usage = load_usage(args.usage_evidence)
        policy = load(args.policy)
        result = evaluate_provider_capacity(
            p8, evidence, usage, policy, now=args.now, previous_cap=args.previous_cap,
            consecutive_authoritative_observations=args.consecutive_authoritative_observations,
            canary_successes=args.canary_successes, operator_approved=args.operator_approved,
        )
        if args.output:
            write_private_json(args.output, result)
        print(json.dumps(result, indent=2))
        return 0
    except (ContractError, KeyError, TypeError, ValueError, OSError) as error:
        print(f"provider capacity adapter error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
