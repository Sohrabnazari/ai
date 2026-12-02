# Multi-agent team operating model

## Purpose

Use multiple agents only when work can be decomposed into independently verifiable tasks. Parallelism is a scheduling choice, not a quality guarantee. The human operator remains accountable for scope, approvals, and final acceptance.

## Roles

| Role | Responsibility | Default permissions |
|---|---|---|
| Human operator / engineering manager | Sets outcome, constraints, budget, and approval policy | Approves consequential actions |
| Coordinator | Decomposes work, assigns owners, tracks dependencies, resolves blocked tasks | Orchestration; no source edits by default |
| Advisor / architect | Challenges requirements and design; approves the plan | Read-only |
| Explorer | Maps relevant code, APIs, tests, and risks | Read-only |
| Implementer | Delivers one bounded task within its declared owner files | Scoped write |
| Reviewer | Reviews the resulting diff in a separate context | Read-only |
| Verifier | Runs approved checks and captures exit codes and artifacts | Command execution within allowlist |
| Integrator | Resolves cross-task integration and prepares the final branch | Scoped integration write |

Roles are provider-neutral. Map them to the available runtime/model based on capability, entitlement, latency, cost, privacy, and measured results. Do not hard-code a vendor model as the architecture.

## Operating sequence

1. The operator supplies the outcome, acceptance criteria, constraints, budget, and forbidden actions.
2. The coordinator creates tasks with dependencies, one owner, an explicit file/write scope, a base revision, and a verification plan.
3. The advisor reviews the plan before implementation.
4. Explorers inspect in parallel. Implementers work concurrently only when write scopes are disjoint.
5. Each implementer works in an isolated worktree or equivalent workspace and reports changed paths, decisions, tests, and blockers.
6. The integrator reconciles changes and runs integration checks.
7. A separate reviewer inspects the combined diff. The verifier runs required checks and records command, exit code, duration, and artifact references.
8. The operator reviews evidence and approves any publication or other consequential action.

## Concurrency rules

- One authoritative owner per task and one declared write scope per implementer.
- Do not assign overlapping files to concurrent writers. Serialize shared-file changes or create a separately owned integration task.
- Dependencies must be explicit; a task cannot start before its required inputs are accepted.
- Keep task worktrees isolated from one another and from the operator's working tree.
- Limit concurrency to the smallest useful number. Increase it only when measured throughput improves without unacceptable rework or coordination overhead.
- A failed, cancelled, or timed-out task must leave a recoverable state and a clear owner; never infer completion from an agent message alone.

## Evidence and approvals

A task is complete only when its acceptance criteria and required checks have evidence. Store the base revision, changed paths, test commands, exit codes, review findings, artifact references, and final disposition.

Require explicit human approval for push, PR publication where policy requires it, merge, release, deployment, production access, destructive actions, secret access, budget expansion, and scope expansion. Approval must apply to the exact action being approved; changed payloads require renewed approval.

## Fit with this repository

- Shared task lifecycle and evidence semantics remain in `core/contracts/`.
- This pack supplies reusable orchestration guidance, not a competing task database.
- The Engineering OS remains authoritative for task state and approvals.
- The AI Coding Hub remains authoritative for sessions, provider routing, run attempts, budgets, and orchestration.
- Workers own temporary execution workspaces, not durable task state.
- Project source and Project Brain data stay in their project repositories.
