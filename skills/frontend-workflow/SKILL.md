---
name: frontend-workflow
description: Run frontend work as independent tickets with an Opus advisor and Haiku sub-agents. Use when splitting a feature into parallel pull requests, applying the review or quiet agent config, or following the standard explore-plan-implement-test-review flow.
---

# Frontend workflow

Read `tickets/PROJECT.md`, `tickets/BOARD.md`, and the Standard development workflow in `CLAUDE.md`. Follow the Frontend section in `CLAUDE.md` when it is present.

When a command field or the pull-request host in `tickets/PROJECT.md` is empty, fill it from `package.json` and `git remote get-url origin` using the rules in that file.

Config files live in the `template/` directory of this skill's source repository. `ai.config.example.json` runs quality checks and asks the review agent. `ai.config.json` keeps skills and MCP on and leaves checks off. `ai.config.no-storybook.example.json` and `ai.config.no-storybook.json` are the same two files. Active work starts from the example file unless the user asks for the quiet file. Copy `template/mcp.json` to `.mcp.json` when the project has none. `nx-mcp` is enabled in the agent config and is installed later with the Nx skills command. It is not a server entry in `mcp.json`.

## Plan

Break the work into tickets from `tickets/TICKET.template.md`. Each ticket needs an id, a branch, acceptance criteria, and an `owner_files` list. A file belongs to one ticket. Consult the Opus advisor before locking the plan, then update `tickets/BOARD.md`.

## Run

Start one session per ticket whose files do not overlap another in-progress ticket.

- A normal clone: `claude --worktree <branch>` from the project root.
- A checkout that is already a linked worktree: open `claude` in that directory.

Give that session `prompts/ticket-worker.md` with the ticket id. Use `ticket-explorer`, `ticket-test-runner`, and `ticket-reviewer` for those steps. The session model writes the code and opens the pull request.

## Stop

Stop and ask the user when a ticket needs a file outside its `owner_files` list, when the git remote is missing, or when the advisor and the plan disagree.
