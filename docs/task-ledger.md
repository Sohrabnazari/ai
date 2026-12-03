# Task ledger

One JSON file, `.ai/tasks.json`, holds milestone status plus the task and step in progress. Progress views read it; none of them owns task data. This follows the rule in [engineering-os-dashboard.md](engineering-os-dashboard.md): the ledger is authoritative, views render it.

Tool: `tools/task_ledger.py`. Tests: `tests/platform/test_task_ledger.py`. Settings fragment: `providers/claude/settings/task-ledger.settings.json` (opt-in, not merged by the installer).

## Status rule

The rule behind the Platform Progress Board, unchanged:

| Status | When |
|---|---|
| done | recorded state is `complete` or `merged`, or its evidence branch is the head of a merged pull request |
| blocked | not done, and a dependency is not done |
| in_progress | recorded state is `in_progress` or `draft_pr`, or it was started with `start` |
| todo | everything else |

Progress counts done as 1, in progress as 0.5, the rest as 0. Checked against the board: the pre-#198 roadmap and the pull requests merged before #198 give 80 done, 58 blocked, 12 in progress, 27 to do, 49%, the numbers the board showed.

## Use

```bash
python3 tools/task_ledger.py sync --from-github        # rebuild rows from the roadmap and merged PRs
python3 tools/task_ledger.py start U1 --step "draft schemas"
python3 tools/task_ledger.py step "write validator"
python3 tools/task_ledger.py done U1
python3 tools/task_ledger.py statusline                 # U1 write validator | step 2 | 58% (102/177)
```

`start` refuses a blocked milestone. `done` is a local override that unblocks dependents until the next roadmap change makes it real.

## Views

| View | How |
|---|---|
| Claude Code status line | `statusLine` command in the settings fragment prints the current task, step count and overall progress. |
| Side pane | The `task-ledger` mod (`providers/claude/mods/task-ledger/`): `/ledger` opens a read-only pane with progress, the current task and its last steps, and the milestones that block the most work. `/ledger refresh` and the pane's refresh button re-read the file; `/ledger close` closes it. |
| Chat | `/task start ID [step text]`, `/task step TEXT`, `/task done ID`, `/task clear`, `/task status` (`providers/claude/commands/task.md`). The command runs one allowed Bash command on `tools/ai/task_ledger.py` and reports the line it prints. It has `disable-model-invocation`, so only you can start it. |
| Hook log | `SubagentStart`, `SubagentStop`, `TaskCreated` and `TaskCompleted` hooks append metadata only: event, agent type, and for task events the subject cut to 80 characters. Prompts, task descriptions, tool input and tool output are never stored. The hook does nothing when no ledger exists and never fails the session. |
| Board artifact | `task_ledger.py export --out DIR` writes `milestones.json`, `merged_prs.json`, `subtasks.json` and `critical_path.json` in the board's row format. See "Refreshing the board". |

## Subtasks and subagents

The ledger's `subtasks` list records what each subagent or subtask is doing and for which task. A row has `id`, `task_id` (a milestone ID, or `unassigned`), `kind` (`subagent` or `task`), `agent`, `description` (80 characters at most), `status` (`running`, `done`, `failed`), `started_at` and `ended_at`.

- **Automatic:** `SubagentStart` opens a row on the current task (`/task start ID`); with no current task it goes to `unassigned`. `SubagentStop` closes it by `agent_id`; a stop with no matching start still leaves a closed row. `TaskCreated` and `TaskCompleted` do the same for task events, with the subject cut to 80 characters. Prompts and task descriptions are never stored.
- **Manual:** `task_ledger.py subtask start TASK AGENT TEXT`, `subtask done ID [--failed]`, or `/task sub start ...` and `/task sub done ID`.
- **Views:** the status line shows running subagents (`2 agents | 58% (102/177)`); the pane lists what is running now; `export` writes `subtasks.json` with each row joined to its task title and track (`Unassigned` when not linked). The list keeps the newest 500 rows.

Rows exist only where the hooks are installed. The board shows a snapshot, refreshed on request.

## Real-time view for every agent

`tools/ledger_server.py` serves the ledger live on loopback:

```bash
python3 tools/ledger_server.py --ledger .ai/tasks.json --port 8765 --token "$LEDGER_TOKEN"
```

Open `http://127.0.0.1:8765/` in any browser pane (the Claude desktop browser, T3 Code's browser, Cursor's Simple Browser). The page updates by server-sent events within about half a second of any ledger change, and shows progress, the current task and its steps, what is running now, recently finished work and the top of the critical path. `GET /state` returns the same data as JSON.

Anything that can run a command or send an HTTP request can report. Both paths take one validated, agent-neutral event (`agent`, `kind` one of `subagent_start`, `subagent_stop`, `task_start`, `task_done`, `step`, `id`, `text` of at most 80 characters) and store nothing else:

```bash
python3 tools/ai/task_ledger.py event --agent cursor --kind subagent_start --id "$ID" --text "map schemas"
curl -s -X POST http://127.0.0.1:8765/event -H 'Content-Type: application/json' -H "X-Ledger-Token: $LEDGER_TOKEN" \
  -d '{"agent":"codex","kind":"subagent_stop","id":"'"$ID"'"}'
```

