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
| Hook log | `SubagentStart` and `SubagentStop` hooks append metadata only (event, agent type, time). Prompts, tool input and tool output are never stored. The hook does nothing when no ledger exists and never fails the session. |
| Board artifact | The Platform Progress Board reads the same row fields (`id`, `track`, `track_name`, `title`, `recorded_state`, `status`, `blocked_by`, `phase`, `pr`). Refresh it from the ledger. |

## Install in a project

Copy `tools/task_ledger.py` to `tools/ai/`, run `sync`, and merge the settings fragment into `.claude/settings.json` by hand. The fragment changes the status line and registers hooks, so the installer leaves it to you.

## Not built

A side pane (mod) and a write path from chat to the ledger. The hook payload fields for subagent events were not verified against a live session; the hook records whatever event name arrives and ignores the rest.
