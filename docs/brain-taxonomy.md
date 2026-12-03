# Global Brain taxonomy and source-of-truth policy

Status: Phase B1 contract. This document defines classification and ownership; it does not implement an ingestion or retrieval service.

## Knowledge domains

| Type | Purpose | Canonical owner |
|---|---|---|
| Engineering principle | Durable cross-project engineering rule | Global Brain |
| Architecture pattern | Reusable architecture approach and trade-offs | Global Brain |
| Decision record | Context, decision, consequences and supersession | Global Brain or Project Brain |
| Research | External or internal research with provenance and freshness | Scope of the research |
| Skill | Reusable procedure with inputs, outputs and safety boundaries | Global Brain / template repository |
| Agent definition | Role contract, permissions and evidence requirements | Global Brain / template repository |
| Policy | Security, data, tool, command and approval rules | Global Brain; project may add stricter rules |
| Template | Versioned project archetype or capability composition | Global Brain / template repository |
| Evaluation | Reproducible fixture, benchmark or regression case | Global Brain / template repository |
| Project context | Project purpose, stack, architecture, domain and local conventions | Project Brain |
| Project learning | Verified lesson from implementation or operation | Project Brain until approved for promotion |
| Source record | Immutable reference to an imported or observed source | Brain scope that ingested it |
| Raw import | Unreviewed source material or export | Its original scope; untrusted by default |

A type describes what an item is. A scope describes who may access it. A lifecycle status describes how much trust/review it has. These dimensions must not be collapsed into one folder name or one status field.

## Access scopes

- **global** — approved reusable knowledge available to authorized projects.
- **project** — knowledge owned by exactly one project. Cross-project access requires an explicit grant.
- **private** — personal or individually restricted information. Never copied into project templates or the global engineering index.

The project owner is mandatory for project-scoped records. Private records require an explicit private owner and must not be promoted to global scope by an automated process.

## Physical folders are not scope or authorization

Folders are an organizational aid, not a security or data-model boundary. A folder name, path prefix, Obsidian tag, backlink, or numeric ordering prefix must not determine access rights or silently change a record's scope.

- Numeric folder prefixes are optional visual sorting conventions. They have no technical effect on knowledge-graph relationships, RAG retrieval, metadata validation, or agent behavior.
- Use explicit record metadata and the existing project registry to identify type, scope, owner, trust/review state and provenance.
- Global Brain folders may contain project index/reference notes, but the owning project repository (or explicitly registered shared-docs location) remains canonical for Project Brain source files.
- Application code and Git worktrees belong in the Code workspace, not inside the Global Brain vault.
- Obsidian is an optional authoring/navigation surface. Its vault boundary and graph view do not replace server-side authorization or source ownership.
- An ingestion adapter may use a configured folder as a classification hint, but must validate the resulting scope and owner against the registry before reading or indexing content.

See [workspace-wide Agent and Brain integration](workspace-agent-brain-integration.md#physical-workspace-layout-and-obsidian) for the practical directory layout and implementation sequence.

## Trust lifecycle

`raw → unreviewed → under_review → verified`

Alternative terminal outcomes are `rejected` and `superseded`. Raw imports and agent-generated observations are untrusted until provenance is recorded and review criteria are satisfied. Confidence scores do not replace review.

## Source-of-truth rules

1. Global Brain owns reusable engineering knowledge, shared policies, approved skills, agent recipes, templates, evaluations and source provenance.
2. Each project repository owns its Project Brain source files, architecture, ADRs, domain glossary, local conventions and verified project learnings.
3. Engineering OS owns initiatives, tasks, dependencies, approvals and task lifecycle state.
4. AI Coding Hub owns execution sessions, immutable run attempts, provider/model resolution, usage, worker leases, logs and artifacts.
5. This repository owns distributable contracts, schemas, provider projections, packs, skills, validators and installer/generator code.
6. Search indexes, embeddings, caches and summaries are derived data. They must be rebuildable from authorized canonical sources.
7. A project learning is proposed for global promotion as a reviewed copy. It is never silently moved or exposed across scopes.
8. Raw exports, private personal notes, credentials and secrets do not belong in this public repository or in generated project configuration.

## Required provenance

Every knowledge item must identify its source records, capture/observation time, transformation method, content hash where available, scope, sensitivity, review state and canonical content reference. Missing provenance is an explicit limitation, not an invitation to invent a source.

## Retrieval policy

Authorization and scope filtering happen before ranking, summarization or semantic search. A vector index must never be used as an authorization boundary. Global results may be combined with a project's own context; private or other-project records require explicit authorization.

## Acceptance criteria

B1 is satisfied when the taxonomy is machine-readable, scope/ownership/trust semantics are documented, representative fixtures are validated, and project-to-global promotion is explicitly review-gated.
