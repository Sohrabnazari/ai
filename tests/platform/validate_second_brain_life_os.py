#!/usr/bin/env python3
"""Validate synthetic Second Brain Life OS records and their scope-safe relations."""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "schemas" / "second-brain-life-os-record.schema.json"
FIXTURE = ROOT / "tests" / "platform" / "fixtures" / "second-brain-life-os.json"
ROADMAP = ROOT / "registry" / "second-brain-life-os-roadmap.json"
ROADMAP_SCHEMA = ROOT / "schemas" / "second-brain-life-os-roadmap.schema.json"

REQUIRED = {
    "para_record": {"title", "para_class", "status"},
    "life_task": {"title", "task_state", "priority"},
    "goal": {"title", "status"},
    "habit": {"title", "cadence", "active"},
    "habit_log": {"habit_id", "occurred_on", "outcome"},
    "journal_entry": {"entry_date", "body"},
    "financial_account": {"title", "currency", "opening_balance_minor"},
    "financial_transaction": {"account_id", "occurred_on", "amount_minor", "currency", "direction", "category"},
    "budget": {"title", "period", "limit_minor", "currency"},
    "trip": {"title", "destination", "start_date", "end_date", "time_zone"},
    "document": {"title", "document_type", "object_ref"},
    "contact": {"display_name"},
    "inbox_capture": {"title", "capture_kind", "triage_state", "captured_at"},
}
SENSITIVE_TYPES = {"journal_entry", "financial_account", "financial_transaction", "budget", "trip", "contact", "document"}
TASK_STATES = {
    "queued", "preparing", "exploring", "awaiting_plan_approval", "implementing",
    "verifying", "awaiting_review", "awaiting_action_approval", "completed",
    "blocked", "failed", "cancelled",
}
RELATION_FIELDS = {
    "parent_area_id", "para_record_id", "goal_id", "habit_id", "account_id",
    "budget_id", "trip_id", "reverses_transaction_id", "triaged_record_id",
}
RELATION_ARRAY_FIELDS = {
    "related_record_ids", "depends_on", "para_record_ids", "contact_ids",
    "checklist_ids", "milestone_ids",
}


def fail(message: str) -> None:
    raise SystemExit(f"Second Brain Life OS validation failed: {message}")


def load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot load {path.relative_to(ROOT)}: {error}")


