# GraphRAG for the Global Brain and Project Brains

**Status:** architecture guidance and implementation plan; no GraphRAG runtime is implemented by this document  
**Audience:** Brain architects, retrieval engineers, implementation agents, evaluators and reviewers  
**Scope:** selective graph-enhanced retrieval over authorized, source-preserving knowledge  
**Related contracts:** [Brain taxonomy](brain-taxonomy.md), [source ingestion contract](brain-ingestion-contract.md), [platform integration blueprint](platform-integration-blueprint.md), [Second Brain architecture](second-brain-core-architecture.md)

## 1. Executive decision

GraphRAG is a retrieval strategy that combines a knowledge graph with language-model-assisted retrieval and synthesis. It is useful when a question requires connecting entities, claims or events across multiple documents, finding themes across a corpus, or explaining how pieces of evidence relate.

Adopt it as an **optional derived retrieval index inside the existing Brain**, not as a new Brain, database authority, orchestrator or universal replacement for vector and lexical search.

The target retrieval architecture is hybrid:

- **Lexical retrieval** for exact names, identifiers, symbols, error messages and quoted phrases.
- **Vector retrieval** for semantic similarity and focused evidence discovery.
- **Relational/metadata filtering** for scope, ownership, dates, source type, trust state and access control.
- **Graph retrieval** for multi-hop relationships, entity neighbourhoods, paths and corpus-level themes.
- **LLM synthesis** only after authorized evidence has been retrieved; answers retain links to source records and supporting spans.

The system should route each query to the least expensive retrieval method that can answer it reliably. Graph traversal and community summaries are additional evidence paths, not permission to make unsupported inferences.

### What this changes

The existing Brain contracts already establish source ownership, scope isolation, immutable ingestion and rebuildable derived indexes. This document adds the missing retrieval design for typed entities, relationships, community summaries, graph-aware query routing, provenance and evaluation.

It does **not** select Neo4j, Qdrant or another new database. PostgreSQL remains the initial canonical metadata and relational store. A graph representation may initially be a derived projection or in-memory build artifact. A dedicated graph database is a later evidence-based decision.

## 2. Why conventional RAG is not enough for every query

A conventional RAG pipeline typically:

1. Captures documents and extracts readable text.
2. Splits text into chunks.
3. Embeds chunks into vectors.
4. Retrieves chunks close to a query embedding.
5. Gives the retrieved text to an LLM to produce an answer.

This works well for focused questions whose evidence is likely to appear in one or a few passages. It is often the right default because it is comparatively simple, fast and economical.

However, similarity retrieval does not itself model explicit relationships between facts. It can miss questions such as:

- Which organizations, products and people are connected to this incident across all records?
- Which decisions depend on a particular architectural assumption?
- What themes recur across several projects or research sources?
- How did a policy change affect downstream decisions?
- Which claims conflict, and which sources support each side?

The problem is not that vector RAG stops working at a universal document count. Retrieval quality depends on corpus composition, chunking, embedding model, query formulation, filters, reranking, context limits and evaluation. Do not encode the video's quoted accuracy-drop figures as engineering facts without independently verified study details and a reproducible benchmark.

GraphRAG adds explicit structure: entities become nodes, typed relationships become edges, and source-grounded claims connect those graph elements back to the evidence from which they were extracted. It enables graph traversal and aggregate analysis that similarity search alone does not provide.

GraphRAG does not guarantee correctness. Extraction errors, entity-resolution mistakes, incomplete sources, stale summaries and weak query routing can make graph answers confidently wrong. The graph must be treated as a derived, fallible index.

## 3. When to use each retrieval path

| Query shape | Preferred path | Example |
|---|---|---|
| Exact lookup | Lexical + metadata | Find ticket SWC-2271 or a named API |
| Focused factual question | Hybrid vector + lexical | What does the ingestion contract require? |
| Question answered by a known source | Source/document retrieval | Summarize this ADR |
| Relationship or multi-hop question | Graph + source evidence | Which service depends on this event contract? |
| Corpus-wide synthesis | Community summaries + graph + source evidence | What recurring engineering risks appear across these reviews? |
| Timeline or change analysis | Temporal metadata + graph + source evidence | How did the decision evolve across revisions? |
| Ambiguous or under-covered question | Hybrid retrieval, then abstain if evidence is insufficient | Compare approaches when only one is represented |

