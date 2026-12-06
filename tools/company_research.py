#!/usr/bin/env python3
"""Offline contract for V8: company research, cross-source company dedup, explainable fit score.

Draft-first and offline: no network, no scraping, no job-board access. Inputs are
caller-supplied JSON documents; shipped fixtures are synthetic. Stdlib only.

Reuses the V5 evidence model (tools/content_proposal.py: evidence id, source,
retrieved_at, sha256, freshness) and the V4 strict-key helpers. Identifiers are
never normalised (case, whitespace and unicode-lookalike variants are refused);
only human-readable company names are normalised, and only to *compare* them:
a name match never merges two companies without a matching domain.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from functools import wraps
from typing import Any
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.actor_ids import is_reserved_actor
from tools.content_proposal import (  # noqa: E402
    _validate_evidence, evidence_problems, is_id, require_now, strict_ts,
)
from tools.personal_visibility_v4_v11_v14 import (  # noqa: E402
    CLOCK_SKEW, SAFETY, _common, _http_url, _keys, _nonempty, _obj,
)

SINGLE_FIELDS = ("legal_name", "website", "industry", "headcount_band", "headquarters", "funding_stage")
MULTI_FIELDS = ("tech_stack", "recent_news")
FACT_FIELDS = SINGLE_FIELDS + MULTI_FIELDS
LEGAL_SUFFIXES = {"inc", "incorporated", "llc", "ltd", "limited", "gmbh", "ag", "corp", "corporation", "co",
                  "plc", "sa", "bv", "oy", "ab", "pty"}
CONFUSABLES = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x", "у": "y",
    "і": "i", "ѕ": "s", "ј": "j", "ο": "o", "α": "a", "ρ": "p", "ι": "i",
    "ν": "v", "ı": "i",
})
DOMAIN_RE = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", re.ASCII)
LEGAL_FORM_CANON = {"incorporated": "inc", "corporation": "corp", "limited": "ltd"}

RESEARCH_KEYS = {"record_type", "company_id", "facts", "evidence"}
FACT_KEYS = {"field", "value", "evidence_refs"}
OBS_KEYS = {"record_type", "observations"}
OBS_ITEM_KEYS = {"source_id", "ref", "name", "domain"}
RUBRIC_KEYS = {"record_type", "rubric_id", "owner", "criteria"}
RUBRIC_CRIT_KEYS = {"criterion_id", "weight", "description"}
FIT_KEYS = {"record_type", "fit_id", "job_ref", "company_id", "rubric_id", "rubric_sha256", "criteria",
            "evidence", "total", "decision_authority", "decider", "approval"}
FIT_APPROVAL_KEYS = {"approved_by", "approver_type", "approved_at", "content_hash"}
FIT_CRIT_KEYS = {"criterion_id", "weight", "score", "rationale", "evidence_refs"}


class CompanyError(ValueError):
    pass


def canonical_hash(doc: Any) -> str:
    blob = json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(blob.encode("ascii")).hexdigest()


def _guard_list(fn):
    """Validators return problems, never raw TypeError/AttributeError on malformed input."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except (TypeError, AttributeError) as error:
            return [f"malformed document: {type(error).__name__}"]
        except (KeyError, IndexError) as error:
            raise CompanyError(f"internal error {type(error).__name__}: {error}") from error
    return wrapper


