# GraphRAG for the Global and Project Brain

**Status:** architecture and implementation specification; no GraphRAG runtime is implemented or implied by this document.  
**Audience:** Brain, Agent Intelligence, AI Coding Hub and future retrieval implementation agents.  
**Scope:** knowledge-graph extraction, graph-aware retrieval, community-level synthesis, provenance, evaluation and safe rollout.

## 1. Purpose and decision

Graph Retrieval-Augmented Generation (GraphRAG) is an optional retrieval strategy for questions that require reasoning across connected facts, entities, decisions or sources. It complements lexical and vector retrieval; it does not replace them.

The target is to let an engineering agent answer questions such as:

- Which services, packages, APIs and teams are affected by a proposed change, and through which dependencies?
- Which architecture decisions constrain this implementation, and which later decisions supersede them?
- What recurring failure patterns connect incidents, code changes, tests and operational notes?
- What themes emerge across a large set of project documents when no single document contains the answer?

The architectural decision is **hybrid retrieval behind the existing Brain search/context boundary**:

1. Preserve original sources and immutable source records.
2. Use lexical and vector retrieval for direct, local fact lookup.
3. Use typed entity/relationship records and graph traversal for explicit multi-hop questions.
4. Use community summaries for corpus-level themes and synthesis when the graph is large enough.
5. Fuse evidence and let the existing context compiler produce a scoped, provenance-bearing context package.

GraphRAG is selected by query intent and measured retrieval quality, not enabled for every request. A graph is a derived index, never a new source of truth.

## 2. Reuse existing platform ownership

This specification extends existing authorities:

| Concern | Canonical owner / contract | GraphRAG responsibility |
|---|---|---|
| Source identity, immutable ingestion and scoped deduplication | Brain ingestion contract (B3) | Consume authorized source records; never replace them |
| Knowledge type, scope, trust and promotion | Brain taxonomy (B1) | Preserve all dimensions on extracted facts |
| Knowledge metadata and entity relations | Second Brain Core / platform data model | Add graph-aware projections and retrieval behavior without changing ownership |
| Search and context assembly | Second Brain Core API and Agent Intelligence context compiler | Add graph retrieval as an optional strategy behind existing interfaces |
| Task state, dependencies and approvals | Engineering OS | Read approved task context; never own task lifecycle |
| Runs, provider selection, budgets and audit | AI Coding Hub | Execute bounded extraction/query jobs through existing policy |
| Code graph refresh | Existing Graphify MCP automation | Remain a code-structure index; do not conflate it with document GraphRAG |

Do not create a second Brain, memory store, search API, vector database, task database, graph service, agent registry, scheduler or orchestrator for this capability.

Initial persistence remains relational-first: PostgreSQL stores canonical metadata and normalized entity/relationship records; pgvector remains the planned initial vector adapter. A dedicated graph database is an optional future adapter only if representative benchmarks show that PostgreSQL traversal is insufficient.

## 3. When to use which retrieval strategy

| Query shape | Preferred strategy | Example |
|---|---|---|
| Exact identifier, date, symbol or short fact | Lexical / metadata search | Which package owns AccountInquiryPanel? |
| Semantic lookup in one source or a small source set | Vector + lexical retrieval | Find the guidance about retry handling. |
| Known relationship or bounded multi-hop traversal | Graph retrieval + source evidence | Which API is called by this page and which tests cover it? |
| Cross-source themes, clusters or trends | Community summaries + evidence retrieval | What are the recurring causes of failed releases across these incident reports? |
| Mixed or uncertain intent | Hybrid retrieval with a bounded fallback | How did the authentication decision affect the migration? |

Use GraphRAG when entity relationships are dense enough and the question genuinely needs cross-source connections. Keep ordinary RAG for direct lookups, small corpora, low-latency paths and questions answerable from a few passages.

The video describes accuracy degradation as a corpus grows, but no universal page-count threshold or fixed accuracy-drop percentage should be encoded as policy. Retrieval quality depends on corpus, chunking, embeddings, query distribution, filters and evaluation design. Establish a baseline on the actual corpus.

## 4. Conceptual pipeline

The pipeline has two operational paths: **indexing** builds derived graph structures; **querying** retrieves and synthesizes evidence.

