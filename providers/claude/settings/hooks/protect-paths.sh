#!/usr/bin/env bash
# PreToolUse for Read, Edit, Write and MultiEdit. Exit 2 when the target is a credential file.
# Add more paths with PROTECTED_PATHS, a regular expression matched against the normalized path.
# Idea from the aitmpl protected-paths-guard mod; implemented here without installing it.
set -euo pipefail

python3 -c '
import json, os, re, sys

raw = sys.stdin.read()
try:
    data = json.loads(raw) if raw.strip() else {}
except json.JSONDecodeError:
    sys.exit(0)

tool_input = data.get("tool_input") or data.get("input") or {} if isinstance(data, dict) else {}
path = ""
if isinstance(tool_input, dict):
    path = tool_input.get("file_path") or tool_input.get("path") or tool_input.get("notebook_path") or ""
if not path:
    sys.exit(0)

normalized = os.path.normpath(path).replace(os.sep, "/")
name = os.path.basename(normalized)
SAFE_ENV = {".env.example", ".env.sample", ".env.template", ".env.dist"}
rules = [
    (name not in SAFE_ENV and (name == ".env" or name.startswith(".env.")), "environment file"),
    (re.search(r"\.(pem|key|p12|pfx)$", name) is not None, "key or certificate file"),
    (re.match(r"^id_(rsa|dsa|ecdsa|ed25519)(\.pub)?$", name) is not None and not name.endswith(".pub"), "SSH private key"),
    (re.search(r"(^|/)\.ssh/", normalized) is not None, "SSH directory"),
    (re.search(r"(^|/)\.aws/credentials$", normalized) is not None, "AWS credentials"),
    (name in {".netrc", ".pgpass"}, "credential file"),
]
extra = os.environ.get("PROTECTED_PATHS")
if extra:
    rules.append((re.search(extra, normalized) is not None, "path in PROTECTED_PATHS"))
for hit, label in rules:
    if hit:
        sys.stderr.write("Blocked: " + label + " " + normalized + ". Ask the user to handle credential files themselves.\n")
        sys.exit(2)
sys.exit(0)
'
