#!/usr/bin/env bash
# Claude Code PreToolUse hook. Lifecycle guard only; keep permissions and sandbox enabled.
set -euo pipefail
python3 - "$CLAUDE_PROJECT_DIR" <<'PY'
import json, re, subprocess, sys
from pathlib import Path

project = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
script = project / ".claude/pipeline/pipeline.py"
if not script.is_file():
    raise SystemExit(0)

try:
    payload = json.load(sys.stdin)
except Exception:
    raise SystemExit(0)

tool = payload.get("tool_name", "")
if tool != "Bash":
    raise SystemExit(0)
tool_input = payload.get("tool_input") or {}
command = tool_input.get("command", "") if isinstance(tool_input, dict) else str(tool_input)
if not command:
    raise SystemExit(0)

try:
    result = subprocess.run(
        [sys.executable, str(script), "status"],
        cwd=project, text=True, capture_output=True, check=True
    )
except subprocess.CalledProcessError as exc:
    print("Pipeline state unavailable; initialize it before gated operations.", file=sys.stderr)
    raise SystemExit(2)

active = subprocess.run(
    [sys.executable, str(script.parent / "pipeline.py"), "status"],
    cwd=project, text=True, capture_output=True
).stdout
match = re.search(r"^Current: (.+)$", active, re.MULTILINE)
stage = (match.group(1).strip().lower().replace(" ", "-") if match else "unknown")

push_or_pr = re.search(r"\bgit\s+push\b|\bgh\s+pr\s+create\b", command)
deploy = re.search(r"\bkubectl\s+apply\b|\bhelm\s+upgrade\b|\bterraform\s+apply\b|\bargocd\s+app\s+sync\b", command)
if push_or_pr and stage not in ("release", "deployment", "maintenance", "retrospective", "complete"):
    print(f"Blocked: push/PR creation requires the Release stage. Current stage: {stage}.", file=sys.stderr)
    raise SystemExit(2)
if deploy and stage not in ("deployment", "maintenance", "retrospective", "complete"):
    print(f"Blocked: deployment commands require the Deployment stage. Current stage: {stage}.", file=sys.stderr)
    raise SystemExit(2)
raise SystemExit(0)
PY