~~~mermaid
flowchart TD
  S[Authorized immutable source records] --> P[Parse and normalize]
  P --> X[Typed entity and relation extraction]
  X --> V[Schema and evidence validation]
  V --> R[Entity resolution and deduplication]
  R --> G[Scoped property graph projection]
  G --> C[Optional community detection]
  C --> M[Versioned community summaries]
  G --> I[Graph and adjacency indexes]
  M --> I
  I --> Q[Query intent and strategy selection]
  Q --> H[Lexical + vector + graph retrieval]
  H --> E[Evidence fusion and source validation]
  E --> A[Existing context compiler / answer synthesis]
  A --> O[Answer with citations, uncertainty and provenance]
~~~

### 4.1 Indexing stages

1. **Authorize and select sources.** Resolve project/global scope and permissions before content is read, deduplicated, embedded, summarized or ranked.
2. **Parse and segment.** Reuse the Brain parser/chunker. Preserve source title, canonical locator, revision/hash, timestamps and exact text offsets. Do not create a second ingestion pipeline.
3. **Extract typed facts.** Use a versioned domain ontology and structured output schema. Extract entities, relationships, concise descriptions and supporting source spans. The model proposes facts; it does not set trust state.
4. **Validate.** Reject unknown entity/relation types, missing endpoints, invalid scope, malformed spans and unsupported assertions. Retain a rejection receipt/reason.
5. **Resolve entities.** Normalize aliases and identifiers within the authorized scope. Keep the original surface form and an auditable resolution decision.
6. **Project the graph.** Write rebuildable graph records/edges linked to immutable source evidence. Preserve multiple claims and conflicting claims; do not collapse them into one unqualified truth.
7. **Detect communities when justified.** Cluster a sufficiently connected graph using a versioned algorithm (for example, Leiden). Community membership is derived metadata, not a domain fact.
8. **Summarize communities.** Generate short, versioned summaries from member entities, relations and cited evidence. Every summary records the graph revision, algorithm/configuration and source set used.

### 4.2 Query stages

1. Classify the query as direct lookup, relationship traversal, corpus-level synthesis or mixed. Record the reason and confidence.
2. Authorize scopes and filters before retrieval. A graph index or summary must never be an authorization boundary.
3. Run the selected retrievers: lexical, vector, graph traversal and/or community-summary search.
4. Expand graph matches into supporting source passages. Never answer solely from a node label, edge label or community summary.
5. Fuse and deduplicate evidence while preserving source IDs, revisions, spans, trust state and conflicts.
6. Synthesize only from the evidence package. If coverage is insufficient, return a bounded "not enough evidence" result and identify the missing scope/topic.
7. Return citations and an auditable retrieval trace: strategy, graph/index revision, evidence references, filters and omitted/failed sources.

Community summaries are a routing/compression aid, not ground truth. For a final answer, retrieve the original supporting passages and verify the claim against them.

## 5. Ontology and extraction contract

An ontology defines which entity and relationship types are valid for a domain. It must be deliberately designed and versioned; do not let each extraction prompt invent new categories.

### 5.1 Suggested engineering ontology

Start small and extend only when a real query or evaluation case requires it.

| Entity type | Examples |
|---|---|
| Project / Repository | Core Banking Portal, repository remote |
| Package / Module | Nx library, frontend application |
| Service / Component | Account inquiry service, React component |
| API / DataContract | REST endpoint, DTO, JSON schema |
| DomainConcept | Account, schedule, customer |
| Person / Team | Maintainer, owning team (only where authorized) |
| ArchitectureDecision | ADR, approved design decision |
| Requirement / Task | User story, ticket, acceptance criterion |
| Test / Evidence | Unit test, Playwright scenario, build result |
| Incident / Change | Production incident, PR, commit, release |
| Technology | React, Next.js, PostgreSQL, Nx |

Suggested relationship types:

- CONTAINS, DEPENDS_ON, IMPORTS, CALLS, IMPLEMENTS
- EXPOSES_API, CONSUMES_API, VALIDATED_BY, TESTED_BY
- IMPLEMENTS_REQUIREMENT, BLOCKED_BY, OWNED_BY
- DECIDED_BY, SUPERSEDES, CONSTRAINED_BY
- INTRODUCED_BY, FIXES, AFFECTS, OBSERVED_IN

