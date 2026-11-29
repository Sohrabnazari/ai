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

The machine-readable source is [registry/platform-roadmap.json](../registry/platform-roadmap.json). Current counts cover **39 milestones** across five delivery tracks, not effort or code-completion percentages:

- 1 merged foundation milestone.
- 6 open draft-PR milestones (F2–F7).
- 8 active milestones across Phase 9 and Phase 10 implementation branches (B1–B3, E1–E3, H0, A1).
- 24 planned milestones.

~~~mermaid
xychart-beta
  title "Roadmap milestones by delivery state"
  x-axis ["Merged", "Draft PR", "In progress", "Planned"]
  y-axis "Milestones" 0 --> 24
  bar [1, 6, 8, 24]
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
| Merged | 1 | 2.2% |
| Open stacked draft PR | 6 | 13.0% |
| In progress | 15 | 32.6% |
| Planned | 24 | 52.2% |
| **Total** | **46** | **100%** |

Counts are roadmap milestones, not effort-weighted progress. The detailed source of truth is [registry/platform-roadmap.json](../registry/platform-roadmap.json).


## Phase 11 — Claude Subscription Orchestration & Efficiency

Phase 11 adds a Claude Code subscription-only execution policy. It does not add another provider, API billing, or remote runtime implementation to this repository.

- [Claude orchestration architecture](claude-subscription-orchestration-architecture.md)
- [Phase 11 implementation plan](claude-subscription-orchestration-plan.md)
- [Routing policy](../registry/claude-routing-policy.json)
- [Runtime capability snapshot example](../registry/claude-runtime-capabilities.example.json)
- [Usage event schema](../schemas/agent-usage-event.schema.json)

### Phase 11 milestones

| ID | Deliverable | State on this branch | Runtime evidence |
|---|---|---|---|
| C1 | Subscription-only execution and billing boundary | Contract added | Not run |
| C2 | Runtime-discovered model capabilities | Contract and unverified example added | Not run |
| C3 | Task intelligence and existing-skill matching | Policy contract added | Not run |
| C4 | Capability routing and evidence-based escalation | Policy contract added | Not run |
| C5 | Bounded orchestration and human approvals | Safety policy added | Not run |
| C6 | Usage telemetry and metric definitions | Event schema and fixture added | Not run |
| C7 | Golden-task evaluation and policy governance | Plan and acceptance gates added | Not run |

### Phase 11 progress

- Contract areas represented on this branch: **7/7**.
- Runtime milestones with verified evidence: **0/7**.
- Runtime model availability and account authentication: **not verified**.
- Actual subscription allowance integration: **not connected**.
- Golden-task benchmark: **not run**.

```mermaid
xychart-beta
  title "Phase 11 delivery evidence"
  x-axis ["Contracts on branch", "Runtime verified"]
  y-axis "Milestones" 0 --> 7
  bar [7, 0]
```

The chart distinguishes artifacts present in this branch from working runtime behavior. It is not a release-readiness or overall platform-completion percentage.

The integrated roadmap now tracks **46 milestones across Phases 1–11**: 31 platform milestones, 8 Phase 10 Agent Intelligence milestones, and 7 Phase 11 Claude orchestration milestones. Counts describe milestone states, not effort-weighted completion.


## Phase 12 — Portable Claude Max machine kit

Phase 12 adds a portable machine profile and credential-safe migration path for Claude Code users. It follows Phase 11's Claude-only subscription orchestration policy; it does not transfer a subscription login, create an API entitlement, or implement the separate AI Coding Hub runtime.

| ID | Deliverable | State | Evidence / next gate |
|---|---|---|---|
| P1 | Versioned machine profile contract and Claude Max preset | In progress | Schema and profile added; CI run #434 passed |
| P2 | Machine detection and prerequisite doctor | In progress | OS, architecture, Git and Claude Code executable checks; verify on clean hosts |
| P3 | Credential-safe profile export/import | In progress | SHA-256 manifest, strict archive, safe import and overwrite backup; CI run #434 passed |
| P4 | Cross-platform dependency bootstrap and upgrade | Planned | Dry-run, backups, idempotent setup and explicit permission boundary |
| P5 | Safe project attachment and native configuration projection | In progress | PRs #76/#78/#79: competing project attachment approaches; select one canonical implementation before merge |
| P6 | Claude Code runtime compatibility and session evidence | In progress | PRs #77/#80: competing compatibility-evidence approaches; this P7 stack uses #77 |
| P7 | Usage-aware orchestration, pause/resume and recovery | Planned | Bounded concurrency, rate-limit pause, immutable attempts and audit evidence |

### Phase 12 progress

