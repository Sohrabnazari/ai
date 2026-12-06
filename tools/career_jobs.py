#!/usr/bin/env python3
"""N3 offline job discovery contract: source registry, import, dedup, fit-score adapter, compatibility tracking.

Offline only. No network, no AIHawk process, no real job data. Imported text is untrusted data.
Nothing here can mark a job submitted; submission is a human action outside this tool.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

LIVE_EVIDENCE_MARKER = "live evidence not collected"
SOURCE_KINDS = ("company_site", "job_board", "recruiter", "aihawk", "manual", "other")
CAPABILITIES = ("discovery", "fit_scoring", "form_assistance", "receipt_capture")
COMPAT_STATUS = ("fixture_only", "live_verified", "unsupported")


class JobContractError(ValueError):
    pass


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def normalize_description(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _is_tracking(name: str) -> bool:
    n = name.lower()
    return n.startswith("utm_") or n in ("ref", "fbclid", "gclid", "trk")


def normalize_url(url: str) -> str:
    parts = urlsplit(url.strip())
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise JobContractError(f"source URL must be http(s): {url!r}")
    query = sorted((k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if not _is_tracking(k))
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, urlencode(query), ""))


def validate_registry(registry: dict) -> None:
    sources = registry.get("sources")
    if not isinstance(sources, list) or not sources:
        raise JobContractError("registry needs sources")
    seen = set()
    for src in sources:
        for key in ("source_id", "kind", "base_url", "collection"):
            if not src.get(key):
                raise JobContractError(f"source missing {key}")
        if src["source_id"] in seen:
            raise JobContractError(f"duplicate source_id {src['source_id']}")
        seen.add(src["source_id"])
        if src["kind"] not in SOURCE_KINDS:
            raise JobContractError(f"unknown source kind {src['kind']}")
        if src["collection"] not in ("manual_import", "fixture"):
            raise JobContractError("collection must be manual_import or fixture; unattended crawling is not supported")
        normalize_url(src["base_url"])


def import_job(raw: dict, registry: dict, captured_at: str) -> dict:
    """Build an import record. Requires a source URL and a description (for the content hash)."""
    validate_registry(registry)
    url = raw.get("source_url")
    if not url:
        raise JobContractError("job record requires a source_url")
    description = raw.get("description")
    if not description or not normalize_description(description):
        raise JobContractError("job record requires a description to hash")
    source = next((s for s in registry["sources"] if s["source_id"] == raw.get("source_id")), None)
    if source is None:
        raise JobContractError(f"source_id {raw.get('source_id')!r} is not in the registry")
    canonical = normalize_url(url)
    text = normalize_description(description)
    opportunity = {
        "job_id": "job_" + sha256_text(canonical)[:16],
        "company": raw["company"],
        "role_title": raw["role_title"],
        "canonical_url": canonical,
        "captured_at": captured_at,
        "source": {"kind": source["kind"], "reference": canonical},
        "requirements": [],
        "assessment": {"score": 0, "decision": "not_assessed", "review_state": "pending"},
    }
    for opt in ("location", "work_mode", "seniority"):
        if raw.get(opt):
            opportunity[opt] = raw[opt]
    return {
        "schema_version": "1.0.0",
        "source_id": source["source_id"],
        "source_url": canonical,
        "content_sha256": sha256_text(text),
        "description_text": text,
        "untrusted_content": True,
        "alternate_source_urls": [],
        "possible_duplicate_of": [],
        "submission_state": "not_submitted",
        "fit_suggestion": None,
        "opportunity": opportunity,
    }


def validate_import_record(record: dict) -> None:
    if not record.get("source_url"):
        raise JobContractError("missing source_url")
    normalize_url(record["source_url"])
    if not re.fullmatch(r"[0-9a-f]{64}", record.get("content_sha256", "")):
        raise JobContractError("missing or malformed content_sha256")
    if record["content_sha256"] != sha256_text(normalize_description(record.get("description_text", ""))):
        raise JobContractError("content_sha256 does not match description_text")
    if record.get("submission_state") != "not_submitted":
        raise JobContractError("tool records may only carry submission_state 'not_submitted'")
    if record["opportunity"]["canonical_url"] != record["source_url"]:
        raise JobContractError("opportunity URL must equal source_url")


def mark_submitted(*_args, **_kwargs):
    raise JobContractError("submission is a human action; this tool never marks a job submitted")


def parse_ts(value: str) -> dt.datetime:
    if not isinstance(value, str):
        raise JobContractError("timestamp must be a string")
    try:
        t = dt.datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
    except ValueError as error:
        raise JobContractError(f"bad timestamp {value!r}") from error
    if t.tzinfo is None:
        raise JobContractError(f"timestamp must be timezone-aware: {value!r}")
    return t


def _record_key(r: dict) -> tuple:
    o = r["opportunity"]
    stable = sha256_text(json.dumps(r, sort_keys=True, ensure_ascii=False))
    return (parse_ts(o["captured_at"]).astimezone(dt.timezone.utc), r["source_url"], r["content_sha256"],
            o["company"], o["role_title"], stable)


def deduplicate(records: list[dict]) -> list[dict]:
    """Collapse records sharing a canonical URL or a content hash. Deterministic and order independent."""
    for r in records:
        validate_import_record(r)
    ordered = sorted(records, key=_record_key)
    parent = list(range(len(ordered)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def ident(r):
        return (r["opportunity"]["company"].strip().lower(), r["opportunity"]["role_title"].strip().lower())

    first_by_key: dict = {}
    for i, r in enumerate(ordered):
        # same URL always merges; same content hash merges only when company and title also match
        for key in (("url", r["source_url"]), ("hash", r["content_sha256"]) + ident(r)):
            if key in first_by_key:
                parent[find(i)] = find(first_by_key[key])
            else:
                first_by_key[key] = i
    hash_owners: dict = {}
    for i, r in enumerate(ordered):
        hash_owners.setdefault(r["content_sha256"], set()).add(find(i))
    groups: dict[int, list[int]] = {}
    for i in range(len(ordered)):
        groups.setdefault(find(i), []).append(i)
    out = []
    for idxs in groups.values():
        members = [ordered[i] for i in idxs]
        keeper = json.loads(json.dumps(members[0]))
        keeper["alternate_source_urls"] = sorted({m["source_url"] for m in members} - {keeper["source_url"]})
        keeper["possible_duplicate_of"] = sorted(
            ordered[min(g)]["source_url"] for root in hash_owners[keeper["content_sha256"]] if root != find(idxs[0])
            for g in [groups[root]])
        out.append(keeper)
    return sorted(out, key=_record_key)


class FitScoreAdapter:
    """Interface. Scores are untrusted suggestions that never approve or reject a job."""
    adapter_id = "abstract"

    def score(self, record: dict, profile: dict) -> dict:
        raise NotImplementedError


class FakeFitScorer(FitScoreAdapter):
    """Deterministic keyword overlap against a synthetic profile. Not a quality claim."""
    adapter_id = "fake-keyword-overlap"

    def score(self, record: dict, profile: dict) -> dict:
        skills = sorted({s.lower() for s in profile.get("skills", [])})
        words = set(re.findall(r"[a-z0-9+#.]+", record["description_text"].lower()))
        hits = [s for s in skills if s in words]
        value = round(100 * len(hits) / len(skills), 1) if skills else 0.0
        return {"adapter_id": self.adapter_id, "score": value, "matched_skills": hits,
                "trust": "untrusted_suggestion", "live_evidence": LIVE_EVIDENCE_MARKER}


def apply_fit_suggestion(record: dict, suggestion: dict) -> dict:
    out = json.loads(json.dumps(record))
    out["fit_suggestion"] = suggestion
    out["opportunity"]["assessment"] = {
        "score": suggestion["score"], "decision": "not_assessed", "review_state": "pending",
        "rationale": "Adapter suggestion only; a human decides.",
    }
    return out


def track_compatibility(entries: list[dict]) -> dict:
    """Platform compatibility table. live_verified requires an evidence_ref; otherwise carry the marker."""
    rows = []
    for e in entries:
        if e["capability"] not in CAPABILITIES or e["status"] not in COMPAT_STATUS:
            raise JobContractError(f"bad compatibility entry {e}")
        if e["status"] == "live_verified" and not e.get("evidence_ref"):
            raise JobContractError("live_verified needs an evidence_ref")
        row = dict(e)
        if e["status"] != "live_verified":
            row["evidence_ref"] = None
            row["note"] = LIVE_EVIDENCE_MARKER
        rows.append(row)
    return {"platform": "aihawk", "rows": sorted(rows, key=lambda r: r["capability"])}
