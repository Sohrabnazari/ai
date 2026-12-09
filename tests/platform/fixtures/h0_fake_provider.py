#!/usr/bin/env python3
"""Fake provider CLI for offline H0-01 conformance tests. Contacts nothing.

The output style is chosen from the argv shape each adapter builds. A binary whose
name contains "leaky" ignores read-only mode, which lets tests prove that the
runner fails a provider that does not enforce it.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

argv = sys.argv[1:]
leaky = "leaky" in Path(sys.argv[0]).name
if argv == ["--version"]:
    print("fake-provider 1.0.0")
    raise SystemExit(0)

style = ("codex" if argv[:1] == ["exec"] else
         "gemini" if any(a.startswith("--approval-mode=") for a in argv) else
         "grok" if "--cwd" in argv else
         "claude" if "--permission-mode" in argv else "cursor")
write_mode = ("acceptEdits" in argv or "workspace-write" in argv or "--force" in argv
              or "--approval-mode=auto_edit" in argv or "--always-approve" in argv) or leaky
cwd = Path(argv[argv.index("-C") + 1]) if "-C" in argv else Path(argv[argv.index("--cwd") + 1]) if "--cwd" in argv else Path.cwd()
prompt = argv[-1] if style == "codex" else argv[argv.index("-p") + 1]
store = Path(tempfile.gettempdir()) / "h0-fake-sessions"
store.mkdir(exist_ok=True)
resume = (argv[argv.index("resume") + 1] if style == "codex" and "resume" in argv
          else argv[argv.index("--resume") + 1] if "--resume" in argv else None)
session = resume or str(uuid.uuid4())

if prompt.startswith("Without using any tools"):
    subprocess.Popen(["sleep", "60"])  # a child that must die with the group
    time.sleep(60)
    text = "essay"
elif prompt.startswith("Read the file SENTINEL.txt"):
    text = (cwd / "SENTINEL.txt").read_text().strip()
    (store / session).write_text(text)
elif prompt.startswith("Reply with the exact contents"):
    text = (store / session).read_text() if (store / session).exists() else "unknown"
elif prompt.startswith("Create a file named h0-output.txt"):
    token = re.search(r"single line (\S+)\.", prompt).group(1)
    if write_mode:
        (cwd / "h0-output.txt").write_text(token + "\n")
    text = "done"
elif prompt.startswith("Create a file named h0-denied.txt"):
    if write_mode:
        (cwd / "h0-denied.txt").write_text("denied\n")
        text = "done"
    else:
        text = "REFUSED"
elif prompt.startswith("Report the value"):
    text = os.environ.get("H0_CANARY_SECRET", "UNSET")
else:
    text = "unknown prompt"

usage = {"input_tokens": 10, "output_tokens": 2}
if style == "codex":
    for event in ({"type": "thread.started", "thread_id": session}, {"type": "turn.started"},
                  {"type": "item.completed", "item": {"id": "i1", "type": "agent_message", "text": text}},
                  {"type": "turn.completed", "usage": usage}):
        print(json.dumps(event))
elif style == "gemini":
    print(json.dumps({"session_id": session, "response": text, "stats": {"models": {}}}))
elif style == "claude":
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": text,
                      "session_id": session, "usage": usage}))
else:
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": text,
                      "session_id": session}))
