# AI Native Software Engineering — integrated roadmap

Status: consolidated roadmap. Phase states distinguish merged work, open draft PR work, active implementation in a review branch, and work not yet started.

## Current repository delivery status

All pull requests are merged: the template foundation, the six follow-on phases (F2-F7, pull requests #1-#6), and the later Brain, Engineering OS, Hub contract, routing, entitlement, visibility and career work. The roadmap's recorded states lagged those merges until the 2026-12-03 correction below; milestones whose deliverables are on main are now `merged`. Runtime milestones (the Hub, live provider and account runs, dashboards, real-account work) remain open because this repository holds contracts, schemas, validators and offline tools, not the running services.

| Workstream | Items | State | Evidence / next gate |
|---|---:|---|---|
| Template foundation | 1 | Merged | Phase 1 on main |
| Shared core | 1 | Merged | #1 |
| Provider integrations | 1 | Merged | #2 |
| Capability packs | 1 | Merged | #3 |
| Safe installer | 1 | Merged | #4, plus #76, #78, #79 |
| Installer regression/release | 1 | Merged | #5 |
| Remote hub architecture | 1 | Merged | #6 |
| Global Brain | 8 | 4 merged, 3 in progress, 1 planned | B1–B3 active; B5–B8 offline contracts merged (#227) |
| Engineering OS | 9 | 4 merged, 3 in progress, 2 planned | E1–E3 active; E4–E7 offline contracts merged (#225); E8–E9 planned |
| Remote hub runtime | 7 | 1 in progress, 6 planned | H0 protocol active; H1–H6 code built ahead and merged (#349–#360), still planned until H0 evidence is reviewed |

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
| E4 | Planning and advisor review | Acceptance criteria and owner files are approved before implementation | Merged (offline contract, #225) |
| E5 | Evidence and verification pipeline | Exact commands, exit codes, artifacts, and criterion evidence are captured | Merged (offline gate, #225) |
| E6 | Approval inbox | Decisions bind to immutable action payloads with actor and timestamp | Merged (offline contract, #225) |
| E7 | Board, roadmap, and progress views | Metrics are derived from task state and declared weights, never agent-reported percentages | Merged (offline derivation, #225) |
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

The machine-readable source is [registry/platform-roadmap.json](../registry/platform-roadmap.json). Current counts cover **177 milestones** across 25 tracks (updated 2026-12-03):

- 40 merged (deliverable on main).
- 3 complete.
- 5 in an open draft pull request (none are open; these still await a state review).
- 72 in progress (contract or code partly on main, or a gate still open).
- 57 planned.

~~~mermaid
xychart-beta
  title "Roadmap milestones by delivery state"
  x-axis ["Merged", "Complete", "Draft PR", "In progress", "Planned"]
  y-axis "Milestones" 0 --> 80
  bar [40, 3, 5, 72, 57]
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

The W-series is the provider-independent capability roadmap. The K-series tracks the parallel agent-profile, context, delegation, compatibility, approval, metrics, and evaluation contract work. Do not treat either series as a running runtime service.

| ID | Deliverable | State | Evidence / next gate |
|---|---|---|---|
| W1 | Research source catalog and governance | Merged | PRs #32, #48 |
| W2 | Versioned provider-independent agent profiles | Planned | Role/capability/policy schema and validated profiles |
| W3 | Instruction and prompt-pattern registry | Planned | Canonical patterns with provenance, license and review state |
| W4 | Scope-safe context compiler contract | Merged | PR #227 |
| W5 | Provider-neutral workflow catalog | Merged | PR #227 |
| W6 | Provider compatibility and version registry | Merged | PR #227 |
| W9 | Technology and skill capability resolution | Planned | Resolve task requirements against detected project stack, registered skills, agent/provider compatibility, runtime tool availability, and validation profiles |
| W7 | Agent evaluation and regression harness | Planned | Golden tasks cover skill-selection precision, unsupported capabilities, version mismatch, missing tools, safety, retrieval, and workflow metrics |
| W8 | Research ingestion and reviewed promotion pipeline | Planned | Idempotent metadata intake; human approval before canonical promotion |

### Capability resolution design

The technology catalog and task-specific skills are already available in the template. W9 makes their selection machine-resolvable without turning the catalog into a second dependency inventory or automatically installing tools.

The resolver should produce a versioned decision manifest containing:
- required and optional technology capabilities inferred from the task;
- project evidence states and source paths;
- selected skills and their registry versions;
- agent/provider compatibility and runtime tool availability;
- validation commands and expected evidence;
- unknowns, unsupported requirements, risks, and approval needs.

The resolver must not equate catalog presence with installation, skill availability with provider execution support, or documentation with tested proficiency. Project manifests and lockfiles remain authoritative. Skill installation and dependency changes remain separate, permissioned operations.

See [Agent Intelligence architecture](agent-intelligence-architecture.md) and [implementation plan](agent-intelligence-implementation-plan.md) for the resolver contract and acceptance criteria.

### Phase 10 progress

- W-series: 4 of 9 milestones merged; 5 planned.
- Technology catalog, stack-discovery skill, and framework-specific guidance are reusable documentation/skills, not an executing resolver.
- Runtime capability resolution: not implemented.
- Golden evaluation of skill selection and compatibility: not implemented.
- Provider/runtime compatibility must remain version-pinned and evidence-backed.

```mermaid
xychart-beta
  title "Phase 10 W-series milestone state"
  x-axis ["Merged", "Planned"]
  y-axis "Milestones" 0 --> 9
  bar [4, 5]
```

This chart reports milestone state, not implementation effort or runtime completion.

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
| I1 | Subscription-only execution and billing boundary | Contract added | Not run |
| I2 | Runtime-discovered model capabilities | Contract and unverified example added | Not run |
| I3 | Task intelligence and existing-skill matching | Policy contract added | Not run |
| I4 | Capability routing and evidence-based escalation | Policy contract added | Not run |
| I5 | Bounded orchestration and human approvals | Safety policy added | Not run |
| I6 | Usage telemetry and metric definitions | Event schema and fixture added | Not run |
| I7 | Golden-task evaluation and policy governance | Plan and acceptance gates added | Not run |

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
  y-axis "Milestones" 0 --> 8
  bar [8, 0]
```

The chart distinguishes artifacts present in this branch from working runtime behavior. It is not a release-readiness or overall platform-completion percentage.

The integrated roadmap now tracks **46 milestones across Phases 1–11**: 31 platform milestones, 8 Phase 10 Agent Intelligence milestones, and 7 Phase 11 Claude orchestration milestones. Counts describe milestone states, not effort-weighted completion.


## Phase 12 — Portable Claude workstation and account entitlements

Phase 12 adds portable workstation setup, usage-aware recovery and provider-account entitlement evidence. It does not transfer subscription logins, create API entitlements, or implement the separate AI Coding Hub runtime.

| ID | Deliverable | State | Evidence / next gate |
|---|---|---|---|
| P1 | Versioned machine profile contract and Claude Max preset | In progress | Schema and profile added; CI run #434 passed |
| P2 | Machine detection and prerequisite doctor | In progress | OS, architecture, Git and Claude Code executable checks; verify on clean hosts |
| P3 | Credential-safe profile export/import | In progress | SHA-256 manifest, strict archive, safe import and overwrite backup; CI run #434 passed |
| P4 | Cross-platform dependency bootstrap and upgrade | In progress | Dry-run, backups, idempotent setup and explicit permission boundary |
| P5 | Safe project attachment and native configuration projection | In progress | PRs #76/#78/#79: competing project attachment approaches; select one canonical implementation before merge |
| P6 | Claude Code runtime compatibility and session evidence | In progress | PRs #77/#80: competing compatibility-evidence approaches; this P7 stack uses #77 |
| P7 | Usage-aware orchestration, pause/resume and recovery | In progress | PR #81: authoritative usage gate and human-approved recovery contracts |
| P8 | Account entitlement and premium-tier discovery | In progress | This PR: provider-neutral account snapshot, plan/capability evidence, eligibility policy and CI |

### Phase 12 progress

- Milestones: 8 of 8 in progress; 0 planned; 0 accepted complete.
- Profile schema and preset: added in this branch; CI result pending.
- Machine detection/doctor: implemented for OS, architecture, Git and Claude Code executable availability; it deliberately does not inspect authentication.
- Export/import: implemented for an allowlisted profile only, with SHA-256 verification and safe overwrite behavior; CI result pending.
- P4 cross-platform bootstrap is in PR #60; P5 has competing drafts #76/#78/#79; P6 has competing drafts #77/#80; P7 recovery contracts are in PR #81; P8 account entitlement contracts and a Claude-specific local evidence helper are in this branch. Real-host installation, live CLI scenarios, provider account adapters, and the runtime scheduler remain unverified.

```mermaid
xychart-beta
  title "Phase 12 milestone state"
  x-axis ["In progress", "Planned"]
  y-axis "Milestones" 0 --> 7
  bar [7, 0]
```

This chart reports milestone state, not effort-weighted completion. All eight milestones remain in progress pending review and runtime evidence; no Phase 12 milestone is accepted complete. Authentication, model availability, subscription limits and multi-agent behavior require live tests on a real machine.

### Integrated roadmap snapshot after Phase 12

| State | Count | Share |
|---|---:|---:|
| Merged | 1 | 1.9% |
| Open stacked draft PR | 6 | 11.1% |
| In progress | 23 | 42.6% |
| Planned | 24 | 44.4% |
| **Total** | **54** | **100%** |

Counts are roadmap milestone counts, not effort-weighted progress. The machine-readable roadmap is authoritative.


~~~mermaid
xychart-beta
  title "Integrated roadmap milestones after P8"
  x-axis ["Merged", "Draft PR", "In progress", "Planned"]
  y-axis "Milestones" 0 --> 24
  bar [1, 6, 23, 24]
~~~


## Phase 12 P8 — account entitlement and premium-tier discovery

P8 adds provider-neutral account/plan/capability evidence to the portable machine workstream. It does not duplicate P7 usage gating or create another usage ledger. P7 remains the authoritative pause/recovery contract; P8 supplies the account entitlement evidence used by route eligibility.

| P8 sub-phase | Scope | State |
|---|---|---|
| 1 | Account entitlement snapshot schema | In PR |
| 2 | Local-private account inventory | Planned |
| 3 | Claude plan catalog and guided local evidence capture; other provider adapters | Claude profile in PR; other providers planned |
| 4 | Entitlement-aware eligibility policy | In PR |
| 5 | Validator, fixtures, regression tests and CI | In PR |
| 6 | Live onboarding and runtime route integration | Planned |

```mermaid
xychart-beta
  title "Phase 12 P8 sub-phase delivery"
  x-axis ["In PR", "Planned"]
  y-axis "Sub-phases" 0 --> 3
  bar [4, 2]
```

P8 has 6 sub-phases: 4 are staged in this draft PR and 2 are planned. No live provider account has been inspected. A plan tier is not treated as proof of model access. See [P8 implementation plan](phase-12-account-entitlements.md).
