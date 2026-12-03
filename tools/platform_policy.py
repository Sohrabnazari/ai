#!/usr/bin/env python3
"""Autonomy policy engine contract (milestone U1). Offline; no credential, no network.

Implements docs/autonomy-policy-and-execution.md: operating mode and autonomy are separate dimensions,
decisions are per named capability (deny, approval, allow), the effective decision is the least-privilege
intersection across the scope chain organization -> project -> workflow -> task -> session, and a session
runs on an immutable snapshot.
"""
from __future__ import annotations

import copy
import hashlib
import json
from typing import Iterable

MODES = ("monitoring", "orchestration", "hybrid")
AUTONOMY = ("supervised", "semi_autonomous", "highly_autonomous")
DECISIONS = ("deny", "approval", "allow")  # ordered from most to least restrictive
SCOPES = ("organization", "project", "workflow", "task", "session")

CAPABILITIES = (
    "project.read", "repository.read", "repository.write", "task.plan", "task.decompose", "agent.dispatch",
    "workspace.create", "workspace.exec_allowlisted", "git.branch.create", "git.push", "pull_request.create",
    "pull_request.merge", "release.create", "deployment.staging", "deployment.production",
    "secrets.request_scoped", "mcp.invoke", "budget.increase", "policy.modify",
)

# Capabilities an agent can never grant itself, whatever the preset says.
NEVER_SELF_AUTHORIZED = ("policy.modify", "budget.increase")
# Monitoring mode observes and records; it never dispatches agents or mutates a workspace.
MONITORING_DENIED = (
    "repository.write", "agent.dispatch", "workspace.create", "workspace.exec_allowlisted", "git.branch.create",
    "git.push", "pull_request.create", "pull_request.merge", "release.create", "deployment.staging",
    "deployment.production",
)
READ_ONLY = ("project.read", "repository.read", "task.plan", "mcp.invoke")

_AUTO, _ASK, _DENY = "allow", "approval", "deny"
PRESETS: dict[str, dict[str, str]] = {
    "supervised": {
        "task.decompose": _ASK, "agent.dispatch": _ASK, "workspace.create": _ASK, "workspace.exec_allowlisted": _AUTO,
        "repository.write": _ASK, "git.branch.create": _ASK, "git.push": _ASK, "pull_request.create": _ASK,
        "pull_request.merge": _ASK, "release.create": _ASK, "deployment.staging": _ASK, "deployment.production": _ASK,
        "secrets.request_scoped": _ASK,
    },
    "semi_autonomous": {
        "task.decompose": _AUTO, "agent.dispatch": _AUTO, "workspace.create": _AUTO, "workspace.exec_allowlisted": _AUTO,
        "repository.write": _AUTO, "git.branch.create": _AUTO, "git.push": _ASK, "pull_request.create": _ASK,
        "pull_request.merge": _ASK, "release.create": _ASK, "deployment.staging": _ASK, "deployment.production": _ASK,
        "secrets.request_scoped": _ASK,
    },
    "highly_autonomous": {
        "task.decompose": _AUTO, "agent.dispatch": _AUTO, "workspace.create": _AUTO, "workspace.exec_allowlisted": _AUTO,
        "repository.write": _AUTO, "git.branch.create": _AUTO, "git.push": _ASK, "pull_request.create": _ASK,
        "pull_request.merge": _ASK, "release.create": _ASK, "deployment.staging": _ASK, "deployment.production": _ASK,
        "secrets.request_scoped": _ASK,
    },
}


class PolicyError(ValueError):
    pass


def preset_decisions(autonomy: str) -> dict[str, str]:
    """Starting decisions for a preset. Production is never above approval; policy changes are always denied."""
    if autonomy not in PRESETS:
        raise PolicyError(f"unknown autonomy level: {autonomy}")
    out = {cap: _AUTO for cap in READ_ONLY}
    out.update(PRESETS[autonomy])
    out["policy.modify"] = _DENY
    out["budget.increase"] = _DENY
    return out


