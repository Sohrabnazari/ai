# AI templates and skills

The README at the root of this folder is the description of the kit. This file keeps the same workflow. There is no per-product folder here. `copy-into.sh` generates the ticket files in the project you pass. Nothing is installed into `~/.claude`, Cursor, or a live repo until that script is run on a path you name.

The three agents are Claude, ChatGPT, and Grok. They share one workflow. The model ids differ.

| Role | Claude | ChatGPT (GPT-5.6 in Cursor) | Grok |
| --- | --- | --- | --- |
| Builder | sonnet | Terra | grok |
| Advisor, before the plan is locked and before done | opus | Sol | grok, fresh read-only pass |
| Explore, review, verify | haiku | Luna | grok, fresh read-only pass |

Claude files in this kit use `sonnet`, `opus`, and `haiku`. Those are the ids `copy-into.sh` already merges.

## Shared workflow

Brainstorm, then write the plan, then implement inline or with a sub-agent, then test-driven development (red, green, refactor), then review, using one git worktree per ticket, then finish the branch.

1. Brainstorm the outcome and the constraints. Read `tickets/SE-PLAN.md` when the review-loop template is present.
2. Write the plan on the ticket. Lock `owner_files`. The advisor sees the plan before implementation.
3. Implement on that ticket's branch. A normal clone uses `claude --worktree <branch>`. A checkout that is already a linked worktree opens the agent in that directory.
4. Test-driven development when the repo already has a test runner: a failing test, then the change, then the refactor.
5. Review with a read-only agent. The parent fixes findings at confidence 75 or above.
6. Verify with the commands in `tickets/PROJECT.md`. Write `tickets/<id>.evidence.json` from the exit codes.
7. Finish the branch with the pull-request command in `tickets/PROJECT.md`. `done` waits for the advisor and for required commands that exited 0.

Two tickets run together only when their file lists do not overlap.

## Where each agent's data lives

| Agent | Later-use files |
| --- | --- |
| Claude | `providers/claude/settings/user.settings.json`, `providers/claude/settings/project.settings.json`, `providers/claude/settings/hooks/block-destructive.sh`, `providers/claude/settings/claudeignore` |
| ChatGPT in Cursor | `providers/cursor/rules/workflow.mdc` |
| Codex | reads the target `AGENTS.md`; this kit has no Codex config file |
| Grok | `providers/grok/instructions/workflow.md` |

`providers/claude/settings/user.settings.json` is a user-scope example. `providers/claude/settings/project.settings.json` is the file to commit in a monorepo later. `copy-into.sh` does not merge these permission files. Shared rules stay in `core/instructions/AGENTS.md`.

The user example allows routine git, Nx, npm, yarn, pnpm, Biome, and Docker commands, and it asks before `git push` and `docker push`. The hook exits 2 for `rm -rf`, `git push --force`, `git reset --hard`, and `sudo`. The same bans are in the ChatGPT rule and the Grok workflow.

Telemetry env in the Claude example: `DISABLE_TELEMETRY`, `DISABLE_ERROR_REPORTING`, `CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY`, `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`, and `SUPERPOWERS_DISABLE_TELEMETRY`.

## Superpowers, install later

[obra/superpowers](https://github.com/obra/superpowers) is a Claude Code skills plugin. Its SessionStart hook tells the session to use a skill before acting. Skills include `brainstorming`, `writing-plans`, `test-driven-development`, `subagent-driven-development`, `using-git-worktrees`, and `requesting-code-review`.

Inside a Claude Code session, user scope, then restart:

```text
/plugin install superpowers@claude-plugins-official
```

Or:

```text
/plugin marketplace add obra/superpowers-marketplace
/plugin install superpowers@superpowers-marketplace
```

This kit does not install that plugin. The commands are also in `install-later.md`.

Official settings references: [settings](https://code.claude.com/docs/en/settings), [settings reference](https://code.claude.com/docs/en/settings-reference), [settings example](https://code.claude.com/docs/en/settings-example).
