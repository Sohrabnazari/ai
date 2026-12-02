# AI Native Software Engineering — integrated roadmap

Status: consolidated roadmap. Phase states below distinguish merged work, open draft PR work, and work not yet implemented. Planned items are not represented as completed implementation.

## Current repository delivery status

The reusable template foundation is on `main`. Six follow-on phases exist as open stacked draft PRs. The project-template engine adds a separate six-step workstream: its first three milestones are included in this draft PR and the remaining three are planned. The integration branch includes those commits as ancestry and adds this cross-system architecture, data model, and machine-readable roadmap.

| Workstream | Items | State | Evidence / next gate |
|---|---:|---|---|
| Template foundation | 1 | Merged | Phase 1 on `main` |
| Shared core | 1 | Draft PR | #1 |
| Provider integrations | 1 | Draft PR | #2, depends on #1 |
| Capability packs | 1 | Draft PR | #3, depends on #2 |
| Safe installer | 1 | Draft PR | #4, depends on #3 |
| Installer regression/release | 1 | Draft PR | #5, depends on #4 |
| Remote hub architecture | 1 | Draft PR | #6, depends on #5 |
| Project template engine | 6 | 4 draft PR, 2 planned | P1–P4 in PR #10 |
| Global Brain | 8 | Planned | B1–B8 below |
| Engineering OS | 9 | Planned | E1–E9 below |
| Remote hub runtime | 7 | Proposed | H0–H6 in remote-hub implementation plan |
| Universal AI Development Platform | 8 | Planned | U1–U8; see universal platform architecture |

## Delivery dependency graph

```mermaid
flowchart TD
  F1[Phase 1: foundation<br/>merged] --> F2[Phase 2: shared core<br/>PR #1]
  F2 --> F3[Phase 3: providers<br/>PR #2]
  F3 --> F4[Phase 4: capability packs<br/>PR #3]
  F4 --> F5[Phase 5: safe installer<br/>PR #4]
  F5 --> F6[Phase 6: regression and release<br/>PR #5]
  F6 --> F7[Phase 7: remote hub architecture<br/>PR #6]
  F7 --> B[Global Brain B1-B8]
  F7 --> E[Engineering OS E1-E9]
  F7 --> H0[Hub H0: technical spikes]
  B --> E
  E --> H1[Hub H1: control plane]
  H0 --> H1
  H1 --> H2[Hub H2: workers]
  H2 --> H3[Hub H3: model/provider gateway]
  H3 --> H4[Hub H4: orchestration and approvals]
  H4 --> H5[Hub H5: operator experience]
  H5 --> H6[Hub H6: hardening and limited release]
```

Global Brain and Engineering OS contracts can progress in parallel with H0. Production runtime implementation should not begin before H0 has evidence-backed provider and worker decisions.

## Global Brain track

| ID | Deliverable | Acceptance gate |
|---|---|---|
| B1 | Brain domain taxonomy and source-of-truth policy | Knowledge, skills, agents, policies, templates, evaluations, sources, and project scope are distinct |
| B2 | Canonical metadata and provenance schema | Every item has stable ID, type, scope, source, timestamps, confidence, and review state |
| B3 | Ingestion pipeline | Raw imports are immutable, deduplicated, source-linked, and never silently treated as trusted knowledge |
| B4 | Retrieval/index abstraction | Keyword-first retrieval works; semantic/vector index is optional and replaceable |
| B5 | Project Brain contract | Project context is isolated and owned by its project repository |
| B6 | Knowledge promotion/harvesting workflow | Project learnings require review and sanitization before global promotion |
| B7 | Skill/agent/template registries | Versioned, composable, dependency-aware, and validated |
| B8 | Backup, export, and lifecycle policy | Rebuildable indexes, portable source data, retention and deletion documented |

## Project template engine track

The template generator is part of Global Brain B7 and the repository distribution plane. It composes existing packs; it does not create a second pack registry or installer. See [templates/README.md](../templates/README.md).

| ID | Deliverable | Acceptance gate |
|---|---|---|
| P1 | Versioned schema, catalog, and archetype contracts | Catalog is validated; available and planned templates are explicit |
| P2 | Project discovery and read-only planning CLI | Existing repositories can be inspected without writes |
| P3 | Safe project bootstrap | Existing pack manager installs dependencies; project metadata is never silently overwritten |
| P4 | Provider-native projections | Shared AGENTS.md and native provider bridges; create-if-missing and additive Gemini JSON merge |

| P5 | Template lifecycle and upgrades | Pinned versions, drift detection, migration, backup, and rollback work |
| P6 | Evaluations and release | Representative stack/provider fixtures pass; compatibility is documented |

## Engineering OS track

