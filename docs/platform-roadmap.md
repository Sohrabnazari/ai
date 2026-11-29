# AI Native Software Engineering — integrated roadmap

Status: consolidated roadmap. Phase states distinguish merged work, open draft PR work, active implementation in a review branch, and work not yet started.

## Current repository delivery status

The reusable template foundation is on main. Six follow-on phases exist as open stacked draft PRs. The integration branch carries the cross-system architecture, data model, and machine-readable roadmap. Phase 9 adds B3/E3/H0 contract and experiment protocols; this Phase 10 branch adds Agent Intelligence research governance and registry foundations.

| Workstream | Items | State | Evidence / next gate |
|---|---:|---|---|
| Template foundation | 1 | Merged | Phase 1 on main |
| Shared core | 1 | Draft PR | #1 |
| Provider integrations | 1 | Draft PR | #2, depends on #1 |
| Capability packs | 1 | Draft PR | #3, depends on #2 |
| Safe installer | 1 | Draft PR | #4, depends on #3 |
| Installer regression/release | 1 | Draft PR | #5, depends on #4 |
| Remote hub architecture | 1 | Draft PR | #6, depends on #5 |
| Global Brain | 8 | 3 in progress, 5 planned | B1–B3 active; B4–B8 planned |
| Engineering OS | 9 | 3 in progress, 6 planned | E1–E3 active; E4–E9 planned |
| Remote hub runtime | 7 | 1 in progress, 6 planned | H0 protocol active; H1–H6 planned |
| Agent Intelligence | 8 | 1 in progress, 7 planned | A1 source governance active; A2–A8 planned |
| Provider routing and handoff | 8 | 2 in progress, 6 planned | R1 contracts and R3 entitlement discovery active; R2, R4–R8 planned |

## Delivery dependency graph

~~~mermaid
flowchart TD
  F1[Phase 1 foundation - merged] --> F2[Phase 2 shared core - PR 1]
  F2 --> F3[Phase 3 providers - PR 2]
  F3 --> F4[Phase 4 capability packs - PR 3]
  F4 --> F5[Phase 5 safe installer - PR 4]
  F5 --> F6[Phase 6 regression and release - PR 5]
  F6 --> F7[Phase 7 remote hub architecture - PR 6]
  F7 --> B[Global Brain B1-B8]
  F7 --> E[Engineering OS E1-E9]
  F7 --> H0[Hub H0 technical spikes]
  B --> E
  E --> H1[Hub H1 control plane]
  H0 --> H1
  H1 --> H2[Hub H2 workers]
  H2 --> H3[Hub H3 model/provider gateway]
  H3 --> H4[Hub H4 orchestration and approvals]
  H4 --> H5[Hub H5 operator experience]
  H5 --> H6[Hub H6 hardening and limited release]
~~~

Global Brain and Engineering OS contracts can progress in parallel with H0. Production runtime implementation should not begin before H0 has evidence-backed provider and worker decisions.

## Global Brain track

| ID | Deliverable | Acceptance gate | State |
|---|---|---|---|
| B1 | Brain domain taxonomy and source-of-truth policy | Knowledge, skills, agents, policies, templates, evaluations, sources, and project scope are distinct | In progress |
| B2 | Canonical metadata and provenance schema | Every item has stable ID, type, scope, source, timestamps, confidence, and review state | In progress |
| B3 | Immutable source ingestion and deduplication | Imports are immutable, source-linked, hash-addressed and idempotent | In progress |
| B4 | Replaceable retrieval and indexing abstraction | Keyword-first retrieval works; semantic/vector index is optional and replaceable | Planned |
| B5 | Project Brain contract and isolation | Project context is isolated and owned by its project repository | Planned |
| B6 | Reviewed knowledge harvesting and promotion | Project learnings require review and sanitization before global promotion | Planned |
| B7 | Versioned skill, agent, and template registries | Versioned, composable, dependency-aware, and validated | Planned |
| B8 | Backup, export, and lifecycle policy | Rebuildable indexes, portable source data, retention and deletion documented | Planned |

B1 is specified in [brain-taxonomy.md](brain-taxonomy.md) and [knowledge-taxonomy.json](../registry/knowledge-taxonomy.json). B2 is represented by [knowledge-item.schema.json](../schemas/knowledge-item.schema.json) and [source-record.schema.json](../schemas/source-record.schema.json).

## Engineering OS track

