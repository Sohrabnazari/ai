#!/usr/bin/env python3
"""Global Brain contracts for milestones B5-B8. Offline; stdlib only; no network, no credentials, no clock.

B5 project brain isolation, B6 reviewed knowledge promotion, B7 versioned registries of skills, agents and
templates, B8 retention, export manifests and deletion with tombstones. Timestamps are always passed in.
Functions return new dicts and never mutate their inputs. Scope and trust are separate fields; folders,
paths and tags never grant access (docs/brain-taxonomy.md). Invariants: docs/brain-contracts.md.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
from datetime import datetime

SCOPES = ("global", "project", "private")
PROMOTION_STATES = ("candidate", "reviewed", "promoted", "rejected", "superseded")
PROMOTABLE_SENSITIVITY = ("public", "internal")
RECORD_CLASSES = ("source_record", "raw_import", "project_learning", "promoted_knowledge", "audit_event",
                  "registry_entry")
REGISTRY_KINDS = ("skill", "agent", "template")
SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
NAME_RE = re.compile(r"^[a-z][a-z0-9-]{0,63}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class BrainError(ValueError):
    """Base class for every refusal in this module."""


class IsolationError(BrainError):
    pass


class PromotionError(BrainError):
    pass


class RegistryError(BrainError):
    pass


class LifecycleError(BrainError):
    pass


class LegalHoldError(LifecycleError):
    pass


def canonical(obj) -> str:
    """Stable JSON: sorted keys, no whitespace, UTF-8 kept."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _ts(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


# ---------------------------------------------------------------- B5 project brain isolation

def project_brain(*, brain_id: str, project_id: str, owner: str, created_at: str) -> dict:
    """A Project Brain descriptor. Project-scoped records need a project owner; the owner is mandatory."""
    if not project_id or not owner:
        raise IsolationError("a project brain needs a project_id and an owner")
    return {"id": brain_id, "scope": "project", "project_id": project_id, "owner": owner,
            "grants": [], "created_at": created_at}


def grant_read(brain: dict, *, grantee_project_id: str, granted_by: str, granted_at: str) -> dict:
    """Only the owner can grant cross-project read access. Grants are explicit and read-only."""
    if granted_by != brain["owner"]:
        raise IsolationError("only the brain owner can grant access")
    if grantee_project_id == brain["project_id"]:
        raise IsolationError("the owning project already has access")
    out = copy.deepcopy(brain)
    if any(g["grantee_project_id"] == grantee_project_id for g in out["grants"]):
        return out
    out["grants"].append({"grantee_project_id": grantee_project_id, "access": "read",
                          "granted_by": granted_by, "granted_at": granted_at})
    return out


def authorize(brain: dict, *, requester_project_id: str, operation: str, record: dict) -> bool:
    """Allow one read or write, or raise IsolationError. Decided on scope and owner fields before content.

    - private records are never reachable from a project brain;
    - global records are read-only here and readable only when promoted and hash-verified;
    - project records must belong to this brain; writes need the owning project, reads may use a grant.
    """
    if operation not in ("read", "write"):
        raise IsolationError(f"unknown operation: {operation}")
    scope = record.get("scope")
    if scope == "private":
        raise IsolationError("private records are not reachable from a project brain")
    if scope == "global":
        if operation == "write":
            raise IsolationError("global records change only through promotion")
        return authorize_global_read(record)
    if scope != "project":
        raise IsolationError(f"unknown scope: {scope}")
    if record.get("project_id") != brain["project_id"]:
        raise IsolationError("record belongs to another project")
    if requester_project_id == brain["project_id"]:
        return True
    if operation == "read" and any(g["grantee_project_id"] == requester_project_id for g in brain["grants"]):
        return True
    raise IsolationError("requester has no grant for this project brain")


def authorize_global_read(record: dict) -> bool:
    """Global Brain knowledge is readable only as a promoted, hash-verified record."""
    if record.get("scope") != "global" or record.get("state") != "promoted":
        raise IsolationError("global read is allowed only through promoted records")
    verify_content_hash(record)
    return True


# ---------------------------------------------------------------- B6 reviewed promotion