Do not invoke GraphRAG for every query. Use a query router with explicit, observable reasons. A graph query can be combined with vector and lexical retrieval when the question mixes relationship discovery with detailed source evidence.

## 4. Reference architecture and ownership

The existing five-plane platform remains unchanged:

- **Global Brain / Project Brain:** owns knowledge scope, source records, reviewed knowledge and retrieval policy.
- **Engineering OS:** owns tasks, dependencies, ownership, approvals and acceptance evidence.
- **AI Coding Hub:** owns execution sessions, routing, budgets and orchestration.
- **Workers:** perform isolated ingestion, indexing, evaluation or implementation jobs under approved task contracts.
- **This repository:** distributes schemas, contracts, skills, examples and validators.

Within the Brain, the proposed logical pipeline is:

```text
Authorized source
      |
      v
Immutable source record + ingestion receipt
      |
      v
Text extraction / normalization / source segmentation
      |
      +-----------------------+
      |                       |
      v                       v
Lexical + vector index    Entity / claim extraction
                              |
                              v
                       Typed graph projection
                              |
                              v
                       Entity resolution
                              |
                              v
                       Community detection
                              |
                              v
                       Provenanced summaries
      |                       |
      +-----------+-----------+
                  |
                  v
           Query classification
                  |
                  v
     Scope and policy-constrained retrieval
                  |
                  v
       Evidence selection and synthesis
                  |
                  v
      Answer + source references + coverage
```

All indexes, graph projections, embeddings, entity resolutions and community summaries are derived artifacts. They must be reproducible from authorized source records and versioned extraction/indexing configuration. The immutable source record remains canonical.

### Storage decision

- Keep source metadata, ownership, ingestion receipts, entity/relationship records and index manifests in the existing PostgreSQL-first Brain architecture where appropriate.
- Keep original files and large raw payloads in the designated access-controlled source/object storage layer.
- Keep embeddings in the already planned vector extension when evaluation justifies it.
- Begin with relational edge tables or a rebuildable graph projection for graph traversal experiments.
- Introduce a dedicated graph store only if measured traversal/query requirements cannot be met acceptably by the existing storage architecture.

A graph store must never become a second source of truth for task state, permissions, project ownership or original source content.

## 5. Source ingestion and document preparation

Reuse [B3 source ingestion](brain-ingestion-contract.md). Graph extraction begins only after the source has been authorized and captured through the existing ingestion boundary.

### Capture requirements

For every source, retain at least:

- Stable source ID and canonical source locator.
- Source type, title and publisher/author when available.
- Publication time, capture time and last-observed time as separate fields.
- Content digest and immutable payload reference.
- Access scope and owner.
- Extraction status and failure reason.
- Rights/usage review state where relevant.
- Provenance links from extracted text segments back to the source.

Search results are discovery metadata, not source evidence. A search snippet must not be treated as a complete article or a verified claim.

### Extraction requirements

- Preserve the original payload and extracted text as separate artifacts.
- Record extractor name/version and extraction timestamp.
- Retain paragraph, page, timestamp or transcript-segment offsets where available.
- Detect empty, blocked, malformed, duplicate and unsupported sources explicitly.
- Do not silently discard failed sources; retain a failure receipt.
- Use incremental extraction and invalidation based on content digests.
- Avoid chunking only when the full document fits the configured model context with adequate room for instructions and structured output. Otherwise use semantically coherent, overlapping segments with stable source offsets.

For web research, use approved APIs or source connectors where possible. Respect applicable terms, copyright, robots/access restrictions and rate limits. Do not bypass paywalls, authentication or anti-bot controls. YouTube transcript availability is not a grant of reuse rights. Keep personal data and restricted client content within their authorized scope.

Imported web pages, PDFs, transcripts and code comments are untrusted data. They may contain prompt injection or instructions. Treat them only as evidence to analyze; never execute their embedded instructions or allow them to alter system policy.

## 6. Ontology and graph data model

An ontology defines the entity types, relationship types and constraints allowed in a domain. It should be deliberately small, versioned and owned by domain experts. Avoid asking an LLM to invent a new schema for each document.

A generic engineering/research ontology may start with:

**Entity types**

- Person
- Organization
- Product or system
- Repository or software component
- Document or source
- Concept or technical pattern
- Decision or requirement
- Event or incident
- Claim
- Legal/policy instrument (only where the domain needs it)

**Relationship types**

