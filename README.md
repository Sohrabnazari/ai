# Frontend template

Generic files for a frontend repo. Nothing here names a product or a remote.

The session model is Sonnet. The advisor is Opus. Sub-agents are Haiku.

## Apply the files

```bash
./copy-into.sh /absolute/path/to/the/project
```

The script copies agents, prompts, tickets, and both agent configs. It writes `ai.config.json` from the review config only when the project has none. It writes `.mcp.json` only when the project has none. It merges the model settings into `.claude/settings.json` and adds the workflow blocks to `CLAUDE.md`.

| File | Role |
| --- | --- |
| `template/ai.config.example.json` | Checks on. Also saved as `ai.config.no-storybook.example.json`. |
| `template/ai.config.json` | Checks off. Also saved as `ai.config.no-storybook.json`. |
| `template/mcp.json` | Docs, graphify, Playwright, Chrome DevTools, Next DevTools, Ant Design, Context7, and breaking-changes. The same file is `template/mcp/mcp.json`. |
| `template/claude.settings.json` | Nx plugin and the `/tmp/.nx` sandbox. Applied only when the project has `nx.json`. |
| `template/worktrees.md` | One checkout per ticket. |
| `template/settings.json` | Sonnet, Opus advisor, Haiku sub-agents. |
| `skills/frontend-workflow/SKILL.md` | The workflow an agent follows. |

`applications` is `deposit-portal` and `loc-portal`. Change that list for a repo that uses other app names.

## Install the skill alone

```bash
npx skills add Sohrabnazari/ai -y -a claude-code
```

`Sohrabnazari/ai` is the short GitHub form of https://github.com/Sohrabnazari/ai. The repo has one skill, so `--skill frontend-workflow` is optional. Add `--copy` to copy the files instead of symlinking them.

Commands for other skills, kept for later, are in `install-later.md`.

## Tickets

One session per ticket. A normal clone uses `claude --worktree <branch>`. A checkout that is already a linked worktree opens `claude` in that directory.

`template/prompts/orchestrator.md` splits a feature into tickets. `template/prompts/ticket-worker.md` is the first message in each ticket session.

Two tickets run at the same time only when their file lists do not overlap.
