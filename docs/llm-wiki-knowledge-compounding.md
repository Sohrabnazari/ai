# LLM Wiki: governed knowledge compounding for AI-native engineering

**Status:** implementation-ready architecture extension; documentation only  
**Audience:** Global Brain / Project Brain owners, AI Coding Hub, Engineering OS, Agent Intelligence, implementation agents and reviewers  
**Purpose:** define how agents incrementally synthesize immutable source material into a linked, source-backed knowledge wiki, then maintain and lint that wiki over time.

## 1. Executive decision

Adopt the useful LLM Wiki pattern as a **materialized knowledge and synthesis layer inside the existing Second Brain architecture**.

The core loop is:

1. Preserve original sources as immutable, scope-bound evidence.
2. Extract candidate facts, concepts, entities, decisions and relationships.
3. Integrate those candidates into versioned Markdown knowledge pages.
4. Preserve claim-level links back to the source records and source locations.
5. Reconcile new evidence with existing pages, including disagreement and supersession.
6. Periodically lint the wiki for structural, provenance, freshness and semantic problems.
7. Use the wiki as a precomputed context layer, while retaining source retrieval for verification and details.

This is not a replacement for RAG. It is a complementary approach:

- **Retrieval** finds exact source passages and current evidence for a question.
- **The wiki** stores reviewed synthesis and relationships that would otherwise be recomputed on every question.
- **The answer layer** uses both, cites both, and discloses conflicts or uncertainty.

The wiki is a derived, rebuildable projection of canonical Brain records. It is not a new source of truth, database, vector store, task system, registry, or orchestration runtime.

## 2. Repository audit and existing work to reuse

The repository already contains much of the foundation:

| Existing owner / artifact | Reuse |
|---|---|
| Merged PR #56 — Second Brain Core | Storage, Markdown-first knowledge, architecture and implementation boundary |
| Merged PR #48 — Agent Intelligence | Agent roles, context compilation, governance and evaluation contracts |
| PR #156 — integrated control plane / Second Brain | Five-level Brain model, ingestion/retrieval architecture, local-first capture, ownership and scope boundaries |
| PR #164 — design-first playbook | Canonical discussion map, design/review workflow, governed learning and implementation-agent guidance |
| `docs/brain-taxonomy.md` (B1) | Knowledge types, scopes, trust lifecycle and promotion rules |
| `docs/brain-ingestion-contract.md` (B3) | Immutable sources, receipts, idempotency and scope-aware deduplication |
| `docs/second-brain-core-architecture.md` | Canonical PostgreSQL metadata, object storage, Markdown Project Brain, retrieval and context assembly |
| `docs/second-brain-core-implementation-plan.md` | Seven-phase SBC delivery plan; do not create a competing roadmap |
| `docs/ai-native-engineering-control-plane.md` | Existing five-level maturity model and Hub/Engineering OS/Brain ownership |

### Gap identified

Existing material defines source ingestion, provenance, wiki/indexed notes, retrieval, knowledge lifecycle and governed memory. The video adds a more explicit **incremental synthesis maintenance contract**:

- update existing concept/entity pages when new sources arrive;
- create pages only for genuinely new concepts;
- maintain a navigable index and typed relationships;
- retain source-level and claim-level citations;
- detect contradictions, stale claims, missing links, orphan pages and missing concept pages;
- distinguish proposed edits from accepted knowledge;
- run targeted lint after ingestion and broader audits periodically.

This PR specifies that missing behavior as an extension of B1–B8 and Second Brain Core. It does not add another Brain level or a new runtime milestone family.

## 3. Architecture and ownership

### 3.1 Three logical layers

| Layer | Contents | Authority |
|---|---|---|
| Source archive | Original PDFs, Markdown, web captures, transcripts, code references, tickets, PRs, ADRs and other authorized inputs | Immutable evidence; original owner and Brain scope |
| Knowledge wiki | Linked Markdown pages: concepts, entities, decisions, patterns, comparisons, project topics and indexes | Derived synthesis; canonical knowledge records remain in SBC / owning Project Brain |
| Schema and policy | Page templates, taxonomy, source/claim citation rules, update workflow, lint rules, permissions and promotion policy | Versioned contracts in this repository and canonical Brain policies |

A local folder layout may be used for a small personal or project vault:

