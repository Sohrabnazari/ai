# Multi-agent team operating model

Use multiple agents only when work can be decomposed into independently verifiable tasks. Parallelism is a scheduling choice, not a quality guarantee. The human operator remains accountable for scope, approvals, and acceptance.

| Role | Responsibility | Default permission |
|---|---|---|
| Human operator | Sets outcome, constraints, budget, and approval policy | Approves consequential actions |
| Coordinator | Decomposes work, assigns owners, tracks dependencies | Orchestration; no source edits by default |
| Advisor / architect | Challenges requirements and approves plan | Read-only |
| Explorer | Maps code, APIs, tests, and risks | Read-only |
| Implementer | Delivers one bounded task within declared owner files | Scoped write |
| Reviewer | Reviews diff in a separate context | Read-only |
| Verifier | Runs approved checks and captures exit codes/artifacts | Allowlisted command execution |
| Integrator | Reconciles task outputs and prepares final branch | Scoped integration write |

## Operating sequence

1. Operator supplies outcome, acceptance criteria, constraints, budget, and forbidden actions.
2. Engineering OS creates tasks with dependencies, one owner, explicit write scope, base revision, and verification plan.
3. Advisor reviews the plan before implementation.
4. Explorers inspect in parallel. Implementers work concurrently only with disjoint write scopes.
5. Each implementer uses an isolated worktree/workspace and reports changed paths, decisions, tests, and blockers.
6. Integrator reconciles changes and runs integration checks.
7. Separate reviewer inspects the combined diff. Verifier runs required checks and records commands, exit codes, duration, and artifacts.
8. Engineering OS records evidence and state transition. Operator approves publication or other consequential actions.

## Concurrency and safety

- One authoritative owner per task and one declared write scope per implementer.
- Never assign overlapping files to concurrent writers. Serialize shared-file changes.
- Keep task worktrees isolated from one another and the operator's working tree.
- Start with the smallest useful concurrency; increase only when measured throughput improves without unacceptable rework.
- Failed, cancelled, or timed-out tasks must leave recoverable state and a clear owner.
- Push, PR publication, merge, release, deployment, production access, destructive operations, and budget/scope expansion remain approval-gated.
- Approval binds to the exact action payload and expires when that payload changes.

## Evidence

Record base commit, changed paths, runtime/model versions, check commands, exit codes, artifacts, token/cost data where available, and human interventions. An agent message alone is not completion evidence.