def propose(*, record_id: str, proposer: str, project_id: str, title: str, content: str,
            source_refs: list, sensitivity: str, redaction_checked: bool, created_at: str,
            supersedes: str | None = None, version: int = 1) -> dict:
    """A project learning enters as a candidate. It stays in project scope until promoted."""
    if not proposer or not project_id:
        raise PromotionError("a candidate needs a proposer and a source project")
    if sensitivity not in PROMOTABLE_SENSITIVITY:
        raise PromotionError("only public or internal content can be proposed for global promotion")
    if not source_refs:
        raise PromotionError("a candidate needs at least one source reference")
    for ref in source_refs:
        if not ref.get("id") or not SHA256_RE.match(str(ref.get("digest", ""))):
            raise PromotionError("each source reference needs an id and a sha256 digest")
    if version < 1:
        raise PromotionError("version starts at 1")
    return {"id": record_id, "version": version, "supersedes": supersedes, "scope": "project",
            "project_id": project_id, "state": "candidate", "proposer": proposer, "title": title,
            "content": content, "content_hash": sha256_text(content),
            "source_refs": [dict(r) for r in source_refs], "sensitivity": sensitivity,
            "redaction_checked": bool(redaction_checked), "reviewer": None, "review_reason": None,
            "decided_at": None, "created_at": created_at}


def verify_content_hash(record: dict) -> bool:
    if not SHA256_RE.match(str(record.get("content_hash", ""))):
        raise PromotionError("content_hash is missing or malformed")
    if sha256_text(record.get("content", "")) != record["content_hash"]:
        raise PromotionError("content hash mismatch: content was altered after it was recorded")
    return True


def _require_state(record: dict, allowed: tuple, action: str) -> None:
    if record["state"] not in allowed:
        raise PromotionError(f"cannot {action} a record in state '{record['state']}'")


def review(record: dict, *, reviewer: str, approve: bool, reason: str, decided_at: str,
           reviewer_is_agent: bool = False) -> dict:
    """candidate -> reviewed (approve) or rejected. Refuses agent reviewers and self-review."""
    _require_state(record, ("candidate",), "review")
    verify_content_hash(record)
    if reviewer_is_agent:
        raise PromotionError("only a human can review a candidate for promotion")
    if reviewer == record["proposer"]:
        raise PromotionError("self-review refused: the proposer cannot review their own candidate")
    if not reason:
        raise PromotionError("a review needs a reason")
    out = copy.deepcopy(record)
    out.update(state="reviewed" if approve else "rejected", reviewer=reviewer, review_reason=reason,
               decided_at=decided_at)
    return out


def reject(record: dict, *, reviewer: str, reason: str, decided_at: str, reviewer_is_agent: bool = False) -> dict:
    """reviewed -> rejected, by a human who is not the proposer."""
    _require_state(record, ("reviewed",), "reject")
    if reviewer_is_agent or reviewer == record["proposer"] or not reason:
        raise PromotionError("rejection needs a human reviewer other than the proposer and a reason")
    out = copy.deepcopy(record)
    out.update(state="rejected", reviewer=reviewer, review_reason=reason, decided_at=decided_at)
    return out


def promote(record: dict, *, promoted_at: str) -> dict:
    """reviewed -> promoted. Produces the global copy (scope becomes global); the source stays unchanged."""
    _require_state(record, ("reviewed",), "promote")
    verify_content_hash(record)
    reviewer = record.get("reviewer")
    if not reviewer:
        raise PromotionError("promotion requires a human reviewer")
    if reviewer == record["proposer"]:
        raise PromotionError("promotion refused: the reviewer is the proposer")
    if record.get("redaction_checked") is not True:
        raise PromotionError("promotion requires a completed redaction and rights check")
    if not record.get("source_refs"):
        raise PromotionError("promotion requires a source reference")
    if record.get("sensitivity") not in PROMOTABLE_SENSITIVITY:
        raise PromotionError("private or restricted content is never promoted")
    out = copy.deepcopy(record)
    out.update(state="promoted", scope="global", decided_at=promoted_at)
    return out


def revise(promoted: dict, *, new_id: str, proposer: str, content: str, source_refs: list,
           redaction_checked: bool, created_at: str) -> dict:
    """Promoted content is immutable. A change is a new candidate version that supersedes it."""
    _require_state(promoted, ("promoted",), "revise")
    verify_content_hash(promoted)
    return propose(record_id=new_id, proposer=proposer, project_id=promoted["project_id"],
                   title=promoted["title"], content=content, source_refs=source_refs,
                   sensitivity=promoted["sensitivity"], redaction_checked=redaction_checked,
                   created_at=created_at, supersedes=promoted["id"], version=promoted["version"] + 1)


def supersede(old: dict, *, successor: dict) -> dict:
    """promoted -> superseded, only when a promoted successor names the old record in its supersedes link."""
    _require_state(old, ("promoted",), "supersede")
    if successor.get("supersedes") != old["id"] or successor.get("state") != "promoted":
        raise PromotionError("successor must be a promoted record that supersedes this one")
    out = copy.deepcopy(old)
    out["state"] = "superseded"
    return out


# ---------------------------------------------------------------- B7 versioned registries

