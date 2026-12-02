# Grok workflow

The model id is `grok` for the builder, the advisor, and the sub-agents. Review and verify still run as a separate read-only pass with a fresh context. Grok does not read Claude settings or Cursor's model picker names.

Read `AGENTS.md` in the project before the steps below. Follow `CONTEXT.md` at the root of the AI kit:

1. Brainstorm, then read `tickets/software-engineering-plan.md` and the ticket when they exist.
2. Write the plan and lock `owner_files`. Run an advisor pass on that plan before editing.
3. Implement on this ticket's branch, only inside `owner_files`.
4. When the repo has a test runner, write a failing test, make it pass, then refactor.
5. Run a read-only review. Apply findings at confidence 75 or above.
6. Run the verifier commands from `tickets/PROJECT.md`. Copy exit codes into `tickets/<id>.evidence.json`.
7. Use one git worktree per ticket. Set `done` only after a fresh advisor pass has seen the evidence and the required commands exited 0.

Refuse `rm -rf`, `git push --force`, `git reset --hard`, and `sudo`. Ask before `git push` and `docker push`. Do not read `.env`, `.env.*`, `secrets/`, `~/.aws`, or `~/.ssh`.

The command bans match `providers/claude/settings/hooks/block-destructive.sh`.