Claude Code needs nothing more: its registered hooks write the ledger, and the server notices the file change. Writers are serialised with a lock file, so hooks and the server can run at the same time.

Safety: the server refuses to bind anything but loopback, rejects requests whose `Host` or `Origin` is not loopback, caps bodies at 16 KiB, requires `application/json`, and with `--token` requires the `X-Ledger-Token` header on `POST /event`. A page on claude.ai cannot open a connection to `localhost`, so the hosted Platform Progress Board stays a snapshot (refresh it as described below); this live page is the real-time view.

Wiring other agents. Codex, Cursor and Gemini each have their own hook or wrapper mechanism. Point a start or stop event at one of the two commands above. The event names those tools send were not verified here, so check each tool's own hook documentation before relying on a recipe; the `event` command itself is tested.

## Foundation gates and the critical path

Some prerequisites are not roadmap milestones. `registry/foundation-gates.json` declares them; today it holds **H0**, the foundation and runtime validation gate, with its three work packages (issues #15, #16, #17). A roadmap item that lists a gate id in `depends_on` (H1 lists H0) stays blocked until every work package issue of that gate is closed. `sync --from-github` reads the issue states through `gh`; when an issue cannot be read, the gate counts as not accepted.

`critical_path` ranks every unfinished gate and milestone by how much work it holds up. `total` counts the different unfinished milestones that reach it through any chain, as a set, so a milestone reached by two paths counts once and finished work is left out. `direct` counts only milestones that list it in `depends_on`. `unblocks_now` counts dependents whose only unfinished blocker is this node. `depth` is the longest chain of unfinished milestones below it; it is a longest chain, not a critical path, because milestones have no durations. Each row also carries `synced_at`, the time of the ledger sync, so the board can show how fresh it is. `export` writes it as `critical_path.json`. On the current roadmap the H0 gate holds up 25 milestones and the chain H1 to H6 holds up 23, 21, 20, 16, 9 and 5, ahead of everything else. These runtime milestones cannot be finished in this repository; the view shows where work has to start.

## Hook payload fields (checked against the Claude Code documentation)

All hooks receive `session_id`, `cwd`, `hook_event_name` and more. `SubagentStart` and `SubagentStop` add `agent_id` and `agent_type`. `TaskCreated` and `TaskCompleted` add `task_id` and `task_subject`. The ledger hook reads exactly these. Plain stdout is not documented for these four events, so the hook prints nothing. These were read from the documentation, not captured from a live session. The statusLine command receives a JSON object on stdin that the ledger ignores.

## Refreshing the board

The board page cannot read a local file, so a refresh is a short run, not a live feed:

```bash
python3 tools/task_ledger.py sync --from-github
python3 tools/task_ledger.py export --out /tmp/board
```

Then upload the two files as assets of the board artifact and point the `milestones` and `merged_prs` dataset documents at the new asset URLs (their `source.url` field, at the top level of each document). Ask Claude to do it: "refresh the progress board from the ledger".

## Install in a project

1. Copy `tools/task_ledger.py` to `tools/ai/` and run `python3 tools/ai/task_ledger.py sync --from-github`.
2. Merge `providers/claude/settings/task-ledger.settings.json` into `.claude/settings.json` by hand. It changes the status line and registers hooks, so the installer leaves it to you.
3. Copy `providers/claude/commands/task.md` to `.claude/commands/task.md`.
4. For the pane, copy `providers/claude/mods/task-ledger/` to `.claude/skills/task-ledger/` (Claude Code 2.1.287 or later, trusted folder). Run `claude plugin validate .claude/skills/task-ledger` first.

## Verification

- `python3 -m unittest tests/platform/test_task_ledger.py`: ledger rules, hooks, export (10 tests).
- `node --test tests/providers/mods/task-ledger-view.test.ts`: the pane's view model (5 tests). CI runs it on Node 24.
- `claude plugin validate providers/claude/mods/task-ledger`: passes. It type-checks the pane against Claude Code's own mod types. It warns about the `.ts` import extension (the stack-viewer mod does the same) and a missing icon.

## Live check (one session, about two minutes)

This proves what the documentation could not. In a project with the ledger installed:

1. Merge the settings fragment, adding `--capture .ai/hook-capture.jsonl` to the hook command.
2. Start Claude Code, run a task that spawns one subagent, and create one task.
3. Read `.ai/hook-capture.jsonl`. Each line holds the event name and the payload's key names, never values. Confirm `SubagentStart` lists `agent_id` and `agent_type`, and `TaskCreated` lists `task_id` and `task_subject`.
4. Run `/ledger` and compare the pane with `python3 tools/task_ledger.py status`.
5. Remove `--capture` again.

## Not verified

The pane has not been opened in a live Claude Code session. The validator checks structure and types, not what the pane looks like. If `/ledger` misbehaves, the view model and the file path are the first places to look.
