# Workspace Manager contract

## Responsibility

Create and manage isolated task workspaces using Git worktrees. It owns Git workspace lifecycle, not task scheduling or agent execution.

## Input

- Canonical repository path/remote.
- Base branch and immutable base commit SHA.
- Task ID and safe branch slug.
- Declared owner files and workspace policy.

## Output

- Workspace ID and worktree path.
- Task branch name and base commit SHA.
- Workspace status (ready, dirty, failed, preserved, removed).
- Changed file list and Git status.

## Rules

1. Create one worktree and branch per implementation task.
2. Never use the operator's primary checkout for parallel agent writes.
3. Record the base SHA before the worker starts.
4. Use stable, sanitized task-based branch names.
5. Reject paths that escape the configured workspace root.
6. Inspect changed paths against the task's declared owner files.
7. Never delete a worktree with uncommitted changes.
8. Preserve failed or cancelled workspaces until their artifacts are captured or an operator explicitly removes them.
9. Clean up only after a terminal task state and successful artifact capture.
10. Do not push branches or open PRs; publication is a separate approval-gated action.

## Acceptance

- Two tasks receive different worktree paths and branches.
- Both worktrees start from their recorded base revision.
- Dirty worktrees are preserved during cleanup.
- Changes outside owner files are reported as scope violations.


## Phase 2 conformance

Detailed lifecycle, security, idempotency, cleanup, and acceptance rules are in docs/workspace-manager-phase-2.md. Persisted workspace records conform to schemas/task-workspace.schema.json. This is a workspace record, not a second task record or task state machine.
