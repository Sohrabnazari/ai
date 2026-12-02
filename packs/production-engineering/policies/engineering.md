# Engineering policy

- Every task declares ID, owner, priority, acceptance criteria, dependencies, exact write scope, budget, timeout, and required checks.
- Change only declared `owner_files`; scope expansion pauses for approval.
- Never overwrite user changes or another task's worktree.
- Follow target-project architecture and conventions; do not impose an example stack.
- Prefer incremental changes and small pull requests.
- Add or update tests for changed behavior.
- Run applicable lint, typecheck, test, build, and security checks.
- Record skipped checks as `not_run` with a reason.
- Update documentation when behavior or operations change.
- Parallel tasks require disjoint write scopes and no conflicting side effects.
- Completion requires acceptance evidence, passing required checks, independent review, documentation assessment, and required approvals.
