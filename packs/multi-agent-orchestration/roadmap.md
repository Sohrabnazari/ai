# Multi-agent orchestration adoption roadmap

This is a five-phase workstream for evaluating and integrating coordinated coding teams into the AI Native Software Engineering system. It is separate from the repository's existing seven-phase template/remote-hub delivery sequence.

## Phases

| Phase | Scope | Exit criteria | State |
|---|---|---|---|
| 1. Research and evidence baseline | Assess Agent Teams AI architecture, roadmap, security, license, and benchmark claims; define the provider-neutral operating model | Assessment and benchmark protocol reviewed and published | Complete in stacked PR #20 |
| 2. Runtime integration contract | Define adapter boundary, task/run/event mapping, cancellation, retries, context handoff, worktree ownership, permission model, and Hermes capability mapping | Contract maps to Engineering OS and Hub without duplicate task state; Hermes limitations and fail-closed behavior documented | Complete in stacked PR #22; pending review |
| 3. Reproducible benchmark harness | Build run fixtures, instrumentation, result schema, evaluator, and failure taxonomy | Same task can be run repeatedly in single-agent and multi-agent configurations with auditable raw results | Implemented in this PR; pending review |
| 4. Controlled project pilot | Execute a small representative feature in an isolated non-production repository; compare single-agent and coordinated team | At least five valid runs per configuration with acceptance, cost, latency, rework, and intervention data | Planned |
| 5. Adoption and hardening decision | Evaluate reliability, security, licensing, scale, cost controls, recovery, and operator burden | Written go/no-go decision; accepted integration tasks or documented rejection | Planned |

## Progress

<pre>
Completed in PR stack  [######....] 3/5  60%
Remaining              [####......] 2/5  40%
Merged into main       [..........] 0/5   0%
</pre>

~~~mermaid
xychart-beta
  title "Multi-agent orchestration phases"
  x-axis ["Completed in PR stack", "Remaining", "Merged into main"]
  y-axis "Phases" 0 --> 5
  bar [3, 2, 0]
~~~

Progress is phase-state accounting, not an effort-weighted completion estimate. Phase 1 is in open draft PR #20; Phase 2 is in open draft PR #22; Phase 3 is implemented in this stacked PR and awaits review. No live agent benchmark or controlled project pilot has been run. Until the PR chain is merged, merged-to-main remains 0/5.

## Phase 3 deliverables

- Standard-library Python CLI with plan validation, dry-run matrix preview, execution, human evaluation, and report generation.
- Immutable base commit and one fresh detached Git worktree per run.
- Shell-free argv adapters and explicit environment-variable allowlists.
- Raw JSONL run records, adapter metadata allowlist, verification output, patch/log artifacts, and separate human evaluation records.
- JSON Schema for benchmark plans and an example A/B/D configuration.
- Unit/integration tests using a local fake adapter; no paid model/provider calls in CI.

## Dependencies and boundaries

- Phase 2 preserves Engineering OS as task/dependency/approval source of truth.
- Phase 3 provides measurement infrastructure only; it does not choose an orchestrator or runtime.
- Phase 4 depends on a working harness and equivalent task fixtures.
- Phase 5 depends on pilot evidence and a security/licensing review.
- Keep runtime services, credentials, private Brain data, and project source outside this template repository.