| ID | Deliverable | Acceptance gate | State |
|---|---|---|---|
| E1 | Project/initiative registry | Links Git repo, default branch, Project Brain, template pin, and policy profile | In progress |
| E2 | Task/dependency state machine | Uses canonical task/evidence contracts; transitions are validated and auditable | In progress |
| E3 | Ownership and concurrency scheduler | Rejects overlapping write scopes or serializes them explicitly | In progress |
| E4 | Planning and advisor review | Acceptance criteria and owner files are approved before implementation | Planned |
| E5 | Evidence and verification pipeline | Exact commands, exit codes, artifacts, and criterion evidence are captured | Planned |
| E6 | Approval inbox | Decisions bind to immutable action payloads with actor and timestamp | Planned |
| E7 | Board, roadmap, and progress views | Metrics are derived from task state and declared weights, never agent-reported percentages | Planned |
| E8 | Workflow orchestration integration | Hub runs are linked to OS tasks without duplicating task state | Planned |
| E9 | Knowledge harvesting | Completed tasks propose scoped learnings with provenance and review status | Planned |

E1 schemas: [project.schema.json](../schemas/project.schema.json) and [initiative.schema.json](../schemas/initiative.schema.json). E2 schemas and allowed transitions: [engineering-task.schema.json](../schemas/engineering-task.schema.json), [task-transition.schema.json](../schemas/task-transition.schema.json), and [task-state-machine.json](../registry/task-state-machine.json).

## Remote AI Coding Hub track

The detailed H0–H6 implementation plan remains in [remote-ai-hub-implementation-plan.md](remote-ai-hub-implementation-plan.md).

| ID | Scope | Exit condition |
|---|---|---|
| H0 | Provider execution and worker isolation spikes; deployment/auth decisions | Reproducible evidence for one viable provider and secure worker boundary |
| H1 | API, identity, PostgreSQL, durable state, audit | Authenticated, restart-safe project/task/run foundation |
| H2 | Worker image, persistent workspace, task worktree, artifacts | Isolated worker returns patch, logs, exit codes, and artifacts |
| H3 | Model gateway and first provider adapter | Bounded provider run with credential isolation and usage attribution |
| H4 | Orchestration, dependencies, review, verification, approvals | End-to-end task lifecycle; publication approval-gated |
| H5 | UI/CLI, logs, artifacts, budgets, operations | Operator manages tasks without shell access to server |
| H6 | Threat model, adversarial tests, recovery, backup/restore | Limited self-hosted release with documented support envelope |

## Initial execution order

1. Review and merge the existing stacked template PRs in dependency order, after their CI and code review gates pass.
2. Run H0 provider and worker spikes; do not infer runtime compatibility from documentation alone.
3. Implement B1/B2 and E1/E2 as versioned contracts and schemas in this repository.
4. Build the first hub vertical slice in a separate runtime repository.
5. Connect the hub to pinned template versions and project-local .ai/ output.
6. Expand Brain ingestion/retrieval, OS workflow UI, additional providers, and evaluations from observed usage.

## Progress data and chart

The machine-readable source is [registry/platform-roadmap.json](../registry/platform-roadmap.json). Current counts cover **47 milestones** across seven delivery tracks, not effort or code-completion percentages:

- 1 merged foundation milestone.
- 6 open draft-PR milestones (F2–F7).
- 10 active milestones across Phase 9, Phase 10, and Phase 11 (B1–B3, E1–E3, H0, A1, R1, R3).
- 30 planned milestones.

~~~mermaid
xychart-beta
  title "Roadmap milestones by delivery state"
  x-axis ["Merged", "Draft PR", "In progress", "Planned"]
  y-axis "Milestones" 0 --> 31
  bar [1, 6, 10, 30]
~~~

This chart counts roadmap items only. It does not claim equal effort per milestone or that an open draft PR is merged/release-ready. Update the JSON registry when a milestone's state changes; update the table/chart in the same change.


## Phase 9 — Brain ingestion, ownership concurrency, and H0 preflight

Phase 9 continues the Global Brain and Engineering OS tracks while preparing the Remote AI Hub runtime without moving runtime code into this repository.

| Milestone | Deliverable | State | Exit evidence |
|---|---|---|---|
| B3 | Immutable source ingestion, idempotency, scope-aware deduplication | In progress | Event/receipt schemas, fixtures, validator; live ingestion service remains future work |
| E3 | Exclusive write leases, path overlap checks, lease expiry, fencing tokens | In progress | Ownership claim schema, fixture, conflict validator; distributed scheduler remains future work |
| H0 | Provider execution and worker isolation experiments | In progress | Ten-scenario evidence contract and execution protocol; fixture is explicitly not_run |

