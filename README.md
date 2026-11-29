# AI kit

Two templates for a frontend repo. The session model is Sonnet. The advisor is Opus. Sub-agents are Haiku. `applications` in the agent configs is `deposit-portal` and `loc-portal` until a project changes that list.

`review-loop` is the second template. It adds Cursor agents, ChatGPT and Grok provider roles, a software-engineering plan, and an evidence file. The board stays `tickets/BOARD.md`.

## Apply the files

```bash
./copy-into.sh /absolute/path/to/the/project
./copy-into.sh /absolute/path/to/the/project review-loop
```

The first command copies the frontend kit. It writes `ai.config.json` from the checks-on example only when the project has none, and it always writes the checks-off file as `ai.config.quiet.json`. It writes `.mcp.json` only when the project has none. It merges the model settings into `.claude/settings.json` and adds the workflow blocks to `CLAUDE.md`.

The second command copies the review-loop agents, rules, providers, engineering plan, and evidence template. It does not replace an existing `ai.config.json` or `.mcp.json`.

| File | Role |
| --- | --- |
| `skills/frontend-workflow/template/ai.config.example.json` | Checks on. Also saved as `ai.config.no-storybook.example.json`. |
| `skills/frontend-workflow/template/ai.config.json` | Checks off. Copied to the project as `ai.config.quiet.json`. |
| `skills/frontend-workflow/template/mcp.json` | Docs, graphify, Playwright, Chrome DevTools, Next DevTools, Ant Design, Context7, and breaking-changes. |
| `template/claude.settings.json` | Nx plugin and the `/tmp/.nx` sandbox. Applied only when the project has `nx.json`. |
| `template/worktrees.md` | One checkout per ticket. |
| `template/settings.json` | Sonnet, Opus advisor, Haiku sub-agents. |
| `skills/frontend-workflow/SKILL.md` | The frontend workflow an agent follows. |
| `templates/review-loop/` | Cursor and Claude review loop, evidence file, and engineering steps. |
| `projects/` | Engineering plans for the checkouts this kit already knows. |

## Install a skill alone

```bash
npx skills add Sohrabnazari/ai -y -a claude-code
npx skills add Sohrabnazari/ai --skill review-loop -y -a claude-code
```

`Sohrabnazari/ai` is the short GitHub form of https://github.com/Sohrabnazari/ai. Add `--copy` to copy the files instead of symlinking them. `copy-into.sh` still plants agents, tickets, and `CLAUDE.md`.

Commands for other skills, kept for later, are in `install-later.md`.

## Tickets

One session per ticket. A normal clone uses `claude --worktree <branch>`. A checkout that is already a linked worktree opens `claude` in that directory.

`template/prompts/orchestrator.md` splits a feature into tickets. `template/prompts/ticket-worker.md` is the first message in each ticket session.

Two tickets run at the same time only when their file lists do not overlap.
