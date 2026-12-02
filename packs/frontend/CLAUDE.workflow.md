<!-- parallel-dev:start -->
## Standard development workflow

The main Claude Code session is the **Opus engineering lead**. Every standard spawned subagent is **Haiku**; this workflow does not use forked or `model: inherit` subagents. Start with `claude --model opus`; project settings also set `model: opus` and force subagents to Haiku. Verify with `/model` and `/tasks`.

Follow this for every ticket under `tickets/`. The board is `tickets/BOARD.md`. Commands, base branch, max parallel workers, and PR host are in `tickets/PROJECT.md`. The project lifecycle is `.ai/vendor/packs/production-engineering/workflows/software-engineering-lifecycle.md` when that pack is installed.

Status flow: `backlog` → `explore` → `plan` → `implement` → `test` → `review` → `document` → `pr` → `done`. `blocked` and `changes_requested` preserve the last valid progress weight.

1. **Explore.** Delegate read-only repository exploration to `ticket-explorer`. Record relevant files, call sites, constraints, and unknowns on the ticket.
2. **Plan.** Opus defines the approach, acceptance criteria, dependencies, verification profile, base SHA, and exact `owner_files`. Do not start implementation until the human owner approves the backlog and Opus locks the write scope.
3. **Schedule.** Start only tasks whose dependencies are complete. Begin with at most three concurrent implementation workers. File overlap, ancestor/descendant path overlap, shared API/schema changes, migrations, package locks, generated outputs, shared test databases, ports, or other mutable side effects make tasks non-parallel unless explicitly coordinated.
4. **Implement.** Spawn one `ticket-worker` Haiku subagent per eligible task. The agent has `isolation: worktree`; `worktree.baseRef: head` ensures its worktree starts from the approved parent HEAD. Each worker owns one ticket and edits only its locked `owner_files`. It commits locally and reports worktree path, branch, base SHA, commit SHA, changed files, and test results. It does not push or create a PR.
5. **Verify.** Run `ticket-test-runner` against that worker's exact worktree and commit. Record exact commands and exit codes. Do not confuse a worker's self-reported tests with independent verification.
6. **Review.** Run `ticket-reviewer` read-only against the worker worktree diff. Fix findings at confidence 75 or above; send changes back to the task worker. Opus handles architecture and cross-task integration decisions.
7. **Document.** Update docs, ADRs, comments, or release notes that the behavior change makes wrong. If none apply, record why.
8. **PR.** After evidence and review pass, Opus publishes one task branch and one PR by default using the command in `tickets/PROJECT.md`. Pushing and PR creation remain permission-gated. No worker merges. The human owner approves merge.
9. **Complete.** A task becomes `done` only after required checks pass on the reviewed commit, evidence exists, the Opus lead has reviewed it, and the configured human approval/merge condition is satisfied.

## Parallel execution rules

- One task, one worker, one worktree, one branch, and normally one PR.
- Two tasks run together only when their write ownership and shared side effects are non-conflicting.
- Unknown paths or uncertain shared state fail closed: serialize or request an architecture decision.
- A worker needing a file outside `owner_files` stops and requests a plan update.
- Never reuse a worker worktree for another task.
- Preserve failed worktrees and execution reports for diagnosis; do not discard unreviewed changes.

The Opus session owns the lifecycle, backlog, board, scheduler, integration, independent verification coordination, PR publication, and final status. Haiku workers implement bounded tasks. The human owner controls protected merges, releases, deployments, and policy exceptions.
<!-- parallel-dev:end -->
