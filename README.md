# AI template: parallel tickets

Copy this folder into a project when you want Claude Code to plan work as Jira-like tickets, then build independent tickets at the same time. Each ticket gets its own git worktree, branch, and pull request.

This folder is the source. It does not change a project until you run `copy-into.sh`.

## Roles

| Role | Model | What it does |
| --- | --- | --- |
| Orchestrator | Sonnet | Owns the board, writes code, commits, opens the PR |
| Advisor | Opus | Plan lock, architecture, a test that fails twice, final check before done |
| Sub-agents | Haiku | Explore, run tests, review the diff |

Haiku sub-agents inherit the Opus advisor. Opus is called at the decision points in the workflow, not on every edit.

Your user settings stay as they are. Inside a project that has this template, `.claude/settings.json` sets `model` to `sonnet`, `advisorModel` to `opus`, and forces every sub-agent onto `haiku`.

## Install into one project

From this folder:

```bash
./copy-into.sh /absolute/path/to/the/frontend
```

That applies the `frontend` profile, which is the combined template for a Next.js or Nx frontend. The script:

- merges the model, advisor, sub-agent, and worktree keys into `.claude/settings.json` and leaves every other key in place
- copies `.claude/agents/` and `.claude/skills/parallel-tickets/`
- copies `tickets/` only when those files are not already there
- adds the workflow block and the frontend block to `CLAUDE.md`
- fills `tickets/PROJECT.md` from the profile when that file is missing or still blank
- adds `ai.config.json` and `.mcp.json` when the checkout does not already have them
- adds the Nx plugin settings when the checkout has `nx.json`

The per-project notes that this profile was built from are in `projects/README.md`. Pass one of those names as the second argument to install that snapshot instead.

Open the project and confirm:

```bash
claude
```

In the session, `/model` should show Sonnet and `/advisor` should show Opus.

## Run several tickets at once

One Claude session per ticket. Each session uses its own checkout, so the agents can edit, test, and open a pull request together.

Normal clone (GitHub or a single working tree):

```bash
claude --worktree feat-auth
claude --worktree feat-payments
claude --worktree feat-dashboard
```

`worktree.baseRef` is `head`, so each new worktree starts from the commit you are on, including unpushed commits.

Portal bare repo (`core-banking-portal`): open Claude inside the existing worktree directory, for example `Code/core-banking-portal/fix/<branch>/`. That layout already isolates the checkout. A second `--worktree` on top of it is unnecessary.

Paste `prompts/ticket-worker.md` as the first message in each session, with the ticket id filled in. In the lead session, paste `prompts/orchestrator.md` to split a feature into tickets first.

`claude agents` lists background sessions. Agent teams are already enabled in your user settings (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`). Use a team when the sessions must share one task list. Use separate `--worktree` sessions when each ticket should end as its own pull request.

## What each ticket goes through

The steps live in `CLAUDE.workflow.md`. After install they also live in the project's `CLAUDE.md`.

1. Explore (Haiku `ticket-explorer`)
2. Plan, then consult Opus before the plan is locked
3. Implement on that ticket's branch. Write the failing test first when the repo already has a test runner
4. Test (Haiku `ticket-test-runner`, in this checkout)
5. Self-review (Haiku `ticket-reviewer`)
6. Document when behavior changed
7. Commit and open the pull request

Two tickets may run at the same time only when their `owner_files` lists do not overlap. Shared files stay on one ticket.

## Files

| Path | Lands in the project as |
| --- | --- |
| `settings.json` | merged into `.claude/settings.json` |
| `agents/*.md` | `.claude/agents/` |
| `skills/parallel-tickets/SKILL.md` | `.claude/skills/parallel-tickets/SKILL.md` |
| `CLAUDE.workflow.md` | the `parallel-dev` block in `CLAUDE.md` |
| `tickets/` | `tickets/` |
| `prompts/` | `prompts/` |
