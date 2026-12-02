# Software engineering plan

Use the project-level [15-stage software engineering lifecycle](../production-engineering/workflows/software-engineering-lifecycle.md) when the production-engineering pack is installed. Select applicable phases for the project; record skipped phases and reasons. This ticket loop is the execution procedure for approved work items, not a replacement for project discovery, requirements, architecture, release, or maintenance planning.

Fill the command fields in `tickets/PROJECT.md` from this checkout before starting tickets. Tick each execution step by linking the ticket IDs that carried it.

1. **Requirements.** Define the outcome, scope, constraints, and measurable acceptance criteria.
2. **Explore.** The read-only explorer identifies relevant files, call sites, dependencies, and unknowns.
3. **Plan.** Opus decomposes work into epics/stories/tasks, defines dependencies and verification, and locks non-conflicting `owner_files`. Human owner approves scope before implementation.
4. **Implement.** One Haiku `ticket-worker` per unblocked task, each in its own Claude-managed worktree based on the approved parent HEAD. Start with at most three concurrent workers. Each worker edits only its task's `owner_files`.
5. **Verify.** A separate test-runner executes required commands in the exact worker worktree and confirms the expected commit SHA.
6. **Review.** A separate read-only reviewer inspects the exact diff. Opus resolves architecture and integration decisions; fix actionable findings at confidence 75 or above.
7. **Evidence.** Write `tickets/<id>.evidence.json` from actual verifier exit codes, changed files, commit SHA, and acceptance results.
8. **Document.** Update affected docs/ADRs/release notes or record why none apply.
9. **Pull request.** Opus publishes one PR per task after review and verification. Workers do not push or create PRs. The human owner approves protected merges.

A ticket cannot move directly from `implement` to `done`. The path is verification → review → evidence → PR → human approval/merge → `done`.

Two tasks may run concurrently only when their file ownership and shared side effects do not conflict. Check parent/child paths, generated files, migrations, package lockfiles, shared contracts, test resources, ports, and external mutable systems. Unknown conflicts fail closed.

Progress is size-weighted, from the status weights on `tickets/BOARD.md`:

`sum(size × weight) / sum(size)`.

Phase completion is reported separately and requires phase deliverables and exit criteria.
