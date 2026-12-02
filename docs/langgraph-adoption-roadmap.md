# LangChain / LangGraph adoption workstream

This is a separate framework-evaluation workstream. It does not renumber the repository's nine major delivery phases or the 31 platform milestones.

## Decision target

Evaluate LangGraph.js as an optional stateful workflow engine around the existing Claude Code CLI executor and custom AI Native orchestrator. Keep LangChain.js abstractions, LangSmith, and Deep Agents optional or deferred.

## Six-phase plan

| Phase | Scope | Exit evidence | State |
|---|---|---|---|
| 1 | Research and architecture fit | Official capability review, ownership boundaries, subscription/API distinction, go/no-go hypothesis | Complete |
| 2 | Workflow contract and reusable distribution pack | Typed workflow contract, pause/retry/recovery rules, pack + skill, CI validation | Complete in this PR |
| 3 | TypeScript runtime spike | Minimal LangGraph.js adapter invoking the existing Claude Code CLI executor; restart/resume and approval interrupts | Planned |
| 4 | Comparative benchmark | Reproducible comparison against the existing SQLite workflow engine on three workloads | Planned |
| 5 | Controlled pilot | At least five valid runs per workload and engine, security/recovery checks, review of operational overhead | Planned |
| 6 | Adoption decision | Evidence-backed adopt / defer / reject decision; optional LangSmith privacy and cost review | Planned |

**Current workstream progress: 2/6 phases complete (33.3%).** This is phase-state accounting, not an effort-weighted estimate. The two completed phases cover research and reusable contracts only. No LangGraph runtime, live benchmark, or production integration is implemented yet.

## Benchmark design

Compare two orchestration implementations while keeping the coding executor, model selection, task inputs, repository snapshots, verification commands, and budgets constant:

- **Baseline:** current custom SQLite-backed workflow engine.
- **Candidate:** LangGraph.js adapter using the same Claude Code CLI executor.

Do not compare a Claude subscription run with a separately billed Anthropic API run. The initial evaluation must use the existing Claude Code CLI path and account. Capture any usage information exposed by the CLI; do not invent per-task API cost for subscription usage.

### Workloads

| Workload | Representative task | Required evidence |
|---|---|---|
| API integration | Integrate a bounded REST endpoint with validation, error handling, and tests | Diff, test output, contract correctness, reviewer findings |
| Frontend feature | Implement a bounded React/TypeScript UI feature with accessible states and tests | Diff, type-check/lint/test output, accessibility review |
| Complex debugging | Reproduce and fix a cross-module defect with a regression test | Reproduction, root-cause evidence, regression test, reviewer findings |

### Run protocol

- Five valid runs per workload per engine: 3 workloads × 2 engines × 5 runs = **30 valid runs**.
- Use the same pinned base commit and task specification for paired runs.
- Randomize engine order to reduce time/order bias; run serially at first to avoid account rate-limit and machine-load confounders.
- Use the same Claude Code version, model-routing policy, tool permissions, workspace limits, and verification commands.
- Record invalidated runs and reasons; never silently discard failures.
- A run is valid only if its full input, environment, output, and verification evidence are captured.

### Metrics

| Metric | Why it matters |
|---|---|
| Task success rate | Whether the workflow reaches the accepted outcome |
| Acceptance/test pass rate | Deterministic correctness |
| Independent review findings | Quality and defect signal |
| Wall-clock duration | End-to-end latency |
| Retry count and failed-node count | Workflow stability |
| Restart/checkpoint recovery success | Durable execution value |
| Duplicate side effects | Idempotency and safety |
| Token/usage data where available | Resource consumption |
| Subscription usage/limits and any incremental API spend | Cost without pretending a subscription has per-task API pricing |
| Implementation and maintenance effort | Whether the framework reduces total system complexity |
| Operational burden | Checkpoint store, upgrades, debugging, monitoring, and incident recovery |

### Decision gates

Adopt only if the candidate:

1. Preserves every existing security, workspace, approval, and data-ownership invariant.
2. Has no material regression in accepted task quality or test outcomes.
3. Demonstrates reliable restart/resume and no duplicate side effects.
4. Provides a measurable advantage in reliability, recovery, maintainability, or operational effort.
5. Does not require an unapproved subscription, API provider, or recurring service.
6. Has a viable checkpoint persistence and migration strategy.

Agree numeric thresholds before running the benchmark. If the candidate does not demonstrate a meaningful advantage, keep the custom engine.

## LangSmith decision

LangSmith is not required for the prototype. Start with local structured events and the existing SQLite metrics. If LangSmith is later evaluated:

- Keep tracing disabled by default.
- Redact prompts, code, private Brain content, credentials, and tool outputs.
- Review data residency, retention, access control, and export/deletion behavior.
- Compare hosted tracing with a self-hosted/BYOC deployment only if operationally justified.
- Treat LangSmith as observability/evaluation, never as the task database or workflow engine.

## Current progress data

The machine-readable source is [registry/langgraph-adoption-roadmap.json](../registry/langgraph-adoption-roadmap.json).

| State | Phases | Share |
|---|---:|---:|
| Complete | 2 | 33.3% |
| Planned | 4 | 66.7% |
| **Total** | **6** | **100%** |

~~~mermaid
xychart-beta
  title "LangGraph adoption workstream — phase status"
  x-axis ["Complete", "Planned"]
  y-axis "Phases" 0 --> 6
  bar [2, 4]
~~~

~~~mermaid
xychart-beta
  title "Benchmark execution status"
  x-axis ["Required valid runs", "Completed valid runs"]
  y-axis "Runs" 0 --> 30
  bar [30, 0]
~~~

The charts show phase states and the planned benchmark sample size. They do not represent runtime adoption, quality improvement, or measured performance.

## Repository boundary

This repository contains the reusable assessment, workflow contract, pack, skill, schemas, and validation. The TypeScript runtime spike and benchmark harness belong in the separate AI Coding Hub/runtime repository once that repository and H1 control-plane foundation are ready. Do not add a production server or framework dependency to this template repository.
