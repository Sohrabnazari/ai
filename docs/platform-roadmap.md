# AI Native Software Engineering — integrated roadmap

Status: consolidated roadmap. Phase states distinguish merged work, open draft PR work, active implementation in a review branch, and work not yet started.

## Current repository delivery status

The reusable template foundation is on main. Six follow-on phases exist as open stacked draft PRs. The integration branch carries the cross-system architecture, data model, and machine-readable roadmap. This branch begins implementation of the first four Global Brain / Engineering OS contract milestones.

| Workstream | Items | State | Evidence / next gate |
|---|---:|---|---|
| Template foundation | 1 | Merged | Phase 1 on main |
| Shared core | 1 | Draft PR | #1 |
| Provider integrations | 1 | Draft PR | #2, depends on #1 |
| Capability packs | 1 | Draft PR | #3, depends on #2 |
| Safe installer | 1 | Draft PR | #4, depends on #3 |
| Installer regression/release | 1 | Draft PR | #5, depends on #4 |
| Remote hub architecture | 1 | Draft PR | #6, depends on #5 |
| Global Brain | 8 | 2 in progress, 6 planned | B1–B2 in this branch; B3–B8 planned |
| Engineering OS | 9 | 2 in progress, 7 planned | E1–E2 in this branch; E3–E9 planned |
| Remote hub runtime | 7 | Planned | H0–H6 in remote-hub implementation plan |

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
| B3 | Immutable source ingestion and deduplication | Imports are immutable, source-linked, hash-addressed and idempotent | Planned |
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
| E3 | Ownership and concurrency scheduler | Rejects overlapping write scopes or serializes them explicitly | Planned |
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

The machine-readable source is [registry/platform-roadmap.json](../registry/platform-roadmap.json). Current counts cover **31 milestones**, not effort or code-completion percentages:

- 1 merged foundation milestone.
- 6 open draft-PR milestones (F2–F7).
- 4 active milestones in this branch (B1, B2, E1, E2).
- 20 planned milestones.

~~~mermaid
xychart-beta
  title "Roadmap milestones by delivery state"
  x-axis ["Merged", "Draft PR", "In progress", "Planned"]
  y-axis "Milestones" 0 --> 20
  bar [1, 6, 4, 20]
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


## Phase 10 — Brain Agent Workforce, Learning Journeys, and Knowledge-to-Content

Phase 10 adds reusable contracts to activate Global Brain knowledge through specialized, provider-independent roles and durable workflows. It builds on Phase 9 (B3/E3/H0) and preserves the ownership boundaries: this repository distributes contracts; private Brain storage owns personal knowledge; Engineering OS owns tasks and approvals; AI Coding Hub owns runtime orchestration and model/provider sessions.

| Track | Milestones | Contract status in this branch | Runtime status |
|---|---:|---|---|
| Agent Workforce (A1–A4) | 4 | Definitions, workflow contracts, and validation added | Not implemented |
| Learning Journeys (L1–L4) | 4 | Journey schema, curriculum workflow, assessment/progress contract, fixtures | Not implemented |
| Knowledge-to-Content (C1–C4) | 4 | Brief schema, multi-channel workflow, editorial/publication gates, fixtures | Not implemented |
| **Phase 10 total** | **12** | **12/12 contract milestones represented in this PR** | **0/12 runtime milestones implemented** |

### Phase 10 delivery chart

```mermaid
xychart-beta
  title "Phase 10 contract artifacts vs runtime implementation"
  x-axis ["Agent workforce", "Learning", "Content"]
  y-axis "Milestones" 0 --> 4
  bar [4, 4, 4]
```

The chart measures contract milestones represented by this branch. It does not claim running agents, learning services, publishing integrations, or production readiness.

### Updated platform roadmap snapshot

The machine-readable registry now tracks **43 milestones** across the existing template, Global Brain, Engineering OS, Remote AI Hub, and Phase 10 workstreams:

| Delivery state | Milestones | Share |
|---|---:|---:|
| Merged | 1 | 2.3% |
| Open draft PR | 6 | 14.0% |
| In progress | 19 | 44.2% |
| Planned | 17 | 39.5% |
| **Total** | **43** | **100%** |

