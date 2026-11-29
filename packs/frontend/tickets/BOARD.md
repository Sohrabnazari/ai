# Board

One row per independently executable work item. Parent initiatives, epics, and stories group tasks; they are not implementation workers themselves.

## Status and progress weights

| Status | Kanban | Weight |
| --- | --- | ---: |
| backlog, todo | To do | 0 |
| explore, plan | In progress | 0.2 |
| implement, test, blocked, changes_requested | In progress | 0.5 |
| review, document, pr | In review | 0.9 |
| done | Done | 1 |

A blocked task retains its last valid weight. A worker's self-reported percentage never changes progress. Project progress is size-weighted:

`sum(size × status_weight) / sum(size)`

Report phase completion separately from task progress. A phase exits only when its deliverables and exit criteria are met.

## Scheduling rules

- Only tasks with completed dependencies can start.
- Each task has one worker, one isolated worktree, one branch, and normally one PR.
- Default concurrency is three implementation workers; lower it for shared resources or constrained machines.
- `owner_files` must not overlap, including parent/child paths. Also check migrations, generated files, package locks, public contracts, shared test resources, ports, and external side effects.
- Unknown conflicts fail closed. Do not infer that disjoint files guarantee safe parallelism.
- The worker cannot set `done`. The Opus lead verifies evidence and the human owner approves protected merges.

## Task board

| ID | Parent | Phase | Title | Type | Status | Category | Size | Priority | Branch | Owner files | Blocked by | PR |
| --- | --- | --- | --- | --- | --- | --- | ---: | --- | --- | --- | --- | --- |
| | | | | | | | | | | | | |
