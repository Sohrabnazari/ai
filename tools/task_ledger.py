#!/usr/bin/env python3
"""Task ledger: one JSON file that records milestone status and the task and step in progress.

The ledger is the source of truth for progress views (status line, board artifact, side pane).
Status is derived from registry/platform-roadmap.json with the rule the Platform Progress Board uses:
  done        recorded state is complete or merged, or its evidence branch is the head of a merged pull request
  blocked     not done, and a dependency is not done
  in_progress recorded state is in_progress or draft_pr, or a task was started with `start`
  todo        everything else

    task_ledger.py sync [--from-github | --merged-prs FILE]  rebuild milestone rows, keep current task and log
    task_ledger.py start ID [--step TEXT]                  mark a milestone as the current task
    task_ledger.py step TEXT                               record a step on the current task
    task_ledger.py done ID                                 mark a milestone done (recorded as a local override)
    task_ledger.py clear                                   clear the current task
    task_ledger.py status [--json]                         counts and the current task
    task_ledger.py statusline                              one line for the Claude Code status line
    task_ledger.py hook [--capture FILE]                   read a Claude Code hook payload on stdin and log it;
                                                           --capture also appends the event name and the payload's
                                                           key names (never values) to FILE
    task_ledger.py subtask start TASK AGENT TEXT           record a subtask or subagent working on a task
    task_ledger.py subtask done ID [--failed]              close a subtask
    task_ledger.py event --agent A --kind K [--id ID] [--text T]   agent-neutral event (see EVENT_KINDS); no prompts stored
    task_ledger.py export --out DIR                        write milestones.json, merged_prs.json, subtasks.json and
                                                           critical_path.json for the progress board

The ledger default is .ai/tasks.json. It never stores prompts or tool output: hook events record only
the event name, tool name and a timestamp. Nothing here touches the network.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROADMAP = ROOT / "registry" / "platform-roadmap.json"
DEFAULT_GATES = ROOT / "registry" / "foundation-gates.json"
DEFAULT_LEDGER = Path(os.environ.get("TASK_LEDGER", ".ai/tasks.json"))
LOG_LIMIT = 200
SUBTASK_LIMIT = 500
UNASSIGNED = "unassigned"
STATUSES = ("todo", "blocked", "in_progress", "done")


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def derive(roadmap: dict, overrides: dict[str, str] | None = None, started: set[str] | None = None,
           merged_heads: set[str] | None = None, gates: dict[str, bool] | None = None) -> list[dict]:
    """`gates` maps a gate id to whether it is accepted. A dependency on a gate that is not accepted blocks."""
    overrides = overrides or {}
    merged_heads = merged_heads or set()
    gates = gates or {}
    started = started or set()
    items = {}
    for track in roadmap["tracks"]:
        for item in track["items"]:
            items[item["id"]] = (track, item)

    def is_done(item_id: str) -> bool:
        item = items[item_id][1]
        return (overrides.get(item_id) == "done" or item["state"] in ("complete", "merged")
                or item.get("evidence") in merged_heads)

    rows = []
    for item_id, (track, item) in items.items():
        unmet = [d for d in item.get("depends_on", [])
                 if (d in items and not is_done(d)) or (d in gates and not gates[d])]
        if is_done(item_id):
            status = "done"
        elif unmet:
            status = "blocked"
        elif item_id in started or item["state"] in ("in_progress", "draft_pr"):
            status = "in_progress"
        else:
            status = "todo"
        rows.append({
            "id": item_id, "track": track["id"], "track_name": track["name"], "title": item["title"],
            "recorded_state": item["state"], "status": status, "blocked_by": ",".join(unmet),
            "phase": item.get("phase", ""), "evidence": item.get("evidence", ""),
        })
    return rows


@contextlib.contextmanager
def locked(path: Path):
    """Serialise ledger read-modify-write across processes with a lock file (POSIX; a no-op elsewhere)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = open(str(path) + ".lock", "a")
    try:
        try:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX)
        except ImportError:
            pass
        yield
    finally:
        handle.close()


EVENT_KINDS = ("subagent_start", "subagent_stop", "task_start", "task_done", "step")
AGENT_RE = re.compile(r"^[A-Za-z0-9._-]{1,40}$")
ID_RE = re.compile(r"^[A-Za-z0-9._:/-]{1,128}$")


