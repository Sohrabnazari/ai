#!/usr/bin/env python3
"""N5 offline job evaluation and tailored application preparation. Draft-only, human-approved, never submits.

Evaluation scores a job's explicit criteria against a verified profile and cites claim ids as evidence.
Preparation may only select and reorder claims already in the verified profile; claim text, employers and
dates are copied from the profile, never from the caller. No network, no real data, stdlib only.
Validators return error lists and do not raise on malformed input.
"""
from __future__ import annotations

import datetime as dt
import functools
import hashlib
import importlib.util
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

_TOOLS = Path(__file__).resolve().parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, _TOOLS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


career_jobs = _load("career_jobs")          # N3 import record validation
visibility = _load("personal_visibility_v4_v11_v14")  # draft-first forbidden-state scan

SCHEMA_VERSION = "1.0"
CLAIM_KINDS = ("skill", "employment", "achievement", "education")
PREP_STATES = ("draft", "approved", "rejected")
ID_RE = re.compile(r"[a-z][a-z0-9_-]{0,62}")
JOB_ID_RE = re.compile(r"job_[0-9a-f]{16}")
DATE_RE = re.compile(r"\d{4}-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?")
SHA_RE = re.compile(r"[0-9a-f]{64}")
CLAIM_FIELDS = ("claim_id", "kind", "text", "employer", "start", "end", "evidence_ref")

TOP_KEYS = {"schema_version", "synthetic", "live_evidence", "profile", "job", "evaluation", "preparation"}
PROFILE_KEYS = {"profile_id", "claims"}
CLAIM_KEYS = {"claim_id", "kind", "text", "employer", "start", "end", "evidence_ref", "verified"}
CLAIM_REQUIRED = {"claim_id", "kind", "text", "evidence_ref", "verified"}
JOB_KEYS = {"job_id", "content_sha256"}
EVAL_KEYS = {"evaluation_id", "job_id", "job_captured_at", "job_content_sha256", "profile_sha256", "criteria", "results", "score",
             "suggestion", "decision", "review_state", "adapter_trust"}
CRITERION_KEYS = {"criterion_id", "description", "weight", "keywords", "claim_kinds"}
PREP_KEYS = {"preparation_id", "job_id", "job_content_sha256", "evaluation_sha256", "profile_sha256", "selected_claim_ids",
             "selected_claims", "body", "content_sha256", "state", "approval", "submission_state", "auto_submit"}
APPROVAL_KEYS = {"approver", "approver_type", "approved_at", "content_sha256", "job_content_sha256",
                 "evaluation_sha256", "profile_sha256"}
# Names of tools and automation. Never acceptable as a human identity, in addition to any per-record tool ids.
RESERVED_IDS = frozenset({"tool", "agent", "bot", "system", "automation", "assistant", "model", "llm", "claude", "codex",
                          "aihawk", "crm-tool", "fake-keyword-overlap", "scheduler", "cron", "script", "robot", "service"})


class EvaluationError(ValueError):
    pass


def guard(error_cls):
    """Turn any unexpected exception from malformed input into the module error."""
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                return fn(*args, **kwargs)
            except error_cls:
                raise
            except (KeyError, TypeError, AttributeError, ValueError, IndexError) as error:  # malformed input only
                raise error_cls(f"{fn.__name__}: malformed input ({type(error).__name__}: {error})") from error
        return wrapper
    return deco


def canon(obj: Any) -> str:
    """Canonical JSON text; distinguishes 3 from 3.0 and 1 from true."""
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def same(a: Any, b: Any) -> bool:
    try:
        return canon(a) == canon(b)
    except (TypeError, ValueError):
        return False


def reserved_id(value: str) -> bool:
    return _norm_text(value) in RESERVED_IDS