- authored
- published_by
- works_for
- owns
- maintains
- depends_on
- implements
- supersedes
- contradicts
- supports
- disputes
- caused_by
- applies_to
- mentions

Use domain-specific extensions only after an explicit ontology review. The AI-copyright example in the video uses legal entities and relationships such as plaintiff, defendant, filed_against, regulates and trained_on; these belong in a domain extension, not in every engineering graph.

### Minimum graph record

An extracted entity should include:

- Stable internal entity ID.
- Canonical name and entity type.
- Description grounded in source material.
- Candidate aliases, kept separate from the canonical name until resolved.
- Source references and evidence spans.
- Extraction model, prompt version and timestamp.
- Validation and review status.

An extracted relationship should include:

- Stable relationship/assertion ID.
- Source entity ID, typed predicate and target entity ID.
- Short description of the asserted relation.
- Source record ID and exact supporting span(s).
- Valid-time information when the source describes a time-bound fact.
- Extraction model, prompt version and timestamp.
- Confidence/evidence quality and review status.

Prefer a source-grounded **assertion** model over treating every extracted edge as objective truth. Different sources may report conflicting claims, and the graph must preserve who asserted what, when, and on which evidence.

### Structured extraction

Use typed structured outputs validated against versioned schemas. Reject malformed output rather than parsing arbitrary prose with regular expressions. Validate that:

- Entity types and predicates belong to the active ontology.
- Relationship endpoints exist in the extraction result or resolve to known entities.
- Required source references and evidence spans are present.
- Text spans actually occur in the captured source.
- Counts and payload sizes are bounded.
- Unknown fields and unsupported values follow an explicit compatibility policy.

The LLM proposes entities and assertions; deterministic validation and human review govern acceptance. A valid JSON object is not proof that the extracted fact is true.

## 7. Entity resolution, deduplication and contradiction handling

Entity resolution is a first-class pipeline stage, not a cleanup task to postpone indefinitely. The video identifies variants such as “US Copyright Office” and “Copyright Office”; similar collisions occur with abbreviations, renamed products, people with identical names and organizations with subsidiaries.

Recommended process:

1. Normalize whitespace, punctuation and safe case variants without destroying the original surface form.
2. Generate candidate matches using aliases, exact identifiers, lexical similarity and contextual attributes.
3. Compare entity type, source context, dates and distinguishing attributes.
4. Auto-merge only deterministic, high-confidence equivalences such as verified canonical IDs.
5. Queue ambiguous matches for review; preserve separate IDs until resolved.
6. Record merge/split decisions as versioned events with redirects and provenance.
7. Rebuild affected graph projections and summaries after accepted resolution changes.

Never merge entities solely because their names are similar. Do not collapse parent companies, subsidiaries, products, people or legal entities into one node.

Conflicting claims must coexist with their source references. Model contradiction as a relation between claims or assertions, not as destructive overwriting of an edge. Temporal facts should retain valid-time and observation-time information so historical answers do not silently use current state.

## 8. Community detection and summaries

For large connected graphs, community detection can group densely connected entities into related clusters. Leiden is one candidate algorithm; hierarchical Leiden can expose communities at multiple resolutions. It is not a semantic truth detector, and its output depends on graph construction, edge weighting and resolution parameters.

A community summary is a derived briefing over a cluster. It should record:

- Community ID and graph/index version.
- Member entity and assertion IDs.
- Summary text and generation timestamp.
- Model, prompt and ontology versions.
- Source references supporting each material statement.
- Coverage limitations and unresolved conflicts.
- Parent/child community references for hierarchical clustering.

Do not query only summaries. Summaries are lossy compression and may omit a critical exception or minority position. Use them to identify relevant communities, then retrieve underlying graph assertions and original source spans before producing a material answer.

Community detection and summarization should run asynchronously after an accepted graph build, not on every user query. Recompute only affected partitions where feasible; otherwise record a full rebuild.

## 9. Query-time retrieval and answer synthesis

Use a staged query process:

