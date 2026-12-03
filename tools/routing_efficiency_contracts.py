#!/usr/bin/env python3
"""Offline routing and efficiency contracts for R19 and C12-C15. Pure stdlib; no network, no credentials.

Each function is a deterministic check over explicit inputs. Nothing here calls a provider, reads a usage export,
reads a clock (callers pass `now`), or starts a subagent. Invalid input raises ContractError. An ineligible route
or an unsafe batch is a returned decision ("blocked", "refused", "block") that carries its matched rules and
rejected candidates, so the caller can explain it.

Reused, not copied: billing/source/confidence vocabularies and timestamp/private-field checks come from
tools/provider_usage_gate.py; segment-aware path overlap comes from core/contracts/ownership.py; risk floors and the
default worker cap come from registry/claude-routing-policy.json.
"""
from __future__ import annotations

import importlib.util
import json
import math
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REGISTRY = ROOT / "registry" / "routing-efficiency.example.json"
DEFAULT_CLAUDE_POLICY = ROOT / "registry" / "claude-routing-policy.json"


def _load_sibling(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_gate = _load_sibling("provider_usage_gate", ROOT / "tools" / "provider_usage_gate.py")
_ownership = _load_sibling("ownership", ROOT / "core" / "contracts" / "ownership.py")


class ContractError(ValueError):
    """Invalid input. An ineligible route is returned as a decision, never raised."""


TIERS = ("lightweight", "standard", "advanced")
TIER_RANK = {tier: rank for rank, tier in enumerate(TIERS)}
SIZES = ("xs", "s", "m", "l")
RISKS = ("low", "medium", "high", "critical")
ENTITLEMENTS = ("verified", "unknown", "denied")
ACCESS_MODES = ("exclusive_write", "shared_read")
TOKEN_FIELDS = ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens")
EVENT_FIELDS = frozenset(("event_id", "provider", "model", "billing_mode", "timestamp") + TOKEN_FIELDS)
CONTENT_FIELDS = frozenset(("prompt", "response", "transcript", "messages", "content", "source_code"))
TASK_FIELDS = frozenset(("kind", "size", "risk", "needs_write", "context_size"))
SESSION_FIELDS = frozenset(("current_alias", "mid_session", "prompt_cache_warm", "saving_claim"))
EFFORT_BY_TIER = {"lightweight": "low", "standard": "medium", "advanced": "high"}
CLAUDE_PROVIDER_ID = "claude-code"
SYNTHETIC_STATUS = "synthetic_example"


# ---------- validation helpers ----------

def _is_num(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _nonneg_int(value, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ContractError(f"{name} must be a non-negative integer, got {value!r}")
    return value


def _pos_number(value, name: str):
    if not _is_num(value) or value <= 0:
        raise ContractError(f"{name} must be a positive finite number, got {value!r}")
    return value


def _nonneg_number(value, name: str):
    if not _is_num(value) or value < 0:
        raise ContractError(f"{name} must be a non-negative finite number, got {value!r}")
    return value


def _choice(value, allowed, name: str):
    if not isinstance(value, str) or value not in allowed:
        raise ContractError(f"{name} must be one of {sorted(allowed)}, got {value!r}")
    return value


def _text(value, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ContractError(f"{name} must be a non-empty string")
    return value


def _bool(value, name: str) -> bool:
    if not isinstance(value, bool):
        raise ContractError(f"{name} must be a boolean, got {value!r}")
    return value


def _time(value, name: str):
    try:
        return _gate.parse_time(value)
    except ValueError as exc:
        raise ContractError(f"{name}: {exc}") from exc


def _no_unknown_keys(obj: dict, allowed: frozenset, name: str) -> None:
    extra = set(obj) - allowed
    if extra:
        raise ContractError(f"{name} has unknown fields {sorted(extra)}")


# ---------- registry and policy ----------

def _claude_policy(path: Path = DEFAULT_CLAUDE_POLICY) -> tuple[dict, int]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    floors = data["routing"]["risk_floors"]
    for risk, tier in floors.items():
        _choice(tier, TIERS, f"risk_floors.{risk}")
    return dict(floors), _nonneg_int(data["safety"]["max_concurrent_workers"], "max_concurrent_workers")


def validate_allowance(allowance: dict) -> None:
    """Shape check. A missing or unknown total or an unknown source is NOT a raise: the gate blocks on it."""
    if not isinstance(allowance, dict):
        raise ContractError("allowance must be an object")
    for key in ("window_id", "provider"):
        _text(allowance.get(key), f"allowance.{key}")
    _choice(allowance.get("billing_mode"), _gate.BILLING, "allowance.billing_mode")
    start = _time(allowance.get("window_start"), "allowance.window_start")
    end = _time(allowance.get("window_end"), "allowance.window_end")
    if end <= start:
        raise ContractError("allowance.window_end must be after window_start")
    if allowance.get("total_allowance") is not None:
        _pos_number(allowance["total_allowance"], "allowance.total_allowance")
    _time(allowance.get("observed_at"), "allowance.observed_at")
    _choice(allowance.get("source"), _gate.SOURCES, "allowance.source")
    _choice(allowance.get("confidence"), _gate.CONFIDENCE, "allowance.confidence")
    weights = allowance.get("weights")
    if not isinstance(weights, dict) or set(weights) != set(TOKEN_FIELDS):
        raise ContractError(f"allowance.weights must name exactly {sorted(TOKEN_FIELDS)}")
    for field in TOKEN_FIELDS:
        _nonneg_number(weights[field], f"allowance.weights.{field}")
    warn, block = allowance.get("warn_utilization"), allowance.get("block_utilization")
    _pos_number(warn, "allowance.warn_utilization")
    _pos_number(block, "allowance.block_utilization")
    if not (warn < block <= 1):
        raise ContractError("thresholds must satisfy 0 < warn_utilization < block_utilization <= 1")
    _pos_number(allowance.get("max_observation_age_hours"), "allowance.max_observation_age_hours")


def validate_registry(registry: dict) -> None:
    if not isinstance(registry, dict):
        raise ContractError("registry must be an object")
    if registry.get("tiers") != list(TIERS):
        raise ContractError("tiers must be lightweight, standard, advanced")

    classification = registry.get("classification")
    if not isinstance(classification, dict):
        raise ContractError("classification section missing")
    kinds = classification.get("kinds")
    if not isinstance(kinds, dict) or not kinds:
        raise ContractError("classification.kinds must be a non-empty object")
    for kind, tier in kinds.items():
        _choice(tier, TIERS, f"classification.kinds.{kind}")
    steps = classification.get("size_bump_steps")
    if not isinstance(steps, dict) or set(steps) != set(SIZES):
        raise ContractError(f"classification.size_bump_steps must name exactly {list(SIZES)}")
    for size, value in steps.items():
        _nonneg_int(value, f"size_bump_steps.{size}")
    if _nonneg_int(classification.get("context_bump_threshold_tokens"), "context_bump_threshold_tokens") == 0:
        raise ContractError("context_bump_threshold_tokens must be positive")

    providers = registry.get("providers")
    if not isinstance(providers, list) or not providers:
        raise ContractError("providers must be a non-empty list")
    provider_ids: set[str] = set()
    for provider in providers:
        if not isinstance(provider, dict):
            raise ContractError("each provider must be an object")
        pid = _text(provider.get("id"), "provider.id")
        if pid in provider_ids:
            raise ContractError(f"duplicate provider id {pid}")
        provider_ids.add(pid)
        _choice(provider.get("billing_mode"), _gate.BILLING, f"{pid}.billing_mode")
        _choice(provider.get("entitlement"), ENTITLEMENTS, f"{pid}.entitlement")
        if not isinstance(provider.get("capability_verified"), bool):
            raise ContractError(f"{pid}.capability_verified must be a boolean")
        models = provider.get("models")
        if not isinstance(models, list) or not models:
            raise ContractError(f"{pid}.models must be a non-empty list")
        aliases: set[str] = set()
        for model in models:
            if not isinstance(model, dict):
                raise ContractError(f"{pid}: each model must be an object")
            alias = _text(model.get("alias"), f"{pid}.model.alias")
            if alias in aliases:
                raise ContractError(f"duplicate alias {alias} under {pid}")
            aliases.add(alias)
            _choice(model.get("tier"), TIERS, f"{pid}/{alias}.tier")
            _nonneg_int(model.get("cost_rank"), f"{pid}/{alias}.cost_rank")
            if _nonneg_int(model.get("context_limit_tokens"), f"{pid}/{alias}.context_limit_tokens") == 0:
                raise ContractError(f"{pid}/{alias}.context_limit_tokens must be positive")
            for flag in ("write_capable", "verified"):
                if not isinstance(model.get(flag), bool):
                    raise ContractError(f"{pid}/{alias}.{flag} must be a boolean")

    claude = next((p for p in providers if p["id"] == CLAUDE_PROVIDER_ID), None)
    if claude is None:
        raise ContractError("registry must include the claude-code provider")
    if {m["tier"] for m in claude["models"]} != set(TIERS):
        raise ContractError("claude-code needs one alias per tier")

    allowance = registry.get("allowance")
    validate_allowance(allowance)
    if allowance.get("total_allowance") is None:
        raise ContractError("registry allowance needs a total_allowance before it can be used")

    cache = registry.get("cache_policy")
    if not isinstance(cache, dict):
        raise ContractError("cache_policy section missing")
    _pos_number(cache.get("ttl_seconds"), "cache_policy.ttl_seconds")
    compact = _nonneg_int(cache.get("compact_at_tokens"), "cache_policy.compact_at_tokens")
    clear = _nonneg_int(cache.get("clear_at_tokens"), "cache_policy.clear_at_tokens")
    if not (0 < compact < clear):
        raise ContractError("cache_policy needs 0 < compact_at_tokens < clear_at_tokens")

    concurrency = registry.get("concurrency")
    if not isinstance(concurrency, dict) or _nonneg_int(concurrency.get("hard_max"), "concurrency.hard_max") < 1:
        raise ContractError("concurrency.hard_max must be at least 1")


def load_registry(path: Path = DEFAULT_REGISTRY) -> dict:
    registry = json.loads(Path(path).read_text(encoding="utf-8"))
    validate_registry(registry)
    return registry


def _registry_or_default(registry: dict | None) -> dict:
    """Every entry point validates a caller-supplied registry, so a malformed one can never fail open."""
    if registry is None:
        return load_registry()
    validate_registry(registry)
    return registry


# ---------- R19: task classification and provider/model routing ----------

def classify_task(task: dict, *, registry: dict | None = None) -> dict:
    """Classify a task into a tier. Unknown fields or enum values raise; nothing is defaulted."""
    registry = _registry_or_default(registry)
    if not isinstance(task, dict):
        raise ContractError("task must be an object")
    _no_unknown_keys(task, TASK_FIELDS, "task")
    classification = registry["classification"]
    kind = _choice(task.get("kind"), set(classification["kinds"]), "kind")
    size = _choice(task.get("size"), SIZES, "size")
    risk = _choice(task.get("risk"), RISKS, "risk")
    needs_write = _bool(task.get("needs_write"), "needs_write")
    context_size = _nonneg_int(task.get("context_size"), "context_size")

    floors, _ = _claude_policy()
    rules = [f"kind:{kind}->{classification['kinds'][kind]}"]
    rank = TIER_RANK[classification["kinds"][kind]]
    floor = floors.get(risk)
    if floor and TIER_RANK[floor] > rank:
        rank = TIER_RANK[floor]
        rules.append(f"risk_floor:{risk}->{floor}")
    steps = classification["size_bump_steps"][size]
    if context_size >= classification["context_bump_threshold_tokens"]:
        steps += 1
        rules.append(f"context_at_or_above_{classification['context_bump_threshold_tokens']}_tokens")
    if steps and rank < TIER_RANK["advanced"]:
        bumped = min(rank + steps, TIER_RANK["advanced"])
        rules.append(f"size_or_context_bump:+{bumped - rank}")
        rank = bumped
    return {"kind": kind, "size": size, "risk": risk, "needs_write": needs_write,
            "context_size": context_size, "tier": TIERS[rank], "matched_rules": rules}


def _candidate_rejection(provider: dict, model: dict, cls: dict, allow_api_billing: bool) -> str | None:
    if provider["billing_mode"] not in _gate.BILLING or provider["billing_mode"] == "unknown":
        return "billing_unknown"
    if provider["billing_mode"] == "api_metered" and not allow_api_billing:
        return "api_billing_not_allowed"
    if provider["entitlement"] == "denied":
        return "entitlement_denied"
    if provider["entitlement"] != "verified":  # allowlist: anything but a verified entitlement fails closed
        return "entitlement_unknown"
    if provider["capability_verified"] is not True or model["verified"] is not True:
        return "capability_unverified"
    if TIER_RANK[model["tier"]] < TIER_RANK[cls["tier"]]:
        return "tier_below_required"
    if model["context_limit_tokens"] < cls["context_size"]:
        return "context_too_small"
    if cls["needs_write"] and not model["write_capable"]:
        return "write_not_supported"
    return None


def route_task(task: dict, *, allow_api_billing: bool = False, registry: dict | None = None) -> dict:
    """Pick the cheapest eligible provider/model for a classified task, or return a blocked decision.

    Every gate is fail-closed: unknown entitlement, unverified capability or unknown billing excludes a candidate.
    API-metered candidates need an explicit allow_api_billing=True. Entries are aliases; exact model IDs are
    resolved and verified at runtime, not here.
    """
    registry = _registry_or_default(registry)
    cls = classify_task(task, registry=registry)
    rules = list(cls["matched_rules"])
    eligible, rejected = [], []
    for index, provider in enumerate(registry["providers"]):
        for model in provider["models"]:
            reason = _candidate_rejection(provider, model, cls, allow_api_billing)
            if reason:
                rejected.append({"provider_id": provider["id"], "model": model["alias"], "reason": reason})
            else:
                eligible.append((model["cost_rank"], index, model["alias"], provider, model))
    eligible.sort(key=lambda item: item[:3])
    rules.append(f"eligible_candidates:{len(eligible)}")
    rules.append(f"rejected_candidates:{len(rejected)}")

    base = {"schema_version": "1.0.0", "classification": {k: cls[k] for k in
            ("kind", "size", "risk", "needs_write", "context_size", "tier")},
            "matched_rules": rules, "rejected_candidates": rejected, "eligible_count": len(eligible)}
    if not eligible:
        rules.append("no_eligible_candidate:fail_closed")
        return {**base, "decision": "blocked", "provider_id": None, "model": None, "billing_mode": None,
                "explanation": f"Blocked: task classified {cls['tier']}; no candidate passed every gate."}
    _, _, alias, provider, model = eligible[0]
    rules.append(f"cheapest_eligible:{provider['id']}/{alias}")
    return {**base, "decision": "routed", "provider_id": provider["id"], "model": alias,
            "billing_mode": provider["billing_mode"],
            "explanation": f"Routed to {provider['id']}/{alias}: task classified {cls['tier']} by "
                           f"{'; '.join(cls['matched_rules'])}."}


# ---------- C12: usage ingestion and allowance reconciliation ----------

def _clean_event(event) -> dict:
    if not isinstance(event, dict):
        raise ContractError("event must be an object")
    if any(not isinstance(key, str) for key in event):
        raise ContractError("event keys must be strings")
    _gate.reject_private(event)  # raises for credential-like fields
    if CONTENT_FIELDS & set(event):
        raise ContractError(f"event carries content fields {sorted(CONTENT_FIELDS & set(event))}")
    _no_unknown_keys(event, EVENT_FIELDS, "event")
    missing = EVENT_FIELDS - set(event)
    if missing:
        raise ContractError(f"event is missing fields {sorted(missing)}")
    event_id = _text(event["event_id"], "event_id")
    if event_id != event_id.strip():
        raise ContractError("event_id must not have leading or trailing whitespace")
    clean = {
        "event_id": event_id,
        "provider": _text(event["provider"], "provider"),
        "model": _text(event["model"], "model"),
        "billing_mode": _choice(event["billing_mode"], _gate.BILLING, "billing_mode"),
        "timestamp": _time(event["timestamp"], "timestamp"),
    }
    for field in TOKEN_FIELDS:
        clean[field] = _nonneg_int(event[field], field)
    return clean


def _report(decision: str, reasons: list, now, rejected: list, counts: dict, allowance, window,
            totals: dict, metrics: dict) -> dict:
    return {"schema_version": "1.0.0", "decision": decision, "reasons": reasons, "now": now,
            "allowance": allowance, "window": window, "counts": counts, "totals": totals,
            "used_units": metrics["used_units"], "remaining_units": metrics["remaining_units"],
            "utilization": metrics["utilization"], "burn_rate_units_per_hour": metrics["burn_rate_units_per_hour"],
            "projected_exhaustion_at": metrics["projected_exhaustion_at"], "rejected_events": rejected,
            "note": "Weighted token workload units. Not a provider quota measurement; the allowance figure "
                    "must come from its declared source."}


def reconcile_usage(events: list, *, allowance: dict | None, now: str) -> dict:
    """Ingest usage events and gate them against one allowance window.

    Per-event rejection: a bad event (missing, negative, boolean or non-finite number, unknown or content
    field, bad timestamp) is dropped and listed with its reason; the rest of the batch still counts.
    Duplicates: the first valid occurrence of an event_id counts; later ones are ignored and counted
    (duplicate_conflicts counts repeats whose content differs). Only events matching the allowance provider,
    billing_mode and window [window_start, window_end) count. Missing or unverified allowance blocks.
    """
    now_dt = _time(now, "now")
    if not isinstance(events, list):
        raise ContractError("events must be a list")

    rejected, accepted, seen = [], [], {}
    duplicates = conflicts = 0
    for index, event in enumerate(events):
        try:
            clean = _clean_event(event)
        except ValueError as exc:
            event_id = event.get("event_id") if isinstance(event, dict) else None
            rejected.append({"index": index, "event_id": event_id if isinstance(event_id, str) else None,
                             "reason": str(exc)})
            continue
        dedupe_key = clean["event_id"].casefold()
        if dedupe_key in seen:
            duplicates += 1
            if seen[dedupe_key] != clean:
                conflicts += 1
            continue
        seen[dedupe_key] = clean
        accepted.append(clean)

    counts = {"valid_unique": len(accepted), "counted": 0, "duplicates_ignored": duplicates,
              "duplicate_conflicts": conflicts, "out_of_window": 0, "excluded_scope": 0, "rejected": len(rejected)}
    zero_totals = {field: 0 for field in TOKEN_FIELDS}
    empty = {"used_units": 0, "remaining_units": None, "utilization": None,
             "burn_rate_units_per_hour": None, "projected_exhaustion_at": None}

    if allowance is None:
        return _report("block", ["allowance_missing"], now_dt.isoformat(), rejected, counts, None, None,
                       zero_totals, empty)
    validate_allowance(allowance)
    start = _time(allowance["window_start"], "window_start")
    end = _time(allowance["window_end"], "window_end")
    window = {"start": start.isoformat(), "end": end.isoformat()}
    allowance_view = {k: allowance[k] for k in ("window_id", "provider", "billing_mode", "total_allowance",
                                                 "source", "confidence", "observed_at")}

    in_scope = []
    for event in accepted:
        if event["provider"] != allowance["provider"] or event["billing_mode"] != allowance["billing_mode"]:
            counts["excluded_scope"] += 1
        elif not (start <= event["timestamp"] < end):
            counts["out_of_window"] += 1
        else:
            in_scope.append(event)
    counts["counted"] = len(in_scope)
    totals = {field: sum(e[field] for e in in_scope) for field in TOKEN_FIELDS}
    weights = allowance["weights"]
    used = sum(weights[field] * totals[field] for field in TOKEN_FIELDS)

    total = allowance.get("total_allowance")
    reasons = []
    if total is None:
        reasons.append("allowance_unknown")
    if allowance["source"] == "unknown" or allowance["confidence"] == "unknown":
        reasons.append("allowance_unverified_source")
    observed = _time(allowance["observed_at"], "observed_at")
    if observed > now_dt:
        reasons.append("allowance_observed_after_now")
    elif now_dt - observed > timedelta(hours=allowance["max_observation_age_hours"]):
        reasons.append("allowance_stale")
    if now_dt < start:
        reasons.append("window_not_started")
    elif now_dt >= end:
        reasons.append("window_closed")

    metrics = dict(empty, used_units=used)
    if total is not None:
        remaining = total - used
        utilization = used / total
        metrics["remaining_units"] = remaining
        metrics["utilization"] = utilization
        elapsed_hours = (now_dt - start).total_seconds() / 3600
        if elapsed_hours > 0 and used > 0:
            burn = used / elapsed_hours
            metrics["burn_rate_units_per_hour"] = burn
            hours_left = max(remaining, 0) / burn
            metrics["projected_exhaustion_at"] = (now_dt + timedelta(hours=hours_left)).isoformat()

    if total is not None and metrics["remaining_units"] <= 0:
        reasons.append("allowance_exhausted")  # remaining_units may be negative when over the limit
    if reasons:
        decision = "block"
    elif metrics["utilization"] >= allowance["block_utilization"]:
        decision, reasons = "block", ["utilization_at_or_above_block"]
    elif metrics["utilization"] >= allowance["warn_utilization"]:
        decision, reasons = "warn", ["utilization_at_or_above_warn"]
    elif metrics["projected_exhaustion_at"] and _time(metrics["projected_exhaustion_at"], "projection") < end:
        decision, reasons = "warn", ["projected_exhaustion_before_window_end"]
    else:
        decision, reasons = "allow", ["within_thresholds"]
    return _report(decision, reasons, now_dt.isoformat(), rejected, counts, allowance_view, window, totals, metrics)


# ---------- C13: explainable Claude model routing ----------

def _saving_allows_upgrade(claim) -> tuple[bool, str]:
    if not isinstance(claim, dict):
        return False, "no_saving_claim"
    try:
        saving = _pos_number(claim.get("estimated_saving_usd"), "estimated_saving_usd")
        rebuild = _nonneg_number(claim.get("cache_rebuild_cost_usd"), "cache_rebuild_cost_usd")
        _text(claim.get("justification"), "justification")
    except ContractError:
        return False, "invalid_saving_claim"
    if saving <= rebuild:
        return False, "saving_not_above_cache_rebuild_cost"
    return True, ""


def route_claude(task: dict, *, requested_alias: str | None = None, session: dict | None = None,
                 registry: dict | None = None) -> dict:
    """Explainable Claude alias (haiku, sonnet, opus) with effort, for one task inside one session.

    Refuses an upgrade of the main model mid-session while the prompt cache is warm, unless a saving claim shows
    an estimated saving above the cache rebuild cost. Downgrades are not gated here. Unsupported aliases fail closed.
    The result carries no model IDs: resolved_model_id stays null until runtime verification.
    """
    registry = _registry_or_default(registry)
    session = dict(session or {})
    _no_unknown_keys(session, SESSION_FIELDS, "session")
    cls = classify_task(task, registry=registry)
    claude = next(p for p in registry["providers"] if p["id"] == CLAUDE_PROVIDER_ID)
    aliases = {m["alias"]: m for m in claude["models"]}
    recommended = next(m["alias"] for m in claude["models"] if m["tier"] == cls["tier"])
    current = session.get("current_alias")
    mid_session = _bool(session.get("mid_session", False), "mid_session")
    cache_warm = _bool(session.get("prompt_cache_warm", False), "prompt_cache_warm")
    rules = list(cls["matched_rules"])
    rules.append(f"recommended_alias:{recommended}")

    def result(decision: str, alias: str | None, blocked_text: str | None = None) -> dict:
        tier = aliases[alias]["tier"] if alias else None
        effort = EFFORT_BY_TIER[tier] if tier else None
        if effort:
            rules.append(f"effort:{effort}")
        if decision == "blocked":
            text = blocked_text or "Blocked: no supported alias to route to (fail closed); no provider switch."
        elif decision == "refused":
            text = f"Refused upgrade; kept {alias}."
        else:
            text = f"Routed to {alias} ({tier}, effort {effort})."
        return {"schema_version": "1.0.0", "decision": decision, "alias": alias, "tier": tier, "effort": effort,
                "recommended_alias": recommended, "requested_alias": requested_alias, "current_alias": current,
                "resolved_model_id": None, "matched_rules": rules,
                "explanation": f"{text} Rules: {'; '.join(rules)}."}

    if requested_alias is not None and (not isinstance(requested_alias, str) or requested_alias not in aliases):
        rules.append(f"unsupported_alias:{requested_alias!r}")
        return result("blocked", None, "Blocked: requested alias is not a supported Claude alias (fail closed).")
    if current is not None and (not isinstance(current, str) or current not in aliases):
        rules.append(f"unsupported_current_alias:{current!r}")
        return result("blocked", None, "Blocked: current alias is not supported (fail closed).")

    floors, _ = _claude_policy()
    floor = floors.get(cls["risk"])
    if requested_alias and floor and TIER_RANK[aliases[requested_alias]["tier"]] < TIER_RANK[floor]:
        rules.append(f"requested_alias_below_risk_floor:{requested_alias}<{floor}")
        return result("blocked", None,
                      f"Blocked: requested {requested_alias} is below the {floor} risk floor for "
                      f"{cls['risk']} risk; no downgrade below the floor.")

    chosen = requested_alias or recommended
    if requested_alias:
        rules.append(f"explicit_request:{requested_alias}")
    if TIER_RANK[aliases[chosen]["tier"]] < TIER_RANK[cls["tier"]]:
        rules.append(f"below_recommended_tier:{recommended}")

    decision = "routed"
    upgrade = current is not None and TIER_RANK[aliases[chosen]["tier"]] > TIER_RANK[aliases[current]["tier"]]
    if upgrade and mid_session and cache_warm:
        ok, why = _saving_allows_upgrade(session.get("saving_claim"))
        if ok:
            rules.append("upgrade_allowed:explicit_saving_exceeds_cache_rebuild")
        else:
            rules.append(f"refused_cache_invalidating_upgrade:{why}")
            decision, chosen = "refused", current
    return result(decision, chosen)


# ---------- C14: prompt-cache optimization advice ----------

def analyze_prompt_cache(turns: list, *, ttl_seconds, compact_at_tokens: int, clear_at_tokens: int) -> dict:
    """Expected cache behaviour for a turn sequence. Advice only: it never compacts, clears or calls a provider.

    A turn reuses the cache when it has the same prefix_id as the previous turn and the gap is less than or equal
    to ttl_seconds (a gap equal to the TTL is a hit). A longer gap is an idle gap and a miss. A changed prefix_id
    is a miss. The first turn is a cold write. ttl_seconds is an input, not a verified provider constant.
    """
    _pos_number(ttl_seconds, "ttl_seconds")
    compact = _nonneg_int(compact_at_tokens, "compact_at_tokens")
    clear = _nonneg_int(clear_at_tokens, "clear_at_tokens")
    if not (0 < compact < clear):
        raise ContractError("compact_at_tokens must be positive and below clear_at_tokens")
    if not isinstance(turns, list) or not turns:
        raise ContractError("turns must be a non-empty list")

    parsed = []
    for index, turn in enumerate(turns):
        if not isinstance(turn, dict):
            raise ContractError(f"turn {index} must be an object")
        _no_unknown_keys(turn, frozenset(("timestamp", "prefix_id", "prefix_tokens", "context_tokens")), f"turn {index}")
        ts = _time(turn.get("timestamp"), f"turn {index} timestamp")
        prefix_id = _text(turn.get("prefix_id"), f"turn {index} prefix_id")
        prefix = _nonneg_int(turn.get("prefix_tokens"), f"turn {index} prefix_tokens")
        context = _nonneg_int(turn.get("context_tokens"), f"turn {index} context_tokens")
        if prefix > context:
            raise ContractError(f"turn {index} prefix_tokens cannot exceed context_tokens")
        if parsed and ts < parsed[-1]["ts"]:
            raise ContractError(f"turn {index} timestamp is earlier than the previous turn")
        parsed.append({"ts": ts, "prefix_id": prefix_id, "prefix": prefix, "context": context})

    rows, idle_gaps = [], []
    hits = misses = cold = read_tokens = write_tokens = 0
    for index, turn in enumerate(parsed):
        if index == 0:
            row = {"index": 0, "gap_seconds": None, "expected": "cold_write", "cache_read_tokens": 0,
                   "cache_write_tokens": turn["prefix"]}
            cold += 1
        else:
            previous = parsed[index - 1]
            gap = (turn["ts"] - previous["ts"]).total_seconds()
            if turn["prefix_id"] != previous["prefix_id"]:
                expected = "miss_prefix_changed"
            elif gap > ttl_seconds:
                expected = "miss_idle_gap"
            else:
                expected = "hit"
            if gap > ttl_seconds:
                idle_gaps.append({"after_index": index - 1, "gap_seconds": gap})
            if expected == "hit":
                hits += 1
                row = {"index": index, "gap_seconds": gap, "expected": expected,
                       "cache_read_tokens": turn["prefix"], "cache_write_tokens": 0}
            else:
                misses += 1
                row = {"index": index, "gap_seconds": gap, "expected": expected,
                       "cache_read_tokens": 0, "cache_write_tokens": turn["prefix"]}
        read_tokens += row["cache_read_tokens"]
        write_tokens += row["cache_write_tokens"]
        rows.append(row)

    final_context = parsed[-1]["context"]
    if final_context >= clear:
        recommendation = {"action": "clear", "threshold_tokens": clear, "reason": "context_at_or_above_clear_threshold"}
    elif final_context >= compact:
        recommendation = {"action": "compact", "threshold_tokens": compact,
                          "reason": "context_at_or_above_compact_threshold"}
    else:
        recommendation = {"action": "none", "threshold_tokens": compact,
                          "reason": "context_below_compact_threshold"}
    reusable = hits + misses
    return {"schema_version": "1.0.0", "ttl_seconds": ttl_seconds, "turns": rows,
            "expected_hits": hits, "expected_misses": misses, "cold_writes": cold,
            "hit_ratio": hits / reusable if reusable else None, "idle_gaps": idle_gaps,
            "expected_cache_read_tokens": read_tokens, "expected_cache_write_tokens": write_tokens,
            "final_context_tokens": final_context, "recommendation": recommendation,
            "note": "Advice only. Nothing is compacted, cleared or sent."}


# ---------- C15: subagent orchestration batch plan ----------

TASK_PLAN_FIELDS = frozenset(("id", "owner_files", "access", "side_effects", "depends_on"))


def _plan_task(raw, index: int) -> dict:
    if not isinstance(raw, dict):
        raise ContractError(f"task {index} must be an object")
    _no_unknown_keys(raw, TASK_PLAN_FIELDS, f"task {index}")
    task_id = _text(raw.get("id"), f"task {index} id")
    depends = raw.get("depends_on")
    if depends is not None and not (isinstance(depends, list) and not depends):
        raise ContractError(f"task {task_id}: depends_on is not supported; sequence dependent tasks manually")
    owners_raw = raw.get("owner_files")
    if owners_raw is None:
        owners_raw = []
    if not isinstance(owners_raw, list):
        raise ContractError(f"task {task_id} owner_files must be a list or null")
    owners = []
    for path in owners_raw:
        if not isinstance(path, str) or path != path.strip() or any(s != s.strip() for s in path.split("/")):
            raise ContractError(f"task {task_id} owner_files must be canonical paths without surrounding whitespace: {path!r}")
        try:
            owners.append(_ownership.normalize_repo_path(path).casefold())  # case-insensitive overlap
        except ValueError as exc:
            raise ContractError(f"task {task_id} owner_files: {exc}") from exc
    access = _choice(raw.get("access", "exclusive_write"), ACCESS_MODES, f"task {task_id} access")
    side_effects = raw.get("side_effects", [])
    if not isinstance(side_effects, list) or any(not isinstance(s, str) or not s.strip() for s in side_effects):
        raise ContractError(f"task {task_id} side_effects must be a list of non-empty strings")
    keys = sorted({s.strip().casefold() for s in side_effects})  # trimmed and case-insensitive keys
    return {"id": task_id, "owners": owners, "unknown": not owners, "access": access, "side_effects": keys}


def _conflict(a: dict, b: dict) -> str | None:
    """Return a reason code when two tasks may not run in the same batch, otherwise None."""
    if a["unknown"] or b["unknown"]:
        return "unknown_ownership"
    shared = sorted(set(a["side_effects"]) & set(b["side_effects"]))
    if shared:
        return f"side_effect:{shared[0]}"
    for left in a["owners"]:
        for right in b["owners"]:
            if _ownership.claims_conflict(a["access"], [left], b["access"], [right]):
                return "owner_path_overlap"
    return None


def plan_subagent_batches(tasks: list, *, max_concurrency: int | None = None,
                          registry: dict | None = None) -> dict:
    """Group tasks into batches that run in parallel, within a concurrency cap.

    Tasks in one batch never overlap: segment-aware owner paths (parent/child included) that conflict under the
    access modes, a shared side-effect key (lockfile, migration, port), or an unknown ownership (empty or null
    owner_files, which fails closed and runs alone). Order is deterministic: input order, first-fit per round.
    Each round places at least one task, so the plan always terminates. Dependencies are rejected, not ordered.
    """
    registry = _registry_or_default(registry)
    _, default_cap = _claude_policy()
    hard_max = registry["concurrency"]["hard_max"]
    cap = default_cap if max_concurrency is None else max_concurrency
    if isinstance(cap, bool) or not isinstance(cap, int) or not (1 <= cap <= hard_max):
        raise ContractError(f"max_concurrency must be an integer from 1 to {hard_max}")
    if not isinstance(tasks, list) or not tasks:
        raise ContractError("tasks must be a non-empty list")

    plans = [_plan_task(t, i) for i, t in enumerate(tasks)]
    ids = [p["id"] for p in plans]
    if len(set(ids)) != len(ids):
        raise ContractError("task ids must be unique")

    remaining = plans
    batches, deferrals = [], []
    round_index = 0
    while remaining:
        batch, deferred = [], []
        for task in remaining:
            if len(batch) >= cap:
                deferrals.append({"task_id": task["id"], "round": round_index, "reason": "concurrency_cap",
                                  "blocked_by": None})
                deferred.append(task)
                continue
            blocker = None
            for member in batch:
                reason = _conflict(member, task)
                if reason:
                    blocker = (member["id"], reason)
                    break
            if blocker:
                deferrals.append({"task_id": task["id"], "round": round_index, "reason": blocker[1],
                                  "blocked_by": blocker[0]})
                deferred.append(task)
            else:
                batch.append(task)
        batches.append({"index": len(batches), "task_ids": [t["id"] for t in batch]})
        remaining = deferred
        round_index += 1

    return {"schema_version": "1.0.0", "max_concurrency": cap, "task_count": len(plans),
            "batch_count": len(batches), "batches": batches, "deferrals": deferrals,
            "note": "Batches are advisory. Dependencies are rejected, not ordered. Ownership leases and "
                    "fencing are enforced by the ownership contract, not here."}
