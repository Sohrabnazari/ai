#!/usr/bin/env python3
"""Small stdlib-only state machine for the opt-in Claude Code SDLC pipeline."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "pipeline.json"
STATE = ROOT / "state.json"


def load_config():
    data = json.loads(CONFIG.read_text(encoding="utf-8"))
    stages = data.get("stages", [])
    if not stages or len({s["id"] for s in stages}) != len(stages):
        raise ValueError("pipeline.json must define uniquely identified stages")
    return data


def load_state(config):
    if not STATE.exists():
        raise FileNotFoundError("Pipeline not initialized. Run: python3 .claude/pipeline/pipeline.py init")
    state = json.loads(STATE.read_text(encoding="utf-8"))
    expected = [s["id"] for s in config["stages"]]
    actual = [s["id"] for s in state.get("stages", [])]
    if actual != expected:
        raise ValueError("State does not match pipeline.json; back up state and re-initialize deliberately")
    return state


def save(state):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    tmp.replace(STATE)


def progress(state):
    total = len(state["stages"])
    closed = sum(s["status"] in ("done", "skipped") for s in state["stages"])
    return closed, total, round(closed * 100 / total)


def current_stage(state):
    return next((s for s in state["stages"] if s["status"] == "pending"), None)


def init(_args):
    config = load_config()
    if STATE.exists():
        print(f"State already exists: {STATE}")
        return 1
    now = datetime.now(timezone.utc).isoformat()
    save({
        "schema_version": 1,
        "pipeline": config["name"],
        "created_at": now,
        "updated_at": now,
        "stages": [
            {"id": stage["id"], "name": stage["name"], "status": "pending", "evidence": None, "reason": None, "closed_at": None}
            for stage in config["stages"]
        ]
    })
    print(f"Initialized {config['name']} with {len(config['stages'])} ordered stages.")
    return 0


def status(_args):
    config = load_config()
    state = load_state(config)
    closed, total, pct = progress(state)
    active = current_stage(state)
    print(f"Progress: {closed}/{total} stages ({pct}%)")
    print(f"Current: {active['name'] if active else 'Complete'}")
    for item in state["stages"]:
        mark = {"done": "DONE", "skipped": "SKIP", "pending": "TODO"}[item["status"]]
        detail = item["evidence"] or item["reason"] or ""
        print(f"[{mark:4}] {item['name']}" + (f" — {detail}" if detail else ""))
    return 0


def close_stage(args, skipped=False):
    config = load_config()
    state = load_state(config)
    stage = current_stage(state)
    if stage is None:
        print("Pipeline is already complete.")
        return 1
    value = args.reason.strip() if skipped else args.evidence.strip()
    if not value:
        print("A non-empty reason/evidence value is required.", file=sys.stderr)
        return 2
    stage["status"] = "skipped" if skipped else "done"
    stage["reason" if skipped else "evidence"] = value
    stage["closed_at"] = datetime.now(timezone.utc).isoformat()
    state["updated_at"] = datetime.now(timezone.utc).isoformat()
    save(state)
    closed, total, pct = progress(state)
    next_stage = current_stage(state)
    print(f"{stage['name']} marked {stage['status']}. Progress: {closed}/{total} ({pct}%).")
    print(f"Next: {next_stage['name'] if next_stage else 'Pipeline complete'}")
    return 0


def active_id():
    config = load_config()
    state = load_state(config)
    active = current_stage(state)
    return active["id"] if active else "complete"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    sub.add_parser("status")
    advance = sub.add_parser("advance")
    advance.add_argument("--evidence", required=True, help="Evidence that the current stage's exit criteria were met")
    skip = sub.add_parser("skip")
    skip.add_argument("--reason", required=True, help="Why the current stage is not applicable")
    args = parser.parse_args()
    try:
        if args.command == "init":
            code = init(args)
        elif args.command == "status":
            code = status(args)
        elif args.command == "advance":
            code = close_stage(args)
        else:
            code = close_stage(args, skipped=True)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        code = 2
    raise SystemExit(code)


if __name__ == "__main__":
    main()