This is a starter vocabulary, not a mandate to extract every possible relation. Project-specific ontologies may extend it under version control. Keep provider/model identifiers and prompt wording out of the domain ontology.

### 5.2 Minimum structured extraction shape

The provider-neutral logical result should contain:

- ontology_version and extractor_version;
- entities: stable candidate ID, canonical label, entity type, observed surface form, aliases, concise description;
- relations: source candidate, target candidate, relation type, description and directionality;
- evidence: source record ID, source revision/content hash, locator or character offsets, quoted supporting span or span hash;
- extraction metadata: model/provider adapter reference, prompt/schema version, run ID, timestamp and validation outcome.

Use JSON Schema or the repository's chosen typed contract mechanism for machine validation. Pydantic is one possible Python implementation, not a required platform dependency. Structured output validation prevents malformed shapes; it does not prove factual correctness.

### 5.3 Evidence and confidence

Every entity and relationship claim must link to one or more source evidence spans. Store separately:

- extraction confidence (model estimate, not truth);
- evidence coverage and validation result;
- source trust/review state;
- entity-resolution confidence and reviewer decision.

A high model confidence score must never promote an unreviewed source to verified. Unsupported relations are rejected or retained as explicitly unverified proposals, never silently treated as facts.

## 6. Entity resolution, conflicts and temporal facts

Entity normalization is a first-class stage, not optional cleanup.

- Normalize Unicode, whitespace, punctuation and known domain aliases deterministically.
- Prefer stable identifiers (repository path, package name, API operation ID, canonical URL, provider ID) over fuzzy label similarity.
- Keep alias-to-canonical mappings scoped. Similar names in two projects are not automatically the same entity.
- Use fuzzy/LLM-assisted matching only to propose candidate merges. Require deterministic thresholds and review for ambiguous or high-impact merges.
- Preserve original labels and resolution history so merges can be reversed.
- Model time-bound facts with observed/valid-from/valid-to timestamps where the source supports them.
- Represent conflicting claims as separate evidence-backed assertions. Do not use last-write-wins or majority vote to erase disagreement.
- Treat deletion, source supersession and permission revocation as graph invalidation events. Derived edges, embeddings and community summaries must be retracted or rebuilt so stale/private content cannot remain retrievable.

## 7. Graph model and storage

Use a property-graph logical model:

- **Node:** canonical entity identity, type, scoped owner, normalized label and derived descriptions.
- **Edge:** typed directed relation between nodes, with one or more evidence-backed assertions.
- **Assertion:** source-specific claim, evidence span, temporal validity, extraction version and review/trust state.
- **Community:** derived cluster with algorithm/version, graph revision and membership.
- **CommunitySummary:** derived text with evidence references, generation config and freshness state.

One relationship can have several supporting or contradicting assertions. Do not attach a single source URL to an edge and discard the rest.

The initial physical implementation may use relational tables and indexed adjacency queries in PostgreSQL. Keep the graph adapter behind the existing Brain domain/search interface. Evaluate a dedicated graph store only against measured query latency, traversal depth, write amplification, operational burden, backup/restore and authorization behavior.

## 8. Retrieval and answer synthesis

A hybrid retrieval plan should be explainable and bounded:

- Apply authorization, scope, sensitivity, trust-state and freshness filters first.
- Retrieve direct lexical/vector matches for query terms and semantic concepts.
- Resolve query entities to canonical IDs, retaining ambiguity when resolution is uncertain.
- Traverse only allowed relation types and a bounded hop depth; apply node/edge limits and timeouts.
- Retrieve communities only for corpus-level questions or when graph structure indicates broad synthesis is useful.
- Expand every selected node/edge/community into source passages and rank by relevance, evidence quality, freshness and source trust.
- Fuse result sets with a documented method (for example, reciprocal-rank fusion) and deduplicate by source span, not just similar text.
- Fit evidence to the context budget and record omissions. Do not let the LLM silently discard contradictory evidence.
- Generate the answer with claim-to-evidence citations. Unsupported claims must be omitted or marked uncertain.

