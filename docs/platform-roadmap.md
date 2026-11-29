# AI Native Software Engineering — integrated roadmap

Status: consolidated delivery roadmap. The machine-readable source of truth is registry/platform-roadmap.json. States distinguish merged work, open draft PR work, active implementation, and planned work.

## Current delivery state

The platform tracks **37 milestones** across the template foundation, Global Brain, Engineering OS, Remote AI Coding Hub, and Career Intelligence tracks.

| State | Count | Share |
|---|---:|---:|
| Merged | 1 | 2.7% |
| Open draft PR | 7 | 18.9% |
| In progress | 7 | 18.9% |
| Planned | 22 | 59.5% |
| **Total** | **37** | **100%** |

~~~mermaid
xychart-beta
  title "Platform milestones by delivery state"
  x-axis ["Merged", "Draft PR", "In progress", "Planned"]
  y-axis "Milestones" 0 --> 22
  bar [1, 7, 7, 22]
~~~

Counts are milestone counts, not effort-weighted completion. A draft PR is not merged or release-ready. The detailed state and evidence for each milestone are in registry/platform-roadmap.json.

## Delivery dependency graph

~~~mermaid
flowchart TD
  F1[Phase 1 foundation] --> F2[Phase 2 shared core]
  F2 --> F3[Phase 3 provider integrations]
  F3 --> F4[Phase 4 capability packs]
  F4 --> F5[Phase 5 safe installer]
  F5 --> F6[Phase 6 installer regression]
  F6 --> F7[Phase 7 hub architecture]
  F7 --> B[Global Brain B1-B8]
  F7 --> E[Engineering OS E1-E9]
  F7 --> H0[Hub H0 experiments]
  B --> E
  E --> H1[Hub H1-H6 runtime]
  H0 --> H1
  B1[Brain B1/B2 contracts] --> C1[Career C1 foundation]
  F4 --> C1
  C1 --> C2[Career C2 private Brain]
  C2 --> C3[Career C3 AIHawk]
  C2 --> C4[Career C4 LinkedIn Skills]
  C3 --> C5[Career C5 applications]
  C4 --> C5
  C5 --> C6[Career C6 CRM and analytics]
~~~

Global Brain and Engineering OS contracts can progress alongside H0. Production hub runtime work should not begin before H0 has evidence-backed provider and worker decisions. Career C1 depends on the reusable pack contract and Brain taxonomy/provenance foundations.

## Global Brain track

| ID | Deliverable | State |
|---|---|---|
| B1 | Domain taxonomy and source-of-truth policy | In progress |
| B2 | Knowledge metadata and provenance schema | In progress |
| B3 | Immutable source ingestion and deduplication | In progress |
| B4 | Replaceable retrieval and indexing abstraction | Planned |
| B5 | Project Brain contract and isolation | Planned |
| B6 | Reviewed knowledge harvesting and promotion | Planned |
| B7 | Versioned skill, agent, and template registries | Planned |
| B8 | Backup, export, retention, and deletion lifecycle | Planned |

B1 is specified in docs/brain-taxonomy.md and registry/knowledge-taxonomy.json. B2 is represented by schemas/knowledge-item.schema.json and schemas/source-record.schema.json. B3 adds immutable ingestion receipts, scoped deduplication, and provenance contracts; it does not yet provide a live ingestion service.

## Engineering OS track

| ID | Deliverable | State |
|---|---|---|
| E1 | Project and initiative registry | In progress |
| E2 | Task and dependency state machine | In progress |
| E3 | Ownership claims, lease expiry, fencing tokens, and conflict rules | In progress |
| E4 | Planning and advisor approval workflow | Planned |
| E5 | Verification and evidence pipeline | Planned |
| E6 | Approval inbox bound to action hashes | Planned |
| E7 | Derived board, roadmap, and progress views | Planned |
| E8 | Hub orchestration integration | Planned |
| E9 | Reviewed knowledge harvesting | Planned |