def apply_event(data: dict, event: dict) -> str:
    """Apply one agent-neutral event to the ledger. Raises ValueError on anything malformed.

    Fields: agent (who), kind (one of EVENT_KINDS), id (subagent or task id), text (80 characters at most).
    Only these fields are read; nothing else in the payload is stored.
    """
    agent, kind = event.get("agent"), event.get("kind")
    if not isinstance(agent, str) or not AGENT_RE.match(agent):
        raise ValueError("agent must match [A-Za-z0-9._-]{1,40}")
    if kind not in EVENT_KINDS:
        raise ValueError("kind must be one of " + ", ".join(EVENT_KINDS))
    ident = event.get("id", "")
    if kind in ("subagent_start", "subagent_stop", "task_start", "task_done") and (not isinstance(ident, str) or not ID_RE.match(ident)):
        raise ValueError("id must match [A-Za-z0-9._:/-]{1,128}")
    text = event.get("text", "")
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    text = text[:80]
    sub_id = f"{agent}:{ident}"
    task = _task_id(data)
    if kind == "subagent_start":
        open_subtask(data, sub_id=sub_id, task_id=task, kind="subagent", agent=agent, description=text or agent)
    elif kind == "subagent_stop":
        close_subtask(data, sub_id, create={"task_id": task, "kind": "subagent", "agent": agent, "description": text or agent})
    elif kind == "task_start":
        open_subtask(data, sub_id=f"task:{sub_id}", task_id=task, kind="task", agent=agent, description=text or "task")
    elif kind == "task_done":
        close_subtask(data, f"task:{sub_id}", create={"task_id": task, "kind": "task", "agent": agent, "description": text or "task"})
    elif kind == "step":
        current = data.get("current")
        if current:
            current.setdefault("steps", []).append({"at": now(), "text": f"{agent}: {text}"[:120]})
    log(data, "event", agent=agent, event_kind=kind)
    return kind


def load(path: Path) -> dict:
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"schema_version": 1, "milestones": [], "current": None, "overrides": {}, "log": [], "subtasks": []}


def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tasks-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")
    os.replace(tmp, path)


def log(data: dict, kind: str, **fields) -> None:
    data["log"].append({"at": now(), "kind": kind, **fields})
    del data["log"][:-LOG_LIMIT]


def fetch_merged_prs() -> list[dict]:
    """Merged pull requests from GitHub through the gh CLI. Returns [] when gh is missing or fails."""
    import subprocess
    try:
        out = subprocess.run(["gh", "pr", "list", "--state", "merged", "--limit", "500",
                              "--json", "number,title,headRefName,mergedAt,createdAt"],
                             capture_output=True, text=True, timeout=60, check=True).stdout
        return json.loads(out)
    except Exception:
        return []


def fetch_issue_states(numbers: list[int]) -> dict[int, str]:
    """Issue states (OPEN or CLOSED) from GitHub through the gh CLI. An unreadable issue is left out."""
    import subprocess
    out = {}
    for number in numbers:
        try:
            raw = subprocess.run(["gh", "issue", "view", str(number), "--json", "state"], capture_output=True, text=True,
                                 timeout=30, check=True).stdout
            out[number] = json.loads(raw)["state"]
        except Exception:
            continue
    return out


def build_gates(gates_path: Path, issue_states: dict[int, str] | None, previous: list[dict]) -> list[dict]:
    """Gates with each work package's issue state. Unknown state counts as not accepted."""
    if not gates_path.is_file():
        return []
    old = {wp["issue"]: wp.get("state", "UNKNOWN") for g in previous for wp in g.get("work_packages", [])}
    gates = []
    for gate in json.loads(gates_path.read_text(encoding="utf-8"))["gates"]:
        wps = []
        for wp in gate["work_packages"]:
            state = (issue_states or {}).get(wp["issue"]) or old.get(wp["issue"], "UNKNOWN")
            wps.append({**wp, "state": state})
        gates.append({"id": gate["id"], "title": gate["title"], "work_packages": wps,
                      "accepted": all(w["state"] == "CLOSED" for w in wps)})
    return gates