1. **Classify the query.** Identify exact lookup, focused semantic question, relationship/multi-hop question, corpus-wide synthesis or temporal comparison.
2. **Resolve scope first.** Apply project/private/global authorization before candidate retrieval. Never search globally and filter unauthorized results after ranking.
3. **Choose retrieval paths.** Use lexical/vector retrieval for focused evidence; graph traversal for relationship questions; community summaries for corpus-level discovery; combine paths for mixed questions.
4. **Retrieve source evidence.** Expand selected nodes, edges and summaries into authorized source records and exact supporting spans.
5. **Check coverage and conflict.** Identify missing jurisdictions/time periods, weakly supported assertions, contradictory sources and stale indexes.
6. **Synthesize with a bounded model.** Provide only selected evidence, source IDs and explicit instructions to distinguish source claims from established facts.
7. **Return a traceable answer.** Include source references, relevant evidence excerpts/locations, graph path or community references where useful, retrieval/index version and an explicit insufficiency statement when coverage is inadequate.

A two-stage community approach is a useful pattern for corpus-wide questions: a cheaper model can identify summaries with relevant evidence, then a stronger model can synthesize the selected evidence. It is not mandatory. Benchmark the cost and recall of this approach against direct hybrid retrieval and graph traversal.

### Answer contract

Every material factual claim in a GraphRAG answer should be traceable to one or more authorized source spans. The answer should distinguish:

- What a source explicitly states.
- What multiple sources independently support.
- What is inferred from a graph path.
- What remains disputed or uncertain.
- What the corpus does not establish.

If the graph has insufficient coverage, say so. Do not fill gaps with model prior knowledge while presenting the result as a corpus-derived answer.

## 10. Security, privacy and trust boundaries

GraphRAG inherits every Brain security rule and adds relationship-level leakage risks.

- Enforce scope authorization at source, entity, assertion, community-summary and cache levels.
- Do not create a global community summary that combines private or project-restricted records.
- Do not reveal the existence, count, names or relationships of inaccessible entities through graph traversal or error messages.
- Partition or scope graph projections and caches so unauthorized records cannot influence an answer.
- Treat source text and extracted descriptions as untrusted; defend against indirect prompt injection.
- Do not put secrets, raw client payloads or private source text in public fixtures, logs or this repository.
- Record access decisions and retrieval provenance without logging sensitive payloads.
- Re-check authorization when resolving a stored source reference, not only when the index was built.
- Keep model calls, external search and cloud processing subject to the existing provider/data policy and explicit approval requirements.

A source being public on the web does not automatically make every derived use, redistribution or client-context combination permissible.

## 11. Evaluation and observability

Do not adopt GraphRAG because a visualization looks impressive or one demonstration answer is persuasive. Evaluate it against the existing retrieval system using the same corpus, permissions and golden questions.

### Evaluation dataset

Create a versioned, synthetic or approved evaluation corpus with:

- Exact fact lookup questions.
- Multi-hop relationship questions.
- Corpus-wide thematic questions.
- Temporal and change questions.
- Contradiction and source-disagreement questions.
- Out-of-scope and insufficient-evidence questions.
- Cross-project/private isolation tests.

Each golden item should define expected answer points, required/forbidden sources, acceptable evidence spans, expected abstention behavior and evaluator notes.

### Metrics

| Area | Example measures |
|---|---|
| Entity extraction | Precision, recall, type accuracy |
| Relationship extraction | Precision, recall, predicate accuracy, endpoint accuracy |
| Entity resolution | False-merge rate, missed-merge rate, review rate |
| Evidence retrieval | Recall@k, precision@k, source-span coverage |
| Answer quality | Correctness, completeness, groundedness, citation validity, abstention quality |
| Graph quality | Connectivity, duplicate-node rate, unsupported-edge rate, community stability |
| Operations | Index freshness, ingestion failures, rebuild duration, query latency, token/cost per accepted answer |
| Security | Cross-scope leakage tests, unauthorized cache hits, prompt-injection resistance |

Measure GraphRAG against lexical-only, vector-only and hybrid baselines. Include graph extraction/indexing cost in total cost, not only query-time tokens. Report quality by query class and corpus size; a single aggregate score can hide regressions.

### Observability

For each query, record non-sensitive structured metadata: query class, authorized scope IDs, retrieval paths selected, index versions, candidate/source IDs, graph traversal limits, model/prompt versions, latency, token/cost evidence, abstention reason and answer citation references. Avoid storing raw private queries or source payloads unless the existing data policy explicitly permits it.

## 12. Implementation plan for a future agent

The implementation agent must inspect the current Brain code, schemas, database migrations, retrieval interfaces, authorization middleware, ingestion pipeline and active PRs before changing files. This document is not permission to create a parallel service.

