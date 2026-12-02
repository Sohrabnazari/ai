# Project commands and execution policy

Fill these values from this checkout before planning tickets. Keep them current.

- Default branch:
- Test command:
- Lint command:
- Typecheck command:
- Build command:
- Pull-request host:
- Pull-request command:
- Applications:
- Max parallel workers: 3
- Default verification profile:
- Notes:

## Command discovery

Read `package.json` `scripts` and `packageManager`. Use `pnpm` when `packageManager` starts with `pnpm`; otherwise use `npm`.

| Script present | Command |
| --- | --- |
| `test` | `<pm> test` |
| no `test` | leave the test command empty |
| `lint` | `<pm> run lint` |
| `type-check` or `type:check` | `<pm> run <that script>` |
| neither typecheck script, and TypeScript is installed | `<pm> exec tsc --noEmit` |
| `build` | `<pm> run build` |

When `nx.json` exists, run Nx through the repository's package scripts. Prefer targeted project/test commands before the full workspace suite.

## Pull requests

Read `git remote get-url origin`. A GitHub remote uses host `github` and command `gh pr create`. For another host, record the URL and leave the command blank unless a verified CLI is configured; write the PR title/body on the ticket.

The default branch is the branch `origin/HEAD` points at. A task PR targets the task's approved base branch.

## Worktrees and concurrency

- The Opus lead starts at most three implementation workers concurrently by default.
- Each Haiku `ticket-worker` uses its own Claude-managed worktree. Do not create a nested worktree inside an existing linked worktree.
- Claude's `worktree.baseRef` is configured as `head`; workers start from the current approved parent HEAD.
- File ownership and shared side effects must be checked before scheduling. If uncertain, run sequentially.
- Workers commit locally but do not push or create PRs. The Opus lead publishes after independent verification and review.
- Pushing, PR creation, protected merges, production deployment, and destructive actions remain permission-gated.
