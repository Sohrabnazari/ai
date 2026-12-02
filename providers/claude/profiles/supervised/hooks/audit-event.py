#!/usr/bin/env python3
"""Metadata-only Claude hook audit; never records prompts or tool output."""
import json, os, sys
from datetime import datetime, timezone
from pathlib import Path

def main():
    event = sys.argv[1] if len(sys.argv) > 1 else "unknown"
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        payload = {}
    project = os.environ.get("CLAUDE_PROJECT_DIR")
    if not project:
        return 0
    log_dir = Path(project) / ".claude" / ".runtime"
    try:
        log_dir.mkdir(parents=True, exist_ok=True)
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "session_id": payload.get("session_id") if isinstance(payload, dict) else None,
            "tool_name": payload.get("tool_name") if isinstance(payload, dict) else None,
            "cwd": payload.get("cwd") if isinstance(payload, dict) else None
        }
        with (log_dir / "events.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError:
        pass
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