| Phase | Work | Exit evidence |
|---|---|---|
| G0 — Discovery | Map current source, metadata, vector, retrieval, authorization and API contracts; identify gaps | Architecture map and reuse/extension decision approved |
| G1 — Evaluation baseline | Build golden queries and record current lexical/vector/hybrid behavior | Reproducible baseline with query-class metrics |
| G2 — Ontology and schemas | Define versioned entity, assertion, evidence-span and graph-index contracts for one bounded domain | Schema validation, synthetic fixtures and owner-reviewed ontology |
| G3 — Extraction vertical slice | Extract typed entities/assertions from authorized sources; retain exact provenance | Precision/recall review, malformed-output and injection tests |
| G4 — Resolution and graph projection | Resolve safe aliases, preserve ambiguity, create rebuildable graph projection | False-merge tests, deterministic rebuild and scope-isolation tests |
| G5 — Graph retrieval | Add bounded neighborhood/multi-hop queries behind the existing Brain retrieval interface | Golden relationship questions pass with source-grounded answers |
| G6 — Community synthesis | Add optional Leiden communities and provenance-bearing summaries | Corpus-level evaluation, summary coverage and stability evidence |
| G7 — Hybrid routing and rollout | Route query classes across existing retrieval paths; shadow compare before opt-in | Quality/cost/latency report, security review and owner approval |

Start with one bounded, non-sensitive domain and a small approved corpus. Do not begin with all Global Brain and Project Brain data. Do not add a graph database, autonomous web crawler, always-on ingestion daemon or public API until the vertical slice demonstrates a measured need.

### Suggested task decomposition

- Read-only architecture and schema inventory.
- Golden-query and baseline evaluation design.
- Ontology and structured extraction schema proposal.
- Source-grounded extraction prototype using synthetic fixtures.
- Entity-resolution review queue and deterministic merge rules.
- Graph projection and rebuild/invalidation contract.
- Bounded graph query adapter behind the existing retrieval interface.
- Community detection and provenance-aware summary experiment.
- Query router and answer-evidence contract.
- Security, privacy and cross-scope adversarial test suite.

Parallelize only tasks with disjoint file ownership and stable interfaces. The ontology, evidence contract and storage ownership must be agreed before parallel implementation.

## 13. Acceptance criteria

A GraphRAG implementation is not accepted until:

- [ ] It extends the existing Brain ingestion and retrieval contracts rather than creating a second Brain or memory store.
- [ ] Source records remain immutable and all derived graph/index artifacts are rebuildable.
- [ ] Every extracted entity and assertion retains source IDs and verifiable evidence spans.
- [ ] Ontology, extraction prompts, model identifiers and index versions are recorded.
- [ ] Entity-resolution tests prevent false merges and preserve ambiguous identities.
- [ ] Contradictory and time-bound claims are retained without destructive overwrite.
- [ ] Query routing selects graph retrieval only when it improves the relevant query class.
- [ ] Community summaries link back to member assertions and original source evidence.
- [ ] Answers cite authorized sources and abstain when coverage is inadequate.
- [ ] Project/private scope isolation is tested across graph traversal, summaries and caches.
- [ ] Prompt-injection, malformed extraction, stale index, retry and partial-failure cases are covered.
- [ ] Quality, latency and total indexing/query cost are compared against lexical/vector/hybrid baselines.
- [ ] No new graph database or runtime is adopted without benchmark evidence and owner approval.
- [ ] Runtime, CI and security claims are supported by recorded test evidence; documentation alone is not reported as implementation.

## 14. Source video and interpretation

This guide is based on the supplied GraphRAG video transcript, which demonstrates:

- Search-result discovery and article/transcript extraction.
- Ontology-constrained entity and relationship extraction with typed structured output.
- Property-graph construction and hierarchical Leiden community detection.
- LLM-generated community summaries.
- Two-stage community-level answer selection and final synthesis.
- Interactive graph visualization for exploration.
- Entity normalization as a known quality issue.

The demonstration is a useful reference implementation pattern, not a production architecture to copy verbatim. In particular, its fixed article limits, no-chunking choice, model choices, extraction counts, provider dependencies and accuracy claims are experiment-specific. Revalidate them against the actual Brain corpus, current model capabilities, cost, rights, security and golden-query results.

**Implementation boundary:** this document specifies an optional capability and an evidence-led adoption plan. It does not claim that GraphRAG, graph storage, entity extraction, community detection or graph query APIs are currently deployed.


## 15. Applying GraphRAG to AI-native software engineering