```mermaid
xychart-beta
  title "43 platform milestones by delivery state"
  x-axis ["Merged", "Draft PR", "In progress", "Planned"]
  y-axis "Milestones" 0 --> 19
  bar [1, 6, 19, 17]
```

These are milestone counts, not effort-weighted completion percentages. "In progress" includes work represented by open implementation branches/PRs; it does not mean merged, deployed, or runtime complete. Phase 9 H0 still requires real provider/worker experiments. Phase 10 runtime services are intentionally deferred to the private Brain/Engineering OS/Hub implementation repositories.

### Phase 10 acceptance boundaries

- Agent roles are provider-neutral capabilities, not 15 separately running model processes.
- The coordinator delegates structured tasks; the workflow engine owns durable step state.
- Knowledge retrieval is scope-filtered before ranking or summarization.
- Learning completion requires practical evidence and assessment, not merely reading generated material.
- Content claims must trace to approved knowledge/source IDs.
- Publication is disabled unless an explicit approval matches the exact immutable revision hash.
- Runtime metrics, model usage, publishing credentials, personal knowledge, and private source data stay outside this public template repository.

See [Brain Agent Workforce architecture](brain-agent-workforce-architecture.md), [agent registry](../registry/brain-agent-workforce.json), and [workflow registry](../registry/brain-workflows.json).

## Phase 11 — Personal AI Toolchain Integration

Phase 11 connects an existing developer environment to the AI Native platform without copying private settings, changing native provider files, or creating a second configuration source of truth.

| Milestone | Deliverable | State | Evidence |
|---|---|---|---|
| T11 | Sanitized local toolchain profile and schema | In progress | Example profile, JSON Schema, deterministic validator |
| T12 | Instruction/configuration precedence | In progress | Global → repository → worktree → workflow → task policy |
| T13 | Skill discovery and selection | In progress | Existing 26-skill inventory, lockfile reference, task-relevance policy |
| T14 | MCP inventory and least privilege | In progress | Nine-server inventory, source normalization, deny-unknown default |
| T15 | Provider account slots and capability probes | In progress | Two Claude slots, one Grok slot; all runtime probes remain not_run |
| T16 | Autonomy, approvals, worktrees, observability | In progress | Semi-autonomous default and protected-action approval contract |

### Phase 11 contract progress

- Contract milestones represented: **6/6**.
- Profile/schema/fixture validation: wired into GitHub Actions; execution result pending.
- Provider CLI/authentication probes: **0/3 account slots verified**.
- Skill directories discovered on a live machine: **not run**; 26 is the supplied inventory count.
- MCP process health checks: **0/9 executed**.
- Provider adapters, durable scheduler, dashboard, and remote runtime: **not implemented by this contract slice**.

```mermaid
xychart-beta
  title "Phase 11 contract artifacts vs live runtime evidence"
  x-axis ["Profile", "Config", "Skills", "MCP", "Providers", "Policy"]
  y-axis "Milestones" 0 --> 6
  bar [1, 1, 1, 1, 1, 1]
```

The chart shows that all six contract areas have artifacts in this branch. It does not imply six completed runtime components. Live provider and MCP probes must be executed on the user's machine before those integrations can be marked verified.

### Integrated milestone snapshot after Phase 11

The machine-readable source is [registry/platform-roadmap.json](../registry/platform-roadmap.json). It now tracks **49 milestones**:

| State | Count | Share |
|---|---:|---:|
| Merged | 1 | 2.0% |
| Open draft PR | 6 | 12.2% |
| In progress | 25 | 51.0% |
| Planned | 17 | 34.7% |
| **Total** | **49** | **100%** |

```mermaid
xychart-beta
  title "49 platform milestones by delivery state"
  x-axis ["Merged", "Draft PR", "In progress", "Planned"]
  y-axis "Milestones" 0 --> 25
  bar [1, 6, 25, 17]
```

Milestone counts are not effort-weighted progress. Open draft PR and in-progress work are not merged or production-ready. Phase 11's six contract artifacts are reviewable; its runtime integrations remain unverified.
