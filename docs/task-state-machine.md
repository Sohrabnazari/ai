# Engineering OS task state machine

Status: Phase E2 contract. This defines the authoritative task lifecycle; it is not an implementation of the Engineering OS service.

## States

| State | Meaning |
|---|---|
| queued | Accepted and waiting for preparation |
| preparing | Project/workspace/policy preflight |
| exploring | Read-only repository discovery and requirement clarification |
| awaiting_plan_approval | Plan, acceptance criteria and write scope are waiting for approval |
| implementing | Approved bounded implementation is running |
| verifying | Required allowlisted checks are running and evidence is collected |
| awaiting_review | Independent read-only review is pending or in progress |
| awaiting_action_approval | Review passed; a consequential completion/publication action is waiting for approval |
| completed | Required verification, evidence, review and approval gates passed |
| blocked | Waiting for dependency, user input or policy resolution |
| failed | Execution terminated unsuccessfully |
| cancelled | Explicitly cancelled |

Terminal states are `completed`, `failed`, and `cancelled`. A terminal task cannot transition again. A retry creates a new run attempt; it does not rewrite a terminated run's history.

## Allowed transitions

The machine-readable source is [registry/task-state-machine.json](../registry/task-state-machine.json).

| From | To | Action | Approval |
|---|---|---|---|
| queued | preparing | start_preparation | No |
| preparing | exploring | begin_exploration | No |
| exploring | awaiting_plan_approval | submit_plan | No |
| awaiting_plan_approval | implementing | approve_plan | Yes |
| awaiting_plan_approval | blocked | block_plan | No |
| implementing | verifying | submit_for_verification | No |
| verifying | implementing | request_rework | No |
| verifying | awaiting_review | verification_passed | No |
| awaiting_review | implementing | review_findings | No |
| awaiting_review | awaiting_action_approval | review_accepted | No |
| awaiting_action_approval | completed | approve_completion_action | Yes |
| awaiting_action_approval | implementing | reject_completion_action | No |
| awaiting_action_approval | blocked | block_completion | No |
| blocked | queued | unblock | No |
| Active/blocked | failed or cancelled | fail / cancel | No |

The registry enumerates failure and cancellation transitions explicitly so consumers can validate each edge.

## Invariants

1. The Engineering OS owns task state. Provider sessions and agents cannot set task state directly.
2. Plan approval is required before scoped writes begin.
3. Every implementation task has acceptance criteria, base revision, execution budget/timeout and explicit write mode.
4. A `scoped_write` task must have one or more `owner_files`; a `read_only` task must not write source files.
5. Parallel tasks require disjoint write scopes and no conflicting generated outputs, migrations or external side effects.
6. Verification records exact commands, exit codes and artifact references. Missing required checks are not passes.
7. Reviewer and advisor contexts are independent and read-only by default.
8. Completion requires all required checks, evidence, review and any configured action approval.
9. Push, PR publication, merge, release, deploy, destructive actions, scope expansion and budget expansion require separate approval bound to the exact action payload.
10. Each transition records actor, timestamp, action, action-payload hash and optional approval/run references.
11. Dependency graphs must be acyclic. Self-dependencies are invalid.
12. Blocked tasks can return to queued only after the blocking condition is resolved and recorded.

## Mapping existing ticket boards

Project-local boards may keep their existing labels (for example `backlog`, `todo`, `plan`, `implement`, `test`, `review`, `document`, `pr`, `done`). Adapters map those labels to this canonical lifecycle. They must not create a second authoritative task state or bypass approval/evidence gates.

## Acceptance criteria

E2 is satisfied when the task and transition schemas validate fixtures, the transition registry has no unknown states or terminal-state exits, dependency cycles/self-dependencies are rejected, and the Engineering OS can use this contract without depending on a provider-specific status vocabulary.
