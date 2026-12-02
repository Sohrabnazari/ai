# Multi-agent orchestration adoption roadmap

This is a five-phase workstream for evaluating and integrating coordinated coding teams into the AI Native Software Engineering system. It is separate from the repository's existing seven-phase template/remote-hub delivery sequence.

## Phases

| Phase | Scope | Exit criteria | State |
|---|---|---|---|
| 1. Research and evidence baseline | Assess Agent Teams AI architecture, roadmap, security, license, and benchmark claims; define the provider-neutral operating model | Assessment and benchmark protocol reviewed and published | Complete in this PR |
| 2. Runtime integration contract | Define adapter boundary, task/run/event mapping, cancellation, retries, context handoff, worktree ownership, and permission model | Contract maps cleanly to Engineering OS and Hub without duplicating task state | Planned |
| 3. Reproducible benchmark harness | Build run fixtures, instrumentation, result schema, evaluator, and failure taxonomy | Same task can be run repeatedly in single-agent and multi-agent configurations with auditable raw results | Planned |
| 4. Controlled project pilot | Execute a small representative feature in an isolated non-production repository; compare single-agent and coordinated team | At least five valid runs per configuration with acceptance, cost, latency, rework, and intervention data | Planned |
| 5. Adoption and hardening decision | Evaluate reliability, security, licensing, scale, cost controls, recovery, and operator burden | Written go/no-go decision; accepted integration tasks or documented rejection | Planned |

## Progress

<pre>
Complete  [#....] 1/5  20%
Planned   [####]  4/5  80%
</pre>

```mermaid
xychart-beta
  title "Agent Teams AI workstream phase status"
  x-axis ["Complete", "Planned"]
  y-axis "Phases" 0 --> 5
  bar [1, 4]
```

Progress is phase-state accounting, not a claim that 20% of engineering effort is complete. A phase moves to complete only when its exit criteria have evidence. The first phase is delivered by this PR; no runtime adapter or benchmark harness is claimed as implemented.

## Dependencies and boundaries

- Phase 2 must preserve Engineering OS as the task/dependency/approval source of truth.
- Phase 3 depends on a stable runtime integration contract.
- Phase 4 depends on a working harness and equivalent task fixtures.
- Phase 5 depends on pilot evidence and a security/licensing review.
- Keep runtime services, credentials, personal Brain data, and project source outside this template repository.
