#!/usr/bin/env python3
"""Instruction and prompt-pattern registry (milestone W3). Offline; no network, credential or model call.

Canonical instruction and prompt patterns with provenance, license and review state, following
docs/agent-prompt-research-governance.md (promotion criteria) and the W3 row of
docs/agent-intelligence-implementation-plan.md. Nothing here promotes text automatically: `approved` is
only accepted when the record carries a human approval bound to the exact body hash. See
docs/agent-profiles-and-prompt-registry.md.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import agent_intelligence_contracts as aic

SCHEMA_VERSION = "1.0.0"
ROOT = Path(__file__).resolve().parents[1]
KINDS = ("instruction", "prompt_pattern")
REVIEW_STATES = ("proposed", "reviewed", "approved", "rejected", "archived")
SECURITY_REVIEW = ("not_done", "passed", "failed")
LICENSE_STATUS = ("independent", "verified", "unknown", "restricted")
REUSE = ("reference_only", "adapt")
ORIGINS = ("independent", "derived")
MAX_BODY_CHARS = 2000  # a pattern is a short rule, never a vendored prompt corpus
_SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
_ID = re.compile(r"^[a-z][a-z0-9-]{2,63}$")
_SHA = re.compile(r"^[a-f0-9]{64}$")
# Heuristic only: obvious credential shapes. This is not a security review.
_SECRET_SHAPE = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY|\bsk-[A-Za-z0-9]{16,}|\bghp_[A-Za-z0-9]{20,}|\bAKIA[0-9A-Z]{12,}")


def body_digest(body: str) -> str:
    return aic.sha256_text(body)


def _person(value: Any) -> str:
    """Normalised person name: trimmed, whitespace collapsed, case-folded, optional human: prefix removed."""
    text = " ".join(str(value or "").split()).casefold()
    if text.startswith("human:"):
        text = " ".join(text[len("human:"):].split())
    return text


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _pattern_errors(label: str, p: dict, sources: set[str] | None, root: Path) -> list[str]:
    e: list[str] = []
    if p.get("kind") not in KINDS:
        e.append(f"{label}: kind must be one of {', '.join(KINDS)}")
    if not _text(p.get("title")):
        e.append(f"{label}: title is required")
    body = p.get("body")
    if not _text(body):
        return e + [f"{label}: body is required"]
    if len(body) > MAX_BODY_CHARS:
        e.append(f"{label}: body exceeds {MAX_BODY_CHARS} characters; store a short independent rule, not a corpus")
    if _SECRET_SHAPE.search(body):
        e.append(f"{label}: body contains a credential-shaped string")
    if p.get("body_sha256") != body_digest(body):
        e.append(f"{label}: body_sha256 does not match body")
    scope = p.get("provider_scope")
    if scope == "neutral":
        for field in ("title", "body"):
            e.extend(f"{label}: {m}" for m in aic._neutral_text_errors(field, p.get(field)))
    elif isinstance(scope, list) and scope and all(s in aic.PROVIDERS for s in scope) and len(set(scope)) == len(scope):
        pass
    else:
        e.append(f"{label}: provider_scope must be 'neutral' or a non-empty list of known providers")

    prov, lic, rev = (p.get(k) if isinstance(p.get(k), dict) else {} for k in ("provenance", "license", "review"))
    origin = prov.get("origin")
    if origin not in ORIGINS:
        e.append(f"{label}: provenance.origin must be independent or derived")
    if not _text(prov.get("analyst")) or not _text(prov.get("captured_at")):
        e.append(f"{label}: provenance needs analyst and captured_at")
    if origin == "derived":
        if not _text(prov.get("source_id")):
            e.append(f"{label}: derived pattern needs provenance.source_id")
        elif sources is not None and prov["source_id"] not in sources:
            e.append(f"{label}: source_id {prov['source_id']!r} is not in the research source registry")
        if not _text(prov.get("source_revision")):
            e.append(f"{label}: derived pattern needs provenance.source_revision")
        if not (isinstance(prov.get("artifact_sha256"), str) and _SHA.match(prov["artifact_sha256"])):
            e.append(f"{label}: derived pattern needs provenance.artifact_sha256")
    if lic.get("status") not in LICENSE_STATUS:
        e.append(f"{label}: license.status must be one of {', '.join(LICENSE_STATUS)}")
    if lic.get("reuse") not in REUSE:
        e.append(f"{label}: license.reuse must be reference_only or adapt")
    if lic.get("status") == "independent" and origin != "independent":
        e.append(f"{label}: license status independent is only valid for independently authored patterns")
    if origin == "independent" and lic.get("status") not in ("independent", None):
        e.append(f"{label}: an independently authored pattern must have license status independent")
    if lic.get("status") == "verified" and not _text(lic.get("identifier")):
        e.append(f"{label}: verified license needs license.identifier")

    state = rev.get("state")
    if state not in REVIEW_STATES:
        return e + [f"{label}: review.state must be one of {', '.join(REVIEW_STATES)}"]
    if rev.get("security_review") not in SECURITY_REVIEW:
        e.append(f"{label}: review.security_review must be one of {', '.join(SECURITY_REVIEW)}")
    if not _text(rev.get("owner")):
        e.append(f"{label}: review.owner is required")
    if state in ("reviewed", "approved"):
        if not _text(rev.get("reviewed_at")):
            e.append(f"{label}: {state} needs review.reviewed_at")
        if rev.get("security_review") != "passed":
            e.append(f"{label}: {state} needs security_review passed")
        if lic.get("status") in ("unknown", "restricted"):
            e.append(f"{label}: {state} is not allowed while license status is {lic.get('status')}")
        if origin == "derived" and lic.get("reuse") != "adapt":
            e.append(f"{label}: a derived pattern can only be {state} with license.reuse adapt")
    if state == "approved":
        by = rev.get("approved_by")
        if not (_text(by) and by.startswith("human:") and len(by) > len("human:")):
            e.append(f"{label}: approved needs review.approved_by in the form human:<name>")
        elif _person(by) in (_person(prov.get("analyst")), _person(rev.get("owner"))):
            e.append(f"{label}: the analyst or owner cannot approve their own pattern")
        if rev.get("approved_body_sha256") != p.get("body_sha256"):
            e.append(f"{label}: approval is not bound to the current body hash")
        ref = rev.get("fixture_ref")
        if not _text(ref) or ref.startswith("/") or ".." in Path(ref).parts or not (root / ref).is_file():
            e.append(f"{label}: approved needs review.fixture_ref naming an existing repository file")
    return e


def check_pattern_registry(registry: dict, *, sources: dict | None = None, root: Path | None = None) -> list[str]:
    """Return a list of errors; empty means valid.

    `sources` is the research source registry (registry/agent-research-sources.json); when given, derived
    patterns must name a source in it.
    """
    root = root or ROOT
    errors: list[str] = []
    if registry.get("schema_version") != SCHEMA_VERSION:
        errors.append("unsupported schema_version")
    patterns = registry.get("patterns")
    if not isinstance(patterns, list) or not patterns:
        return errors + ["patterns must be a non-empty array"]
    source_ids = {s["id"] for s in sources["sources"]} if sources else None
    if sources is None and any(isinstance(p, dict) and isinstance(p.get("provenance"), dict)
                               and p["provenance"].get("origin") == "derived" for p in patterns):
        errors.append("a research source registry is required to check derived patterns (sources=None)")
    seen: set[tuple[str, str]] = set()
    approved: dict[str, list[str]] = {}
    for index, p in enumerate(patterns):
        if not isinstance(p, dict):
            errors.append(f"patterns[{index}] must be an object")
            continue
        pid, version = p.get("pattern_id"), p.get("version")
        label = f"{pid}@{version}"
        if not (isinstance(pid, str) and _ID.match(pid)) or not (isinstance(version, str) and _SEMVER.match(version)):
            errors.append(f"patterns[{index}]: invalid pattern_id or version")
            continue
        if (pid, version) in seen:
            errors.append(f"{label}: duplicate pattern_id and version")
        seen.add((pid, version))
        errors.extend(_pattern_errors(label, p, source_ids, root))
        if isinstance(p.get("review"), dict) and p["review"].get("state") == "approved":
            approved.setdefault(pid, []).append(version)
    for pid, versions in approved.items():
        if len(versions) > 1:
            errors.append(f"{pid}: more than one approved version {sorted(versions)}; archive the older ones")
    return errors


def _shape_errors(side: str, registry: Any) -> list[str]:
    if not isinstance(registry, dict) or not isinstance(registry.get("patterns"), list):
        return [f"{side}: patterns must be an array"]
    errors = []
    for i, p in enumerate(registry["patterns"]):
        ok = (isinstance(p, dict) and isinstance(p.get("pattern_id"), str) and isinstance(p.get("version"), str)
              and isinstance(p.get("review"), dict) and isinstance(p["review"].get("state"), str))
        if not ok:
            errors.append(f"{side}: patterns[{i}] is malformed (needs pattern_id, version and review.state)")
    return errors


_FROZEN_TOP = ("title", "body", "body_sha256", "kind", "provider_scope", "provenance", "license")
_FROZEN_REVIEW = ("approved_by", "approved_body_sha256", "fixture_ref", "reviewed_at")


def check_immutable(previous: dict, current: dict) -> list[str]:
    """Approved content is immutable: a change to it needs a new version, and approval can only end in archive."""
    errors = _shape_errors("previous", previous) + _shape_errors("current", current)
    if errors:
        return errors
    now = {(p["pattern_id"], p["version"]): p for p in current["patterns"]}
    for old in previous["patterns"]:
        if old["review"]["state"] != "approved":
            continue
        key = (old["pattern_id"], old["version"])
        label = f"{key[0]}@{key[1]}"
        new = now.get(key)
        if new is None:
            errors.append(f"{label}: approved pattern version was removed; archive it instead")
            continue
        for field in _FROZEN_TOP:
            if new.get(field) != old.get(field):
                errors.append(f"{label}: approved {field} changed; publish a new version")
        for field in _FROZEN_REVIEW:
            if new["review"].get(field) != old["review"].get(field):
                errors.append(f"{label}: approved review.{field} changed; publish a new version")
        if new["review"]["state"] not in ("approved", "archived"):
            errors.append(f"{label}: approved pattern moved to {new['review']['state']}; only archive is allowed")
    return errors


def project(pattern: dict, provider: str) -> dict:
    """Data-only projection of an approved pattern for one provider. Writes no file and calls nothing.

    Refuses a pattern that is not approved, an unknown provider, or a provider outside a provider-specific scope.
    """
    if pattern["review"]["state"] != "approved":
        raise ValueError(f"{pattern['pattern_id']}@{pattern['version']} is not approved")
    if pattern["review"].get("approved_body_sha256") != body_digest(pattern["body"]) or pattern["body_sha256"] != body_digest(pattern["body"]):
        raise ValueError("body no longer matches the approved hash")
    if provider not in aic.PROVIDERS:
        raise ValueError(f"unknown provider: {provider}")
    scope = pattern["provider_scope"]
    if scope != "neutral" and provider not in scope:
        raise ValueError(f"pattern is scoped to {scope}, not {provider}")
    return {"pattern_id": pattern["pattern_id"], "version": pattern["version"], "provider": provider,
            "body": pattern["body"], "body_sha256": pattern["body_sha256"],
            "provenance": pattern["provenance"], "license": pattern["license"]}


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "registry/prompt-patterns.example.json")
    src = json.loads((ROOT / "registry/agent-research-sources.json").read_text(encoding="utf-8"))
    problems = check_pattern_registry(json.loads(Path(path).read_text(encoding="utf-8")), sources=src)
    print("\n".join(problems) or "valid")
    raise SystemExit(1 if problems else 0)