### Phase 9 progress

- Contract artifacts: 3 of 3 milestone contracts added.
- Automated contract validation: added to CI; result pending this branch's workflow run.
- Live Brain ingestion service: not implemented.
- Distributed ownership scheduler: not implemented.
- Live provider/worker experiments: 0 of 10 scenarios executed in the fixture; H0 is not complete.

```mermaid
xychart-beta
  title "Phase 9 milestone contract delivery"
  x-axis ["B3 ingestion", "E3 ownership", "H0 experiment protocol"]
  y-axis "Contract artifacts (%)" 0 --> 100
  bar [100, 100, 100]
```

The chart measures contract-artifact delivery only. It is not a runtime completion percentage. H0 cannot exit until real CLI/worker experiments produce evidence and a decision record.

### Updated platform milestone state

| State | Count | Share |
|---|---:|---:|
| Merged foundation | 1 | 3.2% |
| Open stacked draft PR milestones | 6 | 19.4% |
| Active implementation milestones | 7 | 22.6% |
| Planned milestones | 17 | 54.8% |
| **Total** | **31** | **100%** |

Counts are milestone counts, not effort-weighted progress. The open PR stack and parallel Phase 8/template-engine work are tracked separately; they are not silently treated as merged.


## Phase 9 — Brain ingestion, ownership concurrency, and H0 preflight

Phase 9 continues the Global Brain and Engineering OS tracks while preparing the Remote AI Hub runtime without moving runtime code into this repository.

| Milestone | Deliverable | State | Exit evidence |
|---|---|---|---|
| B3 | Immutable source ingestion, idempotency, scope-aware deduplication | In progress | Event/receipt schemas, fixtures, validator; live ingestion service remains future work |
| E3 | Exclusive write leases, path overlap checks, lease expiry, fencing tokens | In progress | Ownership claim schema, fixture, conflict validator; distributed scheduler remains future work |
| H0 | Provider execution and worker isolation experiments | In progress | Ten-scenario evidence contract and execution protocol; fixture is explicitly not_run |

### Phase 9 progress

- Contract artifacts: 3 of 3 milestone contracts added.
- Automated contract validation: added to CI; result pending this branch's workflow run.
- Live Brain ingestion service: not implemented.
- Distributed ownership scheduler: not implemented.
- Live provider/worker experiments: 0 of 10 scenarios executed in the fixture; H0 is not complete.

```mermaid
xychart-beta
  title "Phase 9 milestone contract delivery"
  x-axis ["B3 ingestion", "E3 ownership", "H0 experiment protocol"]
  y-axis "Contract artifacts (%)" 0 --> 100
  bar [100, 100, 100]
```

The chart measures contract-artifact delivery only. It is not a runtime completion percentage. H0 cannot exit until real CLI/worker experiments produce evidence and a decision record.

### Updated platform milestone state

| State | Count | Share |
|---|---:|---:|
| Merged foundation | 1 | 3.2% |
| Open stacked draft PR milestones | 6 | 19.4% |
| Active implementation milestones | 7 | 22.6% |
| Planned milestones | 17 | 54.8% |
| **Total** | **31** | **100%** |

Counts are milestone counts, not effort-weighted progress. The open PR stack and parallel Phase 8/template-engine work are tracked separately; they are not silently treated as merged.


## Phase 10 — Agent Intelligence & Compatibility

Phase 10 adds a cross-cutting Agent Intelligence subsystem while preserving AgentMemory as the canonical memory foundation and keeping provider execution in the separate AI Hub runtime.

| ID | Deliverable | State | Evidence / next gate |
|---|---|---|---|
| A1 | Research source catalog and governance | In progress | Seven-source metadata registry, provenance schema, quarantine/promotion policy, CI validator |
| A2 | Versioned provider-independent agent profiles | Planned | Role/capability/policy schema and validated profiles |
| A3 | Instruction and prompt-pattern registry | Planned | Canonical patterns with provenance, license and review state |
| A4 | Scope-safe context compiler contract | Planned | Reproducible packages, authorization-before-retrieval, budget/conflict/omission evidence |
| A5 | Provider-neutral workflow catalog | Planned | Shared workflows consumed by multiple provider adapters |
| A6 | Provider compatibility and version registry | Planned | Version-pinned capability matrix backed by direct evidence |
| A7 | Agent evaluation and regression harness | Planned | Repeatable golden tasks and safety/retrieval/workflow metrics |
| A8 | Research ingestion and reviewed promotion pipeline | Planned | Idempotent metadata intake; human approval before canonical promotion |