def validate_policy(policy: dict) -> list[str]:
    errors = []
    if policy.get("scope") not in SCOPES:
        errors.append("scope must be one of " + ", ".join(SCOPES))
    if not policy.get("id") or not isinstance(policy.get("version"), int) or policy["version"] < 1:
        errors.append("id and a positive integer version are required")
    if "operating_mode" in policy and policy["operating_mode"] not in MODES:
        errors.append("unknown operating_mode")
    if "autonomy_level" in policy and policy["autonomy_level"] not in AUTONOMY:
        errors.append("unknown autonomy_level")
    for cap, decision in (policy.get("capabilities") or {}).items():
        if cap not in CAPABILITIES:
            errors.append(f"unknown capability: {cap}")
        if decision not in DECISIONS:
            errors.append(f"{cap}: decision must be deny, approval or allow")
    return errors


def _most_restrictive(decisions: Iterable[str]) -> str:
    return min(decisions, key=DECISIONS.index)


def evaluate(chain: list[dict], capability: str, *, actor: str = "agent") -> dict:
    """Effective decision for one capability across an ordered policy chain (organization first).

    A scope that does not mention a capability inherits; it never widens a parent's decision. Presets seed
    the decision for a scope that sets autonomy_level. Agent or model identity never implies permission.
    """
    if capability not in CAPABILITIES:
        raise PolicyError(f"unknown capability: {capability}")
    for policy in chain:
        problems = validate_policy(policy)
        if problems:
            raise PolicyError(f"{policy.get('id', '?')}: " + "; ".join(problems))
    scopes = [p["scope"] for p in chain]
    if scopes != sorted(scopes, key=SCOPES.index):
        raise PolicyError("policy chain must run organization -> project -> workflow -> task -> session")
    layers: list[tuple[str, str]] = []
    mode = None
    for policy in chain:
        mode = policy.get("operating_mode", mode)
        if "autonomy_level" in policy:
            layers.append((f"{policy['id']}@{policy['version']} preset", preset_decisions(policy["autonomy_level"])[capability]))
        explicit = (policy.get("capabilities") or {}).get(capability)
        if explicit:
            layers.append((f"{policy['id']}@{policy['version']}", explicit))
    reasons = []
    if capability in NEVER_SELF_AUTHORIZED and actor == "agent":
        decision, reasons = _DENY, ["never self-authorized by an agent"]
    elif mode == "monitoring" and capability in MONITORING_DENIED:
        decision, reasons = _DENY, ["monitoring mode cannot dispatch agents or mutate workspaces"]
    elif not layers:
        # Production and unknown grants are denied by default; everything else needs an explicit grant.
        decision, reasons = _DENY, ["no policy grants this capability (deny by default)"]
    else:
        decision = _most_restrictive(d for _, d in layers)
        reasons = [f"{name}: {d}" for name, d in layers]
    if capability == "deployment.production" and decision == _AUTO:
        decision, reasons = _ASK, reasons + ["production deployment is never fully automatic"]
    return {"capability": capability, "decision": decision, "mode": mode, "reasons": reasons,
            "policies": [f"{p['id']}@{p['version']}" for p in chain], "scope_chain": scopes}



def snapshot(chain: list[dict], capabilities: Iterable[str] = CAPABILITIES, *, actor: str = "agent") -> dict:
    """Immutable session snapshot: fully resolved decisions plus a digest that detects any later edit."""
    resolved = {cap: evaluate(chain, cap, actor=actor)["decision"] for cap in capabilities}
    body = {"policies": [f"{p['id']}@{p['version']}" for p in chain], "decisions": resolved,
            "operating_mode": next((p["operating_mode"] for p in reversed(chain) if "operating_mode" in p), None),
            "autonomy_level": next((p["autonomy_level"] for p in reversed(chain) if "autonomy_level" in p), None)}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return {**copy.deepcopy(body), "digest": digest}


def snapshot_intact(snap: dict) -> bool:
    body = {k: v for k, v in snap.items() if k != "digest"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest() == snap.get("digest")
