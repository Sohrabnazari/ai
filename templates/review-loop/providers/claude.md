# Claude

The session that edits uses `sonnet`. The advisor uses `opus`. Explore, review, and verify use `haiku`.

Claude Code reads `template/settings.json` in this kit:

- `model`: `sonnet`
- `advisorModel`: `opus`
- `env.CLAUDE_CODE_SUBAGENT_MODEL`: `haiku`
- `env.CLAUDE_CODE_SUBAGENT_MODEL_FORCE`: `1`

Agent files:

- `.claude/agents/ticket-explorer.md`
- `.claude/agents/ticket-reviewer.md`
- `.claude/agents/ticket-test-runner.md`

`copy-into.sh` merges those keys into the project's `.claude/settings.json`. The Stop hook from `templates/review-loop/settings.claude.json` reminds the session to review and verify. It does not mark a ticket done.

The later user and project settings, including the destructive-command hook, are in `settings/claude/`. The shared workflow is `CONTEXT.md`.
