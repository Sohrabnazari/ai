#!/usr/bin/env bash
# Exit 2 when a Bash command matches a banned pattern. Claude Code treats exit 2 as a block.
set -euo pipefail

python3 -c '
import json, re, sys

raw = sys.stdin.read()
try:
    data = json.loads(raw) if raw.strip() else {}
except json.JSONDecodeError:
    data = {}

command = ""
if isinstance(data, dict):
    tool_input = data.get("tool_input") or data.get("input") or {}
    if isinstance(tool_input, dict):
        command = tool_input.get("command") or tool_input.get("cmd") or ""
    elif isinstance(tool_input, str):
        command = tool_input
if not command and isinstance(data, dict):
    command = data.get("command") or ""

patterns = [
    r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f",
    r"\brm\s+-[a-zA-Z]*f[a-zA-Z]*r",
    r"\brm\s+--recursive\b.*\s--force\b",
    r"\bgit\s+push\b.*(\s--force\b|\s-f\b)",
    r"\bgit\s+reset\b.*\s--hard\b",
    r"\bsudo\b",
]
for pattern in patterns:
    if re.search(pattern, command):
        sys.stderr.write("Blocked destructive command: " + command + "\n")
        sys.exit(2)
sys.exit(0)
'