def human_id_errors(value: Any, path: str, forbidden: Any = ()) -> list[str]:
    """A human identity must be a plain id and must not equal any tool id the caller can see.

    RESERVED_IDS is only a secondary hint against obvious tool names; it is NOT a security control. The control for
    approvers is the explicit allowlist; for CRM actors it is the human-actor requirement plus the tool-id rule.
    """
    if not _valid_id(value):
        return [f"{path} must match [a-z][a-z0-9_-]* (ASCII lowercase)"]
    seen = {_norm_text(f) for f in (forbidden or ()) if isinstance(f, str)}
    if _norm_text(value) in seen:
        return [f"{path} '{value}' is a tool identity used elsewhere and cannot be a human"]
    if reserved_id(value):
        return [f"{path} '{value}' uses a reserved tool name (hint only; approvers are controlled by the allowlist)"]
    return []


def canonical_hash(obj: Any) -> str:
    return hashlib.sha256(canon(obj).encode("utf-8")).hexdigest()


def _norm_text(text: str) -> str:
    return unicodedata.normalize("NFKC", text).casefold()


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9+#]+", _norm_text(text), flags=re.ASCII)


def _valid_id(value: Any) -> bool:
    return isinstance(value, str) and ID_RE.fullmatch(value) is not None


def _ne(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _need(obj: dict, required: set, path: str, errors: list) -> None:
    for key in sorted(required - set(obj)):
        errors.append(f"{path}: missing key '{key}'")


def _strict(obj: dict, allowed: set, required: set, path: str, errors: list) -> None:
    for key in obj:
        if key not in allowed:
            errors.append(f"{path}: unknown key '{key}'")
    _need(obj, required, path, errors)


def _unique_ids(ids: list, path: str, errors: list) -> None:
    seen: dict = {}
    for i in ids:
        if not isinstance(i, str):
            continue
        folded = _norm_text(i)
        if folded in seen:
            errors.append(f"{path}: duplicate id '{i}' (collides with '{seen[folded]}' after normalization)")
        seen[folded] = i


def _require(errors: list[str]) -> None:
    if errors:
        raise EvaluationError("; ".join(errors))


def _ts(value: Any):
    try:
        return career_jobs.parse_ts(value)
    except career_jobs.JobContractError:
        return None


def _ts_ok(value: Any) -> bool:
    return _ts(value) is not None


# ------------------------------------------------------------ profile
def validate_profile(profile: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(profile, dict):
        return ["profile must be an object"]
    _strict(profile, PROFILE_KEYS, PROFILE_KEYS, "profile", errors)
    if not _valid_id(profile.get("profile_id")):
        errors.append("profile.profile_id must match [a-z][a-z0-9_-]* (ASCII lowercase)")
    claims = profile.get("claims")
    if not isinstance(claims, list) or not claims:
        errors.append("profile.claims must be a non-empty list")
        return errors
    ids = []
    for n, claim in enumerate(claims):
        path = f"claim[{n}]"
        if not isinstance(claim, dict):
            errors.append(f"{path} must be an object")
            continue
        _strict(claim, CLAIM_KEYS, CLAIM_REQUIRED, path, errors)
        cid = claim.get("claim_id")
        ids.append(cid)
        if not _valid_id(cid):
            errors.append(f"{path}.claim_id must match [a-z][a-z0-9_-]* (ASCII lowercase): {cid!r}")
        if claim.get("kind") not in CLAIM_KINDS:
            errors.append(f"{path}.kind must be one of {CLAIM_KINDS}")
        if not _ne(claim.get("text")):
            errors.append(f"{path}.text must be a non-empty string")
        if not _ne(claim.get("evidence_ref")):
            errors.append(f"{path}.evidence_ref must be a non-empty string")
        if claim.get("verified") is not True:
            errors.append(f"{path}.verified must be true; unverified claims cannot be in the verified profile")
        for field in ("start", "end"):
            v = claim.get(field)
            if v is not None and not (isinstance(v, str) and DATE_RE.fullmatch(v)):
                errors.append(f"{path}.{field} must be YYYY-MM[-DD] or null")
        emp = claim.get("employer")
        if emp is not None and not _ne(emp):
            errors.append(f"{path}.employer must be a non-empty string or null")
        if claim.get("kind") == "employment" and not _ne(emp):
            errors.append(f"{path}: employment claims need an employer")
    _unique_ids(ids, "profile.claims", errors)
    return errors


def profile_hash(profile: dict) -> str:
    return canonical_hash(profile)


# ------------------------------------------------------------ criteria and evaluation
def validate_criteria(criteria: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(criteria, list) or not criteria:
        return ["criteria must be a non-empty list"]
    ids = []
    for n, c in enumerate(criteria):
        path = f"criterion[{n}]"
        if not isinstance(c, dict):
            errors.append(f"{path} must be an object")
            continue
        _strict(c, CRITERION_KEYS, CRITERION_KEYS, path, errors)
        ids.append(c.get("criterion_id"))
        if not _valid_id(c.get("criterion_id")):
            errors.append(f"{path}.criterion_id must match [a-z][a-z0-9_-]* (ASCII lowercase)")
        if not _ne(c.get("description")):
            errors.append(f"{path}.description required")
        w = c.get("weight")
        if not isinstance(w, int) or isinstance(w, bool) or not 1 <= w <= 10:
            errors.append(f"{path}.weight must be an integer 1..10")
        kws = c.get("keywords")
        if not isinstance(kws, list) or not kws or not all(_ne(k) and _tokens(k) for k in kws):
            errors.append(f"{path}.keywords must be a non-empty list of ASCII-matchable strings")
        kinds = c.get("claim_kinds")
        if not isinstance(kinds, list) or not kinds or not all(k in CLAIM_KINDS for k in kinds):
            errors.append(f"{path}.claim_kinds must be a non-empty list of {CLAIM_KINDS}")
    _unique_ids(ids, "criteria", errors)
    return errors


def _claim_matches(claim: dict, criterion: dict) -> bool:
    if claim["kind"] not in criterion["claim_kinds"]:
        return False
    hay = " " + " ".join(_tokens(claim["text"])) + " "
    return any(" " + " ".join(_tokens(k)) + " " in hay for k in criterion["keywords"])


def _score_results(profile: dict, criteria: list[dict]) -> tuple[list[dict], dict]:
    results = []
    for c in criteria:
        refs = sorted(cl["claim_id"] for cl in profile["claims"] if _claim_matches(cl, c))
        results.append({"criterion_id": c["criterion_id"], "weight": c["weight"], "met": bool(refs), "evidence_refs": refs})
    den = sum(r["weight"] for r in results)
    num = sum(r["weight"] for r in results if r["met"])
    return results, {"numerator": num, "denominator": den, "percent": round(100 * num / den, 1)}


def _suggestion(percent: float) -> str:
    return "pursue" if percent >= 70 else "consider" if percent >= 40 else "skip"


@guard(EvaluationError)
def evaluate_job(job_record: dict, profile: dict, criteria: list[dict], evaluation_id: str) -> dict:
    try:
        career_jobs.validate_import_record(job_record)
    except (career_jobs.JobContractError, KeyError, TypeError) as error:
        raise EvaluationError(f"job record invalid: {error}") from error
    _require(validate_profile(profile) + validate_criteria(criteria))
    if not _valid_id(evaluation_id):
        raise EvaluationError("evaluation_id must match [a-z][a-z0-9_-]*")
    results, score = _score_results(profile, criteria)
    return {
        "evaluation_id": evaluation_id, "job_id": job_record["opportunity"]["job_id"],
        "job_captured_at": job_record["opportunity"]["captured_at"], "job_content_sha256": job_record["content_sha256"], "profile_sha256": profile_hash(profile),
        "criteria": json.loads(json.dumps(criteria)), "results": results, "score": score,
        "suggestion": _suggestion(score["percent"]), "decision": "not_decided", "review_state": "pending",
        "adapter_trust": "untrusted_suggestion",
    }


def validate_evaluation(ev: Any, profile: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(ev, dict):
        return ["evaluation must be an object"]
    perr = validate_profile(profile)
    if perr:
        return perr
    _strict(ev, EVAL_KEYS, EVAL_KEYS, "evaluation", errors)
    if not _valid_id(ev.get("evaluation_id")):
        errors.append("evaluation.evaluation_id is not a valid id")
    if not (isinstance(ev.get("job_id"), str) and JOB_ID_RE.fullmatch(ev["job_id"])):
        errors.append("evaluation.job_id must look like job_<16 hex>")
    if not _ts_ok(ev.get("job_captured_at")):
        errors.append("evaluation.job_captured_at must be a timezone-aware timestamp")
    for f in ("job_content_sha256", "profile_sha256"):
        if not (isinstance(ev.get(f), str) and SHA_RE.fullmatch(ev[f])):
            errors.append(f"evaluation.{f} must be a sha256 hex digest")
    if ev.get("profile_sha256") != profile_hash(profile):
        errors.append("evaluation.profile_sha256 does not match the profile")
    if ev.get("decision") != "not_decided" or ev.get("review_state") != "pending":
        errors.append("evaluation is a suggestion: decision must be 'not_decided' and review_state 'pending'")
    if ev.get("adapter_trust") != "untrusted_suggestion":
        errors.append("evaluation.adapter_trust must be 'untrusted_suggestion'")
    cerr = validate_criteria(ev.get("criteria"))
    errors += cerr
    if cerr:
        return errors
    results, score = _score_results(profile, ev["criteria"])
    if not same(ev.get("results"), results):
        errors.append("evaluation.results do not match recomputation from criteria and profile (forged or stale)")
    if not same(ev.get("score"), score):
        errors.append("evaluation.score does not match recomputation (forged or stale)")
    if ev.get("suggestion") != _suggestion(score["percent"]):
        errors.append("evaluation.suggestion does not match recomputed score")
    return errors


# ------------------------------------------------------------ preparation
def render_body(job_id: str, claims: list[dict]) -> str:
    lines = [f"Application preparation for {job_id}", ""]
    for c in claims:
        span = (c.get("start") or "") + ("/" + c["end"] if c.get("end") else "")
        meta = ", ".join(x for x in (c.get("employer"), span) if x)
        lines.append(f"- [{c['kind']}] {c['text']}" + (f" ({meta})" if meta else ""))
    return "\n".join(lines)


def _prep_hash(job_id: str, job_content_sha256: str, evaluation_sha256: str, profile_sha256: str,
               ids: list[str], body: str) -> str:
    return canonical_hash({"job_id": job_id, "job_content_sha256": job_content_sha256, "evaluation_sha256": evaluation_sha256,
                           "profile_sha256": profile_sha256, "claim_ids": ids, "body": body})


def _copy_claim(c: dict) -> dict:
    return {k: c.get(k) for k in CLAIM_FIELDS}


@guard(EvaluationError)
def prepare_application(evaluation: dict, profile: dict, selected_claim_ids: list[str], preparation_id: str) -> dict:
    """Select and order existing profile claims. The caller supplies ids only; text, employers and dates come from the profile."""
    _require(validate_evaluation(evaluation, profile))
    if not _valid_id(preparation_id):
        raise EvaluationError("preparation_id must match [a-z][a-z0-9_-]*")
    if not isinstance(selected_claim_ids, list) or not selected_claim_ids:
        raise EvaluationError("select at least one claim id")
    by_id = {c["claim_id"]: c for c in profile["claims"]}
    ids: list[str] = []
    for cid in selected_claim_ids:
        if not isinstance(cid, str) or cid not in by_id:
            raise EvaluationError(f"claim id {cid!r} is not in the verified profile (exact match required; no new claims)")
        if cid in ids:
            raise EvaluationError(f"claim id {cid!r} selected twice")
        ids.append(cid)
    body = render_body(evaluation["job_id"], [by_id[i] for i in ids])
    ev_sha, prof_sha = canonical_hash(evaluation), profile_hash(profile)
    return {
        "preparation_id": preparation_id, "job_id": evaluation["job_id"], "job_content_sha256": evaluation["job_content_sha256"],
        "evaluation_sha256": ev_sha, "profile_sha256": prof_sha, "selected_claim_ids": ids,
        "selected_claims": [_copy_claim(by_id[i]) for i in ids],
        "body": body, "content_sha256": _prep_hash(evaluation["job_id"], evaluation["job_content_sha256"], ev_sha, prof_sha, ids, body),
        "state": "draft", "approval": None,
        "submission_state": "not_submitted", "auto_submit": False,
    }


def _approved_at_errors(approved_at: Any, evaluation: dict, now: Any, path: str) -> list[str]:
    at = _ts(approved_at)
    if at is None:
        return [f"{path} must be a timezone-aware timestamp"]
    limit = _ts(now) if now is not None else dt.datetime.now(dt.timezone.utc)
    if limit is None:
        return ["now must be a timezone-aware timestamp"]
    errors = []
    if at > limit:
        errors.append(f"{path} is in the future")
    captured = _ts(evaluation.get("job_captured_at"))
    if captured is not None and at < captured:
        errors.append(f"{path} is before the job was imported ({evaluation['job_captured_at']})")
    return errors


@guard(EvaluationError)
def approve_preparation(prep: dict, evaluation: dict, profile: dict, approver: str, approver_type: str, approved_at: str,
                        allowed_approvers: Any, tool_ids: Any = (), now: Any = None) -> dict:
    """Record a human approval bound to every hash the draft depends on. The approver must be on an explicit allowlist."""
    _require(validate_preparation(prep, evaluation, profile))
    if approver_type != "human":
        raise EvaluationError("only a human can approve a preparation")
    if not isinstance(allowed_approvers, (set, frozenset, list, tuple)) or not allowed_approvers:
        raise EvaluationError("an explicit non-empty allowlist of approvers is required")
    _require(human_id_errors(approver, "approver", tool_ids))
    if approver not in allowed_approvers:
        raise EvaluationError(f"approver '{approver}' is not on the approver allowlist")
    if prep["state"] != "draft":
        raise EvaluationError("only a draft can be approved")
    _require(_approved_at_errors(approved_at, evaluation, now, "approved_at"))
    out = json.loads(json.dumps(prep))
    out["approval"] = {"approver": approver, "approver_type": "human", "approved_at": approved_at,
                       "content_sha256": prep["content_sha256"], "job_content_sha256": prep["job_content_sha256"],
                       "evaluation_sha256": prep["evaluation_sha256"], "profile_sha256": prep["profile_sha256"]}
    out["state"] = "approved"
    return out


@guard(EvaluationError)
def edit_preparation(prep: dict, evaluation: dict, profile: dict, selected_claim_ids: list[str]) -> dict:
    """Re-select claims. The result is a fresh draft: approval is cleared and the content hash changes."""
    return prepare_application(evaluation, profile, selected_claim_ids, prep["preparation_id"])


def mark_submitted(*_args, **_kwargs):
    raise EvaluationError("submission is a human action; this tool never submits or marks an application submitted")


def validate_preparation(prep: Any, evaluation: Any, profile: Any, allowed_approvers: Any = None,
                         tool_ids: Any = (), now: Any = None) -> list[str]:
    if not isinstance(prep, dict):
        return ["preparation must be an object"]
    errors = validate_evaluation(evaluation, profile)
    if errors:
        return errors
    _strict(prep, PREP_KEYS, PREP_KEYS, "preparation", errors)
    if errors:
        return errors
    if prep["state"] not in PREP_STATES:
        errors.append(f"preparation.state must be one of {PREP_STATES}")
    if prep["submission_state"] != "not_submitted" or prep["auto_submit"] is not False:
        errors.append("preparation must carry submission_state 'not_submitted' and auto_submit false")
    if prep["job_id"] != evaluation["job_id"]:
        errors.append("preparation.job_id does not match the evaluation")
    if prep["job_content_sha256"] != evaluation["job_content_sha256"]:
        errors.append("preparation.job_content_sha256 does not match the evaluation")
    if prep["evaluation_sha256"] != canonical_hash(evaluation):
        errors.append("preparation.evaluation_sha256 does not match the evaluation")
    if prep["profile_sha256"] != profile_hash(profile):
        errors.append("preparation.profile_sha256 does not match the profile")
    ids = prep["selected_claim_ids"]
    by_id = {c["claim_id"]: c for c in profile["claims"]}
    if not isinstance(ids, list) or not ids or not all(isinstance(i, str) for i in ids):
        return errors + ["preparation.selected_claim_ids must be a non-empty list of strings"]
    if len(set(ids)) != len(ids):
        errors.append("preparation selects a claim twice")
    unknown = [i for i in ids if i not in by_id]
    if unknown:
        return errors + [f"preparation selects claims not in the verified profile: {unknown}"]
    if not same(prep["selected_claims"], [_copy_claim(by_id[i]) for i in ids]):
        errors.append("preparation.selected_claims differ from the profile claims (new or altered claim content)")
    if prep["body"] != render_body(prep["job_id"], [by_id[i] for i in ids]):
        errors.append("preparation.body is not the deterministic rendering of the selected profile claims (injected content)")
    if prep["content_sha256"] != _prep_hash(prep["job_id"], prep["job_content_sha256"], prep["evaluation_sha256"],
                                                prep["profile_sha256"], ids, prep["body"]):
        errors.append("preparation.content_sha256 does not match its content")
    a = prep["approval"]
    if prep["state"] == "approved":
        if not isinstance(a, dict):
            errors.append("approved preparation requires an approval object")
        else:
            _strict(a, APPROVAL_KEYS, APPROVAL_KEYS, "preparation.approval", errors)
            if a.get("approver_type") != "human":
                errors.append("approval must be by a human")
            errors += human_id_errors(a.get("approver"), "approval.approver", tool_ids)
            if allowed_approvers is not None and a.get("approver") not in allowed_approvers:
                errors.append("approval.approver is not on the approver allowlist")
            for key in ("content_sha256", "job_content_sha256", "evaluation_sha256", "profile_sha256"):
                if a.get(key) != prep[key]:
                    errors.append(f"approval is not bound to the current {key}; re-approve after changes")
            errors += _approved_at_errors(a.get("approved_at"), evaluation, now, "approval.approved_at")
    elif a is not None:
        errors.append("only an approved preparation carries an approval")
    return errors


# ------------------------------------------------------------ bundle
def validate_bundle(doc: Any, allowed_approvers: Any = None, tool_ids: Any = (), now: Any = None) -> list[str]:
    errors: list[str] = []
    if not isinstance(doc, dict):
        return ["$ must be an object"]
    for key in doc:
        if key not in TOP_KEYS:
            errors.append(f"$: unknown key '{key}'")
    if doc.get("schema_version") != SCHEMA_VERSION:
        errors.append("schema_version must be '1.0'")
    if doc.get("synthetic") is not True:
        errors.append("document must declare synthetic=true")
    if doc.get("live_evidence") is not False:
        errors.append("document must declare live_evidence=false")
    visibility._scan_states(doc, "$", errors)
    job, ev = doc.get("job"), doc.get("evaluation")
    if not isinstance(job, dict) or set(job) != JOB_KEYS:
        errors.append("job must be an object with exactly job_id and content_sha256")
    elif isinstance(ev, dict) and (job["job_id"] != ev.get("job_id") or job["content_sha256"] != ev.get("job_content_sha256")):
        errors.append("job reference does not match the evaluation")
    errors += validate_evaluation(ev, doc.get("profile"))
    if doc.get("preparation") is not None:
        prep = doc["preparation"]
        if isinstance(prep, dict) and prep.get("state") == "approved" and (
                not isinstance(allowed_approvers, (set, frozenset, list, tuple)) or not allowed_approvers):
            errors.append("an approved preparation needs an explicit non-empty approver allowlist to validate")
        errors += validate_preparation(prep, ev, doc.get("profile"), allowed_approvers, tool_ids, now)
    return errors
