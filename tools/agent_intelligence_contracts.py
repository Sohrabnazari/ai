#!/usr/bin/env python3
"""Agent Intelligence contracts (milestones W4, W5, W6). Pure stdlib; offline; no network, no credentials.

W4 compile_context: scope-safe, budgeted, deterministic context package with content hashes.
W5 check_workflow_catalog: provider-neutral workflow DAGs whose capabilities resolve in the W6 registry.
W6 lookup / check_compat_registry: provider CLI version and capability matrix; unverified means unsupported.

See docs/agent-intelligence-contracts.md. Nothing here probes a provider, calls a model or reads a secret.
"""
from __future__ import annotations

import hashlib
import json
import math
import operator
import re
from typing import Any

SCHEMA_VERSION = "1.0.0"
COMPILER_VERSION = "0.1.0"

SCOPES = ("global", "project", "private")
SENSITIVITIES = ("public", "internal", "confidential", "restricted", "secret")
CANDIDATE_TRUST = ("untrusted", "reviewed", "verified", "quarantined")
PACKAGE_TRUST = ("untrusted", "reviewed", "verified")
OMISSION_REASONS = ("out_of_scope", "other_project", "secret", "quarantined", "duplicate", "budget")

WORKFLOW_KINDS = ("research", "plan", "implement", "review", "verify", "handover", "memory_proposal")
# Same action vocabulary as schemas/agent-workflow.schema.json, so step actions stay one shared enum.
WORKFLOW_ACTIONS = ("intake", "explore", "plan", "implement", "verify", "review", "handoff", "observe")

PROVIDERS = ("claude", "codex", "cursor", "gemini", "grok")
EVIDENCE_LEVELS = ("documented", "observed", "unverified")
SUPPORT_STATES = ("supported", "unsupported")

_SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
_ID = re.compile(r"^[a-z][a-z0-9-]{2,63}$")
_CAPABILITY = re.compile(r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+$")
_OUTPUT = re.compile(r"^[a-z][a-z0-9_-]{1,63}$")
_SHA256 = re.compile(r"^[a-f0-9]{64}$")

_SOURCE_ID = re.compile(r"^[A-Za-z0-9._:/-]{1,128}$")

# Neutral fields must not name a provider or model family, in any spelling, or carry a provider command.
# Matching is by substring after removing separators, so "Claude_Code" and "ClaudeCode" both match. Fail closed.
_PROVIDER_TERMS = ("claude", "claudecode", "codex", "cursor", "gemini", "grok", "opencode", "chatgpt",
                   "copilot", "aider", "opus", "sonnet", "haiku", "gpt", "anthropic", "openai")
_COMMAND_SHAPE = re.compile(
    r"`|\$\s|(^|\s)/[a-z][\w-]*|(^|\s)--?[a-z][\w-]*|\b(npm|npx|pip|python3?|git|curl|bash)\s",
    re.IGNORECASE,
)


# --- shared helpers ---------------------------------------------------------------------------

def canonical(obj: Any) -> str:
    """Stable JSON: sorted keys, no whitespace, UTF-8 kept."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and value.strip() != ""


def _require_valid(errors: list[str], label: str) -> None:
    if errors:
        raise ValueError(f"{label}: " + "; ".join(errors))


# --- W4: scope-safe context compiler ----------------------------------------------------------

def estimate_tokens(text: str) -> int:
    """Deterministic fallback estimate (about four characters per token). Sources may pass token_estimate."""
    return max(1, math.ceil(len(text) / 4))


def _tokens(candidate: dict) -> int:
    """A source may not claim fewer tokens than its content length implies."""
    return max(candidate.get("token_estimate", 0), estimate_tokens(candidate["content"]))


def _omission(candidate: dict, reason: str) -> dict:
    """Secret and quarantined ids are reported only as a hash, so the report cannot leak them."""
    if reason in ("secret", "quarantined"):
        return {"source_id": "redacted-" + sha256_text(candidate["source_id"])[:16], "reason": reason}
    return {"source_id": candidate["source_id"], "reason": reason}


def _check_task(task: dict) -> None:
    if not isinstance(task, dict):
        raise ValueError("task must be an object")
    for key in ("task_ref", "project_id", "agent_id"):
        if not _nonempty_str(task.get(key)):
            raise ValueError(f"task.{key} is required")
    scopes = task.get("allowed_scopes")
    if not isinstance(scopes, list) or not scopes:
        raise ValueError("task.allowed_scopes must be a non-empty list")
    unknown = sorted(set(scopes) - set(SCOPES))
    if unknown:
        raise ValueError(f"unknown task scope: {unknown}")


def _check_candidate(candidate: dict) -> None:
    if not isinstance(candidate, dict):
        raise ValueError("candidate must be an object")
    if not _nonempty_str(candidate.get("revision")):
        raise ValueError("candidate.revision is required")
    source_id = candidate.get("source_id")
    if not isinstance(source_id, str) or not _SOURCE_ID.match(source_id):
        raise ValueError(f"source_id must match [A-Za-z0-9._:/-]{{1,128}}: {source_id!r}")
    if candidate.get("scope") not in SCOPES:
        raise ValueError(f"unknown candidate scope: {candidate.get('scope')!r}")
    if candidate.get("sensitivity") not in SENSITIVITIES:
        raise ValueError(f"unknown sensitivity: {candidate.get('sensitivity')!r}")
    if candidate.get("trust") not in CANDIDATE_TRUST:
        raise ValueError(f"unknown trust state: {candidate.get('trust')!r}")
    if not isinstance(candidate.get("content"), str):
        raise ValueError(f"candidate {candidate.get('source_id')} content must be a string")
    if not _is_int(candidate.get("priority")):
        raise ValueError(f"candidate {candidate.get('source_id')} priority must be an integer")
    project_id = candidate.get("project_id")
    if project_id is not None and not _nonempty_str(project_id):
        raise ValueError(f"candidate {candidate['source_id']} project_id must be null or a string")
    if "token_estimate" in candidate and (not _is_int(candidate["token_estimate"]) or candidate["token_estimate"] < 0):
        raise ValueError(f"candidate {candidate['source_id']} token_estimate must be a non-negative integer")


def _exclusion_reason(candidate: dict, allowed: set[str], project: str) -> str | None:
    """Order matters: a secret or quarantined source is never included, whatever its scope."""
    if candidate["sensitivity"] == "secret":
        return "secret"
    if candidate["trust"] == "quarantined":
        return "quarantined"
    project_id = candidate.get("project_id")
    if candidate["scope"] == "project" and project_id != project:
        return "other_project"
    if project_id is not None and project_id != project:
        return "other_project"
    if candidate["scope"] not in allowed:
        return "out_of_scope"
    return None


def _package_hash(package: dict, content_map: dict) -> str:
    return sha256_text(canonical({"package": package, "content_sha256": content_map}))


def compile_context(task: dict, candidates: list[dict], *, budget_tokens: int, created_at: str) -> dict:
    """Compile a context package for one task. Output depends only on the inputs, not their order.

    Steps: drop secret and quarantined sources; drop sources from another project; drop sources whose scope
    the task does not allow; drop duplicate content; then fill the token budget by priority (highest first,
    ties broken by source_id), skipping any source that does not fit. Every drop is reported in omissions.
    """
    _check_task(task)
    if not _is_int(budget_tokens) or budget_tokens < 1:
        raise ValueError("budget_tokens must be a positive integer")
    if not _nonempty_str(created_at):
        raise ValueError("created_at is required so the output is reproducible")

    allowed = set(task["allowed_scopes"])
    project = task["project_id"]
    omissions: list[dict] = []
    eligible: list[dict] = []
    seen_ids: set[str] = set()
    for candidate in candidates:
        _check_candidate(candidate)
        source_id = candidate["source_id"]
        if source_id in seen_ids:
            raise ValueError(f"duplicate source_id: {source_id}")
        seen_ids.add(source_id)
        reason = _exclusion_reason(candidate, allowed, project)
        if reason:
            omissions.append(_omission(candidate, reason))
        else:
            eligible.append(candidate)

    eligible.sort(key=lambda c: (-c["priority"], c["source_id"]))
    items: list[dict] = []
    content_map: dict[str, str] = {}
    seen_digests: set[str] = set()
    used = 0
    for candidate in eligible:
        source_id = candidate["source_id"]
        digest = sha256_text(candidate["content"])
        if digest in seen_digests:
            omissions.append({"source_id": source_id, "reason": "duplicate"})
            continue
        tokens = _tokens(candidate)
        if used + tokens > budget_tokens:
            omissions.append({"source_id": source_id, "reason": "budget"})
            continue
        used += tokens
        seen_digests.add(digest)
        content_map[source_id] = digest
        items.append({
            "source_id": source_id,
            "scope": candidate["scope"],
            "trust": candidate["trust"],
            "revision": candidate["revision"],
            "reason": "in scope and within budget",
        })

    omissions.sort(key=lambda o: (o["source_id"], o["reason"]))
    scopes = sorted(allowed)
    package_key = canonical({
        "task_ref": task["task_ref"], "project_id": project, "agent_id": task["agent_id"],
        "scopes": scopes, "budget_tokens": budget_tokens,
        "items": [[item["source_id"], content_map[item["source_id"]]] for item in items],
    })
    package = {
        "schema_version": SCHEMA_VERSION,
        "package_id": "ctx-" + sha256_text(package_key)[:16],
        "project_id": project,
        "agent_id": task["agent_id"],
        "task_ref": task["task_ref"],
        "scopes": scopes,
        "compiler_version": COMPILER_VERSION,
        "created_at": created_at,
        "budget": {"unit": "tokens", "limit": budget_tokens, "used": used},
        "items": items,
        "omissions": omissions,
        "conflicts": [],
    }
    return {
        "schema_version": SCHEMA_VERSION,
        "package": package,
        "content_sha256": content_map,
        "package_sha256": _package_hash(package, content_map),
    }


def check_compile_result(result: dict) -> list[str]:
    """Invariant check on a compile result. Returns error strings; an empty list means valid."""
    errors: list[str] = []
    if not isinstance(result, dict) or result.get("schema_version") != SCHEMA_VERSION:
        return ["unsupported or missing schema_version"]
    package = result.get("package")
    if not isinstance(package, dict):
        return ["package is missing"]
    content_map = result.get("content_sha256")
    if not isinstance(content_map, dict):
        return ["content_sha256 map is missing"]
    scopes = package.get("scopes")
    if not isinstance(scopes, list) or not scopes or not set(scopes) <= set(SCOPES):
        errors.append("package scopes are invalid")
        scopes = []
    budget = package.get("budget", {})
    if budget.get("unit") != "tokens" or not _is_int(budget.get("used")) or not _is_int(budget.get("limit")):
        errors.append("budget is malformed")
    elif not 0 <= budget["used"] <= budget["limit"]:
        errors.append("budget used exceeds limit")
    items = package.get("items", [])
    omissions = package.get("omissions", [])
    item_ids = [item.get("source_id") for item in items]
    if len(item_ids) != len(set(item_ids)):
        errors.append("an item appears twice")
    for item in items:
        if item.get("scope") not in scopes:
            errors.append(f"item scope is not authorized by the package: {item.get('source_id')}")
        if item.get("trust") not in PACKAGE_TRUST:
            errors.append(f"item trust is invalid: {item.get('source_id')}")
    for omission in omissions:
        if omission.get("reason") not in OMISSION_REASONS:
            errors.append(f"unknown omission reason: {omission.get('source_id')}")
    overlap = set(item_ids) & {o.get("source_id") for o in omissions}
    if overlap:
        errors.append(f"source both included and omitted: {sorted(overlap)}")
    if set(item_ids) != set(content_map):
        errors.append("content_sha256 keys must match included items")
    if any(not isinstance(v, str) or not _SHA256.match(v) for v in content_map.values()):
        errors.append("content hash is malformed")
    if result.get("package_sha256") != _package_hash(package, content_map):
        errors.append("package_sha256 does not match the package")
    return errors


# --- W5: provider-neutral workflow catalog ----------------------------------------------------

def names_provider(text: str) -> bool:
    """True when the text contains a provider or model-family term after separators are removed."""
    normalized = re.sub(r"[\s_-]", "", text.lower())
    return any(term in normalized for term in _PROVIDER_TERMS)


def _neutral_text_errors(label: str, text: Any, *, command_check: bool = True) -> list[str]:
    if not _nonempty_str(text):
        return [f"{label} must be non-empty text"]
    errors = []
    if names_provider(text):
        errors.append(f"{label} names a provider: {text!r}")
    if command_check and _COMMAND_SHAPE.search(text):
        errors.append(f"{label} carries a provider-specific command shape: {text!r}")
    return errors


def _capability_errors(label: str, capability: Any) -> list[str]:
    if not isinstance(capability, str) or not _CAPABILITY.match(capability):
        return [f"{label} is not a dotted capability id: {capability!r}"]
    if names_provider(capability):
        return [f"{label} names a provider: {capability!r}"]
    return []


def topological_order(steps: list[dict]) -> list[str]:
    """Step ids in dependency order. Raises ValueError on an unknown dependency or a cycle."""
    ids = [s["id"] for s in steps]
    known = set(ids)
    for step in steps:
        for dep in step.get("depends_on", []):
            if dep not in known:
                raise ValueError(f"step {step['id']} depends on unknown step {dep}")
            if dep == step["id"]:
                raise ValueError(f"step {step['id']} depends on itself")
    remaining = {s["id"]: set(s.get("depends_on", [])) for s in steps}
    order: list[str] = []
    while remaining:
        ready = sorted(sid for sid, deps in remaining.items() if not deps)
        if not ready:
            raise ValueError(f"dependency cycle among steps: {sorted(remaining)}")
        for sid in ready:
            order.append(sid)
            del remaining[sid]
        for deps in remaining.values():
            deps.difference_update(ready)
    return order


def _is_evidenced(record: dict) -> bool:
    return (record.get("support") == "supported" and record.get("evidence_level") in ("documented", "observed")
            and _nonempty_str(record.get("evidence_ref")))


RESOLUTIONS = ("supported", "recorded")


def resolve_capability(registry: dict, capability: str, resolution: str = "supported") -> list[dict]:
    """Provider entries that resolve a capability.

    resolution="supported" (default): only records marked supported with documented or observed evidence.
    resolution="recorded": any record, whatever its support state. Use it for vocabulary checks only.
    """
    if resolution not in RESOLUTIONS:
        raise ValueError(f"resolution must be one of {RESOLUTIONS}")
    found = []
    for entry in registry.get("providers", []):
        for record in entry.get("capabilities", []):
            if record.get("capability") != capability:
                continue
            if resolution == "recorded" or _is_evidenced(record):
                found.append({"provider": entry.get("provider"), "version_range": entry.get("version_range")})
    return found


def check_workflow_catalog(catalog: dict, compat: dict | None = None, resolution: str = "supported") -> list[str]:
    """Return error strings for a workflow catalog. Empty list means valid.

    With a compatibility registry, every declared capability must resolve to at least one provider entry
    under the given resolution (see resolve_capability). The default demands supported, evidenced entries.
    """
    errors: list[str] = []
    if not isinstance(catalog, dict) or catalog.get("schema_version") != SCHEMA_VERSION:
        return ["unsupported or missing schema_version"]
    if not _nonempty_str(catalog.get("catalog_id")) or not _SEMVER.match(str(catalog.get("version", ""))):
        errors.append("catalog_id and semantic version are required")
    elif names_provider(catalog["catalog_id"]):
        errors.append("catalog_id names a provider")
    capabilities = catalog.get("capabilities")
    if not isinstance(capabilities, list) or not capabilities:
        return errors + ["capabilities must be a non-empty list"]
    if len(capabilities) != len(set(capabilities)):
        errors.append("catalog capabilities must be unique")
    for capability in capabilities:
        errors += _capability_errors("catalog capability", capability)
    declared = set(capabilities)
    if compat is not None:
        for capability in capabilities:
            if not resolve_capability(compat, capability, resolution):
                errors.append(f"capability does not resolve ({resolution}) to any provider entry: {capability}")

    workflows = catalog.get("workflows")
    if not isinstance(workflows, list) or not workflows:
        return errors + ["workflows must be a non-empty list"]
    workflow_ids: set[str] = set()
    for workflow in workflows:
        wid = workflow.get("id")
        label = f"workflow {wid}"
        if not isinstance(wid, str) or not _ID.match(wid):
            errors.append(f"invalid workflow id: {wid!r}")
            continue
        if wid in workflow_ids:
            errors.append(f"duplicate workflow id: {wid}")
        workflow_ids.add(wid)
        if workflow.get("kind") not in WORKFLOW_KINDS:
            errors.append(f"{label} has an unknown kind")
        if not _SEMVER.match(str(workflow.get("version", ""))):
            errors.append(f"{label} version must be semantic")
        errors += _neutral_text_errors(f"{label} purpose", workflow.get("purpose"))
        errors += _neutral_text_errors(f"{label} id", wid, command_check=False)
        required = workflow.get("required_capabilities", [])
        for capability in required:
            errors += _capability_errors(f"{label} capability", capability)
            if capability not in declared:
                errors.append(f"{label} uses undeclared capability: {capability}")
        steps = workflow.get("steps")
        if not isinstance(steps, list) or not steps:
            errors.append(f"{label} needs at least one step")
            continue
        step_ids = [s.get("id") for s in steps]
        if len(step_ids) != len(set(step_ids)):
            errors.append(f"{label} has duplicate step ids")
        for step in steps:
            slabel = f"{label} step {step.get('id')}"
            if not isinstance(step.get("id"), str) or not _ID.match(step["id"].replace("_", "-")):
                errors.append(f"{slabel} has an invalid id")
            if step.get("action") not in WORKFLOW_ACTIONS:
                errors.append(f"{slabel} has an unknown action")
            errors += _neutral_text_errors(f"{slabel} description", step.get("description"))
            errors += _neutral_text_errors(f"{slabel} id", step.get("id"), command_check=False)
            for capability in step.get("required_capabilities", []):
                errors += _capability_errors(f"{slabel} capability", capability)
                if capability not in required:
                    errors.append(f"{slabel} uses a capability the workflow does not declare: {capability}")
            for output in step.get("outputs", []):
                if not isinstance(output, str) or not _OUTPUT.match(output):
                    errors.append(f"{slabel} output name is invalid: {output!r}")
                elif names_provider(output):
                    errors.append(f"{slabel} output names a provider: {output!r}")
        try:
            topological_order(steps)
        except (ValueError, KeyError, TypeError) as error:
            errors.append(f"{label}: {error}")
    return errors


def require_valid_catalog(catalog: dict, compat: dict | None = None, resolution: str = "supported") -> dict[str, list[str]]:
    """Like check_workflow_catalog, but raises ValueError and returns the dependency order per workflow."""
    _require_valid(check_workflow_catalog(catalog, compat, resolution), "workflow catalog invalid")
    return {w["id"]: topological_order(w["steps"]) for w in catalog["workflows"]}


# --- W6: provider compatibility and version registry ------------------------------------------

_RANGE_TERM = re.compile(r"^(>=|<=|==|>|<)?([0-9]+)\.([0-9]+)\.([0-9]+)$")
_OPERATORS = {">=": operator.ge, "<=": operator.le, "==": operator.eq, ">": operator.gt, "<": operator.lt}


def parse_version(text: str) -> tuple[int, int, int]:
    """Plain ASCII X.Y.Z only. Whitespace, pre-release or build suffixes and non-ASCII digits are rejected."""
    if not isinstance(text, str):
        raise ValueError("version must be a string")
    match = re.fullmatch(r"([0-9]+)\.([0-9]+)\.([0-9]+)", text)
    if not match:
        raise ValueError(f"version must be X.Y.Z: {text!r}")
    return int(match.group(1)), int(match.group(2)), int(match.group(3))


def parse_range(text: str) -> list[tuple[str, tuple[int, int, int]]]:
    """Comma-separated comparators, e.g. '>=1.2.0,<2.0.0'. A bare version means exact match."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("version range must be non-empty text")
    terms = []
    for raw in text.split(","):
        match = _RANGE_TERM.match(raw.strip())
        if not match:
            raise ValueError(f"invalid version range term: {raw.strip()!r}")
        terms.append((match.group(1) or "==", (int(match.group(2)), int(match.group(3)), int(match.group(4)))))
    return terms


def version_in_range(version: str, range_text: str) -> bool:
    current = parse_version(version)
    return all(_OPERATORS[op](current, bound) for op, bound in parse_range(range_text))


def ranges_overlap(first: str, second: str) -> bool:
    """True when some version satisfies both ranges. Intersect the comparators and test the bounds."""
    lower = upper = None  # (value, inclusive)
    for op, bound in parse_range(first) + parse_range(second):
        if op in (">=", ">", "=="):
            candidate = (bound, op != ">")
            if lower is None or candidate[0] > lower[0] or (candidate[0] == lower[0] and not candidate[1]):
                lower = candidate
        if op in ("<=", "<", "=="):
            candidate = (bound, op != "<")
            if upper is None or candidate[0] < upper[0] or (candidate[0] == upper[0] and not candidate[1]):
                upper = candidate
    if lower is None or upper is None:
        return True
    if lower[0] != upper[0]:
        return lower[0] < upper[0]
    return lower[1] and upper[1]


def make_capability(capability: str, *, support: str, evidence_level: str, evidence_ref: str | None = None) -> dict:
    """Build one capability record. Refuses 'supported' without documented or observed evidence and a reference."""
    errors = _capability_errors("capability", capability)
    if support not in SUPPORT_STATES:
        errors.append(f"unknown support state: {support!r}")
    if evidence_level not in EVIDENCE_LEVELS:
        errors.append(f"unknown evidence level: {evidence_level!r}")
    if support == "supported":
        if evidence_level not in ("documented", "observed"):
            errors.append("cannot mark supported on unverified evidence")
        if not _nonempty_str(evidence_ref):
            errors.append("cannot mark supported without an evidence reference")
    _require_valid(errors, "capability record refused")
    return {"capability": capability, "support": support, "evidence_level": evidence_level,
            "evidence_ref": evidence_ref}


def check_compat_registry(registry: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(registry, dict) or registry.get("schema_version") != SCHEMA_VERSION:
        return ["unsupported or missing schema_version"]
    providers = registry.get("providers")
    if not isinstance(providers, list) or not providers:
        return ["providers must be a non-empty list"]
    for i, first in enumerate(providers):
        for second in providers[i + 1:]:
            if first.get("provider") != second.get("provider"):
                continue
            try:
                if ranges_overlap(first["version_range"], second["version_range"]):
                    errors.append(f"{first.get('provider')}: overlapping version ranges "
                                  f"{first['version_range']!r} and {second['version_range']!r}")
            except (ValueError, KeyError, TypeError):
                pass  # malformed ranges are reported by the per-entry check below
    for entry in providers:
        provider = entry.get("provider")
        if provider not in PROVIDERS:
            errors.append(f"provider is not in the allowed set: {provider!r}")
        try:
            parse_range(entry.get("version_range"))
        except ValueError as error:
            errors.append(f"{provider}: {error}")
        records = entry.get("capabilities")
        if not isinstance(records, list):
            errors.append(f"{provider}: capabilities must be a list")
            continue
        names = [r.get("capability") for r in records]
        if len(names) != len(set(names)):
            errors.append(f"{provider}: duplicate capability record")
        for record in records:
            name = record.get("capability")
            errors += _capability_errors(f"{provider} capability", name)
            support = record.get("support")
            level = record.get("evidence_level")
            ref = record.get("evidence_ref")
            if support not in SUPPORT_STATES:
                errors.append(f"{provider} {name}: unknown support state")
            if level not in EVIDENCE_LEVELS:
                errors.append(f"{provider} {name}: unknown evidence level")
            if ref is not None and not _nonempty_str(ref):
                errors.append(f"{provider} {name}: evidence_ref must be null or text")
            if support == "supported":
                if level not in ("documented", "observed"):
                    errors.append(f"{provider} {name}: unverified capability cannot be supported")
                if not _nonempty_str(ref):
                    errors.append(f"{provider} {name}: supported without evidence reference")
    return errors


def lookup(registry: dict, provider: str, version: str, capability: str) -> dict:
    """Is the capability supported for this provider CLI version? Unverified and unknown mean unsupported."""
    result = {"provider": provider, "version": version, "capability": capability, "supported": False,
              "evidence_level": None, "evidence_ref": None, "reason": ""}
    if provider not in PROVIDERS:
        result["reason"] = "unknown provider"
        return result
    try:
        parse_version(version)
    except ValueError:
        result["reason"] = "version is not plain X.Y.Z (pre-release or malformed); treated as unsupported"
        return result
    matches = [e for e in registry.get("providers", [])
               if e.get("provider") == provider and version_in_range(version, e["version_range"])]
    if not matches:
        result["reason"] = "no registry entry covers this version"
        return result
    if len(matches) > 1:
        result["reason"] = "ambiguous: more than one entry covers this version"
        return result
    record = next((r for r in matches[0].get("capabilities", []) if r.get("capability") == capability), None)
    if record is None:
        result["reason"] = "capability not recorded for this provider"
        return result
    result["evidence_level"] = record.get("evidence_level")
    result["evidence_ref"] = record.get("evidence_ref")
    if record.get("evidence_level") not in ("documented", "observed"):
        result["reason"] = "unverified or unknown evidence treated as unsupported"
        return result
    if record.get("support") != "supported":
        result["reason"] = "recorded as unsupported"
        return result
    if not _nonempty_str(record.get("evidence_ref")):
        result["reason"] = "supported claim without an evidence reference refused"
        return result
    result["supported"] = True
    result["reason"] = "supported with evidence"
    return result
