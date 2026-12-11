# Project instructions

Shared rules for every coding agent. Claude, Codex, Cursor, Gemini, and Grok read this file. Tool mechanics stay in provider-specific files.

## Shared engineering standards

The provider-neutral reference standards are maintained in this kit:

- `core/instructions/engineering-principles.md`
- `core/instructions/coding-standards.md`
- `core/instructions/security.md`
- `core/instructions/testing.md`
- `core/instructions/git-workflow.md`

Reusable workflow definitions are in `core/workflows/`; role, task, and evidence contracts are in `core/contracts/`. These source files are not guaranteed to exist in a target checkout unless installed.

## Commands

Read `package.json` scripts and `packageManager` before running commands.

- Use `pnpm` when `packageManager` starts with `pnpm`; otherwise use `npm`.
- `test` becomes `<pm> test`; if absent, leave the test command empty.
- `lint` becomes `<pm> run lint`.
- `type-check` or `type:check` becomes `<pm> run <script>`; otherwise, if TypeScript is installed, use `<pm> exec tsc --noEmit`.
- When `nx.json` exists, run Nx through the package scripts.
- A GitHub remote uses `gh pr create`; for another host, record the PR title/body on the ticket.
- The default branch is the branch `origin/HEAD` points at.

### Repository routing command

Use `/project-repo` before modifying an application, service, or subproject when its GitHub repository is not already unambiguously established.

- `/project-repo resolve <path-or-project>` inspects the target, finds and verifies its GitHub repository, then reuses it or proposes creation.
- `/project-repo audit <root>` discovers application/subproject boundaries and reports repository mapping gaps without making changes.
- The provider-neutral procedure is `commands/project-repo.md`. Providers without slash-command support must follow that procedure directly.

Repository boundary policy:

1. Each independently deployable application/service/subproject should have its own related GitHub repository by default.
2. Reuse a verified existing repository before creating one. Search accessible repositories and inspect identity, remote, README, activity, and default branch; names alone are insufficient.
3. Do not split every package, Nx library, shared component, or tightly coupled module. Keep atomic release/deployment units together unless independent ownership/deployment or an explicit owner request justifies separation.
4. Ask when candidates are ambiguous. If no candidate exists, confirm owner and visibility before creation; never default to public.
5. Record verified mappings in the target project's `.ai/repositories.json`. Preserve entries and exclude credentials/private runtime data.
6. Application implementation, tests, issues, branches, and PRs belong in that application's repository. Link coordinated cross-repository PRs.
7. Generic reusable engineering rules, skills, contracts, templates, and provider adapters belong in `Sohrabnazari/ai`; application source does not. Personal Brain data remains separate.
8. Repository creation, remote changes, history import/push, permission changes, and destructive operations require explicit approval. Never force-push or overwrite existing history.

## Conventions

- Follow existing code patterns before adding abstractions.
- Never commit secrets, `.env` values, or credentials.
- Ask before changing a database schema or production deployment config.
- Two tickets run together only when their file lists do not overlap.
- Use one worktree per ticket unless the checkout is already a linked worktree.

## Skills

- A project skill takes precedence over a conflicting generic skill.
- Keep skill descriptions short and distinct.

## Boundaries

- Do not read `.env`, `.env.*`, `secrets/`, `~/.aws`, or `~/.ssh`.
- Do not run `rm -rf`, `git push --force`, `git reset --hard`, or `sudo`.
- Ask before `git push` and `docker push`.