def sync(data: dict, roadmap_path: Path, merged_prs: list[dict] | None = None,
         issue_states: dict[int, str] | None = None, gates_path: Path = DEFAULT_GATES) -> None:
    roadmap = json.loads(roadmap_path.read_text(encoding="utf-8"))
    data["gates"] = build_gates(gates_path, issue_states, data.get("gates", []))
    current = (data.get("current") or {}).get("id")
    if merged_prs is not None:
        data["merged_prs"] = [{"number": p["number"], "title": p["title"], "head": p["headRefName"],
                               "merged_at": p["mergedAt"], "created_at": p.get("createdAt", "")}
                              for p in sorted(merged_prs, key=lambda p: p["mergedAt"])]
    heads = {p["head"] for p in data.get("merged_prs", [])}
    data["milestones"] = derive(roadmap, data.get("overrides", {}), {current} if current else set(), heads,
                                {g["id"]: g["accepted"] for g in data["gates"]})
    prs = {p["head"]: p["number"] for p in data.get("merged_prs", [])}
    for row in data["milestones"]:
        row["pr"] = prs.get(row["evidence"])
    data["synced_at"] = now()
    data["roadmap_updated_at"] = roadmap.get("updated_at", "")


def counts(data: dict) -> dict:
    out = {status: 0 for status in STATUSES}
    for row in data["milestones"]:
        out[row["status"]] += 1
    out["total"] = len(data["milestones"])
    # Same weighting as the board: done = 1, in progress = 0.5, the rest 0.
    out["progress"] = round(100 * (out["done"] + 0.5 * out["in_progress"]) / out["total"]) if out["total"] else 0
    return out


def find(data: dict, item_id: str) -> dict:
    for row in data["milestones"]:
        if row["id"] == item_id:
            return row
    raise SystemExit(f"unknown milestone: {item_id}")


def statusline(data: dict) -> str:
    c = counts(data)
    current = data.get("current")
    head = f"{c['progress']}% ({c['done']}/{c['total']})"
    agents = running_subagents(data)
    if agents:
        head = f"{agents} agent{'s' if agents != 1 else ''} | {head}"
    if not current:
        return head
    steps = current.get("steps", [])
    last = steps[-1]["text"] if steps else "no step yet"
    return f"{current['id']} {last[:40]} | step {len(steps)} | {head}"


def _subtasks(data: dict) -> list[dict]:
    return data.setdefault("subtasks", [])


def _task_id(data: dict) -> str:
    return (data.get("current") or {}).get("id") or UNASSIGNED


def open_subtask(data: dict, *, sub_id: str, task_id: str, kind: str, agent: str, description: str) -> dict:
    """Add a running subtask. The description is cut to 80 characters; an existing running id is not duplicated."""
    rows = _subtasks(data)
    for row in rows:
        if row["id"] == sub_id and row["status"] == "running":
            return row
    row = {"id": sub_id, "task_id": task_id, "kind": kind, "agent": agent, "description": description[:80],
           "status": "running", "started_at": now(), "ended_at": None}
    rows.append(row)
    del rows[:-SUBTASK_LIMIT]
    return row


def close_subtask(data: dict, sub_id: str, *, failed: bool = False, create: dict | None = None) -> dict | None:
    """Close the newest running subtask with this id. Closes an unknown id only when `create` fields are given."""
    for row in reversed(_subtasks(data)):
        if row["id"] == sub_id and row["status"] == "running":
            row["status"] = "failed" if failed else "done"
            row["ended_at"] = now()
            return row
    if create:
        row = open_subtask(data, sub_id=sub_id, **create)
        row["status"] = "failed" if failed else "done"
        row["ended_at"] = row["started_at"]
        return row
    return None


def running_subagents(data: dict) -> int:
    return sum(1 for r in _subtasks(data) if r["status"] == "running" and r["kind"] == "subagent")