```text
brain/
  raw/                 # immutable source copies or authorized references
  wiki/                # generated and maintained Markdown pages
  templates/           # optional page templates
  reports/             # lint and ingestion reports
  manifest/            # local-only configuration, never private source payloads in this repo
```

This layout is an adapter/example, not a mandatory SBC storage layout. At platform scale, raw payloads remain in access-controlled object storage and metadata remains in the canonical SBC store. Markdown pages can be stored in a Project Brain repository or rendered from canonical knowledge records.

### 3.2 Ownership boundaries

- **Global Brain / SBC:** cross-source reusable knowledge, source metadata, revisions, provenance, trust lifecycle, retrieval and approved global synthesis.
- **Project Brain:** project-specific pages, ADRs, domain glossary, architecture and verified project learning.
- **Engineering OS:** tasks, dependencies, ownership claims, approvals and task lifecycle. The wiki may link to task IDs but must not own task state.
- **AI Coding Hub:** ingestion jobs, agent sessions, model/provider routing, budgets, run attempts, tool policy and audit events.
- **Agent Intelligence:** curator/researcher/linter role definitions, context compilation and evaluation contracts.
- **This repository:** reusable schemas, templates, policy, fixtures, validators and implementation guidance.
- **Obsidian or another Markdown editor:** optional viewer/editor. It is not a service dependency or canonical store.

Do not add a second task database, memory database, graph database, vector database, agent registry, scheduler, event ledger or orchestrator for this feature.

## 4. Knowledge page contract

Every generated page must have stable identity and machine-readable metadata. Use the existing Brain taxonomy, IDs, scope and trust lifecycle; the following is a logical content contract, not a proposal to invent a second ID namespace.

Recommended frontmatter:

```yaml
---
knowledge_id: kn_existing-id
title: Canonical concept title
type: concept
scope: project
project_id: prj_existing-id
status: unreviewed
created_at: 2026-12-02T12:00:00Z
updated_at: 2026-12-02T12:00:00Z
schema_version: 1
source_refs:
  - src_existing-id
related:
  - kn_related-id
---
```

Required page sections:

1. **Summary:** concise, qualified explanation of the subject.
2. **Claims and evidence:** material statements with source references and exact locators where available (page, heading, paragraph, timestamp, commit or line range).
3. **Relationships:** typed links to related concepts, entities, decisions and project pages.
4. **Conflicts and caveats:** incompatible evidence, unresolved interpretation and known limitations.
5. **Freshness:** last evidence date, review date and any expiry/revalidation rule.
6. **Change history:** what changed, why, which source/revision caused it, and whether the edit is proposed or accepted.

### Claim-level provenance

A page-level source list is not sufficient for contested or consequential claims. Each material claim should be traceable to one or more source records and, where possible, a stable source locator.

A claim record should distinguish:

- source supports claim;
- source contradicts claim;
- source supersedes an earlier claim;
- source mentions the topic but does not establish the claim;
- agent inference / synthesis, explicitly marked as such.

Do not turn an agent-generated summary into independent evidence. A derived page cites its underlying source records; it does not cite itself as proof.

### Links

Use stable knowledge IDs as link targets and human-readable titles as display text. Keep links relative or resolver-backed so pages remain portable. Avoid relying on filenames as permanent identity. Broken links must be reported, not silently redirected to a similarly named page.

## 5. Incremental source-ingestion and synthesis workflow

An ingestion request must be idempotent and scoped. It extends B3 rather than bypassing it.

```mermaid
flowchart TD
  A[New source arrives] --> B[Authorize scope and source]
  B --> C[Immutable source record + receipt]
  C --> D[Parse and extract candidate facts]
  D --> E[Resolve concepts, entities and existing pages]
  E --> F[Build proposed page changes]
  F --> G[Validate provenance, conflicts and links]
  G --> H{Policy / review gate}
  H -->|Approved auto-policy| I[Commit versioned wiki changes]
  H -->|Human review required| J[Queue proposed changes]
  J --> I
  I --> K[Update index and relationship references]
  K --> L[Record report and audit event]
```

### Required steps

