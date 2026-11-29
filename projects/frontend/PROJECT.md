# Project commands

Set each field from this checkout before planning tickets. Keep the values after that.

- Default branch: the branch `origin/HEAD` points at. The four source repos use `develop`.
- Test command:
- Lint command:
- Typecheck command:
- Pull-request host:
- Pull-request command:
- Applications:
- Notes:

## How to choose the commands

Read `package.json` `scripts` and `packageManager`. Use `pnpm` when `packageManager` starts with `pnpm`. Otherwise use `npm`.

| Script present | Command |
| --- | --- |
| `test` | `<pm> test` |
| no `test` | leave the test command empty |
| `lint` | `<pm> run lint` |
| `type-check` or `type:check` | `<pm> run <that script>` |
| neither typecheck script, and `typescript` is installed | `<pm> exec tsc --noEmit` |

`<pm> test` matches the recorded scripts: `nx run-many -t test` on `core-banking-portal` develop, `nx test` on `sepandar-front` and `core-banking` `update-next-to-16`, and no test script on `Sohrabnzr-Website`. Lint there is `pnpm lint` (`oxlint src`).

When `nx.json` exists, run the Nx targets through those package scripts. Do not invent a second test command.

## Pull request

Read `git remote get-url origin`.

- A `github.com` remote: host `github`, command `gh pr create`.
- Any other host: set the host to that URL, leave the command empty, and write the pull-request title and body on the ticket.

## Applications

When `apps/*/project.json` exists, list those app names. A single Next app with no `apps/` directory uses the `name` in `package.json`.

## Layout

When this checkout is already a linked worktree, open Claude in this directory. Otherwise start each independent ticket with `claude --worktree <branch>`.