def critical_path(data: dict) -> list[dict]:
    """Unfinished milestones and gates ranked by how much work they hold up.

    direct: unfinished milestones that list it in depends_on. total: all unfinished milestones that reach it through
    any chain of dependencies, counted as a set (a shared descendant counts once). unblocks_now: direct dependents
    whose only unfinished blocker is this node. depth: longest chain of unfinished milestones below it ("longest
    chain", not a critical path, because there are no durations). A gate is a prerequisite that is not a roadmap milestone (foundation-gates.json).
    """
    rows = {m["id"]: m for m in data["milestones"]}
    gates = {g["id"]: g for g in data.get("gates", [])}
    roadmap = json.loads(DEFAULT_ROADMAP.read_text(encoding="utf-8"))
    deps = {i["id"]: i.get("depends_on", []) for t in roadmap["tracks"] for i in t["items"]}
    rev: dict[str, set[str]] = {}
    for item_id, ds in deps.items():
        if item_id in rows and rows[item_id]["status"] != "done":
            for d in ds:
                rev.setdefault(d, set()).add(item_id)

    def downstream(node: str) -> set[str]:
        seen: set[str] = set()
        stack = [node]
        while stack:
            for child in rev.get(stack.pop(), ()):
                if child not in seen:
                    seen.add(child)
                    stack.append(child)
        return seen

    def depth(node: str, memo: dict[str, int]) -> int:
        """Longest chain of unfinished milestones below this node (0 when nothing waits on it)."""
        if node in memo:
            return memo[node]
        memo[node] = 0  # guards against a cycle in bad data
        memo[node] = max((1 + depth(c, memo) for c in rev.get(node, ())), default=0)
        return memo[node]

    def unblocks_now(node: str) -> int:
        """Direct dependents whose only unfinished blocker is this node."""
        count = 0
        for child in rev.get(node, ()):
            open_blockers = [d for d in deps.get(child, [])
                             if (d in rows and rows[d]["status"] != "done") or (d in gates and not gates[d]["accepted"])]
            if open_blockers == [node]:
                count += 1
        return count

    memo: dict[str, int] = {}
    out = []
    for gate in gates.values():
        if gate["accepted"]:
            continue
        done = sum(1 for w in gate["work_packages"] if w["state"] == "CLOSED")
        out.append({"id": gate["id"], "title": gate["title"], "kind": "gate", "track_name": "Foundation gate",
                    "status": "blocked", "direct": len(rev.get(gate["id"], ())), "total": len(downstream(gate["id"])),
                    "unblocks_now": unblocks_now(gate["id"]), "depth": depth(gate["id"], memo),
                    "detail": f"{done} of {len(gate['work_packages'])} work packages accepted"})
    for item_id, row in rows.items():
        if row["status"] == "done":
            continue
        total = len(downstream(item_id))
        if total:
            out.append({"id": item_id, "title": row["title"], "kind": "milestone", "track_name": row["track_name"],
                        "status": row["status"], "direct": len(rev.get(item_id, ())), "total": total,
                        "unblocks_now": unblocks_now(item_id), "depth": depth(item_id, memo),
                        "detail": ("waiting on " + row["blocked_by"]) if row["blocked_by"] else ""})
    out.sort(key=lambda r: (-r["total"], -r["direct"], r["id"]))
    for rank, row in enumerate(out, 1):
        row["rank"] = rank
        row["synced_at"] = data.get("synced_at", "")
    return out


BOARD_KEYS = ("id", "track", "track_name", "title", "recorded_state", "status", "blocked_by", "phase", "pr")


def export_board(data: dict, out: Path) -> None:
    """Write the two row files the Platform Progress Board loads as datasets."""
    out.mkdir(parents=True, exist_ok=True)
    source = f"task ledger synced {data.get('synced_at', '')}"
    rule = ("done = recorded complete/merged or its evidence branch is the head of a merged PR; "
            "blocked = not done with an unfinished dependency")
    meta = [{"label": "Source", "value": source}, {"label": "Rule", "value": rule}]
    rows = [{k: r.get(k) for k in BOARD_KEYS} for r in data["milestones"]]
    (out / "milestones.json").write_text(json.dumps({"rows": rows, "meta": meta}), encoding="utf-8")
    prs = [{"number": p["number"], "title": p["title"], "merged_at": p["merged_at"],
            "merged_day": p["merged_at"][:10], "created_day": p["created_at"][:10]} for p in data.get("merged_prs", [])]
    (out / "merged_prs.json").write_text(json.dumps({"rows": prs, "meta": meta}), encoding="utf-8")
    cp = critical_path(data)
    (out / "critical_path.json").write_text(json.dumps({"rows": cp, "meta": meta}), encoding="utf-8")
    titles = {m["id"]: (m["title"], m["track_name"]) for m in data["milestones"]}
    subs = []
    for r in _subtasks(data):
        title, track = titles.get(r["task_id"], ("Not assigned to a milestone", "Unassigned"))
        minutes = None
        if r["ended_at"]:
            minutes = round((datetime.fromisoformat(r["ended_at"].replace("Z", "+00:00"))
                             - datetime.fromisoformat(r["started_at"].replace("Z", "+00:00"))).total_seconds() / 60, 1)
        subs.append({"id": r["id"], "task_id": r["task_id"], "task_title": title, "track_name": track, "kind": r["kind"],
                     "agent": r["agent"], "description": r["description"], "status": r["status"],
                     "started_at": r["started_at"], "ended_at": r["ended_at"], "minutes": minutes})
    (out / "subtasks.json").write_text(json.dumps({"rows": subs, "meta": meta}), encoding="utf-8")
    print(f"wrote {len(rows)} milestones, {len(prs)} merged pull requests, {len(subs)} subtasks and {len(cp)} critical-path rows to {out}")