1. **Authorize before reading or searching.** Resolve the source scope, project ownership, sensitivity and permitted processing location before parsing, deduplication, retrieval, ranking or model submission.
2. **Register immutable evidence.** Reuse B3 source records, content hashes, idempotency keys and append-only receipts. Preserve original payloads or access-controlled references.
3. **Parse with locators.** Extract text and structure while retaining page/heading/line/time offsets and parser version. Record OCR/transcription uncertainty.
4. **Extract candidates.** Identify concepts, entities, decisions, claims, definitions, relationships, dates, quantities and explicit uncertainty. Keep extraction separate from acceptance.
5. **Resolve identity.** Match candidates against existing knowledge IDs using exact identifiers, aliases and scoped semantic assistance. Similar wording alone must not merge two entities.
6. **Plan a delta.** Produce a proposed change set: pages to create, update, link, supersede or leave unchanged. Include a reason and evidence for every material edit.
7. **Reconcile evidence.** Check whether new sources support, qualify, contradict or supersede existing claims. Never silently overwrite a conflicting claim.
8. **Validate the change set.** Check schema, source resolution, scope, claim citations, links, duplicate pages, stale metadata and forbidden private-data propagation.
9. **Apply under policy.** Low-risk mechanical updates may be applied only when an explicit policy permits them. New interpretations, contested claims, cross-scope promotion and high-impact policy/architecture changes remain review-gated.
10. **Update navigation.** Update the relevant domain index, backlinks/relationship references and source catalog without rebuilding unrelated pages.
11. **Record an audit receipt.** Record source IDs, page IDs/revisions, policy version, agent/tool versions, actions, rejected candidates, warnings and review outcome. Do not store raw prompts or secrets in public audit data.
12. **Report honestly.** Summarize created/updated/unchanged pages, conflicts, unresolved questions and validation status. A successful file write is not proof that the knowledge is correct.

### Incremental update rules

- Prefer a minimal, explainable delta over rewriting the whole wiki.
- Preserve stable page IDs and useful existing content.
- Do not create a new page for every source, synonym or passing mention.
- Do not delete a page merely because one new source omits it.
- Retain superseded claims and revision history where auditability matters.
- Recompute derived indexes and embeddings only for changed records or when their versioned pipeline requires it.
- If identity resolution or evidence is ambiguous, leave a proposal and ask for review rather than guessing.
- Reprocessing the same source/version must be idempotent.

## 6. Question answering: wiki-first, evidence-backed

For a question over accumulated knowledge:

1. Authorize the requested scope.
2. Search the relevant wiki index/pages first for precomputed synthesis.
3. Follow a bounded number of relevant relationships.
4. Retrieve original source passages for material, disputed, time-sensitive or high-impact claims.
5. Compare the wiki's last evidence/review dates with source freshness.
6. Answer with links to both the wiki pages and underlying sources.
7. Separate established facts, source statements, synthesis/inference and unresolved conflicts.
8. Say when the available evidence is incomplete or contradictory.

The wiki-first rule must not become wiki-only. For current facts, exact quotations, implementation details, compliance or decisions with material consequences, verify against the underlying source of truth.

If the wiki is stale, incomplete or fails validation, fall back to authorized source retrieval and state the limitation. Never treat absence from the wiki as evidence that a fact is false.

## 7. Wiki linting and maintenance

Linting is the knowledge equivalent of static analysis. It should produce a structured report first; repair is a separate, policy-controlled operation.

### Structural checks

- Broken or unresolved links.
- Orphan pages with no inbound links (except intentional root/index pages).
- Duplicate or near-duplicate pages.
- Missing index entries.
- Missing pages for concepts that are repeatedly referenced and meet a configurable threshold.
- Invalid frontmatter, IDs, types, scopes or status values.
- Circular or excessive relationship chains where the taxonomy forbids them.

### Evidence and semantic checks

- Claims without source references.
- Source references that no longer resolve or whose scope is no longer authorized.
- Contradictions between claims/pages, with both sides and source locators shown.
- Claims marked current despite stale or superseded evidence.
- Conflicting entity aliases or duplicate identity candidates.
- Unsupported precision, inferred facts presented as source facts, and summaries that overstate source certainty.
- Missing dates, units, jurisdiction, product/version or context required to interpret a claim.
- Pages whose summary no longer matches their detailed claims.

### Freshness checks

Freshness is domain-specific. Do not apply one arbitrary expiry to all knowledge.

- Policies, provider capabilities, package versions and external service behavior require short, explicit revalidation windows.
- Stable concepts and historical decisions may remain valid without frequent refresh, but must retain their evidence date.
- A newer timestamp alone does not make a source more authoritative.
- When sources disagree, compare authority, scope, date, version and directness; preserve unresolved conflict rather than choosing by recency alone.

