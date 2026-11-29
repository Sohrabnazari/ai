# AI Native Software Engineering — integrated roadmap

Status: consolidated roadmap. Phase states distinguish merged work, open draft PR work, active implementation in a review branch, and work not yet started.

## Current repository delivery status

The reusable template foundation is on main. Six follow-on phases exist as open stacked draft PRs. The integration branch carries the cross-system architecture, data model, and machine-readable roadmap. The contract branch implements the first four Global Brain / Engineering OS milestones; this follow-up prepares H0 provider and worker validation without claiming runtime test completion.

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
| Remote hub runtime | 7 | H0 in progress, H1–H6 planned | H0 evidence runbook and fixtures added; provider/worker execution remains pending |


## Numbering and scope clarification

The repository contains several related delivery sequences. They must not be collapsed into one misleading phase count:

- **F1–F7:** the original reusable-kit foundation and engineering sequence. F1 is merged; F2–F7 are represented by the existing stacked draft PRs #1–#6.
- **Phase 8 capability PRs:** PR #11 adds the Architecture Learning Lab pack; PR #12 adds the Production Engineering pack. Both use the Phase 8 label but are separate capabilities, not sequential infrastructure milestones. They are not included in the 31-item F/B/E/H registry yet.
- **Project Template Engine:** PR #10 is a Global Brain B7 sub-workstream with its own six implementation stages; those are not six new top-level platform phases.
- **Architecture Learning Lab:** its eight learning-project stages describe the generated target application's delivery, not the AI platform's top-level phase count.
- **Platform delivery registry:** the authoritative cross-system plan currently contains 31 milestones across four tracks: F1–F7 (7), B1–B8 (8), E1–E9 (9), and H0–H6 (7).

Therefore, describe the repository as having a seven-step original kit foundation sequence plus two separately developed Phase 8 capabilities, while tracking platform implementation through the 31 F/B/E/H milestones. Do not report a single "8 of N" completion percentage from branch names.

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

The detailed H0–H6 implementation plan remains in [remote-ai-hub-implementation-plan.md](remote-ai-hub-implementation-plan.md). H0 execution artifacts are defined in [the H0 spike runbook](hub-h0-spike-runbook.md) and [decision record](hub-h0-decision-record.md).

| ID | Scope | Exit condition |
|---|---|---|
| H0 | Provider execution and worker isolation spikes; deployment/auth decisions | Runbook, evidence schema, and templates added; live provider/worker tests still pending |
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
- 5 active milestones across the current implementation branches (B1, B2, E1, E2, H0).
- 19 planned milestones.

~~~mermaid
xychart-beta
  title "Roadmap milestones by delivery state"
  x-axis ["Merged", "Draft PR", "In progress", "Planned"]
  y-axis "Milestones" 0 --> 20
  bar [1, 6, 5, 19]
~~~

This chart counts roadmap items only. It does not claim equal effort per milestone or that an open draft PR is merged/release-ready. Update the JSON registry when a milestone's state changes; update the table/chart in the same change.
