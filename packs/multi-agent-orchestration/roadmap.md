# Multi-agent orchestration adoption roadmap

This is a five-phase workstream for evaluating and integrating coordinated coding teams into the AI Native Software Engineering system. It is separate from the repository's existing seven-phase template/remote-hub delivery sequence.

## Phases

| Phase | Scope | Exit criteria | State |
|---|---|---|---|
| 1. Research and evidence baseline | Assess Agent Teams AI architecture, roadmap, security, license, and benchmark claims; define the provider-neutral operating model | Assessment and benchmark protocol reviewed and published | Complete in stacked PR #20 |
| 2. Runtime integration contract | Define adapter boundary, task/run/event mapping, cancellation, retries, context handoff, worktree ownership, permission model, and Hermes capability mapping | Contract maps to Engineering OS and Hub without duplicate task state; Hermes limitations and fail-closed behavior documented | Complete in this PR; pending review |
| 3. Reproducible benchmark harness | Build run fixtures, instrumentation, result schema, evaluator, and failure taxonomy | Same task can be run repeatedly in single-agent and multi-agent configurations with auditable raw results | Planned |
| 4. Controlled project pilot | Execute a small representative feature in an isolated non-production repository; compare single-agent and coordinated team | At least five valid runs per configuration with acceptance, cost, latency, rework, and intervention data | Planned |
| 5. Adoption and hardening decision | Evaluate reliability, security, licensing, scale, cost controls, recovery, and operator burden | Written go/no-go decision; accepted integration tasks or documented rejection | Planned |

## Progress

<pre>
Completed in PR stack  [########..] 2/5  40%
Remaining              [..........] 3/5  60%
Merged into main       [..........] 0/5   0%
</pre>

```mermaid
xychart-beta
  title "Multi-agent orchestration phases"
  x-axis ["Completed in PR stack", "Remaining"]
  y-axis "Phases" 0 --> 5
  bar [2, 3]
```

Progress is phase-state accounting, not a claim that 40% of engineering effort is complete. Phase 1 is in open draft PR #20; Phase 2 is delivered by this stacked PR and remains pending review. Neither is counted as merged until its PR chain is merged. No production runtime adapter or benchmark harness is claimed as implemented.

## Dependencies and boundaries

- Phase 2 must preserve Engineering OS as the task/dependency/approval source of truth.
- Phase 3 depends on a stable runtime integration contract.
- Phase 4 depends on a working harness and equivalent task fixtures.
- Phase 5 depends on pilot evidence and a security/licensing review.
- Keep runtime services, credentials, personal Brain data, and project source outside this template repository.
