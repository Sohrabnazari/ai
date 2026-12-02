# AI-assisted development orchestrator — implementation plan

Status: proposed six-phase delivery plan. Phase progress measures this focused workstream only; it is not the overall platform roadmap.

## Delivery phases

| Phase | Scope | Exit criteria | State |
|---|---|---|---|
| 1 | Architecture, module contracts, schema, and DAG fixture | Four module boundaries documented; registry and execution-plan fixture validate | Complete in this PR |
| 2 | Workspace Manager | Lifecycle contract, record schema and conformance fixture added; Hub runtime remains planned | In progress (contract complete) |
| 3 | Agent Runtime | Runs one Claude Code task with Opus/Haiku model selection, structured output, timeout, cancellation, and captured exit status | Planned |
| 4 | Agent Router | Enforces Opus advisor and Haiku delegated-worker defaults; rejects unavailable routes rather than silently substituting | Planned |
| 5 | DAG Scheduler | Rejects cycles, dispatches ready tasks up to the concurrency limit, serializes overlapping write scopes, and bounds retries | Planned |
| 6 | End-to-end verification | Runs at least three independent fixture tasks concurrently in separate worktrees, collects test evidence, and prepares reviewable branches | Planned |

## Recommended implementation order

1. Complete this contract foundation.
2. Implement Workspace Manager first because parallel workers require safe isolation.
3. Implement Agent Runtime using Claude Code as the first adapter.
4. Implement Agent Router against the runtime's declared model capabilities.
5. Implement DAG Scheduler using the existing Engineering OS task contract and ownership rules.
6. Integrate the four modules and verify parallel execution with disposable repositories.

The order is intentionally not a general-purpose agent framework. The first usable result is one Opus advisor coordinating a small number of Haiku workers on independent coding tasks.

## Dependency view

```mermaid
flowchart LR
  P1[Phase 1: Contracts] --> P2[Phase 2: Workspace Manager]
  P1 --> P3[Phase 3: Agent Runtime]
  P2 --> P6[Phase 6: Integration]
  P3 --> P4[Phase 4: Agent Router]
  P4 --> P5[Phase 5: DAG Scheduler]
  P5 --> P6
```

Workspace Manager and Agent Runtime can be developed independently after the contracts are approved. Router depends on the runtime adapter contract. Scheduler integration depends on all three execution modules.

## Progress

**1 of 6 phases complete (16.7% by phase count); Phase 2 contract work is in progress.** This follow-up adds the durable workspace record, lifecycle and cleanup rules, security requirements, and conformance fixture. Runtime code remains outside this repository.

| Measure | Current | Interpretation |
|---|---:|---|
| Phases complete | 1 / 6 | Phase 1 contract foundation |
| Phases in progress | 1 / 6 | Phase 2 workspace lifecycle contract and conformance fixture |
| Runtime modules implemented | 0 / 4 | No runtime code is included in this repository |
| Runtime modules with contracts | 4 / 4 | Router, Scheduler, Runtime, Workspace |
| Concurrent runtime tasks verified | 0 | Requires runtime implementation and H0 provider/worker evidence |

```mermaid
xychart-beta
  title "AI-assisted development orchestrator — phase progress"
  x-axis ["P1 Contracts", "P2 Workspace", "P3 Runtime", "P4 Router", "P5 Scheduler", "P6 Integration"]
  y-axis "Phase completion (%)" 0 --> 100
  bar [100, 65, 0, 0, 0, 0]
```

Phase 2's 65% is contract/fixture progress, not runtime completion. Phase-count completion remains 1/6; runtime implementation remains 0/4.

## Initial operating defaults

- Advisor model: Claude Opus.
- Every delegated task worker: Claude Haiku.
- First execution adapter: Claude Code.
- Workspace isolation: Git worktree per task.
- Initial concurrency: 3 workers.
- Default retry limit: 1 new attempt.
- Task and evidence state: existing Engineering OS contracts.
- PR publication: human-approved action.

These defaults are configuration, not a requirement to add a new database, queue, or dashboard.

## Explicitly deferred

- Jira or external issue tracker integration.
- Dashboard or web UI.
- Distributed scheduling and multi-host workers.
- Kubernetes, Redis/BullMQ, and microservices.
- Multi-tenant identity and permission management.
- Automatic merge, release, or deployment.
- Additional provider adapters before Claude Code works end to end.

## Repository boundary and prerequisite

The repository `Sohrabnazari/ai` owns reusable contracts, schemas, fixtures, and provider-neutral templates. Runtime code belongs in the separate AI Coding Hub repository. The existing H0 provider/worker preflight remains a prerequisite for enabling real unattended execution; this contract PR does not claim that H0 experiments have run.


See [Workspace Manager Phase 2](workspace-manager-phase-2.md) for lifecycle, security, and acceptance gates.
