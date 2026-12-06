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
    # From the aitmpl dangerous-command-blocker hook (davila7/claude-code-templates):
    r"\bdd\s+.*\bof=/dev/",
    r"\b(mkfs(\.\w+)?|mkswap|fdisk|wipefs)\s",
    r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}",
    r"\bchmod\s+(-R\s+)?0?777\s+/(\s|$)",
    r">\s*/dev/(sd|nvme|hd|vd)[a-z0-9]*",
]
for pattern in patterns:
    if re.search(pattern, command):
        sys.stderr.write("Blocked destructive command: " + command + "\n")
        sys.exit(2)

# Optional rules, off unless the project turns them on in the hook environment.
import os
# BLOCK_SUBAGENT_GIT_WRITES=1: subagents edit and report; only the lead session commits or pushes.
if os.environ.get("BLOCK_SUBAGENT_GIT_WRITES") == "1" and isinstance(data, dict) and data.get("agent_id") \
        and re.search(r"\bgit\b.*\b(commit|push)\b", command):
    sys.stderr.write("Blocked: a subagent does not commit or push. Report the changed files to the lead session.\n")
    sys.exit(2)

# Pushes to a protected branch go through a reviewed pull request, never directly.
# Set PROTECTED_BRANCHES to a regular expression to change the list.
import shlex, subprocess

PROTECTED_BRANCH = re.compile(os.environ.get("PROTECTED_BRANCHES") or r"^(main|master|develop|release/.+)$")
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
PUSH_OPTIONS_WITH_VALUE = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}

def current_branch():
    try:
        return subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception:
        return ""

def push_target(refspec):
    ref = refspec.lstrip("+")
    target = ref.split(":", 1)[1] if ":" in ref else ref
    if target == "HEAD":
        target = current_branch()
    return re.sub(r"^refs/heads/", "", target)

def pushes_to_protected_branch(words):
    if "git" not in words:
        return False
    rest = words[words.index("git") + 1:]
    index = 0
    while index < len(rest) and rest[index].startswith("-"):
        index += 2 if rest[index] in GIT_OPTIONS_WITH_VALUE else 1
    if index >= len(rest) or rest[index] != "push":
        return False
    arguments = rest[index + 1:]
    if "--all" in arguments or "--mirror" in arguments:
        return True
    positional = []
    position = 0
    while position < len(arguments):
        argument = arguments[position]
        if argument in PUSH_OPTIONS_WITH_VALUE:
            position += 2
            continue
        if not argument.startswith("-"):
            positional.append(argument)
        position += 1
    refspecs = positional[1:]
    if not refspecs:
        return bool(PROTECTED_BRANCH.match(current_branch()))
    return any(PROTECTED_BRANCH.match(push_target(refspec)) for refspec in refspecs)

for segment in re.split(r"&&|\|\||[;|\n]", command):
    try:
        words = shlex.split(segment)
    except ValueError:
        words = segment.split()
    # BLOCK_NO_VERIFY=1: do not skip the git hooks; fix what they report.
    if os.environ.get("BLOCK_NO_VERIFY") == "1" and "git" in words and "--no-verify" in words:
        sys.stderr.write("Blocked: do not skip the git hooks with --no-verify. Fix what the hook reports: " + command + "\n")
        sys.exit(2)
    if pushes_to_protected_branch(words):
        sys.stderr.write("Blocked push to a protected branch. Push a feature branch and open a pull request: " + command + "\n")
        sys.exit(2)
sys.exit(0)
'
