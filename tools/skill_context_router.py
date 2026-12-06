#!/usr/bin/env python3
"""R21 skill retrieval and scope-safe context routing. Pure stdlib; offline; no model call, no network.

Pipeline (all deterministic, order of input does not matter):
  1. safety filter   : secret, quarantined, other-project and out-of-scope sources are dropped first and reported.
  2. retrieval       : keyword overlap between the task terms and each remaining source (integer score).
  3. compilation     : the selected sources go through the W4 compiler (tools/agent_intelligence_contracts.py),
                       which enforces scope again, de-duplicates and fills the token budget.
  4. measurement     : every omission is reported with its reason and token size; the compiled context gets a
                       stable SHA-256 so a run can be reproduced and compared from the same inputs.

Reused, not copied: scope rules, token estimate, budget fill and omission redaction come from W4
`compile_context`. Skill content is never copied into the result; only hashes and provenance are.
See docs/r21-c16-context-routing-benchmark.md.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FIXTURE = ROOT / "registry" / "skill-context-routing.example.json"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault(name, module)
    spec.loader.exec_module(module)
    return module


_aic = _load("agent_intelligence_contracts", ROOT / "tools" / "agent_intelligence_contracts.py")

SCHEMA_VERSION = "1.0.0"
ROUTER_VERSION = "0.1.0"
KINDS = ("skill", "file")
RETRIEVAL_OMISSIONS = ("not_relevant", "top_k")
OMISSION_REASONS = tuple(_aic.OMISSION_REASONS) + RETRIEVAL_OMISSIONS
_WORD = re.compile(r"[a-z0-9]+")
_PRIORITY_SPAN = 1_000_000


class RoutingError(ValueError):
    """Invalid request or candidate. An unsafe or over-budget source is an omission, never an exception."""


def terms(text: str) -> list[str]:
    """Lowercase alphanumeric words, de-duplicated, sorted. Deterministic."""
    return sorted(set(_WORD.findall(text.lower())))


def _check_request(request: dict) -> None:
    if not isinstance(request, dict):
        raise RoutingError("request must be an object")
    for key in ("task_ref", "project_id", "agent_id", "query"):
        if not _aic._nonempty_str(request.get(key)):
            raise RoutingError(f"request.{key} is required")
    for key in ("budget_tokens", "top_k"):
        if not _aic._is_int(request.get(key)) or request[key] < 1:
            raise RoutingError(f"request.{key} must be a positive integer")
    if not _aic._nonempty_str(request.get("created_at")):
        raise RoutingError("request.created_at is required so the output is reproducible")
    scopes = request.get("allowed_scopes")
    if not isinstance(scopes, list) or not scopes or not all(isinstance(x, str) for x in scopes):
        raise RoutingError("request.allowed_scopes must be a non-empty list of strings")
    if not terms(request["query"]):
        raise RoutingError("request.query has no searchable terms")


def _check_candidate(candidate: dict) -> None:
    try:
        _aic._check_candidate(candidate)
    except ValueError as exc:
        raise RoutingError(str(exc)) from exc
    if candidate.get("kind") not in KINDS:
        raise RoutingError(f"candidate {candidate.get('source_id')} kind must be one of {KINDS}")
    if not isinstance(candidate.get("description", ""), str):
        raise RoutingError(f"candidate {candidate['source_id']} description must be a string")
    keywords = candidate.get("keywords")
    if not isinstance(keywords, list) or not all(_aic._nonempty_str(k) for k in keywords):
        raise RoutingError(f"candidate {candidate['source_id']} keywords must be a list of strings")
    if not 0 <= candidate["priority"] < _PRIORITY_SPAN:
        raise RoutingError(f"candidate {candidate['source_id']} priority must be in 0..{_PRIORITY_SPAN - 1}")


def retrieve(query: str, candidates: list[dict]) -> dict[str, dict]:
    """Integer relevance per source: the number of query terms found in its keywords, id and description."""
    wanted = set(terms(query))
    scores = {}
    for candidate in candidates:
        haystack: set[str] = set()
        for text in list(candidate["keywords"]) + [candidate["source_id"], candidate.get("description", "")]:
            haystack.update(terms(text))
        matched = sorted(wanted & haystack)
        scores[candidate["source_id"]] = {"score": len(matched), "matched_terms": matched}
    return scores


def _omission(candidate: dict, reason: str) -> dict:
    entry = _aic._omission(candidate, reason)
    entry["tokens"] = _aic._tokens(candidate)
    entry["kind"] = candidate["kind"]
    return entry


def route_context(request: dict, candidates: list[dict]) -> dict:
    """Retrieve and compile scoped context for one request. Returns the full measurable result."""
    _check_request(request)
    if not isinstance(candidates, list):
        raise RoutingError("candidates must be a list")
    seen = set()
    for candidate in candidates:
        _check_candidate(candidate)
        if candidate["source_id"] in seen:
            raise RoutingError(f"duplicate source_id: {candidate['source_id']}")
        seen.add(candidate["source_id"])

    task = {"task_ref": request["task_ref"], "project_id": request["project_id"],
            "agent_id": request["agent_id"], "allowed_scopes": list(request.get("allowed_scopes") or [])}
    try:
        _aic._check_task(task)
    except ValueError as exc:
        raise RoutingError(str(exc)) from exc
    allowed = set(task["allowed_scopes"])

    omissions: list[dict] = []
    eligible: list[dict] = []
    for candidate in candidates:
        reason = _aic._exclusion_reason(candidate, allowed, task["project_id"])
        if reason:
            omissions.append(_omission(candidate, reason))
        else:
            eligible.append(candidate)

    scores = retrieve(request["query"], eligible)
    ranked = sorted(eligible, key=lambda c: (-scores[c["source_id"]]["score"], -c["priority"], c["source_id"]))
    selected: list[dict] = []
    seen_digests: set[str] = set()
    for candidate in ranked:
        if scores[candidate["source_id"]]["score"] == 0:
            omissions.append(_omission(candidate, "not_relevant"))
        elif _aic.sha256_text(candidate["content"]) in seen_digests:
            # Duplicates are dropped before top_k so a copy never takes a slot from a distinct source.
            omissions.append(_omission(candidate, "duplicate"))
        elif len(selected) >= request["top_k"]:
            omissions.append(_omission(candidate, "top_k"))
        else:
            seen_digests.add(_aic.sha256_text(candidate["content"]))
            selected.append(candidate)

    # Relevance dominates priority inside the compiler's budget fill.
    compile_input = [dict(c, priority=scores[c["source_id"]]["score"] * _PRIORITY_SPAN + c["priority"])
                     for c in selected]
    compiled = _aic.compile_context(task, compile_input, budget_tokens=request["budget_tokens"],
                                    created_at=request["created_at"])
    by_id = {c["source_id"]: c for c in selected}
    package = compiled["package"]
    for entry in package["omissions"]:
        omissions.append(_omission(by_id[entry["source_id"]], entry["reason"]))
    omissions.sort(key=lambda o: (o["source_id"], o["reason"]))

    included = []
    for item in package["items"]:
        candidate = by_id[item["source_id"]]
        included.append({
            "source_id": item["source_id"],
            "kind": candidate["kind"],
            "scope": item["scope"],
            "trust": item["trust"],
            "revision": item["revision"],
            "content_sha256": compiled["content_sha256"][item["source_id"]],
            "tokens": _aic._tokens(candidate),
            "score": scores[item["source_id"]]["score"],
            "matched_terms": scores[item["source_id"]]["matched_terms"],
        })
    result = {
        "schema_version": SCHEMA_VERSION,
        "router_version": ROUTER_VERSION,
        "request": {"task_ref": request["task_ref"], "project_id": request["project_id"],
                    "agent_id": request["agent_id"], "query": request["query"],
                    "allowed_scopes": sorted(allowed), "budget_tokens": request["budget_tokens"],
                    "top_k": request["top_k"], "created_at": request["created_at"]},
        "compile_result": compiled,
        "included": included,
        "omissions": omissions,
        "totals": _totals(len(candidates), included, omissions, request["budget_tokens"]),
    }
    result["context_sha256"] = context_hash(result)
    return result


def _totals(candidate_count: int, included: list[dict], omissions: list[dict], budget: int) -> dict:
    by_reason: dict[str, int] = {}
    for entry in omissions:
        by_reason[entry["reason"]] = by_reason.get(entry["reason"], 0) + 1
    return {
        "candidates": candidate_count,
        "included": len(included),
        "omitted": len(omissions),
        "tokens_included": sum(i["tokens"] for i in included),
        "tokens_omitted": sum(o["tokens"] for o in omissions),
        "budget_tokens": budget,
        "omissions_by_reason": {k: by_reason[k] for k in sorted(by_reason)},
    }


def context_hash(result: dict) -> str:
    """Stable hash over the request, ordered included items (with content hashes), omissions and package hash.

    created_at is part of the request, so two runs hash equal only when every input matches."""
    body = {"request": result["request"], "included": result["included"], "omissions": result["omissions"],
            "package_sha256": result["compile_result"]["package_sha256"]}
    return _aic.sha256_text(_aic.canonical(body))


_REDACTED = re.compile(r"^redacted-[a-f0-9]{16}$")


def _redacted_id(source_id: str) -> str:
    return "redacted-" + _aic.sha256_text(source_id)[:16]


def check_routing_result(result: dict, candidates: list[dict] | None = None) -> list[str]:
    """Invariant check. Returns error strings; empty means valid.

    Without candidates it checks internal consistency. With candidates it also checks that every candidate is
    included or omitted exactly once, that secret and quarantined ids are redacted, that no excluded source is
    included, and finally that re-running the router on the same inputs reproduces the result exactly."""
    try:
        return _check_routing_result(result, candidates)
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        return [f"result is malformed: {type(exc).__name__}: {exc}"]


def _check_routing_result(result: dict, candidates: list[dict] | None) -> list[str]:
    if not isinstance(result, dict) or result.get("schema_version") != SCHEMA_VERSION:
        return ["unsupported or missing schema_version"]
    if not isinstance(result.get("request"), dict) or not isinstance(result.get("totals"), dict):
        return ["request and totals must be objects"]
    for key in ("included", "omissions"):
        rows = result.get(key)
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            return [f"{key} must be a list of objects"]
    if not isinstance(result.get("compile_result"), dict):
        return ["compile_result must be an object"]
    errors = [f"compile_result: {e}" for e in _aic.check_compile_result(result["compile_result"])]
    if errors:
        return errors
    request = result["request"]
    compiled = result["compile_result"]
    package = compiled["package"]
    scopes = request.get("allowed_scopes")
    if not isinstance(scopes, list) or not all(isinstance(x, str) for x in scopes):
        return ["request.allowed_scopes is invalid"]
    allowed = set(scopes)
    included = result["included"]
    omissions = result["omissions"]
    if not allowed or not allowed <= set(_aic.SCOPES):
        errors.append("request.allowed_scopes is invalid")
    for item in included:
        sid = item.get("source_id")
        if item.get("scope") not in allowed:
            errors.append(f"included source outside the requested scope: {sid}")
        for key in ("kind", "trust", "revision", "content_sha256", "tokens", "score", "matched_terms"):
            if key not in item or item[key] in ("", None):
                errors.append(f"included source lacks provenance field {key}: {sid}")
        if not _aic._is_int(item.get("score")) or item["score"] < 1:
            errors.append(f"included source has no retrieval match: {sid}")
    if [i.get("source_id") for i in included] != [i["source_id"] for i in package["items"]]:
        errors.append("included list does not match the compiled package")
    else:
        for item in included:
            if item.get("content_sha256") != compiled["content_sha256"].get(item["source_id"]):
                errors.append(f"content hash differs from the compiled package: {item['source_id']}")
    for entry in omissions:
        if entry.get("reason") not in OMISSION_REASONS:
            errors.append(f"unknown omission reason: {entry.get('reason')}")
        if not _aic._is_int(entry.get("tokens")) or entry["tokens"] < 0:
            errors.append("omission tokens must be a non-negative integer")
        if entry.get("reason") in ("secret", "quarantined") and not _REDACTED.match(str(entry.get("source_id"))):
            errors.append(f"{entry['reason']} omission must carry a hashed id, not the raw source_id")
    both = {i.get("source_id") for i in included} & {o.get("source_id") for o in omissions}
    if both:
        errors.append(f"source both included and omitted: {sorted(both)}")
    used = sum(i["tokens"] for i in included if _aic._is_int(i.get("tokens")))
    if used != package["budget"]["used"] or used > request.get("budget_tokens", 0):
        errors.append("token budget exceeded or inconsistent")
    if len(included) > request.get("top_k", 0):
        errors.append("included more sources than top_k")
    totals = result["totals"]
    if totals != _totals(totals.get("candidates", -1), included, omissions, request.get("budget_tokens", 0)):
        errors.append("totals do not match included and omissions")
    elif totals["candidates"] != len(included) + len(omissions):
        errors.append("a candidate is neither included nor omitted")
    if result.get("context_sha256") != context_hash(result):
        errors.append("context_sha256 does not match the result")
    if candidates is not None:
        errors.extend(_check_against_candidates(result, candidates, allowed))
    return errors


def _check_against_candidates(result: dict, candidates: list, allowed: set) -> list[str]:
    errors = []
    if not isinstance(candidates, list) or not all(isinstance(c, dict) and isinstance(c.get("source_id"), str)
                                                  for c in candidates):
        return ["candidates must be a list of objects with a source_id"]
    request = result["request"]
    if result["totals"].get("candidates") != len(candidates):
        errors.append("totals.candidates does not equal the number of candidates")
    seen: dict[str, int] = {}
    for item in result["included"]:
        seen[item["source_id"]] = seen.get(item["source_id"], 0) + 1
    for entry in result["omissions"]:
        seen[entry["source_id"]] = seen.get(entry["source_id"], 0) + 1
    for candidate in candidates:
        reason = _aic._exclusion_reason(candidate, allowed, request.get("project_id"))
        shown = _redacted_id(candidate["source_id"]) if reason in ("secret", "quarantined") else candidate["source_id"]
        if seen.get(shown, 0) != 1:
            errors.append(f"candidate must be included or omitted exactly once: {shown} (found {seen.get(shown, 0)})")
        if reason:
            match = [o for o in result["omissions"] if o["source_id"] == shown]
            if any(i["source_id"] == shown for i in result["included"]):
                errors.append(f"included source is excluded by scope policy: {shown}")
            if not any(o["reason"] == reason for o in match):
                errors.append(f"omission reason for {shown} should be {reason}")
    known = {c["source_id"] for c in candidates} | {_redacted_id(c["source_id"]) for c in candidates}
    for sid in seen:
        if sid not in known:
            errors.append(f"result names a source that is not a candidate: {sid}")
    if not errors:
        try:
            again = route_context(request, candidates)
        except RoutingError as exc:
            return [f"result cannot be reproduced from its inputs: {exc}"]
        if again != result:
            errors.append("result differs from re-running the router on the same request and candidates "
                          "(omission reasons, ordering or hashes were altered)")
    return errors


def load_fixture(path: Path = DEFAULT_FIXTURE) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    try:
        fixture = load_fixture(Path(args[0]) if args else DEFAULT_FIXTURE)
        result = route_context(fixture["request"], fixture["candidates"])
    except (RoutingError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    errors = check_routing_result(result, fixture["candidates"])
    print(json.dumps(result, indent=2, sort_keys=True))
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
