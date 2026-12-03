# Parallel work policy: three lanes

Facts come from the Claude Code documentation, read on 2026-12-02 for Claude Code 2.1.331: [sub-agents](https://code.claude.com/docs/en/sub-agents), [agent teams](https://code.claude.com/docs/en/agent-teams), [workflows](https://code.claude.com/docs/en/workflows), [hooks](https://code.claude.com/docs/en/hooks), and [costs](https://code.claude.com/docs/en/costs).

## One usage pool

Sub-agents, teammates, and workflow agents all draw on the plan usage of the session that starts them. Running ten agents does not create ten allowances. Parallel work trades the same allowance for less waiting time.

- Run `/usage` before you scale up and after a large run. It shows the share used by sub-agents, teammates, skills, and MCP servers.
- The documentation publishes no number of parallel agents that fits in a Max plan's five-hour or weekly limit. Do not assume one.
- Use Haiku for fan-out. Keep the lead on Opus, or on Sonnet where the project chose that.

## The lanes

| Lane | What runs | Limit | Model | Writes files |
| --- | --- | --- | --- | --- |
| 1. Read-only fan-out | Explore, search, review, audit, summarize | Up to `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` (at least 20 by default) | Haiku | No |
| 2. Writer workers | One ticket each, in its own worktree | The existing cap (three) after the Phase 13 capacity check | Haiku | Only its `owner_files` |
| 3. Agent teams (opt-in) | Teammates that share a task list and message each other | 3 to 5 teammates, 5 to 6 tasks each | See below | Only their ticket's `owner_files` |

### Lane 1: read-only fan-out

This is the lane to use most. Read-only agents cannot conflict, so the only cost is usage.

- Split by area, not by step: one agent per package, folder, or question.
- Use `fanout-explorer` to find and summarize, and `fanout-reviewer` for a fresh review of one diff or one area. Both are Haiku, read-only, and run in the background.
- Give each agent a narrow question and ask for a short report with file paths and line numbers. The lead reads the reports, not the files again.
- A sub-agent's report is a claim. The lead checks anything it builds on.

### Lane 2: writer workers

Unchanged from [the Opus and Haiku parallel workflow](../../docs/claude-opus-haiku-parallel-workflow.md): disjoint `owner_files`, one worktree per writer, no shared lockfiles, migrations, or generated files, and a separate reviewer and test runner. A project that forbids `isolation: worktree` keeps lane 1 and lane 3 and runs writers one at a time.

`isolation: worktree` branches from the default branch unless `worktree.baseRef` is set to `head`.

### Lane 3: agent teams

Agent teams are experimental and off by default. Turn them on for one person by copying `settings/agent-teams.settings.example.json` into `.claude/settings.local.json`, or for one run with `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1 claude`.

- Ask for the team in plain words: the goal, the number of teammates, and one ticket per teammate.
- Only an interactive session can lead a team. One team per session, no nested teams, and in-process teammates are lost when the session ends.
- `teammateMode: "auto"` shows each teammate in its own tmux pane when Claude Code runs inside tmux.
- The team's task list lives in `~/.claude/tasks/`, not in the repository. Each teammate still writes `tickets/<id>.evidence.json`, and the builder still cannot approve its own work.
- `team-task-gate.py` enforces two rules. `TaskCreated`: a task subject must start with a ticket ID in square brackets, such as `[TICKET-12]`. `TaskCompleted`: the scope guard must pass before a task can be marked complete.
- The documentation suggests Sonnet for teammates. This kit forces sub-agents to Haiku; whether that setting also applies to teammates is not documented. Check `/model` inside a teammate before relying on either.
- Shut teammates down when their tasks are done. Token cost grows with each teammate.

### Dynamic workflows

The Workflow tool runs a script that starts many agents and returns one report. It starts only when your own prompt contains the word `ultracode`, or after `/effort ultracode`. `workflowSizeGuideline` sets the size Claude aims for: `small` (fewer than 5 agents), `medium` (fewer than 10), `large` (fewer than 50), or `unrestricted`. At most 16 agents run at once by default (`CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS`). Run a workflow on a small slice first, then watch it with `/workflows`.

Use a workflow for read-only fan-out at scale (lane 1). A workflow that writes files follows lane 2's rules.

## What stays the same

- Push, pull requests, merge, deploy, and secrets stay approval-gated in every lane.
- No agent runs with `bypassPermissions`, `dontAsk`, or `auto` permission mode.
- Phase 13 remains the only authority for raising writer concurrency.
