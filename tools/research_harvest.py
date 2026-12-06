#!/usr/bin/env python3
"""Research ingestion (W8) and reviewed knowledge harvesting (E9). Offline; stdlib only; no network, no clock.

Both milestones feed one candidate shape. A candidate is a B6 record (tools/brain_contracts.propose) plus
provenance, license and consent flags and a review status. Promotion reuses the E6 approval pattern
(tools/approval_binding): the approval covers the SHA-256 of a canonical payload that names the candidate
content hash, provenance, flags and target scope, so any change to the candidate invalidates it.
Global promotion then runs the existing B6 review and promote steps; nothing here replaces them.
Timestamps are passed in, including the "now" used for approval expiry (it is required, never read from a clock).
Functions return new objects and never mutate their inputs.
"""
from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import approval_binding as ab  # noqa: E402
import brain_contracts as bc  # noqa: E402

SCOPE_RANK = {"private": 0, "project": 1, "global": 2}
REVIEW_STATUS = ("proposed", "approved", "rejected", "stale", "promoted")
KINDS = ("research_pattern", "task_learning")
LICENSE_OK = ("verified", "not_applicable")
CONSENT_VALUES = ("granted", "denied", "unknown")
MAX_CONTENT_CHARS = 2000  # a candidate is a short summary, not a copied corpus
HARVEST_SCOPES = ("private", "project")  # a harvest never starts wider than project
CAPABILITY = "knowledge.promote"
OPERATION = "promote_knowledge"


class IngestionError(bc.BrainError):
    pass


class HarvestError(bc.BrainError):
    pass


class ScopeError(bc.PromotionError):
    pass


# ---------------------------------------------------------------- W8 idempotent intake

def lookup_source(registry: list, source_id: str) -> dict:
    """Find a source in registry/agent-research-sources.json entries. License status is read from here, not the caller."""
    for entry in registry:
        if entry.get("id") == source_id:
            return entry
    raise IngestionError(f"source '{source_id}' is not in the research source registry")


def intake_source(ledger: list, source_id: str, *, registry: list, content_hash: str,
                  received_at: str) -> tuple[list, dict, bool]:
    """Record metadata for one source revision. Same source id, content hash and license status is a no-op.

    Returns (ledger, receipt, created). A changed hash or a changed license status appends revision n+1 and
    supersedes the prior receipt; candidates built on an older revision become stale (mark_stale, promote).
    Only metadata-only sources with no runtime dependency are accepted; license status comes from the registry.
    """
    source = lookup_source(registry, source_id)
    if not bc.SHA256_RE.fullmatch(str(content_hash)):
        raise IngestionError("content_hash must be a sha256 hex digest")
    if source.get("intake_mode") != "metadata-only":
        raise IngestionError("only metadata-only sources are ingested")
    if source.get("runtime_dependency") is not False:
        raise IngestionError("a source must not be a runtime dependency")
    if source.get("license_status") not in ("unknown", "verified", "restricted", "not_applicable"):
        raise IngestionError("license_status is missing or invalid")
    prior = [r for r in ledger if r["source_id"] == source_id]
    for r in prior:
        if r["content_hash"] == content_hash and r["license_status"] == source["license_status"] \
                and r["revision"] == max(x["revision"] for x in prior):
            return ledger, r, False
    receipt = {"source_id": source_id, "kind": "research_source", "revision": len(prior) + 1,
               "content_hash": content_hash, "license_status": source["license_status"],
               "trust": source.get("trust", "untrusted"),
               "supersedes_revision": max(x["revision"] for x in prior) if prior else None, "received_at": received_at}
    return ledger + [receipt], receipt, True


def latest_receipt(ledger: list, source_id: str) -> dict | None:
    rows = [r for r in ledger if r["source_id"] == source_id]
    return max(rows, key=lambda r: r["revision"]) if rows else None


def _cid(*parts) -> str:
    """Candidate id from canonical JSON of the parts, so field boundaries cannot be confused."""
    return "cand-" + bc.sha256_text(bc.canonical(list(parts)))[:16]


def _norm(text: str) -> str:
    """Collapse whitespace runs and trim; used only for digests where spacing carries no meaning."""
    return re.sub(r"\s+", " ", text).strip()