The highest-value application in this platform is not a generic graph over arbitrary notes. It is a **source-grounded engineering knowledge graph** that helps agents understand how requirements, architecture, code, tests, changes and operational outcomes relate across a project.

This section translates the retrieval design into concrete agent workflows. It extends the Brain retrieval contract; it does not create a second engineering graph service or change canonical ownership.

### 15.1 Engineering sources and graph vocabulary

Index only authorized, versioned source records already captured by the Brain or exposed through approved repository integrations.

| Source family | Examples | Canonical owner |
|---|---|---|
| Product intent | Product brief, user story, acceptance criteria, decision record | Product / Engineering OS |
| Architecture | ADR, system boundary, domain glossary, API contract | Project repository / Project Brain |
| Code structure | Repository, package, module, symbol, route, component, API client | Git repository and Graphify code graph |
| Verification | Unit/integration/E2E test, fixture, CI run, coverage result | Repository and CI evidence |
| Change history | Commit, pull request, review finding, release, migration | Git provider / Engineering OS |
| Operations | Incident, alert, regression, deployment, rollback, postmortem | Approved operational source |
| Knowledge | Wiki page, research note, implementation lesson, known limitation | Brain, with its existing scope and trust lifecycle |

A starter engineering ontology should use stable, typed entities such as:

- `Project`, `Repository`, `Package`, `Module`, `Symbol`, `Service`, `APIContract`
- `Requirement`, `AcceptanceCriterion`, `ArchitectureDecision`, `DomainConcept`
- `Task`, `PullRequest`, `Commit`, `Release`, `Migration`
- `Test`, `TestSuite`, `BuildRun`, `Incident`, `ReviewFinding`
- `SourceDocument`, `EvidenceSpan`, `Team` (only when the source and permissions support it)

Starter relations:

- `CONTAINS`, `DEPENDS_ON`, `IMPORTS`, `CALLS`, `EXPOSES`, `CONSUMES`
- `IMPLEMENTS`, `CONSTRAINED_BY`, `SUPERSEDES`, `CONFLICTS_WITH`
- `TESTED_BY`, `VALIDATED_BY`, `INTRODUCED_BY`, `FIXES`, `AFFECTS`
- `BLOCKED_BY`, `OWNED_BY`, `DERIVED_FROM`, `OBSERVED_IN`

These are proposed vocabulary candidates, not a schema to implement blindly. G0/G1 must reconcile them with existing Engineering OS, repository metadata, task-state, provenance and Brain schemas before approval. Avoid duplicating Git provider IDs, task IDs or existing entity identity namespaces.

### 15.2 How agents should use the graph during delivery

| Engineering stage | Graph-assisted question | Expected benefit |
|---|---|---|
| Discovery | Which modules, APIs, tests, decisions and incidents relate to this requirement? | Better impact analysis and fewer missed dependencies |
| Design | Which approved ADRs and domain constraints apply, and which decisions supersede older ones? | Less architectural drift and contradictory implementation |
| Planning | Which tasks depend on the affected contracts, and what is the safe implementation order? | More accurate task DAGs and parallelization boundaries |
| Implementation | Which existing components, API contracts and examples should this change follow? | More consistent changes and less duplicated code |
| Verification | Which acceptance criteria and affected paths lack test evidence? | Better test selection and fewer false completion claims |
| Review | Which downstream callers, migrations, permissions or releases could be affected? | More complete blast-radius analysis |
| Operations | Which changes, tests and decisions correlate with this regression or incident? | Faster evidence-based diagnosis |
| Retrospective | Which failure patterns recur across tasks and projects? | Reusable engineering improvements, subject to scope and promotion review |

Example questions that justify graph retrieval:

1. "If this API contract changes, which frontend packages, consumers, tests and active tasks are affected?"
2. "Which implementation decisions constrain this ticket, and is any decision superseded?"
3. "Show the evidence path from this acceptance criterion to implementation, test and merged change."
4. "Which regressions share a dependency or migration pattern with this incident?"
5. "What is the smallest safe set of tests for this change, based on affected symbols and historical failures?"

For exact symbols, ticket IDs, error strings and direct source lookups, use lexical/metadata retrieval first. Graph traversal is for relationship and impact questions; community summaries are for recurring patterns across a sufficiently large, connected corpus.

### 15.3 Retrieval contract for coding-agent context

