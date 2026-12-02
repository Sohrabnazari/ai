# AI-Native Engineering Roadmap and Progress

Status: integrated planning baseline for the existing seven-phase repository roadmap. Status reflects branches and pull requests inspected on 2026-11-29. Re-check GitHub before treating this as a live status report.

## 1. Preserve the existing seven phases

This architecture work does not renumber the existing phases or create a competing release sequence.

| Phase | Scope | Current repository evidence | Status |
|---|---|---|---|
| 1 | Foundation and repository structure | Present on main | Merged / baseline |
| 2 | Shared engineering core | Draft PR #1, feat/phase-2-shared-core | Open, stacked |
| 3 | Provider integration contracts | Draft PR #2, feat/phase-3-provider-integrations | Open, stacked on Phase 2 |
| 4 | Capability pack contracts | Draft PR #3, feat/phase-4-capability-packs | Open, stacked on Phase 3 |
| 5 | Safe dependency-aware installer | Draft PR #4, feat/phase-5-safe-installer | Open, stacked on Phase 4 |
| 6 | Installer regression and rollback safety | Draft PR #5, feat/phase-6-regression-release | Open, stacked on Phase 5 |
| 7 | Remote AI Coding Hub architecture | Draft PR #6, feat/phase-7-remote-ai-hub-architecture | Open, stacked on Phase 6 |

Phase 1 is the only phase already present on the default branch. Phases 2–7 have proposed changes in open draft PRs. An open PR is staged work, not merged or released work.

## 2. Repository progress snapshot

Snapshot date: 2026-11-29.

- Total numbered phases: 7.
- Merged phases on main: 1 / 7 (14.3%).
- Phases represented by open draft PRs: 6 / 7 (85.7%).
- Do not report 100% completion because all phase branches exist.

    Merged to main   1 / 7  14.3%  [#------]
    Open draft PRs   6 / 7  85.7%  [######-]

This is a phase-status chart, not an estimate of code completion. Phase 6 PR #5 reported passing GitHub Actions for provider validation, pack validation and 11 installer tests. Phase 7 PR #6 is architecture documentation only and explicitly does not claim a running hub.

## 3. Cross-cutting architecture work

Global Brain, Project Brain, BrainSystem, Engineering OS, dashboard, agent roles and orchestration are system-level integration concerns. They are documented as cross-cutting architecture in this branch; they do not add an eighth release phase.

| Workstream | Owner boundary | First deliverable | Status in this branch |
|---|---|---|---|
| Global Brain | Brain | Knowledge taxonomy, reusable standards and migration boundary | Specified |
| BrainSystem | BrainSystem | Retrieval/context assembly and source references | Specified |
| Project Brain | Target project | Project knowledge template and ownership rules | Specified |
| Project AI config | .ai/ in target project | Canonical manifest/config and safe provider projections | Specified; installer support not implemented |
| Engineering OS | Separate runtime/service | Task ledger, state machine, approvals and evidence | Specified |
| Agent orchestration | Hub / Engineering OS | Role contracts, execution envelope and scheduling | Specified |
| Dashboard | Hub / Engineering OS UI | Project/task/evidence views | Specified |
| Remote AI Hub | Separate runtime repository preferred | Control plane, gateway, workers and persistent workspaces | Phase 7 architecture specified; runtime not implemented |
| Infrastructure | Deployment environment | Private network, identity, secrets, isolation, backup and observability | Discovery required |

## 4. Remote Hub delivery milestones

The existing H0-H6 plan remains the delivery sequence for the separate runtime:

| Milestone | Scope | Exit evidence |
|---|---|---|
| H0 | Provider/worker technical spikes and deployment decisions | Reproducible runtime evidence and decision records |
| H1 | Control-plane foundation | Authenticated project/task API and durable state |
| H2 | Worker/workspace runtime | Isolated worker fixture with logs and artifacts |
| H3 | Model gateway and first provider | Budgeted execution with credential isolation |
| H4 | Orchestration and approvals | End-to-end task lifecycle with evidence gates |
| H5 | Operator experience | UI/CLI for tasks, runs, approvals and operations |
| H6 | Hardening and limited release | Threat model, recovery tests and supported operating envelope |

Recommended order: H0 -> H1 -> H2 -> H3 -> H4 -> H5 -> H6. Dashboard implementation belongs primarily in H5, after API and lifecycle contracts stabilize.

## 5. Parallel workstreams and dependencies

- Keep the seven-phase template PR stack in order. Do not merge a dependent phase ahead of its base.
- Complete provider-specific runtime smoke tests before claiming production compatibility.
- Plan Global Brain migration separately from public template repository changes; do not commit personal Brain exports here.
- Define Engineering OS task/evidence/approval contracts before building the dashboard.
- Complete H0 provider and worker validation before selecting production runtime and infrastructure defaults.
- Decide the separate Hub repository boundary before implementing server runtime code.
- Extend existing contracts and registries; do not create duplicate agent registries, task ledgers or knowledge stores.

## 6. Recommended execution order

1. Review and accept the architecture boundaries in this PR.
2. Resolve and merge the existing seven-phase PR stack in dependency order.
3. Finish provider smoke tests and safe installer compatibility tests.
4. Run R0/H0 discovery: repository/server inventory, provider execution tests, worker isolation test, threat model, resource and cost estimates.
5. Define versioned Engineering OS task, run, evidence and approval API contracts.
6. Create a separate Hub runtime repository and implement H1/H2 vertical slice.
7. Implement the first provider adapter and gateway integration after H0 evidence.
8. Implement orchestration, approvals and independent verification.
9. Build the dashboard on stable APIs.
10. Harden, document, back up and rehearse recovery before limited release.

## 7. Release and safety gates

- No server deployment or destructive infrastructure changes without explicit approval.
- No secrets, private Brain data, personal records or live task data in this public repository.
- No public SSH, Docker socket exposure, unrestricted worker egress or shared project credentials.
- No production claim without provider smoke tests and worker isolation evidence.
- No task completion based only on an agent report.
- No dashboard progress percentage without traceable task state and weighting.
- Preserve local execution as a supported mode.
