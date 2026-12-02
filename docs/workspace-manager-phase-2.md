# Workspace Manager — Phase 2

Status: contract, durable record schema, and conformance fixture. Runtime Git operations remain in the separate AI Coding Hub/runtime repository.

## Scope and ownership

Implement safe provisioning, inspection, preservation, and approval-gated removal of one Git worktree per Engineering OS task. This module does not own task status, agent execution, scheduling, provider routing, or PR publication. Engineering OS remains the task/evidence source of truth; the Hub owns execution attempts and policy snapshots.

## Lifecycle

```mermaid
stateDiagram-v2
  [*] --> requested
  requested --> provisioning
  provisioning --> ready
  provisioning --> failed
  ready --> active
  active --> ready: worker stopped
  active --> preserved: failure or cancellation
  ready --> cleanup_pending: terminal task and artifacts captured
  cleanup_pending --> removed: clean and approved
  cleanup_pending --> preserved: dirty or uncaptured artifacts
  failed --> preserved
  preserved --> cleanup_pending: explicit operator request
```

Workspace state is separate from task state. A completed task may retain a preserved workspace while review or evidence capture is pending.

## Provisioning

1. Accept only a registered repository identity and trusted local checkout path.
2. Validate task ID, normalized branch slug, owner-file paths, workspace root, and policy snapshot.
3. Resolve the requested base ref once; persist the immutable commit SHA before worktree creation.
4. Reserve unique workspace ID and branch under a per-repository lock.
5. Create the worktree from the exact SHA, never from a moving branch name.
6. Verify HEAD equals the recorded SHA and the worktree root is the expected path.
7. Persist the record atomically. Partial failures retain diagnostic evidence and never delete unrelated paths.

Use branch namespace ai/task/<safe-slug>-<short-task-id>. Never silently reuse an existing branch or worktree. Collisions are typed conflicts.

## Inspection and scope enforcement

Collect base SHA, HEAD, branch, detached state, porcelain-v2 status, staged/unstaged/untracked/conflict entries, changed paths including renames/deletions, owner-file scope violations, last activity, and artifact-capture status. Path matching is segment-aware. Reject absolute paths, drive prefixes, NUL, dot/dot-dot segments, and symlink escapes. Untracked files count as changes. If Git cannot establish trustworthy status, fail closed and preserve the workspace.

## Cleanup safety

- Never automatically run broad worktree prune or recursive deletion.
- Never remove dirty, conflicted, or artifact-incomplete workspaces.
- Failure, timeout, cancellation, crash, or lost heartbeat defaults to preserve.
- Cleanup requires terminal canonical task state, successful artifact capture, clean Git status, verified managed-root containment, and an allowed policy decision.
- Explicit cleanup of preserved work requires reinspection and separate approval before data can be discarded.
- Removal is idempotent and records intent and result.

## Security and concurrency

Run Git with argument arrays, fixed executable, explicit cwd, bounded timeout, and sanitized environment. Do not inherit provider credentials, SSH-agent sockets, cloud credentials, or secret-bearing environment variables by default. Resolve symlinks and re-check containment immediately before mutation. Serialize create/remove per repository and enforce unique workspace IDs and branches. Workers receive no push, PR, merge, release, or deployment capability from this module. Restrict workspace root access to the Hub service identity.

## Hub interface

| Operation | Input | Output |
|---|---|---|
| provision | task, repository, base SHA, owner files, policy snapshot | workspace record |
| inspect | workspace ID | Git status, changed paths, scope violations |
| preserve | workspace ID, reason | preserved record and evidence refs |
| request_cleanup | workspace ID, actor, approval reference | cleanup decision |
| remove | workspace ID, approved decision | removed record |
| list | repository/project/task filters | paginated workspace records |

Every operation accepts an idempotency operation ID. Typed errors include invalid_input, repository_not_registered, base_revision_missing, branch_conflict, workspace_conflict, path_escape, git_timeout, git_unavailable, dirty_workspace, scope_violation, approval_required, and artifact_capture_incomplete.

## Acceptance gates

1. Two tasks receive distinct worktrees and branches at the exact requested base SHA.
2. Duplicate operation IDs replay the original result; conflicting creates fail without overwriting.
3. Dirty, untracked, conflicted, failed, and cancelled workspaces are preserved.
4. Traversal and symlink attempts cannot escape the managed root.
5. Owner-file violations are reported without deleting worker changes.
6. Cleanup is refused until task terminal state, artifact capture, clean status, and policy approval are present.
7. Timeouts and partial provisioning leave durable recovery evidence.
8. Conformance tests use disposable local repositories; no user checkout is modified.

## Explicitly deferred

Agent Runtime, Agent Router, DAG Scheduler, dashboard, issue tracker integration, remote multi-host workers, and automatic publication remain separate phases/products.
