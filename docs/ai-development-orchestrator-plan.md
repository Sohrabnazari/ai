# AI-assisted development orchestrator — implementation plan

Status: proposed six-phase delivery plan. Phase progress measures this focused workstream only; it is not the overall platform roadmap.

## Delivery phases

| Phase | Scope | Exit criteria | State |
|---|---|---|---|
| 1 | Architecture, module contracts, schema, and DAG fixture | Four module boundaries documented; registry and execution-plan fixture validate | Complete in this PR |
| 2 | Workspace Manager | Creates task branches/worktrees from a recorded base SHA; detects dirty workspaces; preserves failed workspaces | Planned — existing PR #52 covers Claude Code task worktree isolation, but not a standalone runtime manager |
| 3 | Agent Runtime | Runs one Claude Code task with Opus/Haiku model selection, structured output, timeout, cancellation, and captured exit status | In progress — local Haiku preflight harness and offline tests added; live CLI evidence pending |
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

**1 of 6 phases complete (16.7% by phase count); Phase 3 is in progress.** This PR adds the first executable Claude Code Haiku preflight harness and offline regression tests. A real authenticated CLI run is still required.

| Measure | Current | Interpretation |
|---|---:|---|
| Phases complete | 1 / 6 | Contract foundation |\n| Phases in progress | 1 / 6 | Agent Runtime preflight harness |
| Runtime modules implemented | 0 / 4 | No runtime code is included in this repository |
| Runtime modules with contracts | 4 / 4 | Router, Scheduler, Runtime, Workspace |
| Claude Code live preflight runs | 0 | Requires the operator's authenticated local Claude Code CLI |\n| Concurrent runtime tasks verified | 0 | Requires runtime implementation and H0 provider/worker evidence |

```mermaid
xychart-beta
  title "AI-assisted development orchestrator — phase progress"
  x-axis ["P1 Contracts", "P2 Workspace", "P3 Runtime", "P4 Router", "P5 Scheduler", "P6 Integration"]
  y-axis "Phase completion (%)" 0 --> 100
  bar [100, 0, 20, 0, 0, 0]
```

The phase-count percentage is not an effort-weighted runtime completion percentage. The 20% Phase 3 bar represents the preflight harness deliverable only, not a live provider pass. Runtime implementation remains 0/4; the Opus/Haiku operating workflow and task worktree behavior already exist in PR #52, but they do not replace the standalone Hub modules.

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

## Agent Runtime preflight added in the follow-up branch\n\nThe local [Claude Code runtime preflight](claude-code-runtime-preflight.md) checks executable/version discovery and one bounded Haiku edit in a disposable temporary workspace. Its offline fake-CLI tests run in CI. This does not validate real authentication, session resume, cancellation, denied actions, credential isolation, Docker isolation, or concurrency. A live run must be performed on the operator's machine before the Agent Runtime phase can be considered complete.\n\n## Repository boundary and prerequisite

The repository `Sohrabnazari/ai` owns reusable contracts, schemas, fixtures, and provider-neutral templates. Runtime code belongs in the separate AI Coding Hub repository. The existing H0 provider/worker preflight remains a prerequisite for enabling real unattended execution; this contract PR does not claim that H0 experiments have run.
