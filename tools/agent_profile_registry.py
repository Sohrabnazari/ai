#!/usr/bin/env python3
"""Versioned agent profile registry (milestone W2). Offline; no network, credential or model call.

A profile entry binds an agent definition (schemas/agent-definition.schema.json, files under
packs/agent-intelligence/agents/) to a version, a lifecycle status and a policy ceiling expressed in the
capability vocabulary of tools/platform_policy.py. Role is the stable identity. Provider and model names are
never part of it. The ceiling can only narrow what the autonomy policy chain grants; it never widens it.
See docs/agent-profiles-and-prompt-registry.md.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import agent_intelligence_contracts as aic
import platform_policy as pp

SCHEMA_VERSION = "1.0.0"
ROLES = ("coordinator", "architect", "analyst", "implementer", "test_engineer", "reviewer", "operations_monitor")
STATUSES = ("draft", "active", "deprecated")
ROOT = Path(__file__).resolve().parents[1]
_SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
_AGENT_ID = re.compile(r"^[a-z][a-z0-9-]{2,63}$")

# Capabilities that a profile ceiling must keep at "deny" whatever the definition says.
ALWAYS_DENIED = ("policy.modify", "budget.increase")
# External actions: denied when the definition says external_actions is "none", never "allow" when it says
# approval_required.
EXTERNAL = ("git.push", "pull_request.create", "pull_request.merge", "release.create",
            "deployment.staging", "deployment.production")
# Conservative assumption (documented): only a coordinator may dispatch other agents.
DISPATCH_ROLES = ("coordinator",)


def definition_digest(definition: dict) -> str:
    return aic.sha256_text(aic.canonical(definition))


def _ceiling_errors(label: str, ceiling: Any, definition: dict | None) -> list[str]:
    if not isinstance(ceiling, dict):
        return [f"{label}: capability_ceiling must be an object"]
    errors = []
    for cap, decision in ceiling.items():
        if cap not in pp.CAPABILITIES:
            errors.append(f"{label}: unknown capability {cap!r}")
        if decision not in pp.DECISIONS:
            errors.append(f"{label}: {cap} decision must be deny, approval or allow")
    for cap in ALWAYS_DENIED:
        if ceiling.get(cap, "deny") != "deny":
            errors.append(f"{label}: {cap} must be deny")
    if ceiling.get("deployment.production", "deny") == "allow":
        errors.append(f"{label}: deployment.production can never be allow")
    if definition is None:
        return errors
    perm = definition.get("permissions", {})
    fs_mode = perm.get("filesystem", {}).get("mode")
    git = perm.get("git", {})

    def need_deny(cap: str, why: str) -> None:
        if ceiling.get(cap, "deny") != "deny":
            errors.append(f"{label}: {cap} must be deny because {why}")

    if fs_mode != "scoped_write":
        need_deny("repository.write", f"the definition filesystem mode is {fs_mode}")
    if git.get("mode") != "branch_write":
        need_deny("git.branch.create", f"the definition git mode is {git.get('mode')}")
    if git.get("push") is not True:
        need_deny("git.push", "the definition does not allow push")
    if git.get("merge") is not True:
        need_deny("pull_request.merge", "the definition does not allow merge")
    if perm.get("secrets", {}).get("access") != "explicit_grant":
        need_deny("secrets.request_scoped", "the definition grants no secret access")
    if perm.get("external_actions") == "none":
        for cap in EXTERNAL:
            need_deny(cap, "the definition permits no external action")
    elif perm.get("external_actions") == "approval_required":
        for cap in EXTERNAL:
            if ceiling.get(cap) == "allow":
                errors.append(f"{label}: {cap} cannot be allow when the definition requires approval")
    if definition.get("role") not in DISPATCH_ROLES:
        need_deny("agent.dispatch", f"role {definition.get('role')} may not dispatch agents")
    return errors


def _vtuple(version: str) -> tuple[int, ...]:
    return tuple(int(p) for p in version.split("."))


def _load_definition(entry: dict, root: Path, definitions: dict[str, dict] | None, label: str, errors: list[str]) -> dict | None:
    ref = entry.get("definition_ref")
    if not isinstance(ref, str) or not ref or ref.startswith("/") or ".." in Path(ref).parts:
        errors.append(f"{label}: definition_ref must be a relative path inside the repository")
        return None
    if definitions is not None and ref in definitions:
        return definitions[ref]
    try:
        return json.loads((root / ref).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        errors.append(f"{label}: cannot read definition {ref}: {error}")
        return None


def check_profile_registry(registry: dict, *, root: Path | None = None, definitions: dict[str, dict] | None = None) -> list[str]:
    """Return a list of errors; empty means valid.

    Definitions are read from `definition_ref` under `root` (default: the repository), or taken from the
    `definitions` mapping of ref -> document, which lets tests supply modified copies.
    """
    root = root or ROOT
    errors: list[str] = []
    if registry.get("schema_version") != SCHEMA_VERSION:
        errors.append("unsupported schema_version")
    profiles = registry.get("profiles")
    if not isinstance(profiles, list) or not profiles:
        return errors + ["profiles must be a non-empty array"]
    seen: set[tuple[str, str]] = set()
    by_agent: dict[str, list[dict]] = {}
    for index, entry in enumerate(profiles):
        label = f"profiles[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{label} must be an object")
            continue
        agent_id, version = entry.get("agent_id"), entry.get("version")
        label = f"{agent_id}@{version}"
        if not isinstance(agent_id, str) or not _AGENT_ID.match(agent_id):
            errors.append(f"{label}: invalid agent_id")
            continue
        if not isinstance(version, str) or not _SEMVER.match(version):
            errors.append(f"{label}: version must be X.Y.Z")
            continue
        if (agent_id, version) in seen:
            errors.append(f"{label}: duplicate agent_id and version")
        seen.add((agent_id, version))
        by_agent.setdefault(agent_id, []).append(entry)
        if entry.get("status") not in STATUSES:
            errors.append(f"{label}: status must be one of {', '.join(STATUSES)}")
        if entry.get("role") not in ROLES:
            errors.append(f"{label}: unknown role {entry.get('role')!r}")
        for field in ("agent_id", "role"):
            if aic.names_provider(str(entry.get(field, ""))):
                errors.append(f"{label}: {field} names a provider or model; identity must stay provider-independent")
        extra = set(entry) - {"agent_id", "version", "status", "role", "definition_ref", "definition_sha256",
                              "supersedes", "policy"}
        if extra:
            errors.append(f"{label}: unknown fields {sorted(extra)} (provider and model selection do not belong in a profile)")
        definition = _load_definition(entry, root, definitions, label, errors)
        if definition is not None:
            if definition.get("id") != agent_id or definition.get("version") != version:
                errors.append(f"{label}: definition id/version is {definition.get('id')}@{definition.get('version')}")
            if definition.get("role") != entry.get("role"):
                errors.append(f"{label}: role differs from the definition role {definition.get('role')!r}")
            if entry.get("definition_sha256") != definition_digest(definition):
                errors.append(f"{label}: definition_sha256 does not match the definition content")
            for provider in definition.get("runtime", {}).get("providers", []):
                if provider not in aic.PROVIDERS:
                    errors.append(f"{label}: unknown provider {provider!r} in definition")
        policy = entry.get("policy")
        if not isinstance(policy, dict) or set(policy) != {"capability_ceiling"}:
            errors.append(f"{label}: policy must be exactly {{capability_ceiling}}")
        else:
            errors.extend(_ceiling_errors(label, policy["capability_ceiling"], definition))
    for agent_id, entries in by_agent.items():
        active = sorted(e["version"] for e in entries if e.get("status") == "active")
        if len(active) > 1:
            errors.append(f"{agent_id}: more than one active version {active}")
        versions = {e["version"] for e in entries}
        for entry in entries:
            sup = entry.get("supersedes")
            if sup is None:
                continue
            if sup not in versions:
                errors.append(f"{agent_id}@{entry['version']}: supersedes unknown version {sup}")
            elif _vtuple(sup) >= _vtuple(entry["version"]):
                errors.append(f"{agent_id}@{entry['version']}: supersedes a version that is not older")
            else:
                old = next(e for e in entries if e["version"] == sup)
                if entry.get("status") == "active" and old.get("status") != "deprecated":
                    errors.append(f"{agent_id}@{sup}: superseded by active {entry['version']} so it must be deprecated")
                if entry.get("status") == "draft" and old.get("status") == "deprecated":
                    errors.append(f"{agent_id}@{sup}: deprecated while its successor {entry['version']} is only a draft")
    return errors


def effective_decision(entry: dict, chain: list[dict], capability: str, *, actor: str = "agent") -> dict:
    """Decision for one capability: the autonomy chain result narrowed by the profile ceiling.

    A capability the ceiling does not list is denied. The ceiling never widens the chain.
    """
    base = pp.evaluate(chain, capability, actor=actor)
    ceiling = entry["policy"]["capability_ceiling"].get(capability, "deny")
    decision = min((base["decision"], ceiling), key=pp.DECISIONS.index)
    if entry.get("status") != "active":
        decision = "deny"  # draft and deprecated profiles never grant anything
    return {**base, "decision": decision, "profile": f"{entry['agent_id']}@{entry['version']}",
            "profile_ceiling": ceiling, "chain_decision": base["decision"]}


def active_profile(registry: dict, agent_id: str) -> dict | None:
    found = [e for e in registry["profiles"] if e["agent_id"] == agent_id and e["status"] == "active"]
    return found[0] if len(found) == 1 else None


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "registry/agent-profiles.example.json")
    problems = check_profile_registry(json.loads(Path(path).read_text(encoding="utf-8")))
    print("\n".join(problems) or "valid")
    raise SystemExit(1 if problems else 0)
