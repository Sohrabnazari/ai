# Install runbook for AI agents

Any agent (Claude Code, Codex, Cursor, Gemini, Grok) can follow this. The user's approval is required before any install.

1. Run `python3 .ai/vendor/packs/agent-skills-catalog/tools/skills_catalog.py plan --agent <your-agent>`. It prints commands and executes nothing.
2. Show the user the plan. Name every item marked `[HAS HOOKS]`, and say what its hooks do.
3. Ask which items to install. Install only the ones the user approves by name.
4. Never add an item whose decision is `conflicts`, `not-recommended` or `unverified` unless the user names it. Pass it with `--include <id>`.
5. Run `/plugin ...` lines only in Claude Code, by the user or with their approval. Run `npx skills add` lines in a terminal outside the repo's tracked paths, then check `git status` for stray symlinks or agent folders and report them.
6. Re-check each marketplace and plugin name against the project's own marketplace file first. The catalog has not run these commands.
7. Do not write to `~/.claude/settings.json` or the project's `.claude/settings.json` without approval. Never copy `settings.local.json` or anything holding secrets.
8. Report what was installed, what was skipped, and what failed.
