#!/usr/bin/env bash
# Claude Code PreToolUse hook. Lifecycle guard only; keep permissions and sandbox enabled.
set -euo pipefail
payload="$(cat)"
PIPELINE_HOOK_INPUT="$payload" python3 - "$CLAUDE_PROJECT_DIR" <<'PY'
import json, os, re, subprocess, sys
from pathlib import Path

project = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
script = project / ".claude/pipeline/pipeline.py"
try:
    payload = json.loads(os.environ.get("PIPELINE_HOOK_INPUT", "{}"))
except Exception:
    raise SystemExit(0)

if payload.get("tool_name", "") != "Bash":
    raise SystemExit(0)
tool_input = payload.get("tool_input") or {}
command = tool_input.get("command", "") if isinstance(tool_input, dict) else str(tool_input)
release_action = re.search(
    r"\bgit\s+push\b|\bgit\s+merge\b|\bgh\s+pr\s+(create|merge)\b|\bgh\s+release\s+(create|upload)\b|\bdocker\s+push\b",
    command,
)
deploy_action = re.search(
    r"\bkubectl\s+apply\b|\bhelm\s+upgrade\b|\bterraform\s+apply\b|\bargocd\s+app\s+sync\b",
    command,
)
if not (release_action or deploy_action) or not script.is_file():
    raise SystemExit(0)

try:
    result = subprocess.run(
        [sys.executable, str(script), "status"],
        cwd=project, text=True, capture_output=True, check=True
    )
except subprocess.CalledProcessError:
    print("Pipeline state unavailable; initialize it before release/deployment operations.", file=sys.stderr)
    raise SystemExit(2)

match = re.search(r"^Current: (.+)$", result.stdout, re.MULTILINE)
stage = match.group(1).strip().lower().replace(" ", "-") if match else "complete"
if release_action and stage not in ("release", "deployment", "maintenance", "retrospective", "complete"):
    print(f"Blocked: publication/merge operations require the Release stage. Current stage: {stage}.", file=sys.stderr)
    raise SystemExit(2)
if deploy_action and stage not in ("deployment", "maintenance", "retrospective", "complete"):
    print(f"Blocked: deployment commands require the Deployment stage. Current stage: {stage}.", file=sys.stderr)
    raise SystemExit(2)
raise SystemExit(0)
PY