def record_hook(data: dict, payload: dict) -> None:
    # Metadata only: never the prompt, tool input or tool output.
    event = payload.get("hook_event_name") or payload.get("event") or "unknown"
    entry = {"event": event}
    if payload.get("tool_name"):
        entry["tool"] = payload["tool_name"]
    if payload.get("agent_type"):
        entry["agent"] = payload["agent_type"]
    subject = payload.get("task_subject")
    if event in ("TaskCreated", "TaskCompleted") and isinstance(subject, str):
        entry["subject"] = subject[:80]
    log(data, "hook", **entry)
    current = data.get("current")
    if current and event in ("SubagentStart", "SubagentStop"):
        current.setdefault("steps", []).append({"at": now(), "text": f"{event}: {entry.get('agent', 'agent')}"})
    elif current and event in ("TaskCreated", "TaskCompleted") and "subject" in entry:
        current.setdefault("steps", []).append({"at": now(), "text": f"{event}: {entry['subject']}"})
    agent_id = payload.get("agent_id") if isinstance(payload.get("agent_id"), str) else None
    task_id = _task_id(data)
    if event == "SubagentStart" and agent_id:
        open_subtask(data, sub_id=agent_id, task_id=task_id, kind="subagent", agent=entry.get("agent", "agent"),
                     description=entry.get("agent", "agent"))
    elif event == "SubagentStop" and agent_id:
        close_subtask(data, agent_id, create={"task_id": task_id, "kind": "subagent", "agent": entry.get("agent", "agent"),
                                              "description": entry.get("agent", "agent")})
    elif event == "TaskCreated" and isinstance(payload.get("task_id"), str):
        open_subtask(data, sub_id=f"task:{payload['task_id']}", task_id=task_id, kind="task", agent="task",
                     description=entry.get("subject", "task"))
    elif event == "TaskCompleted" and isinstance(payload.get("task_id"), str):
        close_subtask(data, f"task:{payload['task_id']}", create={"task_id": task_id, "kind": "task", "agent": "task",
                                                                   "description": entry.get("subject", "task")})


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("action", choices=["sync", "start", "step", "done", "clear", "status", "statusline", "hook", "export", "subtask", "event"])
    p.add_argument("arg", nargs="?", help="milestone ID for start and done; step text for step; start or done for subtask")
    p.add_argument("rest", nargs="*", help="subtask start: TASK AGENT TEXT; subtask done: ID")
    p.add_argument("--failed", action="store_true", help="subtask done: mark the subtask failed")
    p.add_argument("--agent", help="event: name of the agent (Claude, codex, cursor, ...)")
    p.add_argument("--kind", help="event: subagent_start, subagent_stop, task_start, task_done or step")
    p.add_argument("--id", dest="event_id", default="", help="event: subagent or task id")
    p.add_argument("--text", default="", help="event: short description, 80 characters at most")
    p.add_argument("--step")
    p.add_argument("--roadmap", default=str(DEFAULT_ROADMAP))
    p.add_argument("--ledger", default=str(DEFAULT_LEDGER))
    p.add_argument("--json", action="store_true")
    p.add_argument("--out", help="directory for the export action")
    p.add_argument("--capture", help="hook only: append event name and payload key names (no values) to this file")
    p.add_argument("--merged-prs", help="JSON file from `gh pr list --state merged --json number,title,headRefName,mergedAt,createdAt`")
    p.add_argument("--from-github", action="store_true", help="read merged pull requests through the gh CLI")
    a = p.parse_args(argv)
    path = Path(a.ledger)
    with locked(path):
        return _dispatch(a, path)


