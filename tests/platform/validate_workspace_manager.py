#!/usr/bin/env python3
"""Validate the Phase 2 workspace record and safety invariants."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
schema = json.loads((ROOT / "schemas/task-workspace.schema.json").read_text())
record = json.loads((ROOT / "tests/platform/fixtures/task-workspace.json").read_text())
required = set(schema["required"])
assert required <= record.keys(), f"missing fields: {sorted(required - record.keys())}"
assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
assert record["schema_version"] == "1.0.0"
assert re.fullmatch(r"ai/task/[a-z0-9][a-z0-9-]*-[a-z0-9]{4,16}", record["branch"])
assert re.fullmatch(r"[0-9a-f]{40,64}", record["base_sha"])
assert re.fullmatch(r"[0-9a-f]{40,64}", record["head_sha"])
assert record["state"] in {"requested", "provisioning", "ready", "active", "failed", "preserved", "cleanup_pending", "removed"}
status = record["git_status"]
assert not status["clean"] or not any(status[k] for k in ("staged_count", "unstaged_count", "untracked_count", "conflict_count"))
assert record["artifact_capture"]["state"] in {"not_started", "pending", "complete", "failed"}
print("Validated Phase 2 workspace record, branch namespace, pinned revisions, Git cleanliness, and lifecycle fields.")
