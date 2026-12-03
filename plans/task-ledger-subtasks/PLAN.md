# Plan: show subtasks and subagents on the progress board

Goal: on the Platform Progress Board, see which subagent or subtask is working on which task, whether it is running or finished, and for how long. One source of truth, the task ledger, feeds every view.

## Design

1. **Ledger.** `.ai/tasks.json` gets a `subtasks` list. A row has: `id`, `task_id` (a roadmap milestone or `unassigned`), `kind` (`subagent` or `task`), `agent` (agent type), `description`, `status` (`running`, `done`, `failed`), `started_at`, `ended_at`.
2. **Capture, automatic.** The hooks already registered for `SubagentStart`, `SubagentStop`, `TaskCreated` and `TaskCompleted` create and close rows. A subagent attaches to the current task (`/task start ID`); with none, it attaches to `unassigned` and the board shows it as such. Stored text stays metadata only: agent type, task subject cut to 80 characters, never prompts or task descriptions.
3. **Capture, manual.** `task_ledger.py subtask start TASK AGENT TEXT` and `subtask done ID`, and the `/task` command gains `sub start` and `sub done`, for work the hooks cannot see.
4. **Views.** Status line shows running subagents ("2 agents"). The side pane lists running subtasks under the current task. `export` writes `subtasks.json` in board row form, with the task title and track joined in.
5. **Board.** A `subtasks` dataset plus a section: running count, a table of subtasks grouped by task (agent, description, status, minutes), and a bar of subtasks per track. Refreshing is the existing recipe (sync, export, upload, repoint).

## Not claimed

Rows appear only for sessions where the hooks are installed. The board is a snapshot, refreshed on request, not a live feed. Subagent descriptions come from the hook payload fields that were verified against the documentation (`agent_id`, `agent_type`, `task_id`, `task_subject`); they were not captured from a live session.

## Steps

1. Ledger: rows, hook handling, CLI verbs, export, status counts. Tests first.
2. Pane and `/task` command updates.
3. Docs.
4. Board: dataset and section, after the ledger change merges so the data shape is final.
