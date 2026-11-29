# AI-assisted development orchestrator — implementation plan

Status: proposed six-phase delivery plan. Phase progress measures this focused workstream only; it is not the overall platform roadmap.

## Delivery phases

| Phase | Scope | Exit criteria | State |
|---|---|---|---|
| 1 | Architecture, module contracts, schema, and DAG fixture | Four module boundaries documented; registry and execution-plan fixture validate | Complete in PR #53 |
| 2 | Workspace Manager | Creates task branches/worktrees from a recorded base SHA; detects dirty workspaces; preserves failed workspaces | Planned — conformance suite prepared |
| 3 | Agent Runtime | Runs one Claude Code task with Opus/Haiku model selection, structured output, timeout, cancellation, and captured exit status | Planned |
| 4 | Agent Router | Enforces Opus advisor and Haiku delegated-worker defaults; rejects unavailable routes rather than silently substituting | Planned |
| 5 | DAG Scheduler | Rejects cycles, dispatches ready tasks up to the concurrency limit, serializes overlapping write scopes, and bounds retries | Planned |
| 6 | End-to-end verification | Runs at least three independent fixture tasks concurrently in separate worktrees, collects test evidence, and prepares reviewable branches | Planned |

## Recommended implementation order

1. Complete the contract foundation (PR #53).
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

## Phase 2 — Workspace Manager conformance readiness

The reusable conformance suite is maintained in this repository; the runtime implementation remains in the separate AI Coding Hub repository. The suite defines seven evidence-backed scenarios:

1. Isolated worktree creation under a configured workspace root, with recorded base SHA.
2. Distinct paths and branches for two tasks, both pinned to the requested base.
3. Preservation of dirty workspaces during cleanup.
4. Preservation of failed/cancelled workspaces until artifact capture or explicit operator action.
5. Detection and reporting of changes outside declared owner files.
6. Cleanup only after artifact capture and a clean Git status.
7. No push or PR creation by the Workspace Manager.

The schema and fixture are in `schemas/workspace-manager-evidence.schema.json` and `tests/platform/fixtures/workspace-manager-conformance.example.json`. The standard-library validator accepts redacted runtime evidence through `--evidence`; `--require-passed` enforces all seven passing scenarios. The checked-in fixture remains `not_run` and must never be treated as runtime proof.

## Progress

**1 of 6 phases complete (16.7% by phase count).** PR #53 delivered the documentation/schema/fixture foundation. This follow-up prepares Phase 2 conformance evidence but does not implement or verify the runtime.

| Measure | Current | Interpretation |
|---|---:|---|
| Phases complete | 1 / 6 | Contract foundation |
| Phases in progress | 0 / 6 | Runtime implementation has not started |
| Phases planned | 5 / 6 | Workspace Manager runtime and later phases |
| Module contracts defined | 4 / 4 | Router, Scheduler, Runtime, Workspace |
| Runtime modules implemented | 0 / 4 | No runtime code in this repository |
| Workspace Manager scenarios specified | 7 / 7 | Conformance suite prepared |
| Workspace Manager scenarios executed | 0 / 7 | Fixture is intentionally not_run |
| Concurrent runtime tasks verified | 0 | Requires runtime implementation and H0 provider/worker evidence |

```mermaid
xychart-beta
  title "AI-assisted development orchestrator — phase progress"
  x-axis ["P1 Contracts", "P2 Workspace", "P3 Runtime", "P4 Router", "P5 Scheduler", "P6 Integration"]
  y-axis "Phase completion (%)" 0 --> 100
  bar [100, 0, 0, 0, 0, 0]
```

```mermaid
xychart-beta
  title "Workspace Manager conformance evidence"
  x-axis ["Specified", "Executed"]
  y-axis "Scenarios" 0 --> 7
  bar [7, 0]
```

The phase-count percentage is not an effort-weighted runtime completion percentage. The runtime implementation count remains 0/4, and Phase 2 remains planned until real runtime evidence is independently reviewed.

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

The repository `Sohrabnazari/ai` owns reusable contracts, schemas, fixtures, and provider-neutral templates. Runtime code belongs in the separate AI Coding Hub repository. The existing H0 provider/worker preflight remains a prerequisite for enabling real unattended execution; neither PR #53 nor this conformance suite claims that H0 experiments have run.