### Phase 10 progress

- Milestones: 1 of 8 active; 7 planned.
- Initial contract/documentation slice: source catalog, governance, schemas, architecture, and validator added in this branch.
- Research sources catalogued: 7 of 7.
- License reviews: 0 of 7 completed; all are explicitly marked unknown.
- Runtime context compiler: not implemented.
- Provider compatibility tests: not executed by this contract slice.
- Evaluation baselines: not implemented.

```mermaid
xychart-beta
  title "Phase 10 milestone state"
  x-axis ["In progress", "Planned"]
  y-axis "Milestones" 0 --> 8
  bar [1, 7]
```

This chart reports milestone state, not implementation effort. A1 is not complete until its registry/policy validation passes in CI and its provenance/review rules are accepted. No runtime completion is claimed.

### Integrated roadmap state after Phase 10 planning

| State | Count | Share |
|---|---:|---:|
| Merged | 1 | 2.6% |
| Open stacked draft PR | 6 | 15.4% |
| In progress | 8 | 20.5% |
| Planned | 24 | 61.5% |
| **Total** | **39** | **100%** |

Counts are roadmap milestones, not effort-weighted progress. The detailed source of truth is [registry/platform-roadmap.json](../registry/platform-roadmap.json).


## Phase 11 — Adaptive Provider Routing & Cross-Provider Handoff

Phase 11 extends Agent Intelligence and the Remote AI Hub without creating a second task state machine or moving runtime services into this repository. It defines eight stages (R1–R8) for provider registration, intelligent routing, subscription-aware usage/budgets, skill/context routing, execution orchestration, checkpointed handoff, evaluation, and dynamic onboarding.

| ID | Deliverable | State | Exit evidence |
|---|---|---|---|
| R1 | Provider adapter, routing policy, usage, and handoff contracts | In progress | Four JSON Schemas, Claude-only initial policy, fixtures, validator; CI/review pending |
| R2 | Task classification and intelligent provider/model routing | Planned | Golden routing cases and explainable eligible-candidate decisions |
| R3 | Subscription-aware authentication, usage, and budget controls | In progress | Offline entitlement snapshot and fail-closed eligibility preflight; live account evidence pending |
| R4 | Skill retrieval and scope-safe context routing | Planned | Reproducible scoped context and token-budget evidence |
| R5 | Provider-neutral execution orchestration and escalation | Planned | Verified task lifecycle with immutable run attempts |
| R6 | Checkpointed cross-provider handoff | Planned | Verified checkpoint and exclusive worktree ownership transfer |
| R7 | Evaluation, telemetry, and adaptive optimization | Planned | Repeatable benchmark baseline and measured quality/cost/latency |
| R8 | Dynamic provider onboarding and operator controls | Planned | Second provider added without orchestrator changes |

### Phase 11 progress

- Stages: 0 of 8 complete; R1 and R3 in progress; R2, R4–R8 planned.
- Contract artifacts in this PR: adapter, routing-policy, usage-event, and handoff schemas; provider registry; fixtures; validator.
- Enabled provider: Claude Code native subscription only.
- Optional providers: Codex, Gemini, Grok, and Cursor registered but disabled.
- External API spend ceiling: USD 0; paid fallback requires explicit approval.
- Live provider routing runs: 0.
- Live cross-provider handoffs: 0.

~~~mermaid
xychart-beta
  title "Phase 11 stage status"
  x-axis ["Complete", "In progress", "Planned"]
  y-axis "Stages" 0 --> 8
  bar [0, 2, 6]
~~~

The stage chart is not effort-weighted. R1 is not complete until CI and review pass. Runtime progress is zero until provider/worker behavior is exercised in the separate AI Coding Hub.

R3 account-tier discovery is specified in [account-entitlement-discovery.md](account-entitlement-discovery.md). See [provider routing architecture](provider-routing-architecture.md) and [Phase 11 implementation plan](provider-routing-implementation-plan.md). The machine-readable state is in [platform-roadmap.json](../registry/platform-roadmap.json).


## Phase 11 cross-PR coordination

The provider-routing workstream has related open draft PRs for Claude subscription orchestration (#37), Claude efficiency (#51), model/skill routing (#43), cost-aware usage (#26), and orchestration contracts (#53). These are overlapping or dependent workstreams, not additional independent global Phase 11 phases. Use the [reconciliation map](phase-11-workstream-reconciliation.md) before creating another routing/usage/orchestration branch. Do not count any open draft PR as merged.
