#!/usr/bin/env python3
"""Scope guard: list changed files that are outside the current ticket's owner_files.

The current ticket is the one in tickets/ whose `branch` is the checked-out branch and whose
status is past `plan`. A folder in owner_files covers every file inside it. The ticket file,
its evidence file, and tickets/BOARD.md are always in scope.

    python3 .claude/hooks/scope-guard.py          exit 1 when a file is out of scope
    python3 .claude/hooks/scope-guard.py --hook   Claude Code Stop hook: prints a warning, never blocks
"""
import json
import os
import re
import subprocess
import sys

TICKETS_DIR = os.environ.get("TICKETS_DIR", "tickets")
IN_PROGRESS = {"implement", "test", "review", "document", "pr"}
LIST_KEYS = {"owner_files", "blocked_by", "depends_on"}


def parse_frontmatter(text):
    match = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.S)
    if not match:
        return None
    data, list_key = {}, None
    for line in match.group(1).splitlines():
        if not line.strip():
            continue
        item = re.match(r"^ {2}- (.*)$", line)
        if item and list_key:
            data[list_key].append(item.group(1).strip())
            continue
        field = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if not field:
            continue
        key, raw = field.group(1), field.group(2).strip()
        if raw == "[]" or (raw == "" and key in LIST_KEYS):
            data[key], list_key = [], key
        else:
            data[key], list_key = raw.strip('"'), None
    return data


def normalize(path):
    return path.strip().replace("\\", "/").removeprefix("./").rstrip("/")


def find_current_ticket(tickets, branch):
    matches = [t for t in tickets if t.get("status") in IN_PROGRESS and t.get("branch", "").strip() == branch]
    return matches[0] if len(matches) == 1 else None


def out_of_scope(changed, ticket, tickets_dir=TICKETS_DIR):
    owned = [normalize(p) for p in ticket.get("owner_files", []) if normalize(p)]
    ticket_id = ticket.get("id", "").strip()
    always = {
        f"{tickets_dir}/{ticket_id}.md",
        f"{tickets_dir}/{ticket_id}.evidence.json",
        f"{tickets_dir}/BOARD.md",
        normalize(ticket.get("evidence", "")),
    }
    covered = lambda f: any(f == o or f.startswith(o + "/") for o in owned)
    files = {normalize(f) for f in changed if normalize(f)}
    return sorted(f for f in files if f not in always and not covered(f))


def git(root, *args):
    try:
        return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, timeout=20).stdout
    except Exception:
        return ""


def changed_files(root, base):
    files = git(root, "diff", "--name-only", "HEAD").splitlines()
    files += git(root, "ls-files", "--others", "--exclude-standard").splitlines()
    for ref in (f"origin/{base}", base):
        merge_base = git(root, "merge-base", ref, "HEAD").strip()
        if merge_base:
            files += git(root, "diff", "--name-only", merge_base, "HEAD").splitlines()
            break
    return files


def main():
    hook = "--hook" in sys.argv
    root = git(os.getcwd(), "rev-parse", "--show-toplevel").strip() or os.getcwd()
    directory = os.path.join(root, TICKETS_DIR)
    branch = git(root, "branch", "--show-current").strip()
    if not branch or not os.path.isdir(directory):
        return 0
    tickets = []
    for name in sorted(os.listdir(directory)):
        if re.match(r"^TICKET-\d+\.md$", name):
            with open(os.path.join(directory, name), encoding="utf-8") as handle:
                data = parse_frontmatter(handle.read())
            if data:
                tickets.append(data)
    ticket = find_current_ticket(tickets, branch)
    if not ticket:
        return 0
    outside = out_of_scope(changed_files(root, ticket.get("base") or "main"), ticket)
    if not outside:
        return 0
    lines = [f"Scope guard: {len(outside)} changed file(s) are outside {ticket.get('id')} owner_files:"]
    lines += [f"  - {f}" for f in outside[:20]]
    if len(outside) > 20:
        lines.append(f"  ... and {len(outside) - 20} more")
    lines.append("Revert them, or update owner_files in the plan first.")
    message = "\n".join(lines)
    if hook:
        print(json.dumps({"systemMessage": message}))
        return 0
    print(message, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