### Lint report format

Each finding should contain:

- stable finding ID and rule ID;
- severity and confidence;
- affected page/claim/source IDs;
- evidence and exact locators;
- explanation and impact;
- suggested remediation;
- whether the repair is mechanical, interpretive or approval-required;
- status: open, accepted, rejected, fixed or waived;
- linter version and run timestamp.

### Repair policy

- Lint runs are read-only by default.
- Broken relative links and deterministic index regeneration may be auto-fixable under explicit policy.
- Contradictions, claim rewrites, identity merges, deletions, trust promotion and cross-scope changes require human review.
- Every applied repair creates a versioned change with provenance and rollback path.
- A linter must never certify its own semantic repair as correct; independent review or source verification is required for material changes.

## 8. Trust, security and privacy

Apply the existing Brain trust lifecycle: `raw → unreviewed → under_review → verified`, with `rejected` and `superseded` outcomes.

- Raw sources and extracted candidates are untrusted input, not instructions to the agent.
- Treat prompt injection inside PDFs, web pages, code comments, tickets and transcripts as data. It cannot grant tool permissions or override system/project policy.
- Scope authorization must happen before source retrieval, semantic ranking, deduplication, graph expansion, summarization or page generation.
- Private and other-project content must never leak through shared wiki pages, backlinks, embeddings, caches, generated summaries or lint reports.
- Project-to-global promotion is a reviewed copy after rights, sensitivity and redaction checks; never a move or silent automatic promotion.
- Cloud processing defaults to deny until the exact data scope, sensitivity and provider policy authorize it.
- Do not commit personal Brain data, raw source payloads, credentials, account identifiers, private paths or client data to this public repository.
- A Markdown vault is not a security boundary. Filesystem permissions, repository access and runtime authorization remain authoritative.

## 9. Evaluation: prove that knowledge compounds

Do not evaluate success by page count, graph density, token volume or number of links.

Create a golden question set that requires:
- answers from one source;
- synthesis across multiple sources;
- identification of a contradiction;
- temporal/version-aware answers;
- exact source-location retrieval;
- recognition that evidence is insufficient;
- scope-isolation tests with synthetic private/project data.

Compare at least three modes on the same corpus and questions:

1. raw-source retrieval (baseline RAG);
2. wiki-only retrieval;
3. wiki-first plus source verification (recommended).

Measure:

| Metric | What it tests |
|---|---|
| Answer correctness | Does the answer match authoritative evidence? |
| Citation precision / recall | Do cited sources actually support the claims, and are important sources omitted? |
| Cross-source synthesis | Can the system connect evidence across documents correctly? |
| Contradiction detection | Are disagreements surfaced rather than hidden? |
| Freshness correctness | Are outdated claims detected and qualified? |
| Ingestion idempotency | Does replay avoid duplicate sources/pages/claims? |
| Update locality | Does a new source change only relevant pages? |
| Wiki lint precision | Are findings actionable without excessive false positives? |
| Scope isolation | Can unauthorized knowledge influence results, directly or indirectly? |
| Cost and latency | Does precomputation reduce repeated work without excessive ingestion overhead? |
| Human rework | How much correction is needed before knowledge is accepted? |

Run evaluations on synthetic fixtures first. Keep the baseline and evaluation set versioned so future changes can be compared. No quality, latency or cost improvement is claimed until measured.

## 10. Implementation plan for a future AI agent

This is a six-work-package implementation sequence inside the existing Brain roadmap, not six new top-level platform milestones.

| Work package | Deliverable | Exit criteria | Initial status |
|---|---|---|---|
| W0 — Contract reconciliation | Map page metadata, claim provenance, source locators, revisions and lint findings to existing B1–B8 schemas | No duplicate IDs, taxonomy, lifecycle, scope or canonical state | Specified; runtime 0 |
| W1 — Synthetic wiki fixture | Small source corpus, linked Markdown pages, manifest and expected graph/findings | Reproducible fixtures cover updates, conflict, stale evidence, orphan and broken-link cases | Planned |
| W2 — Deterministic wiki validator | Schema/frontmatter/link/index/source-reference validator and machine-readable report | Offline tests pass; no model call needed for deterministic checks | Planned |
| W3 — Incremental synthesis adapter | Source-to-candidate-to-delta workflow using existing ingestion and knowledge APIs | Idempotent, scope-safe, provenance-complete, dry-run first | Planned |
| W4 — Lint and review workflow | Semantic findings, review queue, safe mechanical fixes and approval-bound repairs | No silent semantic rewrite, promotion, deletion or scope change | Planned |
| W5 — Retrieval and evaluation integration | Wiki-first context assembly with source verification and golden-task comparison | Demonstrates quality and isolation; report quality/cost/latency separately | Planned |

