#!/usr/bin/env bash
# PreToolUse for Bash. Exit 2 when a `git commit` would record a credential-shaped string.
# Scans only added lines of the staged diff. It never prints the matched value.
# Idea from the aitmpl secret-scanner hook; patterns kept to the same set as secret-scan.sh.
set -euo pipefail

python3 -c '
import json, re, subprocess, sys

raw = sys.stdin.read()
try:
    data = json.loads(raw) if raw.strip() else {}
except json.JSONDecodeError:
    sys.exit(0)
tool_input = (data.get("tool_input") or data.get("input") or {}) if isinstance(data, dict) else {}
command = tool_input.get("command", "") if isinstance(tool_input, dict) else ""
if not re.search(r"(^|[;&|\n]\s*)git\b[^;&|\n]*\bcommit\b", command):
    sys.exit(0)

try:
    diff = subprocess.run(["git", "diff", "--cached", "--no-color", "-U0"], capture_output=True, text=True, timeout=20).stdout
except Exception:
    sys.exit(0)

patterns = {
    "AWS access key ID": r"\bAKIA[0-9A-Z]{16}\b",
    "GitHub token": r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{50,}\b",
    "Slack token": r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b",
    "API key (sk- prefix)": r"\bsk-(ant-)?[A-Za-z0-9_-]{32,}\b",
    "Stripe live key": r"\b[sr]k_live_[A-Za-z0-9]{20,}\b",
    "Google API key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "private key block": r"-----BEGIN (RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----",
}
added = "\n".join(line[1:] for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++"))
found = [label for label, pattern in patterns.items() if re.search(pattern, added)]
if found:
    sys.stderr.write("Blocked commit: staged changes contain a credential-shaped string (" + ", ".join(found) + "). Remove it, load it from the environment instead, and rotate it if it was real.\n")
    sys.exit(2)
sys.exit(0)
'