def _candidate(*, kind, cand_id, proposer, scope, project_id, title, content, evidence, sensitivity,
               redaction_checked, license_status, consent, provenance, created_at) -> dict:
    if scope not in SCOPE_RANK:
        raise bc.PromotionError(f"unknown scope: {scope}")
    if consent not in CONSENT_VALUES:
        raise bc.PromotionError("consent must be granted, denied or unknown")
    if not isinstance(content, str) or len(content) > MAX_CONTENT_CHARS:
        raise bc.PromotionError(f"content must be a string of at most {MAX_CONTENT_CHARS} characters")
    refs = [{"id": e["ref"], "digest": e["digest"]} for e in evidence]
    rec = bc.propose(record_id=cand_id, proposer=proposer, project_id=project_id, title=title, content=content,
                     source_refs=refs, sensitivity=sensitivity, redaction_checked=redaction_checked,
                     created_at=created_at)
    rec.update(scope=scope, kind=kind, review_status="proposed", license_status=license_status, consent=consent,
               provenance=provenance)
    return rec


def propose_pattern(ledger: list, *, source_id: str, proposer: str, project_id: str, title: str, content: str,
                    sensitivity: str, redaction_checked: bool, consent: str, created_at: str) -> dict:
    """A reviewed-pattern candidate from an ingested source. Its provenance pins the source revision hash."""
    receipt = latest_receipt(ledger, source_id)
    if receipt is None:
        raise IngestionError("source has no intake receipt; ingest it first")
    return _candidate(
        kind="research_pattern", cand_id=_cid(source_id, receipt["content_hash"], receipt["revision"], title, content), proposer=proposer,
        scope="project", project_id=project_id, title=title, content=content,
        evidence=[{"ref": source_id, "digest": receipt["content_hash"]}], sensitivity=sensitivity,
        redaction_checked=redaction_checked, license_status=receipt["license_status"], consent=consent,
        provenance={"source_kind": "research_source", "source_id": source_id, "task_id": None,
                    "source_revision": receipt["revision"], "source_hash": receipt["content_hash"],
                    "evidence": [{"kind": "source_metadata", "ref": source_id, "digest": receipt["content_hash"]}]},
        created_at=created_at)


# ---------------------------------------------------------------- E9 task harvesting

def harvest_task(ledger: list, task: dict, *, proposer: str, created_at: str) -> tuple[list, list]:
    """Turn a completed task's learnings into scoped candidates. Re-harvesting the same task output is a no-op.

    The task needs status 'done', a project id, a task id, evidence entries with a sha256 digest, and a
    consent value from the project owner. Candidates stay in the task's scope with review_status 'proposed'.
    Returns (ledger, new_candidates).
    """
    if task.get("status") != "done":
        raise HarvestError("only a completed task can propose learnings")
    for key in ("task_id", "project_id"):
        if not task.get(key):
            raise HarvestError(f"task needs {key}")
    evidence = task.get("evidence") or []
    if not evidence:
        raise HarvestError("a learning needs task evidence")
    for e in evidence:
        if not (e.get("kind") and e.get("ref") and bc.SHA256_RE.fullmatch(str(e.get("digest", "")))):
            raise HarvestError("each evidence entry needs kind, ref and a sha256 digest")
    learnings = task.get("learnings") or []
    if not learnings:
        raise HarvestError("task has no learnings to propose")
    scope = task.get("scope", "project")
    if scope not in HARVEST_SCOPES:
        raise HarvestError("harvested learnings start in private or project scope; widening needs a promotion approval")
    sid = f"task:{task['task_id']}"
    # Evidence and learning order carry no meaning and whitespace is collapsed, so the digest is stable under
    # reordering and reformatting. Consent, scope, sensitivity, redaction and project are part of the digest,
    # so changing any of them adds a revision and the older one goes stale.
    digest = bc.sha256_text(bc.canonical({
        "learnings": sorted(({"title": _norm(i["title"]), "content": _norm(i["content"])} for i in learnings),
                            key=bc.canonical),
        "evidence": sorted(evidence, key=bc.canonical),
        "consent": task.get("consent", "unknown"), "scope": scope, "project_id": task["project_id"],
        "sensitivity": task.get("sensitivity", "internal"),
        "redaction_checked": bool(task.get("redaction_checked", False))}))
    prior = [r for r in ledger if r["source_id"] == sid]
    if any(r["content_hash"] == digest for r in prior):
        return ledger, []
    receipt = {"source_id": sid, "kind": "task_harvest", "revision": len(prior) + 1, "content_hash": digest,
               "license_status": "not_applicable", "trust": "untrusted",
               "supersedes_revision": prior[-1]["revision"] if prior else None, "received_at": created_at}
    cands = []
    for item in learnings:
        cands.append(_candidate(
            kind="task_learning", cand_id=_cid(sid, digest, item["title"], item["content"]), proposer=proposer,
            scope=scope, project_id=task["project_id"], title=item["title"],
            content=item["content"], evidence=evidence, sensitivity=task.get("sensitivity", "internal"),
            redaction_checked=bool(task.get("redaction_checked", False)), license_status="not_applicable",
            consent=task.get("consent", "unknown"),
            provenance={"source_kind": "task", "source_id": sid, "task_id": task["task_id"],
                        "source_revision": receipt["revision"], "source_hash": digest,
                        "evidence": [dict(e) for e in evidence]},
            created_at=created_at))
    return ledger + [receipt], cands