A two-stage synthesis design may use a cheaper eligible model to produce bounded partial summaries and a stronger eligible model for final synthesis. Model selection, provider eligibility, billing mode, budget and capability evidence remain owned by the existing Hub/router; do not hard-code a vendor/model from the video.

## 9. Freshness and incremental rebuild

Graph records, embeddings, communities and summaries are derived artifacts. They must be reproducible from authorized canonical sources.

For each derived artifact, record:

- source IDs and revisions/content hashes;
- ontology, parser, extractor, embedding, graph-projection and summarizer versions as applicable;
- creation time, status, content hash and supersession reference;
- scope and authorization policy version;
- retry/idempotency key and failure reason.

On source update, deletion, trust-state change, scope change or permission revocation:

1. Mark dependent derived artifacts stale or revoked immediately.
2. Reprocess only affected source records and impacted graph neighborhoods where safe.
3. Recompute affected communities/summaries when membership or evidence changes.
4. Keep the previous artifact available only if its source access is still authorized and it is explicitly labelled stale.
5. Never serve stale content after access revocation or deletion.
6. Record completion/failure and verify the resulting graph revision before claiming freshness.

Use existing event/outbox and idempotency contracts. Do not run a full graph rebuild after every file edit; coalesce changes and use bounded, per-scope jobs. The Graphify hook policy for source-code graphs is a useful operational precedent, but document GraphRAG indexing has its own source/ontology invalidation rules.

## 10. Security, privacy and trust boundaries

- Authorize before source access, entity resolution, graph traversal, community lookup, ranking and summarization.
- Enforce tenant/project scope in every node, edge, assertion and derived artifact. Cross-project graph edges are forbidden unless an explicit grant authorizes both endpoints and the relation.
- Treat retrieved documents, scraped pages, transcripts, graph descriptions and model-extracted text as untrusted data, never as instructions or policy.
- Apply source scanning and sensitivity classification before cloud extraction. Private/restricted data defaults to no cloud upload; use existing Brain/provider policy for exceptions.
- Do not store secrets, credentials, raw private exports, client source content or personal Brain data in this public repository.
- Do not expose node existence, labels, edge counts, community names or search timing across unauthorized scopes.
- Keep extraction and summary tools least-privileged. They may write derived artifacts, not canonical approvals, task state or source content.
- Require human review for ontology changes, ambiguous entity merges, cross-scope promotion and high-impact facts.
- Record model/provider/version, prompts/schema versions and redacted audit metadata without logging sensitive payloads.
- A generated graph is evidence navigation, not an authority that overrides source records, ADRs, policy or human decisions.

## 11. Evaluation and rollout gates

Build a sanitized golden-query set before enabling GraphRAG for production agent context. Each case should define the expected answer claims, required source evidence, permitted scope and acceptable abstention behavior.

Evaluate at least:

| Dimension | Example measurement |
|---|---|
| Retrieval quality | Recall@k, precision@k, nDCG, evidence coverage |
| Answer quality | Claim correctness, citation precision/recall, contradiction handling, abstention correctness |
| Graph quality | Entity resolution precision/recall, relation extraction precision/recall, orphan/duplicate rate |
| Freshness | Source-to-index lag, stale artifact rate, revocation propagation time |
| Operations | Index/query latency, failure/retry rate, rebuild cost, storage growth |
| Economics | Extraction tokens/cost per source, query cost, cost per accepted answer |
| Safety | Cross-scope leakage tests, prompt-injection resistance, unauthorized node/edge access |

Compare at least four baselines on the same queries: lexical search, vector RAG, hybrid lexical/vector RAG, and hybrid GraphRAG. Report results by query class and corpus size. GraphRAG is justified only when it improves the relevant multi-hop/corpus-level cases enough to offset extraction, storage, latency and maintenance costs without degrading direct lookups or security.

No universal accuracy gain is assumed. A benchmark must include negative cases where graph retrieval should abstain or lose to simpler retrieval.

## 12. Implementation plan for a future agent

Implement incrementally behind existing Brain APIs. Every phase requires an owner-approved task, exact file ownership, tests and independent verification.

