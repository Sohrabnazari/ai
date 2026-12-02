# Agent orchestration integration roadmap

This five-phase workstream extends the existing agent-team research with four additional candidate frameworks. It is separate from the platform's 31-milestone registry; research artifacts are not runtime milestones.

| Phase | Scope | Exit evidence | State |
|---|---|---|---|
| 1. Research baseline | Assess four upstream projects, capabilities, boundaries, risks, and licensing | Research assessment and decision matrix | Complete |
| 2. Integration contract | Map platform ownership; define task/event/result contract and machine-readable candidate registry | No duplicate Brain/task/approval/budget/audit source of truth; validator passes | Complete |
| 3. Adapter spikes | Loop report-only loop; Open SWE isolated task; Agent Squad router comparison; Ruflo plugin/MCP sandbox | Reproducible setup, security review, cost capture, pass/fail evidence | Planned |
| 4. Controlled pilot | Compare single-agent and coordinated execution on representative tasks | At least five valid runs per selected configuration with quality, cost, latency, rework data | Planned |
| 5. Adoption decision | Review reliability, security, license, cost, recovery, operator burden | Written go/no-go; accepted adapters or documented rejection | Planned |

## Progress

```text
Complete  [##...]  2/5  40%
Planned   [###..]  3/5  60%
```

```mermaid
xychart-beta
  title "Agent orchestration workstream phase status"
  x-axis ["Complete", "Planned"]
  y-axis "Phases" 0 --> 5
  bar [2, 3]
```

40% is phase-state accounting, not effort-weighted engineering completion. Research and contracts are present; no live adapter, benchmark execution, or production adoption is claimed.

## Candidate order

1. Loop Engineering: report-only repository health and CI/PR summaries first.
2. Open SWE / Robin: one isolated issue-to-patch flow with restricted GitHub access.
3. Agent Squad: compare with a minimal deterministic router.
4. Ruflo: inspect plugin-only/MCP path, hooks, permissions, memory overlap, and removal behavior in a disposable environment.

Do not combine all candidates in the first pilot.