E1 contracts live in schemas/project.schema.json and schemas/initiative.schema.json. E2 uses schemas/engineering-task.schema.json, schemas/task-transition.schema.json, and registry/task-state-machine.json. E3 currently defines ownership contracts and validation; a distributed scheduler is not implemented.

## Remote AI Coding Hub track

| ID | Scope | Exit condition |
|---|---|---|
| H0 | Provider execution and worker isolation experiments | Reproducible evidence for one viable provider and secure worker boundary |
| H1 | API, identity, PostgreSQL, durable state, audit | Authenticated, restart-safe project/task/run foundation |
| H2 | Worker image, persistent workspace, task worktree, artifacts | Isolated worker returns patch, logs, exit codes, and artifacts |
| H3 | Model gateway and first provider adapter | Bounded provider run with credential isolation and usage attribution |
| H4 | Orchestration, dependencies, review, verification, approvals | End-to-end task lifecycle; publication approval-gated |
| H5 | UI/CLI, logs, artifacts, budgets, operations | Operator manages tasks without shell access to server |
| H6 | Threat model, adversarial tests, recovery, backup/restore | Limited self-hosted release with documented support envelope |

H0 is a protocol and evidence track, not a declaration that the experiments have passed. The current fixture records 0 of 10 scenarios as executed. Runtime implementation remains in a separate repository.

## Career Intelligence track — six phases

Career Intelligence is a private Global Brain capability. This repository contains reusable contracts, blank templates, and workflows only. Real CVs, work history, recruiter contacts, applications, and interview notes stay in the user's private Brain.

| Phase | Scope | State | Next gate |
|---|---|---|---|
| C1 | Domain foundation, privacy policy, schemas, pack, skill, and blank templates | Draft PR | Validate pack, schemas, and roadmap; review privacy boundary |
| C2 | Private career Brain, source ingestion, achievement bank, resume variants | Planned | Evidence-backed profile with private-scope isolation |
| C3 | Job discovery, deduplication, AIHawk adapter | Planned | Source-traceable jobs; human-reviewed submissions only |
| C4 | LinkedIn profile, interview story bank, and content workflows | Planned | Draft-first profile/content changes |
| C5 | Job-fit evaluation, gap analysis, tailored CV and cover letters | Planned | Every claim traces to verified career evidence |
| C6 | Application CRM, contacts, follow-ups, interview feedback, analytics | Planned | Exportable records and metrics with explicit denominators |

### Career phase progress

~~~mermaid
xychart-beta
  title "Career Intelligence phases by delivery state"
  x-axis ["Draft PR", "Planned"]
  y-axis "Phases" 0 --> 6
  bar [1, 5]
~~~

**Progress: 1 of 6 phases (16.7%) has implementation in the review branch.** C1 is implemented as a proposal and awaits review/merge. C2-C6 have plans only. This is not a claim that the complete career application system is operational.

Detailed plan: docs/career-intelligence-roadmap.md. Domain and privacy boundaries: docs/career-intelligence-architecture.md.

## Phase 9 evidence — ingestion, concurrency, and Hub preflight

| Milestone | Contract delivery | Runtime / execution status |
|---|---|---|
| B3 | Event and receipt schemas, fixtures, validator | Live Brain ingestion service not implemented |
| E3 | Ownership claim schema, fixtures, conflict validator | Distributed scheduler not implemented |
| H0 | Ten-scenario evidence contract and execution protocol | 0/10 provider/worker scenarios executed |

The Phase 9 contract artifacts are present. Automated validation is defined in CI; the actual workflow result must be read from the branch's GitHub Actions checks. H0 cannot exit until real experiments produce evidence and a decision record.

## Execution order

1. Review the stacked template PRs in dependency order.
2. Complete H0 provider and worker experiments.
3. Finish B1-B3 and E1-E3 contracts; continue B4-B8 and E4-E9.
4. Build the first hub vertical slice in a separate runtime repository.
5. Deliver Career C1-C6 against the private Brain boundary; keep external integrations replaceable.
6. Connect the hub to pinned template releases and project-local .ai output.

Progress updates must change registry/platform-roadmap.json first, then update this human-readable table and chart in the same PR.
