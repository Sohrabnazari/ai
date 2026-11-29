# Workflow: feature delivery

1. Product Manager confirms the outcome, scope, business rules, and acceptance criteria.
2. Explorer maps relevant code, dependencies, tests, conventions, and unknowns.
3. Solution/API/Database Architects review contracts when changes cross boundaries; Opus records material decisions.
4. Opus decomposes the feature into epics, stories, and independently executable tasks with dependencies, verification profiles, and locked non-overlapping `owner_files`.
5. Opus schedules only dependency-ready, conflict-free tasks. Start with up to three Haiku ticket workers by default; each worker uses its own Claude-managed worktree based on the approved parent HEAD.
6. Each worker implements one task, writes/updates tests, runs targeted checks, commits locally, and reports the worktree, branch, base SHA, commit SHA, changed files, and actual command exit codes. Workers do not push, create PRs, merge, or deploy.
7. A separate verifier runs required checks against the exact worker worktree/commit. A separate read-only reviewer inspects the task diff and acceptance criteria.
8. Opus coordinates integration review for APIs, schemas, migrations, generated outputs, and cross-module behavior. Conflicting tasks are serialized or replanned.
9. Opus writes evidence from actual verification results and publishes one PR per task after checks and review pass. PR publication is permission-gated.
10. Human owner approves protected-branch merges. No worker merges its own changes.
11. Update documentation, ADRs, evidence, release notes, and the task board.

Exit: acceptance evidence exists for the reviewed commit, required checks pass, actionable findings are resolved or explicitly accepted, PRs are open for owner review, and protected merge approval is recorded before tasks become done.