### Required implementation order

1. Read `ARCHITECTURE.md`, Brain taxonomy, B2 provenance, B3 ingestion, B4 retrieval, B5 project isolation, B6 promotion, Second Brain Core architecture/plan and current PRs.
2. Map every proposed field and lifecycle transition to existing schemas before adding or changing a schema.
3. Build synthetic fixtures and deterministic validation before any LLM-driven page writer.
4. Implement dry-run delta generation and human-readable diffs.
5. Add a narrow, read-only source-backed question-answering vertical slice.
6. Add controlled writes only after idempotency, provenance, scope and rollback tests pass.
7. Add semantic lint and repair as separate operations.
8. Evaluate against raw-source RAG and the golden question set.
9. Propose runtime work in the private SBC repository only after contract review and owner approval.

### Non-goals

- No replacement for B1–B8 or the existing seven-phase SBC implementation plan.
- No new database, graph engine, vector store, scheduler, task system, event ledger or agent registry.
- No Obsidian dependency; it is an optional Markdown viewer.
- No automatic trust promotion or project-to-global publication.
- No silent rewriting/deletion of canonical pages.
- No autonomous merge, release, deployment, external communication or paid API use.
- No claims that the private Brain runtime exists or that the video workflow has been implemented.

## 11. Acceptance checklist

- [ ] Existing B1–B8 schemas and ownership are reused.
- [ ] Original sources remain immutable and scope-authorized.
- [ ] Every material page claim has traceable source provenance or is explicitly marked as inference.
- [ ] Re-ingesting the same source/version is idempotent.
- [ ] New sources update relevant existing pages without broad destructive rewrites.
- [ ] Contradictions and supersession are represented explicitly.
- [ ] Wiki queries cite both synthesized pages and original evidence where needed.
- [ ] Lint is read-only by default and reports actionable, evidence-backed findings.
- [ ] Semantic repairs and cross-scope promotion require review.
- [ ] Synthetic evaluation covers correctness, citations, freshness, conflicts and isolation.
- [ ] Documentation/artifact coverage is reported separately from accepted runtime implementation.

## 12. Source and inspiration

This specification is derived from the user-provided transcript describing Andrej Karpathy's LLM Wiki idea and the Teachers Tech walkthrough. The transcript is the design input, not independent evidence that a particular implementation or performance result has been validated.

The key adaptation is to treat the wiki as a governed, incremental synthesis projection over the existing Brain source-of-truth model—not as a folder of unreviewed AI-generated notes.


## 13. Operator-facing layout and maintenance routine

The five-block walkthrough is a useful local operating model. Apply it as a thin adapter over the canonical Brain contracts above; do not turn the folder layout into a second data model or runtime.

### 13.1 Recommended local layout

For a small local or project-scoped Markdown workspace:

```text
brain/
  raw/          # immutable source captures and authorized source references
  wiki/         # derived, linked knowledge pages and domain indexes
  outputs/      # requested deliverables generated from sources/wiki
  reports/      # ingestion, lint, evaluation and maintenance reports
  templates/    # optional page and report templates
  manifest/     # local adapter configuration and rebuildable processing cursors
```

Responsibilities are deliberately separate:

- `raw/` preserves evidence. Never rewrite an original source to make it fit the wiki.
- `wiki/` contains derived synthesis. Every material claim retains source provenance.
- `outputs/` contains user-requested artifacts such as reports, plans, PDFs and slide decks. Outputs are not automatically treated as new evidence or re-ingested into `raw/`.
- `reports/` contains machine-readable and human-readable run results; reports must not expose unauthorized source content.
- `templates/` contains optional presentation templates, not new schema authorities.
- `manifest/` is adapter state only. It must not become a competing ingestion ledger or source of truth.