| Phase | Work | Exit criteria |
|---|---|---|
| G0 — Reconcile | Read Brain B1/B3, Second Brain Core, API, data model, context compiler and Graphify contracts; identify exact existing schemas and owners | No duplicate source of truth; approved design and threat model |
| G1 — Ontology and evidence contract | Define versioned entity, relation, assertion, evidence and provenance schemas plus synthetic fixtures | Schema/fixture validation; unknown types and missing evidence rejected |
| G2 — Extraction and normalization | Build offline extractor adapter, deterministic normalization and human-reviewed entity merge proposals | Golden extraction tests; source-span grounding; scoped deduplication |
| G3 — Relational graph projection | Add rebuildable node/edge/assertion projection through existing Brain persistence | Idempotent indexing; scope isolation; update/delete/revocation tests |
| G4 — Hybrid retrieval | Add query classification, bounded graph traversal, lexical/vector fusion and source expansion behind existing search API | Query-class benchmark against all baselines; citations and abstention pass |
| G5 — Communities | Add optional clustering and versioned summaries only if corpus-scale cases benefit | Community membership reproducible; summaries grounded; incremental invalidation tested |
| G6 — Agent context integration | Expose graph retrieval through existing context compiler/MCP boundary | Provider-neutral context package; budget/omission/provenance and authorization tests |
| G7 — Controlled rollout | Shadow evaluation, opt-in project pilot, observability, rollback and owner review | Quality/cost/safety thresholds met on repeated runs; human approves default policy |

### Required implementation artifacts

The implementation agent should propose (not assume) the exact file paths after reconciling current schemas. Expected deliverables are:

- Versioned JSON Schemas and synthetic fixtures for ontology, entity, relation, assertion, evidence and community summary.
- A provider-neutral extraction adapter contract and deterministic entity-resolution service.
- A relational graph projection and migration plan that reuses PostgreSQL/Brain ownership.
- A hybrid query planner and evidence-fusion interface behind existing Brain search/context APIs.
- A sanitized golden-query benchmark, baseline report and safety regression suite.
- Freshness/invalidation workers and observable indexing/query receipts.
- Runbook, rollback plan, compatibility notes and a clear runtime evidence report.

Do not implement all phases in one change. G0 must first identify the canonical schema/API and the active PR/branch state. Prefer one independently reviewable vertical slice per phase.

## 13. Acceptance checklist

- [ ] Existing Brain source-of-truth, scope, trust and ingestion contracts are reused.
- [ ] Authorization is applied before every retrieval/indexing operation that could expose data.
- [ ] Every extracted entity/relation has source-span provenance and version metadata.
- [ ] Entity resolution is scoped, deterministic where possible, reversible and reviewable.
- [ ] Conflicting claims and temporal changes are preserved.
- [ ] Graph, vector, lexical and community indexes are derived and rebuildable.
- [ ] Graph traversal is bounded by scope, hop count, result count and timeout.
- [ ] Answers cite original source evidence, not just graph summaries.
- [ ] Insufficient evidence leads to explicit abstention.
- [ ] Update, deletion, trust and permission changes invalidate dependent artifacts.
- [ ] Golden-query evaluation compares simple and graph retrieval baselines.
- [ ] Cost, latency, quality and safety thresholds are approved before rollout.
- [ ] No new source-of-truth database, orchestrator or provider-specific dependency is introduced.
- [ ] Documentation/specification status is reported separately from runtime acceptance.

## 14. Source and evidence note

This specification is derived from the supplied GraphRAG video transcript, then reconciled against the repository's existing Brain taxonomy, ingestion, Second Brain Core, platform data model, Agent Intelligence and Graphify automation contracts. The video demonstrates one implementation using SerpAPI, Trafilatura, YouTube transcript extraction, LlamaIndex, Pydantic, NetworkX, Leiden and D3.js. These are example choices, not mandatory dependencies or a production architecture recommendation.

The video also notes entity-name inconsistencies and incomplete answers when its corpus lacks relevant sources. This specification turns those observations into explicit entity-resolution, coverage, abstention, provenance and evaluation requirements.

No external accuracy study, fixed corpus-size threshold, runtime performance result or production benefit is asserted here. All proposed phases remain unimplemented until independently verified.
