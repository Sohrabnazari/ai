# DAG Scheduler contract

## Responsibility

Validate task dependencies and decide which ready tasks may execute concurrently. The scheduler does not execute processes or create Git worktrees.

## Input

An execution plan using the existing Engineering OS task contract:

- Unique task IDs.
- Explicit dependency IDs.
- Declared owner files for write tasks.
- Acceptance criteria and required checks.
- Configured concurrency and retry limits.

## Output

- Validated acyclic dependency graph.
- Ready task IDs.
- Blocked tasks and dependency reasons.
- Scheduling decisions and retry eligibility.

## Rules

1. Reject duplicate task IDs, unknown dependencies, self-dependencies, and cycles.
2. A task is ready only when every dependency is complete under the canonical task state machine.
3. Dispatch no more than the configured concurrency limit; initial default is three.
4. Never run tasks with overlapping write scopes concurrently. Serialize them.
5. Read-only tasks may run concurrently with writers when their declared access permits it.
6. A failed attempt may be retried once by default; every retry is a new run attempt.
7. Cancellation and failure must release scheduling capacity and reconcile workspace ownership.
8. Do not create a second task status vocabulary or task database.
9. The scheduler cannot mark tasks complete; it consumes verified state transitions from Engineering OS.

## Minimal scheduling algorithm

Use deterministic topological scheduling (Kahn's algorithm is sufficient initially):

1. Validate all dependency references and detect cycles.
2. Select tasks whose dependencies are complete.
3. Sort ready tasks deterministically by priority, then task ID.
4. Select up to the concurrency limit while excluding overlapping write scopes.
5. Dispatch selected tasks and wait for terminal run events.
6. Recompute readiness after canonical task state changes.

No distributed queue or workflow engine is required for the first single-process implementation.

## Acceptance

- A valid DAG produces the expected ready-task order.
- Cycles and unknown dependencies are rejected.
- Disjoint tasks can be scheduled together.
- Overlapping write scopes are serialized.
- Concurrency and retry limits are enforced.
