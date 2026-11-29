---
name: parallel-tickets
description: Plan a feature as Jira-like tickets and run independent tickets in parallel worktrees, each with its own pull request. Use when the user asks to split work into tickets, run agents in parallel, open several pull requests at once, or follow the standard development workflow.
---

# Parallel tickets

Read `tickets/PROJECT.md`, `tickets/BOARD.md`, and the Standard development workflow in `CLAUDE.md` before changing the board or the code. Follow the Frontend section in `CLAUDE.md` when it is present.

When a command or the pull-request host in `tickets/PROJECT.md` is empty, fill it from `package.json` and `git remote get-url origin` using the rules in that file.

## Plan

Break the requested work into tickets using `tickets/TICKET.template.md`. Each ticket needs an id, a branch name, acceptance criteria, and an `owner_files` list.

Put a file on one ticket only. A ticket that must edit a file already owned by an in-progress ticket is blocked by that ticket.

Consult the Opus advisor before locking the plan. Then update `tickets/BOARD.md`.

## Run

For each ticket whose `owner_files` do not overlap another in-progress ticket, start one session:

- Normal clone: `claude --worktree <branch>` from the project root.
- A checkout that is already a git worktree (the portal bare-repo layout): open `claude` in that worktree directory and use the ticket's branch there.

Give that session `prompts/ticket-worker.md` with the ticket id. Leave overlapping tickets on the board as `backlog` until the ticket they depend on is `done`.

Inside a ticket session, follow the workflow statuses in order. Use `ticket-explorer`, `ticket-test-runner`, and `ticket-reviewer` for those steps. The session model writes the code and opens the pull request.

## Stop conditions

Stop and ask the user when a ticket needs a file outside its `owner_files` list, when the git remote is missing, or when the advisor and the plan disagree.
