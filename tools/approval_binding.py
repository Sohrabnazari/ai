#!/usr/bin/env python3
"""Approvals bound to an exact action payload (milestone E6). Offline; no credential, no network.

An approval covers one canonical payload and its SHA-256 hash. It stops being valid when the payload or the
base revision changes, when it expires, or when the policy version moves on. An agent never approves its own
action. Records are plain dicts so any runtime can store them durably.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

STATES = ("pending", "approved", "denied", "invalidated", "expired")


def canonical(payload: dict) -> str:
    """Stable JSON: sorted keys, no whitespace, UTF-8 characters kept."""
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def payload_hash(payload: dict) -> str:
    return hashlib.sha256(canonical(payload).encode("utf-8")).hexdigest()


def _ts(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _now(now: str | None) -> datetime:
    return _ts(now) if now else datetime.now(timezone.utc)


def request(*, request_id: str, requester: str, capability: str, payload: dict, policy_version: str,
            base_revision: str, requested_at: str, expires_at: str) -> dict:
    """A durable pending request. The payload must name the target, operation and parameters."""
    for key in ("operation", "target"):
        if key not in payload:
            raise ValueError(f"payload needs '{key}'")
    return {"id": request_id, "state": "pending", "requester": requester, "capability": capability,
            "payload": payload, "payload_hash": payload_hash(payload), "policy_version": policy_version,
            "base_revision": base_revision, "requested_at": requested_at, "expires_at": expires_at,
            "approver": None, "decision_reason": None, "decided_at": None, "invalidation_reason": None}


def decide(record: dict, *, approver: str, approve: bool, reason: str, decided_at: str, approver_is_agent: bool = False) -> dict:
    """Record a decision. Refuses self-approval, agent approvers and a decision on a non-pending record."""
    if record["state"] != "pending":
        raise ValueError(f"request is {record['state']}, not pending")
    if approver == record["requester"]:
        raise PermissionError("requester cannot approve their own action")
    if approver_is_agent:
        raise PermissionError("an agent cannot approve a privileged action")
    if _ts(decided_at) > _ts(record["expires_at"]):
        raise ValueError("request expired before the decision")
    out = dict(record)
    out.update(state="approved" if approve else "denied", approver=approver, decision_reason=reason, decided_at=decided_at)
    return out


def check(record: dict, *, payload: dict, base_revision: str, policy_version: str, now: str | None = None) -> tuple[bool, str]:
    """Is this approval still valid for exactly this action? Returns (valid, reason)."""
    if record["state"] != "approved":
        return False, f"request is {record['state']}"
    if payload_hash(payload) != record["payload_hash"]:
        return False, "payload changed after approval"
    if record["base_revision"] != base_revision:
        return False, "base revision changed"
    if record["policy_version"] != policy_version:
        return False, "policy version changed"
    if _now(now) > _ts(record["expires_at"]):
        return False, "approval expired"
    return True, "valid"


def invalidate(record: dict, reason: str) -> dict:
    out = dict(record)
    out.update(state="invalidated", invalidation_reason=reason)
    return out