def parse_semver(version: str) -> tuple:
    match = SEMVER_RE.match(str(version))
    if not match:
        raise RegistryError(f"version must be MAJOR.MINOR.PATCH: {version!r}")
    return tuple(int(part) for part in match.groups())


def registry_entry(*, kind: str, name: str, version: str, content: str, registered_by: str,
                   registered_at: str, supersedes: str | None = None, dependencies: tuple = ()) -> dict:
    """An immutable registry record. Only the content hash is stored; the content lives in the template repo."""
    if kind not in REGISTRY_KINDS:
        raise RegistryError(f"kind must be one of {', '.join(REGISTRY_KINDS)}")
    if not NAME_RE.match(name):
        raise RegistryError(f"invalid name: {name!r}")
    parse_semver(version)
    if supersedes is not None:
        parse_semver(supersedes)
    deps = [{"kind": d["kind"], "name": d["name"], "version": d["version"]} for d in dependencies]
    for dep in deps:
        if dep["kind"] not in REGISTRY_KINDS or not NAME_RE.match(dep["name"]):
            raise RegistryError("invalid dependency pin")
        parse_semver(dep["version"])
    return {"kind": kind, "name": name, "version": version, "content_hash": sha256_text(content),
            "supersedes": supersedes, "dependencies": deps, "registered_by": registered_by,
            "registered_at": registered_at}


def verify_entry_content(entry: dict, content: str) -> bool:
    return sha256_text(content) == entry["content_hash"]


def register(entries: list, entry: dict) -> list:
    """Return a new list with the entry appended. Re-registering identical content is a no-op.

    A different content hash under an existing (kind, name, version) is refused: versions never overwrite
    silently. supersedes must name an older existing version of the same kind and name. Every dependency pin
    must already be registered, so the dependency graph stays acyclic by construction.
    """
    key = (entry["kind"], entry["name"], entry["version"])
    for existing in entries:
        if (existing["kind"], existing["name"], existing["version"]) == key:
            if existing["content_hash"] == entry["content_hash"]:
                return list(entries)
            raise RegistryError(f"silent overwrite refused for {key}: content differs; publish a new version")
    if entry["supersedes"] is not None:
        target = [e for e in entries if (e["kind"], e["name"]) == (entry["kind"], entry["name"])
                  and e["version"] == entry["supersedes"]]
        if not target:
            raise RegistryError(f"supersedes {entry['supersedes']} is not registered for {entry['kind']}/{entry['name']}")
        if parse_semver(entry["supersedes"]) >= parse_semver(entry["version"]):
            raise RegistryError("a version can only supersede an older version")
    for dep in entry["dependencies"]:
        if not any((e["kind"], e["name"], e["version"]) == (dep["kind"], dep["name"], dep["version"])
                   for e in entries):
            raise RegistryError(f"dependency not registered: {dep['kind']}/{dep['name']}@{dep['version']}")
    return list(entries) + [copy.deepcopy(entry)]


def latest(entries: list, kind: str, name: str) -> dict | None:
    """Highest semantic version for one kind and name, or None."""
    matches = [e for e in entries if e["kind"] == kind and e["name"] == name]
    if not matches:
        return None
    return max(matches, key=lambda e: parse_semver(e["version"]))


# ---------------------------------------------------------------- B8 lifecycle

def validate_retention_policy(policy: dict) -> list:
    """Return a list of problems (empty when valid). Every record class must be covered: fail closed."""
    problems = []
    if not policy.get("id") or not isinstance(policy.get("version"), int) or policy["version"] < 1:
        problems.append("policy needs an id and a version >= 1")
    seen = set()
    for cls in policy.get("classes", []):
        name = cls.get("record_class")
        if name not in RECORD_CLASSES:
            problems.append(f"unknown record class: {name}")
            continue
        if name in seen:
            problems.append(f"duplicate record class: {name}")
        seen.add(name)
        days = cls.get("retention_days")
        if days is not None and (isinstance(days, bool) or not isinstance(days, int) or days < 1):
            problems.append(f"retention_days for {name} must be null or an integer >= 1")
    missing = [name for name in RECORD_CLASSES if name not in seen]
    if missing:
        problems.append("missing record classes: " + ", ".join(missing))
    return problems


def evaluate_retention(policy: dict, *, record_class: str, created_at: str, now: str,
                       legal_hold: bool = False) -> dict:
    """Return {'action': retain | eligible_for_deletion | hold, 'reason': ...}. Legal hold always wins."""
    problems = validate_retention_policy(policy)
    if problems:
        raise LifecycleError("invalid retention policy: " + "; ".join(problems))
    if record_class not in RECORD_CLASSES:
        raise LifecycleError(f"unknown record class: {record_class}")
    if legal_hold:
        return {"action": "hold", "reason": "legal hold active"}
    days = next(c["retention_days"] for c in policy["classes"] if c["record_class"] == record_class)
    if days is None:
        return {"action": "retain", "reason": "indefinite retention"}
    age = (_ts(now) - _ts(created_at)).days
    if age < 0:
        raise LifecycleError("now is before created_at")
    if age >= days:
        return {"action": "eligible_for_deletion", "reason": f"age {age} days >= retention {days} days"}
    return {"action": "retain", "reason": f"age {age} days < retention {days} days"}