- Milestones: 7 of 7 in progress; 0 planned; 0 accepted complete.
- Profile schema and preset: added in this branch; CI result pending.
- Machine detection/doctor: implemented for OS, architecture, Git and Claude Code executable availability; it deliberately does not inspect authentication.
- Export/import: implemented for an allowlisted profile only, with SHA-256 verification and safe overwrite behavior; CI result pending.
- P4 cross-platform bootstrap is in PR #60; P5 has competing drafts in PRs #76/#78/#79; P6 has competing drafts in PRs #77/#80; P7 recovery contracts are in this branch. Real-host installation, live CLI scenarios, and the runtime scheduler remain unverified.

```mermaid
xychart-beta
  title "Phase 12 milestone state"
  x-axis ["In progress", "Planned"]
  y-axis "Milestones" 0 --> 7
  bar [7, 0]
```

This chart reports milestone state, not effort-weighted completion. All seven milestones remain in progress pending review and runtime evidence; no Phase 12 milestone is accepted complete. Authentication, model availability, subscription limits and multi-agent behavior require live tests on a real machine.

### Integrated roadmap snapshot after Phase 12

| State | Count | Share |
|---|---:|---:|
| Merged | 1 | 1.9% |
| Open stacked draft PR | 6 | 11.3% |
| In progress | 22 | 41.5% |
| Planned | 24 | 45.3% |
| **Total** | **53** | **100%** |

Counts are roadmap milestone counts, not effort-weighted progress. The machine-readable roadmap is authoritative.


~~~mermaid
xychart-beta
  title "Integrated roadmap milestones after P7"
  x-axis ["Merged", "Draft PR", "In progress", "Planned"]
  y-axis "Milestones" 0 --> 24
  bar [1, 6, 22, 24]
~~~


## Phase 12 P8 — account entitlement and premium-tier discovery

P8 adds provider-neutral account/plan/capability evidence to the portable machine workstream. It does not duplicate P7 usage gating or create another usage ledger. P7 remains the authoritative pause/recovery contract; P8 supplies the account entitlement evidence used by route eligibility.

| P8 sub-phase | Scope | State |
|---|---|---|
| 1 | Account entitlement snapshot schema | In PR |
| 2 | Local-private account inventory | Planned |
| 3 | Provider plan/capability discovery adapters | Planned |
| 4 | Entitlement-aware eligibility policy | In PR |
| 5 | Validator, fixtures, regression tests and CI | In PR |
| 6 | Live onboarding and runtime route integration | Planned |

```mermaid
xychart-beta
  title "Phase 12 P8 sub-phase delivery"
  x-axis ["In PR", "Planned"]
  y-axis "Sub-phases" 0 --> 3
  bar [3, 3]
```

P8 has 6 sub-phases: 3 are staged in this draft PR and 3 are planned. No live provider account has been inspected. A plan tier is not treated as proof of model access. See [P8 implementation plan](phase-12-account-entitlements.md).


## Phase 12 P8 — provider account entitlement and premium-tier discovery

Phase 12 now has **8 milestones (P1–P8)**. P8 adds account entitlement discovery and local-private storage on top of the portable machine profile and usage-aware recovery contracts.

| Milestone | Scope | State |
|---|---|---|
| P1–P3 | Machine profile, doctor, credential-safe profile portability | In progress |
| P4 | Cross-platform bootstrap | In progress |
| P5 | Safe project attachment/config projection | In progress; competing drafts require consolidation |
| P6 | Claude runtime compatibility evidence | In progress; competing drafts require consolidation |
| P7 | Usage-aware pause/resume and recovery | In progress |
| P8 | Account entitlement discovery and local-private inventory | In progress |

### P8 sub-phase delivery

| Sub-phase | Deliverable | State |
|---|---|---|
| 1 | Provider-neutral account/plan/entitlement schema | Staged |
| 2 | Local-private account inventory and opaque alias store | Added in P8.2 |
| 3 | Provider-specific plan/auth/model capability discovery adapters | Planned |
| 4 | Entitlement-aware route eligibility and subscription-first selection policy | Staged |
| 5 | Synthetic fixtures, validator, tests and CI | Staged; CI validation pending |
| 6 | Real account onboarding, freshness refresh and live Hub routing | Planned |

**P8: 4/6 sub-phases with staged artifacts (66.7%); 0/6 accepted complete.** Live provider account discovery remains 0%. The inventory stores only operator-supplied sanitized snapshots; it does not log in, inspect credentials, call provider APIs, or infer available quota.

~~~mermaid
xychart-beta
  title "Phase 12 P8 sub-phase artifact state"
  x-axis ["Staged", "Planned"]
  y-axis "Sub-phases" 0 --> 6
  bar [4, 2]
~~~

The Phase 12 milestone count is 8; the P8 sub-phase count is 6. These are separate levels of the roadmap and must not be added together.
