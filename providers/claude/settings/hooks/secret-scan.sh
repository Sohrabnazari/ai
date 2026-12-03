#!/usr/bin/env bash
# PostToolUse for Bash and Read. Exit 2 with a warning when the tool output contains a credential-shaped
# string. It never prints the matched value. This warns after the fact; it does not redact. True
# redaction before the model reads output needs the aitmpl secret-redactor mod, which is not installed.
set -euo pipefail

python3 -c '
import json, re, sys

raw = sys.stdin.read()
try:
    data = json.loads(raw) if raw.strip() else {}
except json.JSONDecodeError:
    sys.exit(0)

response = data.get("tool_response") or data.get("tool_output") or "" if isinstance(data, dict) else ""
text = response if isinstance(response, str) else json.dumps(response)

patterns = {
    "AWS access key ID": r"\bAKIA[0-9A-Z]{16}\b",
    "GitHub token": r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{50,}\b",
    "Slack token": r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b",
    "API key (sk- prefix)": r"\bsk-(ant-)?[A-Za-z0-9_-]{32,}\b",
    "Google API key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "private key block": r"-----BEGIN (RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----",
}
found = [label for label, pattern in patterns.items() if re.search(pattern, text)]
if found:
    sys.stderr.write("Tool output contains a credential-shaped string (" + ", ".join(found) + "). Do not repeat it, copy it into files or commit it. Tell the user so they can rotate it.\n")
    sys.exit(2)
sys.exit(0)
'
