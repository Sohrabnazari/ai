# Multi-agent orchestration adoption roadmap

This is a five-phase workstream for evaluating and integrating coordinated coding teams into the AI Native Software Engineering system. It is separate from the repository's template/remote-hub delivery phases.

## Phases

| Phase | Scope | Exit criteria | State |
|---|---|---|---|
| 1. Research and evidence baseline | Assess Agent Teams AI architecture, security, licensing, benchmark claims; define provider-neutral operating model | Assessment and benchmark protocol published | Complete in stacked PR #20 |
| 2. Runtime integration contract | Define adapter boundary, task/run/event mapping, cancellation, retries, context handoff, worktree ownership, permissions, Hermes capability mapping | Contract maps to Engineering OS and Hub without duplicate task state; Hermes limitations and fail-closed behavior documented | Complete in this PR; pending review |
| 3. Reproducible benchmark harness | Build fixtures, instrumentation, result schema, evaluator, failure taxonomy | Same task repeatable across single-agent and multi-agent configurations with auditable raw results | Planned |
| 4. Controlled project pilot | Execute representative feature in isolated non-production repo; compare single-agent and coordinated team | At least five valid runs per configuration with acceptance, cost, latency, rework, intervention data | Planned |
| 5. Adoption and hardening decision | Evaluate reliability, security, licensing, scale, cost controls, recovery, operator burden | Written go/no-go decision; accepted integration tasks or documented rejection | Planned |

## Progress

<pre>
Completed in PR stack  [########..] 2/5  40%
Remaining              [..........] 3/5  60%
Merged into main       [..........] 0/5   0%
</pre>

~~~mermaid
xychart-beta
  title "Multi-agent orchestration phases"
  x-axis ["Completed in PR stack", "Remaining"]
  y-axis "Phases" 0 --> 5
  bar [2, 3]
~~~

Progress is phase-state accounting, not a claim that 40% of engineering effort is complete. Phase 1 is in open draft PR #20; Phase 2 is delivered by this stacked PR and remains pending review. Neither is counted as merged until its PR chain is merged. A phase moves to complete only when its exit criteria have evidence.

## Dependencies and boundaries

- Phase 2 preserves Engineering OS as task/dependency/approval source of truth and the Hub as runtime/session/budget authority.
- Phase 3 depends on a stable runtime integration contract.
- Phase 4 depends on a working harness and equivalent task fixtures.
- Phase 5 depends on pilot evidence and security/licensing review.
- Runtime services, credentials, personal Brain data, and project source stay outside this template repository.
