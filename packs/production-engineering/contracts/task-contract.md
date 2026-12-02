# Production engineering task contract

Every task identifies stable ID, project, title, owner, department, role, outcome, context, assumptions, acceptance criteria, priority, risk, budget, timeout, retry limit, base revision, branch/worktree, exact `owner_files`, prohibited paths, dependencies, allowed tools/commands/network, environment, required checks, reviewers, approvals, artifacts, and evidence destination.

## State transitions
`created → ready → assigned → running → validating → review_required → approval_required → completed`

Failure, cancellation, blocked, and rework states are explicit. The host workflow engine owns authoritative state; agents may request but cannot unilaterally assert completion.

## Parallel execution
Tasks run concurrently only when write scopes and side effects do not conflict. Shared migrations, generated outputs, API contracts, lockfiles, and release files require serialized ownership or an integrator.