| ID | Deliverable | Acceptance gate |
|---|---|---|
| E1 | Project/initiative registry | Links Git repo, default branch, Project Brain, template pin, and policy profile |
| E2 | Task/dependency state machine | Uses existing task/evidence contracts; transitions are validated and auditable |
| E3 | Ownership and concurrency scheduler | Rejects overlapping write scopes or serializes them explicitly |
| E4 | Planning and advisor review | Acceptance criteria and owner files are approved before implementation |
| E5 | Evidence and verification pipeline | Exact commands, exit codes, artifacts, and criterion evidence are captured |
| E6 | Approval inbox | Decisions bind to immutable action payloads with actor and timestamp |
| E7 | Board, roadmap, and progress views | Metrics are derived from task state and declared weights, never agent-reported percentages |
| E8 | Workflow orchestration integration | Hub runs are linked to OS tasks without duplicating task state |
| E9 | Knowledge harvesting | Completed tasks propose scoped learnings with provenance and review status |

## Remote AI Coding Hub track

The detailed H0-H6 implementation plan remains in [remote-ai-hub-implementation-plan.md](remote-ai-hub-implementation-plan.md).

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
5. Connect the hub to pinned template versions and project-local `.ai/` output.
6. Expand Brain ingestion/retrieval, OS workflow UI, additional providers, and evaluations from observed usage.

## Progress data and chart

The machine-readable source is [registry/platform-roadmap.json](../registry/platform-roadmap.json). Current counts are milestone counts, not code-completion percentages:

- 1 merged foundation milestone.
- 6 open draft-PR milestones (Phases 2–7).
- 32 planned milestones across Global Brain (8), Engineering OS (9), Hub runtime (7), and Universal AI Platform (8).

```mermaid
xychart-beta
  title "Roadmap milestones by delivery state"
  x-axis ["Merged", "Draft PR", "Planned"]
  y-axis "Milestones" 0 --> 32
  bar [1, 6, 32]
```

The chart counts roadmap items only. It does not claim that 1/31 of all engineering effort is complete or that each milestone has equal effort. Update the JSON registry when a milestone's state changes; regenerate or update the table/chart in the same change.


## Universal AI Development Platform expansion

The new product expansion has **8 delivery phases (Phase 0–7)**, tracked as U1–U8. These are separate from the existing template/Brain/Engineering OS/Hub milestones.

| Phase | ID | Scope | State | Acceptance gate |
|---|---|---|---|---|
| 0 | U1 | Product contracts, operating modes, autonomy model, policy boundaries | Planned | Architecture and schemas reviewed |
| 1 | U2 | Project/task dashboard and derived analytics | Planned | Authoritative task data drives explainable dashboard metrics |
| 2 | U3 | Integration gateway, local companion, external sessions | Planned | Existing tools register and report normalized events |
| 3 | U4 | Hierarchical policy engine and approvals | Planned | Every execution has an audited effective policy snapshot |
| 4 | U5 | Managed agents, adapters, isolated workspaces | Planned | Validated agent executes a bounded task in isolation |
| 5 | U6 | Workflow templates, scheduling, verification, review | Planned | End-to-end workflow runs with evidence and approval gates |
| 6 | U7 | Security, analytics, observability, recovery | Planned | Isolation, replay, audit, and recovery gates pass |
| 7 | U8 | Highly autonomous policy-controlled lifecycle | Planned | Adversarial and production-readiness gates pass |

~~~mermaid
flowchart TD
  F7[Existing integrated architecture] --> U1[Phase 0: contracts and policy model]
  U1 --> U2[Phase 1: dashboard]
  U1 --> U3[Phase 2: external integrations]
  U1 --> U4[Phase 3: autonomy policy engine]
  U3 --> U5[Phase 4: managed agent execution]
  U4 --> U5
  U5 --> U6[Phase 5: workflow orchestration]
  U2 --> U7[Phase 6: security and observability]
  U6 --> U7
  U7 --> U8[Phase 7: highly autonomous lifecycle]
~~~

See [universal platform architecture](universal-ai-development-platform.md), [autonomy policy](autonomy-policy-and-execution.md), [external agent integration](external-agent-integration.md), and [API/storage contracts](platform-api-and-storage-contracts.md).

## Updated roadmap progress

The registry now tracks **39 milestones**: 1 merged, 6 in open draft PRs, and 32 planned. This is a milestone-count view, not an effort-weighted code-completion percentage.

- Merged: 1/39 (2.6%).
- Open draft PR: 6/39 (15.4%).
- Planned: 32/39 (82.1%).
- New universal-platform runtime phases: 0/8 implemented; all eight remain planned. This PR contributes architecture, schemas, presets, and validation, not the runtime dashboard or orchestration services.

~~~mermaid
xychart-beta
  title "All tracked platform milestones by delivery state"
  x-axis ["Merged", "Open draft PR", "Planned"]
  y-axis "Milestones" 0 --> 32
  bar [1, 6, 32]
~~~