def main() -> None:
    schema = load(SCHEMA)
    fixture = load(FIXTURE)
    roadmap = load(ROADMAP)
    roadmap_schema = load(ROADMAP_SCHEMA)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("record schema must use JSON Schema Draft 2020-12")
    if len(schema.get("oneOf", [])) != len(REQUIRED):
        fail("schema oneOf must expose every supported record type")
    if set(schema.get("$defs", {})) < {"base"}:
        fail("schema must define shared base properties")
    if roadmap_schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("Life OS roadmap schema must use JSON Schema Draft 2020-12")
    if roadmap.get("repository") != "Sohrabnazari/ai" or roadmap.get("total_phases") != 5:
        fail("Life OS roadmap identity or phase count is incorrect")
    if roadmap.get("design_phases_delivered") != 1 or roadmap.get("runtime_phases_total") != 4:
        fail("Life OS roadmap must report 1 design phase and 4 runtime phases")
    if roadmap.get("runtime_phases_complete") != 0 or roadmap.get("runtime_completion_percent") != 0:
        fail("Life OS runtime completion must remain 0 until runtime evidence exists")
    phases = roadmap.get("phases", [])
    if len(phases) != 5 or [phase.get("id") for phase in phases] != [f"LIFE-{i}" for i in range(5)]:
        fail("Life OS phases must be ordered LIFE-0 through LIFE-4")
    if phases[0].get("state") != "design_complete" or any(p.get("state") != "planned" for p in phases[1:]):
        fail("only LIFE-0 may be design_complete in this contract-only branch")
    phase_ids = {phase["id"] for phase in phases}
    for phase in phases:
        if phase.get("runtime_completion_percent") != 0:
            fail(f"{phase['id']} runtime completion cannot be claimed without runtime evidence")
        if not phase.get("deliverables") or not phase.get("acceptance"):
            fail(f"{phase['id']} needs deliverables and acceptance criteria")
        if set(phase.get("dependencies", [])) - phase_ids:
            fail(f"{phase['id']} references an unknown dependency")
    records = fixture.get("records")
    if not isinstance(records, list) or not records:
        fail("fixture must contain a non-empty records array")

    by_id: dict[str, dict[str, Any]] = {}
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            fail(f"records[{index}] must be an object")
        record_id = record.get("id")
        kind = record.get("record_type")
        if not isinstance(record_id, str) or not re.fullmatch(r"[a-z][a-z0-9_-]{2,63}", record_id):
            fail(f"records[{index}] has an invalid stable id")
        if record_id in by_id:
            fail(f"duplicate record id {record_id}")
        if kind not in REQUIRED:
            fail(f"{record_id} has unsupported record_type {kind!r}")
        missing = REQUIRED[kind] - set(record)
        if missing:
            fail(f"{record_id} is missing {sorted(missing)}")
        if record.get("scope") not in {"private", "project", "global"}:
            fail(f"{record_id} has invalid scope")
        if kind in SENSITIVE_TYPES and record["scope"] != "private":
            fail(f"{record_id} ({kind}) must be private by default")
        for timestamp in ("created_at", "updated_at"):
            try:
                datetime.fromisoformat(record[timestamp].replace("Z", "+00:00"))
            except (KeyError, TypeError, ValueError):
                fail(f"{record_id} has invalid {timestamp}")
        by_id[record_id] = record

    for record_id, record in by_id.items():
        kind = record["record_type"]
        if kind == "life_task":
            if record["task_state"] not in TASK_STATES:
                fail(f"{record_id} bypasses the canonical Engineering OS task state machine")
            if "scheduled_start" in record and "scheduled_end" in record:
                start = datetime.fromisoformat(record["scheduled_start"].replace("Z", "+00:00"))
                end = datetime.fromisoformat(record["scheduled_end"].replace("Z", "+00:00"))
                if end <= start:
                    fail(f"{record_id} has a non-positive timebox")
        if kind == "financial_transaction":
            if isinstance(record["amount_minor"], bool) or not isinstance(record["amount_minor"], int):
                fail(f"{record_id} money must use integer minor units")
            if not re.fullmatch(r"[A-Z]{3}", record["currency"]):
                fail(f"{record_id} must use an ISO-style currency code")
        if kind == "financial_account" and not re.fullmatch(r"[A-Z]{3}", record["currency"]):
            fail(f"{record_id} must use an ISO-style currency code")
        if kind == "budget":
            if isinstance(record["limit_minor"], bool) or not isinstance(record["limit_minor"], int):
                fail(f"{record_id} budget must use integer minor units")
        if kind == "trip":
            if date.fromisoformat(record["end_date"]) < date.fromisoformat(record["start_date"]):
                fail(f"{record_id} ends before it starts")

        for field in RELATION_FIELDS:
            target = record.get(field)
            if target is not None and target not in by_id:
                fail(f"{record_id}.{field} references missing record {target}")
        for field in RELATION_ARRAY_FIELDS:
            targets = record.get(field, [])
            if not isinstance(targets, list) or len(targets) != len(set(targets)):
                fail(f"{record_id}.{field} must be a unique array")
            missing = set(targets) - set(by_id)
            if missing:
                fail(f"{record_id}.{field} references missing records {sorted(missing)}")

    print(f"Validated {len(by_id)} synthetic Life OS records across {len(REQUIRED)} record types; private defaults, money precision, task lifecycle, and relations passed.")
    print("Validated 5 Life OS phases: LIFE-0 design complete, 4 runtime phases planned, runtime completion 0%.")


if __name__ == "__main__":
    main()
