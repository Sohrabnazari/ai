# Agent orchestration integration roadmap

This five-phase workstream extends the existing agent-team research with four additional candidate frameworks. It is separate from the platform's 31-milestone registry; research artifacts are not runtime milestones.

| Phase | Scope | Exit evidence | State |
|---|---|---|---|
| 1. Research baseline | Assess four upstream projects, capabilities, boundaries, risks, and licensing | Research assessment and decision matrix | Complete |
| 2. Integration contract | Map platform ownership; define task/event/result contract and machine-readable candidate registry | No duplicate Brain/task/approval/budget/audit source of truth; validator passes | Complete |
| 3. Adapter spikes | Loop report-only tool; Open SWE sandbox preflight; Agent Squad deterministic baseline; Ruflo host-surface preflight | Four local tools and tests exist; upstream runtime validation remains pending | In progress |
| 4. Controlled pilot | Compare single-agent and coordinated execution on representative tasks | At least five valid runs per selected configuration with quality, cost, latency, rework data | Planned |
| 5. Adoption decision | Review reliability, security, license, cost, recovery, operator burden | Written go/no-go; accepted adapters or documented rejection | Planned |

## Progress

```text
Complete     [##...]  2/5  40%
In progress  [#....]  1/5  20%
Planned      [##...]  2/5  40%
```

```mermaid
xychart-beta
  title "Agent orchestration workstream phase status"
  x-axis ["Complete", "Planned"]
  y-axis "Phases" 0 --> 5
  bar [2, 3]
```

Phase-state accounting remains **2/5 complete (40%)**, with Phase 3 in progress and Phases 4–5 planned. Four local spike artifacts are prepared, but **0/4 upstream runtimes have been validated**. This is not effort-weighted engineering completion.

## Candidate order

1. Loop Engineering: report-only repository health and CI/PR summaries first.
2. Open SWE / Robin: one isolated issue-to-patch flow with restricted GitHub access.
3. Agent Squad: compare with a minimal deterministic router.
4. Ruflo: inspect plugin-only/MCP path, hooks, permissions, memory overlap, and removal behavior in a disposable environment.

Do not combine all candidates in the first pilot.

See [Phase 3 adapter spike workbench](phase-3-adapter-spikes.md) for commands, limitations, and exit criteria.
