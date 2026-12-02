#!/usr/bin/env python3
"""Agent-team task gate for Claude Code hooks.

    team-task-gate.py created     TaskCreated: the subject must start with a ticket ID, such as [TICKET-12]
    team-task-gate.py completed   TaskCompleted: the scope guard must pass

Reads the hook JSON on stdin. Exit 0 allows. Exit 2 blocks, and stderr goes back to the model.
The scope guard is .claude/hooks/scope-guard.py from the review-loop pack. Without it, completion is allowed.
"""
import json
import os
import re
import subprocess
import sys

TICKET = re.compile(r"^\[[A-Z][A-Z0-9]*-\d+\]\s+\S")


def check_created(event):
    subject = str(event.get("task_subject") or "")
    if TICKET.match(subject):
        return 0, ""
    return 2, "Start the task subject with its ticket ID in square brackets, for example: [TICKET-12] Add the search filter."


def check_completed(event, project_dir):
    guard = os.path.join(project_dir, ".claude", "hooks", "scope-guard.py")
    if not os.path.isfile(guard):
        return 0, ""
    result = subprocess.run([sys.executable, guard], cwd=event.get("cwd") or project_dir, capture_output=True, text=True, timeout=60)
    if result.returncode == 0:
        return 0, ""
    detail = (result.stdout + result.stderr).strip()[-1500:]
    return 2, "The scope guard found files outside this ticket's owner_files. Revert them or ask the lead to change the scope.\n" + detail


def main(argv):
    mode = argv[1] if len(argv) > 1 else ""
    try:
        event = json.load(sys.stdin)
    except ValueError:
        event = {}
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or os.getcwd()
    if mode == "created":
        code, message = check_created(event)
    elif mode == "completed":
        code, message = check_completed(event, project_dir)
    else:
        print("usage: team-task-gate.py created|completed", file=sys.stderr)
        return 1
    if message:
        print(message, file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
