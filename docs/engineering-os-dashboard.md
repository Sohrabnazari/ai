# Engineering OS Dashboard Specification

Status: product/UI specification only. No dashboard application or live metrics are included in this template repository.

A working offline slice of the ledger exists: see [task-ledger.md](task-ledger.md).

## 1. Product rule

The dashboard is a read/write interface to Engineering OS APIs. It is not an independent task database, spreadsheet or agent-controlled progress tracker.

The task ledger is authoritative. The dashboard renders its state and submits permitted commands such as create task, approve plan, cancel run or approve an action.

## 2. Main views

| View | Required information |
|---|---|
| Portfolio | Projects, health, milestones, weighted progress, risks and blockers |
| Project overview | Goals, milestones, engineering-area progress and open decisions |
| Kanban | Backlog, ready, in progress, verifying, review, blocked and done |
| Task detail | Acceptance criteria, dependencies, allowed paths, plan, owner and history |
| Agent monitor | Role, provider/model, active run, workspace, budget, duration and errors |
| Evidence | Commits, diffs, CI runs, test reports, review findings and artifacts |
| Approvals | Exact pending action, payload summary/hash, requester, policy and decision |
| Knowledge harvest | Candidate reusable patterns and source evidence; human-curated before promotion |
| Operations | Queue depth, worker capacity, provider health, backups and audit events |

## 3. Progress calculation

Use size-weighted task status, consistent with the existing review-loop board model:

    progress = sum(task.size * status.weight) / sum(task.size)

Proposed weights:

| Status | Weight |
|---|---:|
| backlog / todo | 0.00 |
| discovery / planning | 0.25 |
| implementation / verification | 0.50 |
| review / documentation / PR open | 0.90 |
| done / accepted | 1.00 |
| blocked | Preserve last valid weight; report blocked separately |

A task is done only after required verification, review and approval gates pass. Failed or cancelled tasks remain visible and must not silently disappear from the denominator. Exclude cancelled/out-of-scope tasks only through an audited scope change.

Display weighted progress and counts. Never use an agent's self-reported percentage as the source of truth.

## 4. Suggested layout

    Portfolio
      Project | Health | Progress | Milestone | Blockers | Updated

    Project
      Summary: Tasks / In progress / In review / Blocked / Done
      Progress by engineering area
      Milestone timeline
      Kanban board
      Dependency graph / critical path

    Task detail
      Goal + acceptance criteria
      Plan + allowed files + dependencies
      Agent executions + provider/model + cost
      Diff + commits + CI + test evidence
      Review findings + approvals + audit trail

## 5. Example progress data (illustrative only)

These are design examples, not live repository or user project data.

| Area | Done | Total | Example weighted progress |
|---|---:|---:|---:|
| Frontend | 6 | 8 | 75% |
| Backend | 5 | 8 | 63% |
| Database | 4 | 5 | 80% |
| DevOps | 2 | 5 | 40% |
| Security | 3 | 5 | 60% |
| QA | 4 | 6 | 67% |

An implementation calculates values from persisted task sizes and status weights; it does not store displayed percentages as editable fields.

## 6. Data and interaction requirements

- Every metric links to the tasks/evidence that produced it.
- Filters include project, milestone, category, priority, state, role, provider and date.
- Start with Server-Sent Events for live updates; use WebSockets only if bidirectional streaming is required.
- Long-running logs are paginated/streamed and redact secrets.
- Pending approval displays the exact action and consequences.
- The UI distinguishes agent-reported output from independently collected evidence.
- Mutations are authorized by the backend and recorded in the audit log.
- Keyboard navigation and accessible status indicators are required.

## 7. Initial implementation recommendation

Do not build the dashboard before task/run APIs, state machine, evidence model and authorization policy are stable.

A practical first implementation may use Next.js/React/TypeScript, a TypeScript API, PostgreSQL and SSE. Add a queue only when asynchronous execution requires it. The remote hub architecture proposes PostgreSQL, Redis/BullMQ, Docker workers and OIDC; validate these during H0 rather than treating them as final before deployment requirements are known.

## 8. Acceptance criteria

1. Project/task progress is calculated from the authoritative ledger.
2. Every task status and metric traces to events and evidence.
3. Agent runs expose role, provider/model, workspace, cost, duration and exit reason.
4. Reviewers and verifiers are distinguishable from implementers.
5. Approval actions show exact payload and are audited.
6. Blocked, failed, cancelled and retried work remains visible.
7. The dashboard can recover its view from API/database state after restart.