# ---------------------------------------------------------------- reviewed promotion

def promotion_payload(candidate: dict, to_scope: str, allow_widening: bool) -> dict:
    """The exact action an approval covers. Review state is excluded; content, provenance, flags and scope are in."""
    bc.verify_content_hash(candidate)
    return {"operation": OPERATION, "target": candidate["id"],
            "candidate": {"kind": candidate["kind"], "scope": candidate["scope"], "project_id": candidate["project_id"],
                          "title": candidate["title"], "content_hash": candidate["content_hash"],
                          "source_refs": candidate["source_refs"], "provenance": candidate["provenance"],
                          "license_status": candidate["license_status"], "consent": candidate["consent"],
                          "sensitivity": candidate["sensitivity"], "redaction_checked": candidate["redaction_checked"]},
            "to_scope": to_scope, "scope_widening": bool(allow_widening)}


def _scope_check(candidate: dict, to_scope: str, allow_widening: bool) -> None:
    if to_scope not in SCOPE_RANK:
        raise ScopeError(f"unknown target scope: {to_scope}")
    cur = SCOPE_RANK[candidate["scope"]]
    new = SCOPE_RANK[to_scope]
    if new < cur:
        raise ScopeError("promotion cannot narrow scope")
    if new > cur and not allow_widening:
        raise ScopeError("widening scope needs an explicit widening approval")
    if new == cur and allow_widening:
        raise ScopeError("widening flag set but scope does not widen")


def _gate(candidate: dict) -> None:
    if candidate["review_status"] in ("rejected", "stale", "promoted"):
        raise bc.PromotionError(f"candidate is {candidate['review_status']}")
    if candidate.get("license_status") not in LICENSE_OK:
        raise bc.PromotionError(f"license_status '{candidate.get('license_status')}' blocks promotion")
    if candidate.get("consent") != "granted":
        raise bc.PromotionError(f"consent '{candidate.get('consent')}' blocks promotion")
    prov = candidate.get("provenance") or {}
    if not (prov.get("source_id") and prov.get("evidence") and prov.get("source_hash")):
        raise bc.PromotionError("candidate lacks provenance (source, evidence)")
    if prov.get("source_kind") == "task" and not prov.get("task_id"):
        raise bc.PromotionError("task learning lacks task id")


def request_promotion(candidate: dict, *, request_id: str, requester: str, to_scope: str, policy_version: str,
                      requested_at: str, expires_at: str, allow_widening: bool = False) -> dict:
    """A pending approval request bound to the candidate payload hash. Never approved by this function."""
    _gate(candidate)
    _scope_check(candidate, to_scope, allow_widening)
    return ab.request(request_id=request_id, requester=requester, capability=CAPABILITY,
                      payload=promotion_payload(candidate, to_scope, allow_widening), policy_version=policy_version,
                      base_revision=candidate["content_hash"], requested_at=requested_at, expires_at=expires_at)


def _outdated(candidate: dict, latest: dict) -> bool:
    prov = candidate["provenance"]
    return latest["content_hash"] != prov["source_hash"] or latest["revision"] != prov["source_revision"]


