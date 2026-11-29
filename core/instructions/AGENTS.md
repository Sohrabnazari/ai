# Project instructions

Shared rules for every coding agent. Claude, Codex, Cursor, Gemini, and Grok read this file. Tool mechanics stay in `CLAUDE.md`, `.cursor/rules/`, `GEMINI.md`, and `GROK.md`.

## Shared engineering standards

Apply the provider-neutral standards in this order:

1. `core/instructions/engineering-principles.md`
2. `core/instructions/coding-standards.md`
3. `core/instructions/security.md`
4. `core/instructions/testing.md`
5. `core/instructions/git-workflow.md`

Follow the workflow documents in `core/workflows/` for non-trivial work: brainstorm, planning, implementation, TDD, code review, verification, and branch completion. The active pack may add steps, but may not weaken security, ownership, or evidence requirements.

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

## Boundaries

- Do not read `.env`, `.env.*`, `secrets/`, `~/.aws`, or `~/.ssh`.
- Do not run `rm -rf`, `git push --force`, `git reset --hard`, or `sudo`.
- Ask before `git push` and `docker push`.