def _guard_raise(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except (TypeError, AttributeError, KeyError, IndexError) as error:
            raise CompanyError(f"malformed input or internal error {type(error).__name__}: {error}") from error
    return wrapper


def _hidden_chars(text: str) -> bool:
    return any(unicodedata.category(ch) in {"Cc", "Cf", "Co", "Cs"} for ch in text)


# ------------------------------------------------------------ company research

def _evidence_hosts(items: Any) -> dict[str, str]:
    hosts: dict[str, str] = {}
    for item in items if isinstance(items, list) else []:
        source = item.get("source") if isinstance(item, dict) else None
        if isinstance(source, dict) and source.get("kind") == "url" and isinstance(item.get("evidence_id"), str):
            try:
                host = urlparse(source.get("url") or "").hostname
            except ValueError:
                host = None
            if host:
                hosts[item["evidence_id"]] = host
    return hosts


def _company_domain(facts: list[Any]) -> str | None:
    for fact in facts:
        if isinstance(fact, dict) and fact.get("field") == "website" and isinstance(fact.get("value"), str):
            try:
                return urlparse(fact["value"]).hostname
            except ValueError:
                return None
    return None


def _host_matches(host: str | None, domain: str) -> bool:
    return bool(host) and (host == domain or host.endswith("." + domain))


@_guard_list
def validate_company_research(doc: Any, now: datetime | None = None) -> list[str]:
    errors: list[str] = []
    doc = _common(doc, RESEARCH_KEYS, errors)
    if doc is None:
        return errors
    if doc.get("record_type") != "company_research":
        errors.append("record_type must be 'company_research'")
    if not is_id(doc.get("company_id")):
        errors.append("company_id must be a canonical lowercase ascii id")
    evidence_ids = _validate_evidence(doc.get("evidence"), errors)
    facts = doc.get("facts")
    if not isinstance(facts, list) or not facts:
        errors.append("facts must be a non-empty list")
        facts = []
    cited: set[str] = set()
    seen: set[tuple[str, str]] = set()
    singles: set[str] = set()
    fields: set[str] = set()
    hosts = _evidence_hosts(doc.get("evidence"))
    domain = _company_domain(facts)
    for index, raw in enumerate(facts):
        path = f"facts[{index}]"
        fact = _obj(raw, path, errors)
        if fact is None:
            continue
        _keys(fact, FACT_KEYS, path, errors)
        field, value = fact.get("field"), fact.get("value")
        if field not in FACT_FIELDS:
            errors.append(f"{path}.field {field!r} is unsupported; allowed: {FACT_FIELDS}")
        else:
            fields.add(field)
        if not _nonempty(value):
            errors.append(f"{path}.value must be a non-empty string")
        elif _hidden_chars(value):
            errors.append(f"{path}.value contains control or invisible characters")
        elif field == "website" and not _http_url(value):
            errors.append(f"{path}.value must be an http(s) URL for website")
        if isinstance(field, str) and isinstance(value, str):
            if (field, value) in seen:
                errors.append(f"{path}: duplicate fact {field}={value!r}")
            seen.add((field, value))
            if field in SINGLE_FIELDS:
                if field in singles:
                    errors.append(f"{path}: conflicting values for single-valued field {field}")
                singles.add(field)
        refs = fact.get("evidence_refs")
        if not isinstance(refs, list) or not refs:
            errors.append(f"{path}: unsupported fact, evidence_refs must be a non-empty list")
            continue
        for ref in refs:
            if not isinstance(ref, str) or ref not in evidence_ids:
                errors.append(f"{path}.evidence_refs cites nonexistent evidence {ref!r}")
            else:
                cited.add(ref)
        if domain and not any(_host_matches(hosts.get(r), domain) for r in refs if isinstance(r, str)):
            errors.append(f"{path}: unsupported fact, no cited evidence has a source url on the company domain {domain}")
    if "website" not in fields:
        errors.append("facts must include a website fact (it defines the company domain evidence must come from)")
    elif domain is None:
        errors.append("website fact has no usable host")
    if "legal_name" not in fields:
        errors.append("facts must include a legal_name fact")
    for eid in sorted(evidence_ids - cited):
        errors.append(f"evidence {eid} is not cited by any fact")
    if now is not None and not errors:
        require_now(now, CompanyError)
        errors.extend(evidence_problems(doc, now))
    return errors


# ------------------------------------------------------------------ dedup

def normalize_company_name(name: str) -> str:
    """Comparison key only: NFKC, casefold, punctuation removed, trailing legal suffixes dropped."""
    text = re.sub(r"[^\w\s]|_", " ", unicodedata.normalize("NFKC", name).casefold())
    tokens = text.split()
    while len(tokens) > 1 and tokens[-1] in LEGAL_SUFFIXES:
        tokens.pop()
    return " ".join(tokens)


def legal_forms(name: str) -> tuple[str, ...]:
    """Trailing legal-form tokens that normalize_company_name drops, canonicalised and sorted."""
    text = re.sub(r"[^\w\s]|_", " ", unicodedata.normalize("NFKC", name).casefold())
    tokens, forms = text.split(), []
    while len(tokens) > 1 and tokens[-1] in LEGAL_SUFFIXES:
        last = tokens.pop()
        forms.append(LEGAL_FORM_CANON.get(last, last))
    return tuple(sorted(forms))


def _suspect(normalized: str) -> bool:
    """Latin letters mixed with letters of another script: a lookalike attempt, never auto-merged."""
    scripts = {unicodedata.name(ch, "?").split()[0] for ch in normalized if ch.isalpha()}
    return len(scripts) > 1


def _skeleton(normalized: str) -> str:
    return normalized.translate(CONFUSABLES)


@_guard_list
def validate_observations(doc: Any) -> list[str]:
    errors: list[str] = []
    doc = _common(doc, OBS_KEYS, errors)
    if doc is None:
        return errors
    if doc.get("record_type") != "company_observations":
        errors.append("record_type must be 'company_observations'")
    items = doc.get("observations")
    if not isinstance(items, list) or not items:
        errors.append("observations must be a non-empty list")
        return errors
    seen: set[tuple[str, str]] = set()
    for index, raw in enumerate(items):
        path = f"observations[{index}]"
        item = _obj(raw, path, errors)
        if item is None:
            continue
        _keys(item, OBS_ITEM_KEYS, path, errors)
        for key in ("source_id", "ref"):
            if not is_id(item.get(key)):
                errors.append(f"{path}.{key} must be a canonical lowercase ascii id")
        if is_id(item.get("source_id")) and is_id(item.get("ref")):
            if (item["source_id"], item["ref"]) in seen:
                errors.append(f"{path}: duplicate observation {item['source_id']}/{item['ref']}")
            seen.add((item["source_id"], item["ref"]))
        name = item.get("name")
        if not _nonempty(name):
            errors.append(f"{path}.name required")
        elif _hidden_chars(name):
            errors.append(f"{path}.name contains control or invisible characters")
        elif not normalize_company_name(name):
            errors.append(f"{path}.name has no comparable content")
        if "domain" in item:
            domain = item["domain"]
            if not (isinstance(domain, str) and DOMAIN_RE.fullmatch(domain)):
                errors.append(f"{path}.domain must be a lowercase ascii hostname without scheme or path")
            elif domain.startswith("www."):
                errors.append(f"{path}.domain must not start with www.")
    return errors


@_guard_raise
def deduplicate_companies(doc: Any) -> dict[str, Any]:
    """Cluster observations across sources.

    Two observations merge only when normalised name, legal form and domain are all present/equal.
    Every other similarity (name only, domain only, lookalike) is reported as an ambiguity and
    never merged. Output is deterministic and independent of input order.
    """
    errors = validate_observations(doc)
    if errors:
        raise CompanyError("observations invalid: " + "; ".join(errors))
    recs = []
    for item in doc["observations"]:
        norm = normalize_company_name(item["name"])
        recs.append({"key": f"{item['source_id']}/{item['ref']}", "name": item["name"], "norm": norm,
                     "domain": item.get("domain"), "suspect": _suspect(norm), "skeleton": _skeleton(norm),
                     "forms": legal_forms(item["name"])})
    recs.sort(key=lambda r: r["key"])
    parent = list(range(len(recs)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    pairs: list[tuple[int, int, str]] = []
    for i, a in enumerate(recs):
        for j in range(i + 1, len(recs)):
            b = recs[j]
            if a["suspect"] or b["suspect"]:
                if a["skeleton"] == b["skeleton"] and a["norm"] != b["norm"]:
                    pairs.append((i, j, "lookalike_name"))
            elif a["norm"] == b["norm"]:
                if a["domain"] and a["domain"] == b["domain"]:
                    if a["forms"] == b["forms"]:
                        parent[find(i)] = find(j)
                    else:
                        pairs.append((i, j, "different_legal_form"))
                elif a["domain"] and b["domain"]:
                    pairs.append((i, j, "same_name_different_domain"))
                else:
                    pairs.append((i, j, "name_only_match"))
            elif a["domain"] and a["domain"] == b["domain"]:
                pairs.append((i, j, "same_domain_different_name"))
            elif a["skeleton"] == b["skeleton"]:
                pairs.append((i, j, "lookalike_name"))
    groups: dict[int, list[int]] = {}
    for i in range(len(recs)):
        groups.setdefault(find(i), []).append(i)

    def cluster_id(members: list[int]) -> str:
        return "co-" + hashlib.sha256("|".join(recs[m]["key"] for m in members).encode()).hexdigest()[:16]

    ids = {root: cluster_id(m) for root, m in groups.items()}
    clusters = []
    for root, members in groups.items():
        first = recs[members[0]]
        clusters.append({"cluster_id": ids[root], "members": [recs[m]["key"] for m in members],
                         "names": sorted({recs[m]["name"] for m in members}),
                         "identity": {"normalized_name": first["norm"], "domain": first["domain"]},
                         "identity_suspect": any(recs[m]["suspect"] for m in members)})
    ambiguities: dict[tuple, dict] = {}
    for i, j, kind in pairs:
        pair = tuple(sorted((ids[find(i)], ids[find(j)])))
        entry = ambiguities.setdefault((kind, pair), {"kind": kind, "clusters": list(pair), "members": []})
        entry["members"] = sorted(set(entry["members"]) | {recs[i]["key"], recs[j]["key"]})
    return {"clusters": sorted(clusters, key=lambda c: c["cluster_id"]),
            "ambiguities": [ambiguities[k] for k in sorted(ambiguities)], "auto_merged_by_name_only": False}


# --------------------------------------------------------------- fit score

def rubric_hash(rubric: dict[str, Any]) -> str:
    return canonical_hash(rubric)


@_guard_list
def validate_rubric(doc: Any) -> list[str]:
    errors: list[str] = []
    doc = _common(doc, RUBRIC_KEYS, errors)
    if doc is None:
        return errors
    if doc.get("record_type") != "fit_rubric":
        errors.append("record_type must be 'fit_rubric'")
    if not is_id(doc.get("rubric_id")):
        errors.append("rubric_id must be a canonical lowercase ascii id")
    if not is_id(doc.get("owner")) or is_reserved_actor(doc.get("owner")):
        errors.append("owner must be a canonical, non-reserved human id (who owns this rubric)")
    crits = doc.get("criteria")
    if not isinstance(crits, list) or not crits:
        errors.append("criteria must be a non-empty list")
        return errors
    seen: set[str] = set()
    total = 0
    for index, raw in enumerate(crits):
        path = f"criteria[{index}]"
        crit = _obj(raw, path, errors)
        if crit is None:
            continue
        _keys(crit, RUBRIC_CRIT_KEYS, path, errors)
        cid = crit.get("criterion_id")
        if not is_id(cid):
            errors.append(f"{path}.criterion_id must be a canonical lowercase ascii id")
        elif cid in seen:
            errors.append(f"{path}.criterion_id duplicate: {cid}")
        else:
            seen.add(cid)
        weight = crit.get("weight")
        if isinstance(weight, bool) or not isinstance(weight, int) or weight <= 0:
            errors.append(f"{path}.weight must be a positive integer")
        else:
            total += weight
        if not _nonempty(crit.get("description")):
            errors.append(f"{path}.description required")
    if not errors and total != 100:
        errors.append(f"criteria weights must sum to 100, got {total}")
    return errors


def weighted_total(criteria: list[dict[str, Any]]) -> float:
    return round(sum(c["weight"] * c["score"] for c in criteria) / 100, 1)


def fit_content_hash(doc: dict[str, Any]) -> str:
    return canonical_hash({k: v for k, v in doc.items() if k != "approval"})


@_guard_list
def validate_fit_score(doc: Any, rubric: Any, now: datetime | None = None, research: Any = None) -> list[str]:
    """A fit score is explainable only against the exact rubric it names; it may not add, drop or reweight criteria.

    rubric_sha256 only proves the score was made against the rubric supplied here; it cannot prove that
    rubric is the owner's genuine one. If research is supplied, company_id must match its company_id.
    """
    errors: list[str] = []
    rubric_errors = validate_rubric(rubric)
    if rubric_errors:
        return ["rubric invalid: " + "; ".join(rubric_errors)]
    doc = _common(doc, FIT_KEYS, errors)
    if doc is None:
        return errors
    if doc.get("record_type") != "fit_score":
        errors.append("record_type must be 'fit_score'")
    for key in ("fit_id", "job_ref", "company_id"):
        if not is_id(doc.get(key)):
            errors.append(f"{key} must be a canonical lowercase ascii id")
    if doc.get("decision_authority") != "human":
        errors.append("decision_authority must be 'human': a score is a suggestion, never a decision")
    decider = doc.get("decider")
    if not is_id(decider) or is_reserved_actor(decider):
        errors.append("decider must be a canonical, non-reserved human id")
    if research is not None:
        if not isinstance(research, dict) or research.get("company_id") != doc.get("company_id"):
            errors.append("company_id does not match the company research record")
    approval = _obj(doc.get("approval"), "approval", errors) if "approval" in doc else None
    if approval is None:
        errors.append("approval by the decider is required")
    else:
        _keys(approval, FIT_APPROVAL_KEYS, "approval", errors)
        if approval.get("approver_type") != "human" or approval.get("approved_by") != decider:
            errors.append("approval must be a human approval by the decider")
        if approval.get("content_hash") != fit_content_hash(doc):
            errors.append("approval content_hash does not match this fit score")
        when = strict_ts(approval.get("approved_at"))
        if when is None:
            errors.append("approval.approved_at must be a strict timestamp")
        elif now is not None and when - now > CLOCK_SKEW:
            errors.append("approval.approved_at is in the future")
    if doc.get("rubric_id") != rubric["rubric_id"]:
        errors.append("rubric_id does not match the supplied rubric")
    if doc.get("rubric_sha256") != rubric_hash(rubric):
        errors.append("rubric_sha256 does not match the supplied rubric")
    evidence_ids = _validate_evidence(doc.get("evidence"), errors)
    weights = {c["criterion_id"]: c["weight"] for c in rubric["criteria"]}
    crits = doc.get("criteria")
    if not isinstance(crits, list) or not crits:
        errors.append("criteria must be a non-empty list")
        return errors
    seen: set[str] = set()
    cited: set[str] = set()
    for index, raw in enumerate(crits):
        path = f"criteria[{index}]"
        crit = _obj(raw, path, errors)
        if crit is None:
            continue
        _keys(crit, FIT_CRIT_KEYS, path, errors)
        cid = crit.get("criterion_id")
        if cid not in weights:
            errors.append(f"{path}.criterion_id {cid!r} is not in the rubric; unlisted criteria cannot score")
            continue
        if cid in seen:
            errors.append(f"{path}.criterion_id duplicate: {cid}")
        seen.add(cid)
        weight = crit.get("weight")
        if isinstance(weight, bool) or weight != weights[cid]:
            errors.append(f"{path}.weight must equal the rubric weight {weights[cid]}")
        score = crit.get("score")
        if isinstance(score, bool) or not isinstance(score, int) or not 0 <= score <= 100:
            errors.append(f"{path}.score must be an integer 0..100")
        if not _nonempty(crit.get("rationale")):
            errors.append(f"{path}.rationale required")
        refs = crit.get("evidence_refs")
        if not isinstance(refs, list):
            errors.append(f"{path}.evidence_refs must be a list")
            continue
        if isinstance(score, int) and score > 0 and not refs:
            errors.append(f"{path}: a positive score needs evidence_refs")
        for ref in refs:
            if not isinstance(ref, str) or ref not in evidence_ids:
                errors.append(f"{path}.evidence_refs cites nonexistent evidence {ref!r}")
            else:
                cited.add(ref)
    for missing in sorted(set(weights) - seen):
        errors.append(f"rubric criterion {missing} is missing from the score")
    for eid in sorted(evidence_ids - cited):
        errors.append(f"evidence {eid} is not cited by any criterion")
    if not errors:
        total = doc.get("total")
        if isinstance(total, bool) or total != weighted_total(crits):
            errors.append(f"total must equal the weighted sum {weighted_total(crits)}")
        elif now is not None:
            require_now(now, CompanyError)
            errors.extend(evidence_problems(doc, now))
    return errors


@_guard_raise
def build_fit_score(rubric: dict[str, Any], assessments: dict[str, dict[str, Any]], evidence: list[dict[str, Any]],
                    fit_id: str, job_ref: str, company_id: str, decider: str, now: datetime) -> dict[str, Any]:
    """Compose a fit score from a rubric and record the named human decider's approval.

    The tool cannot authenticate the decider; it refuses reserved tool ids. Assessments for unlisted
    criteria are refused, not ignored.
    """
    require_now(now, CompanyError)
    errors = validate_rubric(rubric)
    if errors:
        raise CompanyError("rubric invalid: " + "; ".join(errors))
    if not is_id(decider) or is_reserved_actor(decider):
        raise CompanyError("decider must be a canonical, non-reserved human id")
    weights = {c["criterion_id"]: c["weight"] for c in rubric["criteria"]}
    extra = sorted(set(assessments) - set(weights))
    if extra:
        raise CompanyError(f"assessments for criteria not in the rubric: {extra}")
    criteria = [{"criterion_id": c["criterion_id"], "weight": c["weight"],
                 "score": assessments[c["criterion_id"]]["score"],
                 "rationale": assessments[c["criterion_id"]]["rationale"],
                 "evidence_refs": list(assessments[c["criterion_id"]].get("evidence_refs", []))}
                for c in rubric["criteria"] if c["criterion_id"] in assessments]
    doc = {"schema_version": "1.0", "synthetic": True, "live_evidence": False, "record_type": "fit_score",
           "fit_id": fit_id, "job_ref": job_ref, "company_id": company_id, "rubric_id": rubric["rubric_id"],
           "rubric_sha256": rubric_hash(rubric), "criteria": criteria, "evidence": evidence,
           "decision_authority": "human", "decider": decider, "total": weighted_total(criteria)}
    doc["approval"] = {"approved_by": decider, "approver_type": "human", "approved_at": now.isoformat(),
                       "content_hash": fit_content_hash(doc)}
    problems = validate_fit_score(doc, rubric)
    if problems:
        raise CompanyError("fit score invalid: " + "; ".join(problems))
    return doc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("--rubric", help="rubric JSON, required for fit_score documents")
    parser.add_argument("--research", help="company research JSON; fit_score company_id must match it")
    parser.add_argument("--now", help="strict ISO timestamp (default: current UTC)")
    args = parser.parse_args(argv)
    now = strict_ts(args.now) if args.now else datetime.now(timezone.utc)
    if now is None:
        parser.error("--now must be a strict timezone-aware ISO timestamp")
    doc = json.loads(Path(args.path).read_text(encoding="utf-8"))
    kind = doc.get("record_type") if isinstance(doc, dict) else None
    if kind == "company_research":
        errors = validate_company_research(doc, now)
    elif kind == "company_observations":
        errors = validate_observations(doc)
    elif kind == "fit_rubric":
        errors = validate_rubric(doc)
    elif kind == "fit_score" and args.rubric:
        errors = validate_fit_score(doc, json.loads(Path(args.rubric).read_text(encoding="utf-8")), now,
                                    json.loads(Path(args.research).read_text(encoding="utf-8")) if args.research else None)
    else:
        errors = ["unknown record_type, or fit_score without --rubric"]
    for err in errors:
        print(f"INVALID: {err}", file=sys.stderr)
    if errors:
        return 1
    print(json.dumps({"valid": True, "record_type": kind, "safety": SAFETY}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