def mark_stale(candidates: list, ledger: list) -> list:
    """Candidates whose source has a newer, different revision become stale and cannot be promoted."""
    out = []
    for c in candidates:
        latest = latest_receipt(ledger, c["provenance"]["source_id"])
        if latest and _outdated(c, latest) and c["review_status"] != "promoted":
            c = {**copy.deepcopy(c), "review_status": "stale"}
        out.append(c)
    return out


def _verify_approval_record(approval: dict) -> None:
    """Do not trust a dict only because it says 'approved': re-check who decided and what was hashed."""
    if approval.get("state") != "approved" or approval.get("capability") != CAPABILITY:
        raise bc.PromotionError("approval is not an approved knowledge.promote record")
    approver, requester = approval.get("approver"), approval.get("requester")
    if not approver or not requester or bc._ident(approver, bc.PromotionError) == bc._ident(requester, bc.PromotionError):
        raise bc.PromotionError("approval needs a decider who is not the requester")
    if not approval.get("decided_at") or not isinstance(approval.get("payload"), dict):
        raise bc.PromotionError("approval record is incomplete")
    if ab.payload_hash(approval["payload"]) != approval.get("payload_hash"):
        raise bc.PromotionError("approval payload does not match its recorded hash")


def promote(candidate: dict, approval: dict, *, to_scope: str, policy_version: str, promoted_at: str,
            now: str, ledger: list, allow_widening: bool = False) -> dict:
    """Promote only with a recorded human approval that still matches this exact candidate and target scope."""
    if not now:
        raise bc.PromotionError("an explicit 'now' is required to check approval expiry")
    if not isinstance(ledger, list):
        raise bc.PromotionError("the intake ledger is required for the stale check")
    _gate(candidate)
    latest = latest_receipt(ledger, candidate["provenance"]["source_id"])
    if latest is None:
        raise bc.PromotionError("candidate source has no receipt in the ledger")
    if _outdated(candidate, latest):
        raise bc.PromotionError("source changed since the candidate was proposed; candidate is stale")
    _scope_check(candidate, to_scope, allow_widening)
    _verify_approval_record(approval)
    ok, why = ab.check(approval, payload=promotion_payload(candidate, to_scope, allow_widening),
                       base_revision=candidate["content_hash"], policy_version=policy_version, now=now)
    if not ok:
        raise bc.PromotionError(f"approval does not cover this candidate: {why}")
    if not candidate.get("redaction_checked"):
        raise bc.PromotionError("promotion requires a completed redaction and rights check")
    reviewed = bc.review(candidate, reviewer=approval["approver"], approve=True,
                         reason=approval["decision_reason"] or "approved", decided_at=approval["decided_at"])
    if to_scope == "global":
        out = bc.promote(reviewed, promoted_at=promoted_at)
    else:
        out = copy.deepcopy(reviewed)
        out["state"] = "promoted"
    out.update(review_status="promoted", scope=to_scope, approval_id=approval["id"],
               approval_hash=approval["payload_hash"], decided_at=promoted_at)
    return out


def validate_candidate(c: dict) -> list:
    """Structural problems of a stored candidate, empty when sound. Complements the JSON schema."""
    problems = []
    try:
        bc.verify_content_hash(c)
    except bc.PromotionError as exc:
        problems.append(str(exc))
    if c.get("review_status") not in REVIEW_STATUS:
        problems.append("review_status invalid")
    if c.get("scope") not in SCOPE_RANK:
        problems.append("scope invalid")
    if c.get("kind") not in KINDS:
        problems.append("kind invalid")
    prov = c.get("provenance") or {}
    if not (prov.get("source_id") and prov.get("evidence")):
        problems.append("provenance needs source_id and evidence")
    if c.get("kind") == "task_learning" and not prov.get("task_id"):
        problems.append("task learning needs task_id")
    if c.get("review_status") == "promoted":
        if not c.get("approval_hash"):
            problems.append("promoted candidate has no approval hash")
        if c.get("license_status") not in LICENSE_OK or c.get("consent") != "granted":
            problems.append("promoted candidate has unresolved license or consent")
    return problems


def main(argv: list) -> int:
    if len(argv) != 2:
        print("usage: research_harvest.py <example.json>")
        return 2
    data = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    bad = {c["id"]: p for c in data.get("candidates", []) if (p := validate_candidate(c))}
    for cid, p in bad.items():
        print(f"{cid}: {'; '.join(p)}")
    print("ok" if not bad else "invalid")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
