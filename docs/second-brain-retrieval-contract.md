# Second Brain Core retrieval and context contract

Status: reusable B4/SBC-4 contract package. This repository contains schemas, a versioned starter profile, synthetic evaluation fixtures, and validation. It does not contain the private retrieval service, database indexes, embeddings, or production measurements.

## Scope and dependencies

This package maps to Global Brain B4 — replaceable retrieval and indexing abstraction — and Second Brain Core SBC-4 — retrieval and context assembly. Runtime execution depends on the canonical core/API (SBC-2) and ingestion/connectors (SBC-3). Contract artifacts can be reviewed now; runtime completion remains 0%.

The implementation reuses existing knowledge-item, source-record, project, and scope contracts. It must not create a second source of truth or make a vector index an authorization boundary.

## Read path

1. Authenticate the caller and resolve workspace identity from credentials.
2. Resolve the active project and repository from the authorized project registry.
3. Apply workspace, project, private, trust-state, and type filters before any existence lookup, candidate fetch, lexical query, vector query, ranking, or summarization.
4. Extract exact identifiers (ticket IDs, file paths, symbols, commit SHAs, versions) and preserve them as structured query features.
5. Run PostgreSQL full-text search. Run pgvector only when enabled and authorized for that scope.
6. Fuse ranked candidate lists with reciprocal rank fusion (RRF).
7. Apply configurable freshness, authority, confidence, and importance adjustments. Keep reranking bounded and optional.
8. Expand a bounded number of approved relationships, deduplicate by canonical knowledge ID, diversify, and enforce the requested token budget.
9. Return stable knowledge IDs, source IDs/locators, trust state, freshness, configuration version, and a data snapshot identifier.

A caller cannot supply or override its workspace owner. include_global means approved global records only; it never includes private records or other projects. An omitted or null project must not silently broaden access.

## Replaceable adapters

- Lexical: PostgreSQL full-text search.
- Vector: optional pgvector adapter, disabled in the starter profile until embeddings and evaluations exist.
- Fusion: deterministic RRF over channel ranks.
- Reranking: optional bounded adapter; never required for basic search.
- Context assembly: deterministic section selection and token budgeting, without an LLM on the read path.

Qdrant remains a possible future adapter only after measured relevance, latency, operational cost, and rebuild behavior show PostgreSQL is insufficient. It is not a canonical store. Embeddings and indexes are derived/rebuildable from authorized canonical knowledge and carry model/index version metadata.

## Determinism and cache rules

For a fixed canonical data snapshot, caller scope, query, and retrieval-config version, result ordering and context capsules must be reproducible. Return retrieval_config_version, data_snapshot, exact scope, source locators, excerpt hashes, and a deterministic tie-break key (canonical knowledge ID).

Cache keys include caller/workspace, project, task reference, normalized query, filters, token budget, data snapshot, and retrieval config version. Invalidate derived cache entries on source deletion, trust-state change, revision/supersession, project membership change, or index rebuild. Never cache an unscoped result and filter it afterward.

## Ranking profile

The registry/retrieval-config.json profile is a conservative starter, not a measured optimum: PostgreSQL FTS candidate limit 40; vector search disabled; RRF k 60 and candidate limit 50; explicit freshness/authority/confidence/importance weights; reranking disabled; context default 10,000 tokens and hard maximum 30,000. Tune weights against curated engineering questions.

## Context capsule

A capsule is a deterministic, source-backed projection for one authorized project/task. It contains global rules, project instructions, architecture decisions, related history, active handoffs, and task evidence. Every entry carries a canonical knowledge ID, trust state, and source references. The response records token estimate/budget, retrieval config version, and data snapshot.

## Evaluation protocol

The committed fixture is synthetic and deliberately contains forbidden cross-project/private IDs; it is a contract/security regression set, not a production benchmark. Measure Recall@k, Precision@k, MRR, nDCG@k, scope leakage (must be 0), p50/p95 latency, and provenance coverage (target 100%) on a reviewed privacy-safe golden set. Never place real personal notes, private conversations, credentials, proprietary source, or real user identifiers in this public fixture.

## Acceptance gates

- Request/result/config/context/evaluation schemas validate.
- Fixture covers project-only, project-plus-global, exact-identifier, and private/other-project exclusion.
- Scope authorization is applied before every retrieval channel and ranking step.
- Fixed snapshot/config/query produces deterministic ordering.
- Runtime relevance, latency, and leakage claims remain unreported until the private service is implemented and measured.

## Explicit non-goals

No database migrations, SQL query implementation, embedding generation, vector database, API server, MCP server, connector, personal data, production golden set, or dashboard is added here.