def _dispatch(a: argparse.Namespace, path: Path) -> int:
    data = load(path)

    if a.action == "event":
        try:
            apply_event(data, {"agent": a.agent, "kind": a.kind, "id": a.event_id, "text": a.text})
        except ValueError as error:
            raise SystemExit(f"event refused: {error}")
        save(path, data)
        print(statusline(data))
        return 0

    if a.action == "hook":
        try:
            payload = json.loads(sys.stdin.read() or "{}")
        except json.JSONDecodeError:
            return 0  # fail open: a hook must never break the session
        if a.capture and isinstance(payload, dict):
            try:
                with open(a.capture, "a", encoding="utf-8") as handle:
                    handle.write(json.dumps({"event": payload.get("hook_event_name"), "keys": sorted(payload)}) + "\n")
            except OSError:
                pass
        if path.is_file():
            record_hook(data, payload if isinstance(payload, dict) else {})
            save(path, data)
        return 0

    merged = None
    issue_states = None
    if a.from_github:
        gates_file = DEFAULT_GATES
        if gates_file.is_file():
            nums = [wp["issue"] for g in json.loads(gates_file.read_text(encoding="utf-8"))["gates"] for wp in g["work_packages"]]
            issue_states = fetch_issue_states(nums)
    if a.merged_prs:
        merged = json.loads(Path(a.merged_prs).read_text(encoding="utf-8"))
    elif a.from_github:
        merged = fetch_merged_prs()
    if a.action == "sync" or not data["milestones"]:
        sync(data, Path(a.roadmap), merged, issue_states)
        if a.action == "sync":
            log(data, "sync", total=len(data["milestones"]))
            save(path, data)
            print(json.dumps(counts(data)))
            return 0

    if a.action == "start":
        row = find(data, a.arg or "")
        if row["status"] == "blocked":
            raise SystemExit(f"{row['id']} is blocked by {row['blocked_by']}")
        data["current"] = {"id": row["id"], "title": row["title"], "started_at": now(), "steps": []}
        if a.step:
            data["current"]["steps"].append({"at": now(), "text": a.step})
        log(data, "start", id=row["id"])
        sync(data, Path(a.roadmap))
    elif a.action == "step":
        if not data.get("current"):
            raise SystemExit("no current task; run start first")
        data["current"]["steps"].append({"at": now(), "text": a.arg or ""})
        log(data, "step", id=data["current"]["id"])
    elif a.action == "done":
        find(data, a.arg or "")
        data["overrides"][a.arg] = "done"
        if (data.get("current") or {}).get("id") == a.arg:
            data["current"] = None
        log(data, "done", id=a.arg)
        sync(data, Path(a.roadmap))
    elif a.action == "clear":
        data["current"] = None
        log(data, "clear")
    elif a.action == "status":
        out = {"counts": counts(data), "current": data.get("current")}
        print(json.dumps(out, indent=2) if a.json else json.dumps(out["counts"]))
        return 0
    elif a.action == "subtask":
        if a.arg == "start" and len(a.rest) >= 3:
            task, agent, text = a.rest[0], a.rest[1], " ".join(a.rest[2:])
            if task != UNASSIGNED:
                find(data, task)
            row = open_subtask(data, sub_id=f"manual:{len(_subtasks(data)) + 1}", task_id=task, kind="subagent", agent=agent, description=text)
            log(data, "subtask_start", id=row["id"], task=task)
            print(f"{row['id']} running on {task}")
        elif a.arg == "done" and len(a.rest) == 1:
            row = close_subtask(data, a.rest[0], failed=a.failed)
            if not row:
                raise SystemExit(f"no running subtask: {a.rest[0]}")
            log(data, "subtask_done", id=row["id"])
            print(f"{row['id']} {row['status']}")
        else:
            raise SystemExit("usage: subtask start TASK AGENT TEXT | subtask done ID [--failed]")
    elif a.action == "export":
        if not a.out:
            raise SystemExit("export needs --out DIR")
        export_board(data, Path(a.out))
        return 0
    elif a.action == "statusline":
        print(statusline(data))
        return 0
    save(path, data)
    print(statusline(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
