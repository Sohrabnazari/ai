# Project commands

Set each empty field from this checkout before planning tickets. Keep the values after that.

- Default branch:
- Test command:
- Lint command:
- Typecheck command:
- Pull-request host:
- Pull-request command:
- Applications:
- Notes:

Read `package.json` `scripts` and `packageManager`. Use `pnpm` when `packageManager` starts with `pnpm`. Otherwise use `npm`.

| Script present | Command |
| --- | --- |
| `test` | `<pm> test` |
| no `test` | leave the test command empty |
| `lint` | `<pm> run lint` |
| `type-check` or `type:check` | `<pm> run <that script>` |
| neither typecheck script, and TypeScript is installed | `<pm> exec tsc --noEmit` |

When `nx.json` exists, run Nx through those package scripts.

Read `git remote get-url origin` for the pull request. A `github.com` remote uses host `github` and command `gh pr create`. Any other host uses that URL as the host and an empty command: write the title and body on the ticket.

The default branch is the branch `origin/HEAD` points at.

When this checkout is already a linked worktree, open the agent in this directory. Otherwise start each independent ticket with `claude --worktree <branch>`.