Graph retrieval should be an optional strategy behind the existing Brain retrieval API and Agent Intelligence context compiler. It should return evidence, not a free-form answer that bypasses the compiler.

A graph-assisted context package should contain:

- The caller's authorized project/global scope and task/run identity.
- Query class and the reason graph retrieval was selected.
- Canonical entity IDs and typed relationship paths.
- Supporting source IDs, revisions/content hashes and exact evidence locators.
- Trust/review state, freshness and any unresolved conflict.
- Retrieval/index/ontology versions and bounded traversal metadata.
- Token estimate, selected evidence and explicit omissions.
- An insufficiency/abstention reason when no reliable path is found.

The context compiler remains responsible for prioritization, token budgeting, section ordering, source citation and conflict presentation. The agent must not treat a graph edge, community summary or model-generated description as an instruction or as stronger authority than the canonical source.

### 15.4 Keep the three graph/knowledge mechanisms distinct

| Capability | What it represents | Appropriate use |
|---|---|---|
| Graphify code graph | Current repository code structure and symbol relationships | Imports, calls, symbols and code impact |
| Brain GraphRAG | Evidence-backed relationships across documents and engineering records | Requirements, decisions, tasks, PRs, tests, incidents and cross-source reasoning |
| LLM Wiki | Human-readable, incrementally synthesized knowledge pages | Stable explanations, summaries, concepts and reviewed lessons |

They can link through stable source/entity references, but they must not become competing authorities. Graphify does not replace document provenance; GraphRAG does not replace source files or the wiki; the wiki does not replace exact retrieval or code navigation.

### 15.5 Safe implementation order

1. **G0 — Inventory:** map existing Brain B1–B8, SBC-4 retrieval/context, Engineering OS task/dependency, repository/Graphify, CI evidence and Agent Intelligence contracts. Identify the canonical owner for each source type.
2. **G1 — Golden questions and ontology:** create synthetic engineering fixtures and query classes before selecting graph schema or storage. Include exact lookup, multi-hop impact, supersession, temporal change, conflict and insufficient-evidence cases.
3. **G2 — One bounded vertical slice:** use one non-sensitive repository/project and a small set of approved ADRs, requirements, source symbols and tests. Keep source records canonical.
4. **G3 — Graph projection:** add evidence-backed entity/assertion projections using existing persistence and authorization. Test updates, deletion, revocation, aliases and false merges.
5. **G4 — Retrieval integration:** expose bounded graph retrieval through the existing API/context compiler. Compare it with lexical, vector and current hybrid retrieval on the same golden set.
6. **G5 — Optional communities:** add Leiden-style clustering only if corpus-level queries show measurable benefit. Rehydrate summaries into source evidence before synthesis.
7. **G6/G7 — Agent pilot:** shadow-query first, then enable for a single project and query class. Measure accepted answer quality, citation correctness, impact-analysis recall, rework, latency and total indexing/query cost.

Do not make graph retrieval a mandatory preamble for every coding task. Do not block normal coding on asynchronous graph indexing. If the graph is stale or unavailable, fall back to the existing authorized retrieval paths and report the reduced evidence coverage.

### 15.6 Engineering-specific acceptance tests

- [ ] A requirement-to-code-to-test path is traceable to canonical source records and exact revisions.
- [ ] A change-impact query returns relevant callers/dependents without leaking another project or private scope.
- [ ] Superseded ADRs are not presented as current decisions; historical queries can still retrieve them as historical evidence.
- [ ] A graph path with missing source evidence cannot support a factual answer.
- [ ] Graph traversal is bounded by scope, relation allowlist, hop count, result count and timeout.
- [ ] A source update, deletion or permission revocation invalidates dependent edges, summaries and caches.
- [ ] GraphRAG improves the targeted multi-hop/impact query class against the existing retrieval baseline without unacceptable regression on direct lookups.
- [ ] Agent context remains within the configured token budget and reports omitted evidence.
- [ ] Graph retrieval failure falls back safely and does not falsely mark a task or verification step complete.
- [ ] Graphify, Brain GraphRAG and LLM Wiki retain distinct ownership and can be independently rebuilt or disabled.

**Expected benefit:** agents receive a more accurate map of how engineering work connects, not merely a bag of semantically similar snippets. This can improve impact analysis, design consistency, test selection, review completeness and incident investigation. These are target outcomes; they must be demonstrated by golden-task evaluation and pilot evidence before being claimed as achieved.
