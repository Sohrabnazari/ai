# AI Native Software Engineering — integrated roadmap

Status: consolidated roadmap. Phase states below distinguish merged work, open draft PR work, and work not yet implemented. Planned items are not represented as completed implementation.

## Current repository delivery status

The reusable template foundation is on `main`. Six follow-on template/hub phases exist as open stacked draft PRs. The Dify D1/D2 work is a separate stacked draft-PR workstream layered onto the integration branch; it does not renumber Phases 1–7.

| Workstream | Items | State | Evidence / next gate |
|---|---:|---|---|
| Template foundation | 1 | Merged | Phase 1 on `main` |
| Shared core | 1 | Draft PR | #1 |
| Provider integrations | 1 | Draft PR | #2, depends on #1 |
| Capability packs | 1 | Draft PR | #3, depends on #2 |
| Safe installer | 1 | Draft PR | #4, depends on #3 |
| Installer regression/release | 1 | Draft PR | #5, depends on #4 |
| Remote hub architecture | 1 | Draft PR | #6, depends on #5 |
| Dify workflow orchestration | 2 of 5 | Draft PR | D1 in PR #39; D2 in this PR; D3–D5 remain planned |
| Global Brain | 8 | Planned | B1–B8 below |
| Engineering OS | 9 | Planned | E1–E9 below |
| Remote hub runtime | 7 | Proposed | H0–H6 in remote-hub implementation plan |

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
- 8 open draft-PR milestones (Phases 2–7 plus Dify D1–D2).
- 27 planned milestones across Global Brain (8), Engineering OS (9), Hub runtime (7), and Dify D3–D5 (3).
- 36 total milestones. These are delivery states, not effort percentages.

```mermaid
xychart-beta
  title "Roadmap milestones by delivery state"
  x-axis ["Merged", "Draft PR", "Planned"]
  y-axis "Milestones" 0 --> 27
  bar [1, 8, 27]
```

The chart counts roadmap items only. It does not claim that 1/31 of all engineering effort is complete or that each milestone has equal effort. Update the JSON registry when a milestone's state changes; regenerate or update the table/chart in the same change.


## Dify workflow orchestration track

Dify is an optional workflow runtime connected through the AI Coding Hub. It does not own task state, approvals, project Git access, canonical Brain records, or native coding-agent model sessions.

See [Dify architecture and integration boundaries](dify-workflow-orchestration.md) and the [five-phase implementation plan](dify-implementation-plan.md).

| ID | Deliverable | Acceptance gate | State |
|---|---|---|---|
| D1 | Fit assessment, routing/MCP/data contracts, reusable pack and skill | Architecture boundaries and distribution contracts reviewed; validators pass | Draft PR |
| D2 | Four Dify DSL 0.7.0 prototypes, registry, pack mappings, deterministic fixtures, and CI validator | Local structural/behavior tests pass; target Dify instance accepts all four DSL apps | Draft PR |
| D3 | Hub adapter, MCP grants, task/run correlation | Hub records immutable workflow runs and enforces policy without duplicating task state | Planned |
| D4 | Quality evaluation, tracing, redaction, and cost attribution | Comparable quality/cost/latency evidence and budget enforcement | Planned |
| D5 | Private pilot and adoption decision | Security/license review plus at least five representative runs per accepted workflow | Planned |

**Dify accepted progress: 1/5 phases (20%); Phase 2 is in review.** Four DSL prototypes and deterministic tests are authored, but the target Dify instance import/check has not been run. No Dify service is deployed and no production workflow is validated.

```mermaid
xychart-beta
  title "Dify workstream phase state"
  x-axis ["Complete", "In review", "Planned"]
  y-axis "Phases" 0 --> 5
  bar [1, 1, 3]
```
