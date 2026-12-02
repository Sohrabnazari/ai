# AI coding toolchain integration roadmap

This is a five-phase workstream under the existing AI Native Software Engineering platform. It is not a new top-level replacement for the repository's platform phases and does not change the Remote AI Hub H0-H6 sequence.

## Phases

| Phase | Scope | Exit criteria | State |
|---|---|---|---|
| 1. Upstream research and capability mapping | Review ECC, RTK, Caveman and Claude-Mem; identify current capabilities, supported hosts, install channels, licensing boundaries and overlaps | Source-backed capability and risk matrix | Complete |
| 2. Platform ownership and integration contracts | Map each tool to Core, provider adapters, Engineering OS, Hub, Global/Project Brain and project-local .ai/; define non-overlap rules | No duplicated task, memory, routing or permission authority | Complete |
| 3. Reusable distribution artifacts | Add installable guidance pack, skill, registry entries, machine-readable integration catalog and validation | Pack/skill/catalog validators pass; install remains explicit and non-destructive | Complete in this PR |
| 4. Controlled installation and provider smoke tests | Test pinned versions in isolated user/project scopes; verify install, update, uninstall, hooks, data locations and fallback behavior | Reproducible evidence for each adopted tool/host pair; no unreviewed global mutations | Planned |
| 5. Benchmark, pilot and adoption decision | Compare baseline vs RTK vs Caveman output compression; evaluate ECC workflow components; compare memory retrieval with and without Claude-Mem | Raw run-level evidence, quality/cost/latency/intervention report and keep/configure/remove decision | Planned |

## Progress

    Complete  [###..] 3/5 phases = 60% phase-count progress
    Planned   [##...] 2/5 phases = 40%

```mermaid
xychart-beta
  title "Toolchain integration phases"
  x-axis ["Complete", "Planned"]
  y-axis "Phases" 0 --> 5
  bar [3, 2]
```

**Interpretation:** 3 of 5 phase gates have deliverable artifacts in this branch. This is not a claim that 60% of engineering effort is complete, nor that any external tool is installed or runtime-validated. Phases 4 and 5 require isolated host installations and real task runs.

## Pilot design

Freeze the base commit, task statement, acceptance criteria, verification commands, provider, exact model ID, host version, tool version, hook profile, MCP configuration, network, credentials, environment, permissions, worktree boundaries and budget.

Recommended comparison groups:
1. Baseline: existing provider configuration without the four tools.
2. ECC: minimal selected workflow/agent/hook subset.
3. RTK: baseline plus RTK command filtering.
4. Caveman: baseline plus one selected Caveman capability at a time.
5. Memory: baseline vs Claude-Mem capture/retrieval, with ECC memory disabled or otherwise controlled.

Run at least five repetitions per configuration for an initial pilot. Keep each run isolated. Record acceptance, first-pass verification, total provider cost, input/output tokens, wall-clock time, human interventions, rework, integration failures, defects and failure class. Report medians, p90, ranges and sample counts. Mark incomplete or non-equivalent runs as inconclusive.

## Promotion gates

- Do not enable two command-output compressors on the same commands until equivalence and no double-compression are demonstrated.
- Do not enable multiple persistent memory stores until ownership, source attribution, deduplication, retention and deletion are defined.
- Do not allow external model selectors to override Hub routing policy.
- Do not enable hooks with broad write/network access without a reviewed permission profile.
- Do not publish a cost-saved percentage from token/byte reduction alone.
- Keep push, PR merge, release, deployment, secret access and destructive operations behind the existing human approval policy.

## Decision record template

For each tool/feature, record selected version, host(s), install scope, permissions, data locations, enabled/disabled capabilities, benchmark dataset, raw evidence URI, risks, owner, review date, and keep/configure/remove decision.
