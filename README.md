# AI templates and skills

This folder is a generic kit. Copy it into another project when you want to test it there. It does not contain a folder per product. `copy-into.sh` generates the ticket files in the project you pass.

The session model is Sonnet. The advisor is Opus. Sub-agents are Haiku. ChatGPT uses Terra, Sol, and Luna. Grok uses `grok` for every role, with review in a fresh read-only pass. `applications` in the agent config is a default list. Replace it from the target repo.

## Structure

```text
README.md                 this file
copy-into.sh              plants a template into a target project
install-later.md          skills and plugins to add later
PLAN.md                   the review-loop plan
instructions/             shared AGENTS.md and the Claude, Gemini, and Grok pointers
settings/claude/          user settings, project settings, hook, claudeignore
settings/chatgpt/         Terra / Sol / Luna workflow
settings/grok/            Grok workflow
skills/frontend-workflow/ frontend skill and the agent config JSON
skills/review-loop/       review-loop skill
frontend/                 frontend kit copy-into writes
review-loop/              review-loop kit copy-into writes
```

Running the review-loop on a target generates this inside that project. These paths are not product folders in this repo:

```text
<target>/
  .claude/agents/ticket-explorer.md
  .claude/agents/ticket-reviewer.md
  .claude/agents/ticket-test-runner.md
  .claude/skills/review-loop/SKILL.md
  .claude/settings.json
  .cursor/agents/read-only-explorer.md
  .cursor/agents/module-worker.md
  .cursor/agents/code-reviewer.md
  .cursor/agents/verifier.md
  .cursor/rules/review-loop.mdc
  providers/claude.md
  providers/chatgpt.md
  providers/grok.md
  prompts/orchestrator.md
  prompts/ticket-worker.md
  tickets/SE-PLAN.md
  tickets/BOARD.md
  tickets/PROJECT.md
  tickets/TICKET.template.md
  tickets/evidence.template.json
  tickets/evidence.template.md
  tickets/<id>.evidence.json    written per ticket, from the verifier
  AGENTS.md                 shared rules, created only when the target has none
  CLAUDE.md                 starts with @AGENTS.md
  GEMINI.md
  GROK.md                   pointer only; Grok loads AGENTS.md itself
  .gemini/settings.json     context file is AGENTS.md
  .cursor/rules/agents-md.mdc
  .grok/rules/agents-md.md  pointer only
```

The frontend command also writes `ai.config.json` (checks on, only when missing), `ai.config.quiet.json` (checks off), `.mcp.json` (only when missing), and the frontend skill.

## Apply

```bash
./copy-into.sh /absolute/path/to/the/project
./copy-into.sh /absolute/path/to/the/project review-loop
```

The first command is the frontend kit. The second is the review loop. Re-running either one does not duplicate the Claude or agents blocks, and it does not replace an existing `AGENTS.md`. The review-loop command does not replace an existing `ai.config.json` or `.mcp.json`.

After `review-loop`, fill `tickets/PROJECT.md` from that checkout:

- Use `pnpm` when `packageManager` starts with `pnpm`. Otherwise use `npm`.
- `test` becomes `<pm> test`. No `test` script leaves the test command empty.
- `lint` becomes `<pm> run lint`.
- `type-check` or `type:check` becomes `<pm> run <that script>`. With neither, and TypeScript installed, use `<pm> exec tsc --noEmit`.
- When `nx.json` exists, run Nx through those package scripts.
- A `github.com` remote uses `gh pr create`. Any other host keeps an empty command, and the ticket stores the title and body.
- The default branch is the branch `origin/HEAD` points at.
- A linked worktree opens the agent in that directory. A normal clone uses `claude --worktree <branch>`.

## Workflow

Brainstorm, write the plan, implement, test-driven development, review, one worktree per ticket, then finish the branch.

1. Brainstorm the outcome. Read `tickets/SE-PLAN.md`.
2. Write the plan. Lock `owner_files`. The advisor sees it before implementation.
3. Implement on that ticket's branch, only inside `owner_files`.
4. When the repo has a test runner: failing test, then the change, then the refactor.
5. Read-only review. Fix findings at confidence 75 or above.
6. Run the commands in `tickets/PROJECT.md`. Write `tickets/<id>.evidence.json` from the exit codes.
7. Open the pull request. `done` waits for the advisor and for required commands that exited 0.

Two tickets run together only when their file lists do not overlap. The builder does not set `done`.

| Role | Claude | ChatGPT | Grok |
| --- | --- | --- | --- |
| Builder | sonnet | Terra | grok |
| Advisor | opus | Sol | grok, fresh read-only pass |
| Explore, review, verify | haiku | Luna | grok, fresh read-only pass |

Claude ids in `frontend/settings.json` are `sonnet`, `opus`, and `haiku`, with `CLAUDE_CODE_SUBAGENT_MODEL=haiku` and `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`. Cursor and Grok do not read `advisorModel`.

## Settings for later

`settings/claude/user.settings.json` is the user-scope example. `settings/claude/project.settings.json` is the monorepo example. `copy-into.sh` does not merge those permission files.

The user example allows routine git, Nx, npm, yarn, pnpm, Biome, and Docker commands. It asks before `git push` and `docker push`. `settings/claude/hooks/block-destructive.sh` exits 2 for `rm -rf`, `git push --force`, `git reset --hard`, and `sudo`. The ChatGPT rule and the Grok workflow use the same bans. They do not read `.env`, `secrets/`, `~/.aws`, or `~/.ssh`.

Telemetry in the Claude example: `DISABLE_TELEMETRY`, `DISABLE_ERROR_REPORTING`, `CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY`, `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`, `SUPERPOWERS_DISABLE_TELEMETRY`.

## Install a skill

```bash
npx skills add Sohrabnazari/ai --skill frontend-workflow -y -a claude-code
npx skills add Sohrabnazari/ai --skill review-loop -y -a claude-code
```

`Sohrabnazari/ai` is the short form of https://github.com/Sohrabnazari/ai. Add `--copy` to copy files instead of symlinking them. The skill install does not plant agents or tickets. `copy-into.sh` does that.

Other skills, and Superpowers, are in `install-later.md`. Superpowers is not installed. In Claude Code, user scope, then restart:

```text
/plugin install superpowers@claude-plugins-official
```

Or `/plugin marketplace add obra/superpowers-marketplace` and `/plugin install superpowers@superpowers-marketplace`. Its skills cover brainstorming, writing plans, test-driven development, sub-agents, git worktrees, and code review. That is the same order as the workflow above.

| File | Role |
| --- | --- |
| `skills/frontend-workflow/template/ai.config.example.json` | Checks on. The no-storybook example is the same file. |
| `skills/frontend-workflow/template/ai.config.json` | Checks off. Copied as `ai.config.quiet.json`. |
| `skills/frontend-workflow/template/mcp.json` | Docs, graphify, Playwright, Chrome DevTools, Next DevTools, Ant Design, Context7, and breaking-changes. No `nx-mcp` server. |
| `frontend/claude.settings.json` | Nx plugin and the `/tmp/.nx` sandbox. Applied only when the target has `nx.json`. |
| `frontend/worktrees.md` | One checkout per ticket. |
| `review-loop/se-plan.md` | The nine engineering steps copied to `tickets/SE-PLAN.md` when that file is missing. |
| `review-loop/tickets/BOARD.md` | Status weights. Progress is `sum(size × weight) / sum(size)`. |