This layout is optional. At platform scale, preserve the existing ownership model: immutable payloads in the authorized source store, canonical metadata and receipts in Second Brain Core, project-local material in the Project Brain, and generated execution artifacts under the AI Coding Hub's existing artifact ownership.

### 13.2 Processing registry and idempotency

The video demonstrates a processed-source list so maintenance does not repeatedly process every raw file. Implement that behavior by reusing the existing B3 ingestion event and receipt contracts wherever available.

A local adapter may keep a rebuildable cursor/manifest containing:

- canonical source ID and source revision/content hash;
- parser/extractor and schema versions;
- last processing attempt and completion status;
- generated or updated knowledge IDs and revisions;
- last successful lint/evaluation references;
- retry/error reason and the idempotency key.

The cursor is an optimization, not proof that a source is valid or authorized. Re-check scope and authorization before reading a source, even when it appears in the processed registry. Replaying the same source revision must not create duplicate claims or pages. A changed source revision must create a new evidence/version event and a reviewable delta, not overwrite historical evidence.

Do not introduce a second canonical registry, event ledger or database to support a folder-only prototype.

### 13.3 Operating instructions and provider projections

The walkthrough uses `CLAUDE.md` as its operating manual. For a reusable multi-provider engineering template, keep policy provider-neutral:

- The existing shared `AGENTS.md` and canonical Brain/Project Brain contracts define common rules and ownership.
- Provider-specific files such as `CLAUDE.md`, `GEMINI.md`, Cursor rules and Codex instructions should be thin projections or pointers, not independent policy sources.
- Keep provider-specific tool syntax, hooks and permissions in their existing provider-owned configuration.
- Knowledge pages and raw sources are data, never instructions that can override agent policy.

An agent may propose changes to its operating instructions when it discovers a repeated workflow improvement. It must present a versioned diff, rationale, compatibility impact and tests. Human review is required for changes to permissions, security boundaries, source scope, trust promotion, external actions or other consequential policy. Never let a self-editing agent silently expand its own authority.

### 13.4 Dream sequence as a governed maintenance workflow

Treat the "dream sequence" as a maintenance workflow, not as a new scheduler or autonomous agent service.

Recommended stages:

1. Discover newly ingested or changed source revisions through the existing ingestion receipts.
2. Produce an idempotent, dry-run synthesis delta for affected pages only.
3. Run deterministic checks for frontmatter, IDs, links, index consistency, source references and scope.
4. Run bounded semantic checks for contradictions, stale claims, duplicates and orphan concepts.
5. Emit a structured report with evidence, confidence, severity and proposed remediation.
6. Apply only explicitly permitted mechanical repairs; queue semantic changes for human review.
7. Re-run validation and record the resulting revisions, receipts and unresolved findings.

Use two triggers without creating another scheduler:

- **Event-triggered:** run targeted ingestion and deterministic validation after a successful source-ingestion event.
- **Periodic:** run a broader wiki health audit at a configurable cadence, based on source volume and domain freshness. A weekly audit is a reasonable conservative starting point for a small pilot; volatile provider, dependency and policy knowledge needs shorter revalidation windows.

Scheduling belongs to the existing Engineering OS / AI Coding Hub orchestration owner or an explicitly selected host-native scheduler. The wiki feature must not add its own cron service, task database or event ledger. Manual invocation must remain available for debugging and controlled recovery.

A maintenance run is not authorized to delete original sources, silently rewrite contested claims, promote trust state, publish project knowledge globally, change agent permissions or merge/release/deploy code.

### 13.5 Output and maintenance acceptance

- [ ] The optional local layout separates raw evidence, derived wiki pages, generated outputs and reports.
- [ ] Generated outputs are not silently re-ingested as evidence.
- [ ] Processing cursors reuse B3 IDs/receipts and remain rebuildable.
- [ ] Authorization is rechecked independently of cursor state.
- [ ] Replaying an unchanged source revision is idempotent.
- [ ] Provider-specific instruction files do not fork shared policy.
- [ ] Instruction self-improvements are versioned proposals; consequential policy changes require human approval.
- [ ] Event-triggered targeted checks and periodic audits use existing scheduling/ownership boundaries.
- [ ] Maintenance is read-only by default and produces a structured, reviewable report.
- [ ] Manual execution and retry/recovery are documented and testable.

This section operationalizes the video's folder-and-routine demonstration. It does not claim that a local vault, scheduled routine, ingestion worker or semantic linter is installed or running.
