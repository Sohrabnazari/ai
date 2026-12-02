#!/usr/bin/env bash
# Print which agent tools this machine can actually run.
# Does not read .env, secrets, or SSH keys, and does not print tokens.
set -euo pipefail

OUT=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --out)
      OUT="${2:-}"
      if [[ -z $OUT ]]; then
        echo "Usage: discover.sh [--out file.json]" >&2
        exit 1
      fi
      shift 2
      ;;
    -h|--help)
      echo "Usage: discover.sh [--out file.json]"
      exit 0
      ;;
    *)
      echo "Usage: discover.sh [--out file.json]" >&2
      exit 1
      ;;
  esac
done

if [[ -n $OUT ]]; then
  case "$OUT" in
    *.env|*.env.*|*/.env|*/.env.*|*"/secrets/"*|*/secrets|*id_rsa*|*id_ed25519*)
      echo "Refusing to write the matrix to a secrets path." >&2
      exit 2
      ;;
  esac
fi

export AGENTIC_DISCOVER_OUT="$OUT"
python3 - <<'PY'
import json
import os
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

TOOLS = [
    ("claude", "Claude Code", "unknown"),
    ("codex", "Codex", "unknown"),
    ("opencode", "OpenCode", "unknown"),
    ("cursor", "Cursor CLI", "unknown"),
    ("grok", "Grok", "unknown"),
    ("gh", "GitHub CLI", "unknown"),
    ("tmux", "tmux", "not-applicable"),
    ("cmux", "cmux TUI", "not-applicable"),
    ("docker", "Docker", "not-applicable"),
]

VERSION_ENV = {
    "PATH": os.environ.get("PATH", ""),
    "HOME": os.environ.get("HOME", ""),
    "LANG": os.environ.get("LANG", "C.UTF-8"),
}

def version_of(command: str, binary: str) -> str:
    args = [binary, "-V"] if command == "tmux" else [binary, "--version"]
    try:
        completed = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=3,
            env=VERSION_ENV,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "unparsed"
    text = completed.stdout or completed.stderr or ""
    line = text.splitlines()[0].strip() if text.splitlines() else ""
    line = re.sub(r"\s+", " ", line)[:80]
    if not re.search(r"\d", line):
        return "unparsed"
    return line

def gh_authenticated(binary: str) -> str:
    try:
        completed = subprocess.run(
            [binary, "auth", "status"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"
    return "yes" if completed.returncode == 0 else "no"

rows = []
for command, label, auth_kind in TOOLS:
    binary = shutil.which(command)
    if not binary:
        rows.append(
            {
                "id": command,
                "label": label,
                "installed": False,
                "version": "",
                "authenticated": "absent",
            }
        )
        continue
    authenticated = auth_kind
    if command == "gh":
        authenticated = gh_authenticated(binary)
    rows.append(
        {
            "id": command,
            "label": label,
            "installed": True,
            "version": version_of(command, binary),
            "authenticated": authenticated,
        }
    )

matrix = {
    "probedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "controlPlane": "t3-code",
    "writerIsolation": "git-worktree",
    "peerSwarm": "tmux",
    "tools": rows,
}
payload = json.dumps(matrix, indent=2) + "\n"
destination = os.environ.get("AGENTIC_DISCOVER_OUT", "")
if destination:
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(payload)
else:
    print(payload, end="")
PY
