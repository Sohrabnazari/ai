# Board

One row per independently executable work item. Initiatives, projects, epics, and stories group tasks; they are not implementation workers themselves.

## Status weights

| Status | Kanban | Weight |
| --- | --- | ---: |
| backlog, todo | To do | 0 |
| explore, plan | In progress | 0.2 |
| implement, test, blocked, changes_requested | In progress | 0.5 |
| review, document, pr | In review | 0.9 |
| done | Done | 1 |

A blocked task retains its last valid weight. Progress is `sum(size × weight) / sum(size)`. Category and phase progress use the same formula over the corresponding tasks. Agent-reported percentages do not change status weights.

A task reaches `done` only when the exact reviewed commit has passing required checks, evidence exists, Opus has reviewed the evidence, and the configured human approval/merge condition is satisfied.

## Scheduling rules

- Only dependency-ready tasks can start.
- Each task gets one Haiku worker, one isolated worktree, one branch, and normally one PR.
- Default concurrency is three; reduce it for shared resources or machine limits.
- Check file overlap, parent/child paths, migrations, generated files, package locks, public contracts, shared test resources, ports, and external side effects.
- Unknown conflicts fail closed. The worker cannot expand `owner_files` or mark a task done.

## Task board

| ID | Parent | Phase | Title | Type | Status | Category | Size | Priority | Branch | Owner files | Blocked by | PR |
| --- | --- | --- | --- | --- | --- | --- | ---: | --- | --- | --- | --- | --- |
| | | | | | | | | | | | | |
