# Project instructions

Shared rules for every coding agent. Claude, Codex, Cursor, Gemini, and Grok read this file. Tool mechanics stay in `CLAUDE.md`, `.cursor/rules/`, `GEMINI.md`, and `GROK.md`.

## Shared engineering standards

The provider-neutral reference standards are maintained in this kit:

- `core/instructions/engineering-principles.md`
- `core/instructions/coding-standards.md`
- `core/instructions/security.md`
- `core/instructions/testing.md`
- `core/instructions/git-workflow.md`

The reusable workflow definitions are maintained in `core/workflows/`; role, task, and evidence contracts are in `core/contracts/`. These are source documents in the template repository. Do not assume they exist in a target checkout unless the selected pack or installer has explicitly installed them. The rules below remain the minimum portable instructions for a target project.

## Commands

Read `package.json` `scripts` and `packageManager` in this checkout before running a command.

- Use `pnpm` when `packageManager` starts with `pnpm`. Otherwise use `npm`.
- `test` becomes `<pm> test`. No `test` script leaves the test command empty.
- `lint` becomes `<pm> run lint`.
- `type-check` or `type:check` becomes `<pm> run <that script>`. With neither, and TypeScript installed, use `<pm> exec tsc --noEmit`.
- When `nx.json` exists, run Nx through those package scripts.
- A `github.com` remote uses `gh pr create`. Any other host stores the pull-request title and body on the ticket.
- The default branch is the branch `origin/HEAD` points at.

## Conventions

- Follow the patterns already in this codebase before adding a new abstraction.
- Never commit secrets, `.env` values, or credentials.
- Ask before changing a database schema or a production deployment config.
- Two tickets run together only when their file lists do not overlap.
- A checkout that is already a linked worktree opens the agent in that directory. A normal clone uses one worktree per ticket.

## Skills

- When a separate skill overlaps the project skill, the project skill wins. Ignore generic hints that contradict it.
- Each skill description says what the skill does and when to use it ("Use when ..."), in a few specific words that differ from the other skills. The agent sees only descriptions until it picks a skill, so trigger conditions placed only in the body are never read in time.
- If no skill clearly fits, work without one. Ask which skill to use only when two fit and would lead to different results.

## Boundaries

- Do not read `.env`, `.env.*`, `secrets/`, `~/.aws`, or `~/.ssh`.
- Do not run `rm -rf`, `git push --force`, `git reset --hard`, or `sudo`.
- Ask before `git push` and `docker push`.