def build_export_manifest(*, scope: str, exporter: str, exported_at: str, items: list) -> dict:
    """Hash every exported item. items: [{'id', 'record_class', 'content'}]. Content is not copied into the manifest."""
    if scope not in SCOPES:
        raise LifecycleError("unknown scope")
    ids = [item["id"] for item in items]
    if len(set(ids)) != len(ids):
        raise LifecycleError("duplicate item id in export")
    rows = []
    for item in sorted(items, key=lambda i: i["id"]):
        if item["record_class"] not in RECORD_CLASSES:
            raise LifecycleError(f"unknown record class: {item['record_class']}")
        rows.append({"id": item["id"], "record_class": item["record_class"],
                     "sha256": sha256_text(item["content"]), "bytes": len(item["content"].encode("utf-8"))})
    body = {"manifest_version": "1.0.0", "scope": scope, "exporter": exporter,
            "exported_at": exported_at, "items": rows}
    return dict(body, manifest_hash=sha256_text(canonical(body)))


def verify_export_manifest(manifest: dict, contents: dict) -> list:
    """Return a list of problems (empty when the export is intact). contents maps item id -> content."""
    problems = []
    body = {k: v for k, v in manifest.items() if k != "manifest_hash"}
    if sha256_text(canonical(body)) != manifest.get("manifest_hash"):
        problems.append("manifest_hash does not match the manifest body")
    listed = set()
    for row in manifest.get("items", []):
        listed.add(row["id"])
        if row["id"] not in contents:
            problems.append(f"missing content: {row['id']}")
        elif sha256_text(contents[row["id"]]) != row["sha256"]:
            problems.append(f"hash mismatch: {row['id']}")
    for extra in sorted(set(contents) - listed):
        problems.append(f"content not listed in manifest: {extra}")
    return problems


def _check_audit(entry, *, action: str, target_id: str, at: str, actor: str | None = None) -> None:
    if not isinstance(entry, dict) or not entry.get("id"):
        raise LifecycleError("an audit entry with an id is required")
    if entry.get("action") != action or entry.get("target_id") != target_id or entry.get("at") != at:
        raise LifecycleError("audit entry does not match this deletion step")
    if actor is not None and entry.get("actor") != actor:
        raise LifecycleError("audit entry actor does not match the requester")


def request_deletion(*, request_id: str, record_id: str, record_class: str, requester: str, reason: str,
                     requested_at: str, legal_hold: bool, audit_entry: dict) -> dict:
    """Open a deletion request. Requires a matching audit entry and is refused under legal hold."""
    if record_class not in RECORD_CLASSES:
        raise LifecycleError(f"unknown record class: {record_class}")
    if not reason:
        raise LifecycleError("a deletion request needs a reason")
    if legal_hold:
        raise LegalHoldError("legal hold is active; deletion refused")
    _check_audit(audit_entry, action="deletion_requested", target_id=record_id, at=requested_at, actor=requester)
    return {"id": request_id, "target_id": record_id, "record_class": record_class, "requester": requester,
            "reason": reason, "requested_at": requested_at, "state": "requested",
            "audit_entry_id": audit_entry["id"], "executed_at": None}


def execute_deletion(request: dict, *, content: str, legal_hold: bool, executed_at: str,
                     audit_entry: dict) -> tuple:
    """Execute a requested deletion. Returns (executed request, tombstone). The tombstone holds no content.

    The caller removes the payload from storage; this contract only proves the step was allowed and recorded.
    A hold placed after the request still blocks execution.
    """
    if request["state"] != "requested":
        raise LifecycleError(f"deletion is {request['state']}, not requested")
    if legal_hold:
        raise LegalHoldError("legal hold is active; deletion refused")
    _check_audit(audit_entry, action="deletion_executed", target_id=request["target_id"], at=executed_at)
    tombstone = {"id": f"tombstone:{request['target_id']}", "target_id": request["target_id"],
                 "record_class": request["record_class"], "deleted_at": executed_at,
                 "former_content_hash": sha256_text(content), "request_id": request["id"],
                 "deletion_audit_entry_id": audit_entry["id"], "reason": request["reason"]}
    executed = dict(copy.deepcopy(request), state="executed", executed_at=executed_at)
    return executed, tombstone
