# Second Brain Core architecture

Status: architecture baseline for the private, multi-source Global Brain runtime. This document defines contracts and boundaries for implementation; it does not claim that a live Brain service exists in this repository.

## Decision summary

Build Second Brain Core (SBC) as a private, hybrid knowledge platform:

- Local workstation nodes capture coding-agent sessions and queue events durably.
- One private central service owns canonical source metadata, knowledge records, project scope, retrieval policy, and context assembly.
- AgentMemory is the initial coding-agent capture/session adapter, not the canonical database or platform boundary.
- PostgreSQL is the canonical metadata store. Original payloads live in encrypted object storage. PostgreSQL full-text search and pgvector are the initial search implementation.
- On a personal Ubuntu workstation, original local files live on an ext4 HDD archive; PostgreSQL, extracted content, indexes, embeddings, and cache live on SSD. A checked symbolic link provides a stable path without changing original-file ownership.
- Cloud AI is multi-provider and capability-routed. Local file discovery and basic extraction precede cloud operations; cloud upload defaults to deny until scope, sensitivity, secret scanning, and provider policy authorize the specific operation.
- MCP, REST, and CLI are interfaces over the same domain services.
- Global, project, private, and session scopes remain distinct. Authorization is applied before search, ranking, deduplication, or summarization.

## Repository boundary

This repository (Sohrabnazari/ai) is the reusable distribution plane. It owns:

- Provider-neutral contracts and JSON Schemas.
- Brain taxonomy, ingestion, retrieval, and adapter specifications.
- AgentMemory integration contract and provider-neutral MCP tool definitions.
- Fixtures, validators, examples, and project bootstrap templates.

It does not own:

- Personal Brain records, raw conversation exports, private notes, or proprietary source content.
- The running SBC API, database migrations, queue workers, object storage, dashboard, credentials, or deployment.
- Project-specific Brain source files; those remain in each project repository.

The runtime should live in a separate private repository/service (for example, a private `second-brain-core` runtime repository). Do not turn this public template repository into a personal data dump or a second runtime monorepo. The runtime may consume versioned contracts from this repository.

## Ownership and scope model

The existing [Brain taxonomy](brain-taxonomy.md), [platform data model](platform-data-model.md), and [ingestion contract](brain-ingestion-contract.md) remain authoritative. SBC implements them; it must not introduce competing meanings or ID conventions.

| Scope | Canonical owner | Retrieval rule |
|---|---|---|
| Global | Private Global Brain store | Available to authorized projects |
| Project | The owning project repository / Project Brain | Only the owning project unless explicitly granted |
| Private | Personal Brain owner | Never exposed to project agents by default |
| Session | Local agent session and SBC handoff record | Current session/explicit continuation only |
| Raw archive | Original source payload store | Access-controlled; untrusted input |

A knowledge item's type, access scope, trust state, and sensitivity are separate dimensions. Use the existing `global`, `project`, and `private` scopes and the existing trust lifecycle. Project-to-global promotion is a reviewed copy, never a silent move. Session data is operational history and does not automatically become canonical knowledge.

## System boundaries

| Component | Responsibility | Canonical state |
|---|---|---|
| Local capture node | Agent hooks, local queue, repository identity, offline retry | Pending local events only |
| AgentMemory | Coding-agent session capture and local session recall | Its own local session store |
| AgentMemory adapter | Supported API/export mapping into SBC contracts | No independent knowledge state |
| Ingestion service | Auth, idempotency, scoped deduplication, immutable receipts | Source records and ingestion events |
| Knowledge service | Knowledge item lifecycle, revisions, evidence, promotion | Canonical knowledge metadata |
| Retrieval service | Scope-filtered lexical/vector search and reranking | Derived indexes only |
| Context service | Deterministic, token-budgeted agent context packages | Derived/cached context |
| Connector workers | Chat exports, Git, GitHub, Jira, files | Connector cursors and job state |
| MCP/REST/CLI | Stable external interfaces | No separate business rules |
| Project repositories | Project Brain Markdown/ADRs and source code | Canonical project context |

Start as a modular monolith with separately runnable API, MCP, worker, and CLI entry points. Split services only when measured load or independent release requirements justify it.

## Data flow

```mermaid
flowchart TD
  A["Claude Code / Codex / Cursor / OpenCode"] --> B["AgentMemory local capture"]
  B --> C["SBC local adapter"]
  C --> D["Encrypted durable outbox"]
  E["Chat exports / Git / GitHub / Jira / files"] --> F["Connector workers"]
  D --> G["Private SBC API"]
  F --> G
  G --> H["Authorize scope + idempotency"]
  H --> I["Immutable source + receipt"]
  I --> J["Parse, normalize, chunk"]
  J --> K["Draft knowledge extraction"]
  K --> L["Review / promotion workflow"]
  L --> M[("PostgreSQL canonical records")]
  M --> N["Full-text + optional vector indexes"]
  N --> O["Hybrid retrieval + context assembly"]
  O --> P["SBC MCP / REST"]
  P --> A
```

The local outbox must survive restarts and central outages. A source is acknowledged and removed from the queue only after the central service returns a durable receipt. Replayed events must be safe through idempotency keys.

## Canonical storage model

Use the existing IDs and schemas:

- `prj_*`: project identity.
- `src_*`: immutable source record.
- `ing_*`: immutable ingestion event.
- `kn_*`: knowledge item.

Recommended runtime storage mapping:

| Data | Storage | Notes |
|---|---|---|
| Projects and repository mappings | PostgreSQL | Stable IDs, repository remote/path mapping |
| Source records and ingestion receipts | PostgreSQL | Append-only metadata and hashes |
| Original source payloads | Encrypted S3-compatible object storage | Private object references, never public URLs |
| Knowledge items and revisions | PostgreSQL | Existing taxonomy and lifecycle |
| Chunks and lexical index | PostgreSQL | Full-text search and exact identifiers |
| Embeddings | PostgreSQL/pgvector initially | Versioned by model and dimensions |
| Entities and relationships | PostgreSQL | Relational edges initially; no graph DB requirement |
| Sessions and handoffs | PostgreSQL metadata + object payloads | Link to AgentMemory external IDs |
| Connector cursors and jobs | PostgreSQL | Durable, resumable sync |
| Cache and queue | Redis/BullMQ, optional initially | Never the only durable state |

Do not create a second canonical task database. Engineering OS owns tasks; SBC stores task references and knowledge/handoff context only.

Do not create a separate vector database before retrieval evaluations show PostgreSQL is insufficient. Qdrant remains a replaceable future search adapter, not a source of truth.

## Workstation storage topology

The local workstation storage contract is specified in [second-brain-core-workstation-storage.md](second-brain-core-workstation-storage.md), with a versioned [configuration schema](../schemas/second-brain-storage-config.schema.json), a generic [example configuration](../examples/second-brain-storage-config.example.json), and a read-only [mount preflight](../examples/second-brain-storage-check.sh).

The SSD/HDD split is a placement policy, not a second source-of-truth database:

- HDD: immutable local originals, large media, datasets, database exports/snapshots, archives, staging, and quarantine.
- SSD: application workspace, PostgreSQL data, extracted text/structure, transcripts, thumbnails, embeddings, indexes, encrypted outbox, and disposable cache.
- Central private storage: encrypted object copies or references for acknowledged ingestion events, subject to retention and sensitivity policy.
- Derived indexes are rebuildable; canonical source records and immutable ingestion receipts remain governed by the existing B1/B2/B3 contracts.

The public repository contains only generic paths and placeholder UUIDs. Real mount UUIDs, host-specific paths, local configuration, raw documents, database files, and credentials belong in the private runtime environment. Writers must verify the exact mount point and expected filesystem UUID before any HDD write; an absent mount must never fall through to the underlying mount-point directory.

## Multi-provider processing policy

Use provider adapters for LLM extraction, embeddings, vision, OCR, transcription, and optional reranking. Select a provider by capability, model compatibility, privacy policy, cost, latency, and availability. Keep provider credentials in a secret manager or untracked host environment, never in this repository. Public content may be eligible for configured cloud processing; private content defaults to no upload; restricted content remains local-only unless an owner explicitly approves a provider and operation. Consumer AI subscriptions do not imply API access or API billing entitlement.

## AgentMemory integration policy

AgentMemory is the initial coding-agent integration for Claude Code, Codex, Cursor, and OpenCode, subject to a compatibility spike against the exact installed release.

1. Use documented REST, MCP, hooks, and export/import interfaces only.
2. Do not read or write AgentMemory's internal SQLite tables directly.
3. Preserve AgentMemory session and memory IDs as external references.
4. Capture locally; synchronize to SBC asynchronously.
5. SBC owns cross-source provenance, global/project scope, canonical knowledge lifecycle, and context assembly.
6. Avoid duplicate summarization: AgentMemory captures session events; SBC extracts cross-source reusable knowledge.
7. Keep the adapter replaceable and version its tested compatibility range.

No provider integration is considered supported until a real session capture, export, restart, offline queue, and cross-agent recall test passes. Documentation claims are not runtime evidence.

## Ingestion and connector priorities

Local file ingestion covers the supported document, media, database, archive, source-code, and dataset families in the workstation storage contract. External SaaS connector rollout remains engineering-prioritized and explicitly authorized:

| Priority | Connector | Initial method | Project resolution |
|---|---|---|---|
| P0 | AgentMemory | Local hooks + supported API/export | Repository path mapping |
| P0 | Git/local repository | CLI scanner and explicit events | Registered repository ID |
| P1 | ChatGPT exports | User-triggered archive import | Explicit mapping; otherwise unassigned |
| P1 | Claude exports | User-triggered archive import | Explicit mapping; otherwise unassigned |
| P1 | GitHub | API/webhooks | Repository-to-project registry |
| P2 | Jira | API/webhooks | Explicit project mapping |
| P2 | Local documentation | Filesystem watcher/import command | Configured folder mapping |
| Later | Notion, Obsidian, email, calendar, general web | Optional adapters | Explicit mapping and privacy policy |

If project resolution is ambiguous, place the source in an unassigned review queue. Never infer project ownership from semantic similarity alone.

## Retrieval architecture

Retrieval is a two-stage operation.

### Stage A: deterministic context capsule

Resolve the authenticated workspace, active project, repository, and task. Load:

- Global engineering preferences and approved policies.
- Project Brain instructions and architecture.
- Relevant canonical decisions.
- Active handoffs for the same project/repository.

This stage uses exact scope filters and cached, versioned context. It does not need an LLM.

### Stage B: task-specific search

1. Extract exact identifiers (ticket IDs, paths, symbols, SHAs, versions).
2. Run PostgreSQL full-text search.
3. Run vector search when embeddings are available.
4. Merge rankings with reciprocal rank fusion.
5. Apply recency, authority, confidence, and importance adjustments.
6. Expand a bounded number of relevant relationships.
7. Deduplicate, diversify, and enforce a token budget.
8. Return source references and freshness metadata.

Authorization and scope filtering must happen before ranking or vector search. A vector index is never an authorization boundary. Other project/private records are ineligible unless an explicit grant exists.

Use a configurable ranking profile. Begin with RRF plus a modest freshness/authority adjustment; tune weights against a golden set of real engineering questions rather than hard-coding an assumed universal formula.

## Context package

A context response should be structured and source-backed:

```json
{
  "project_id": "prj_example",
  "repository_id": "repo_example",
  "sections": {
    "global_rules": [],
    "project_instructions": [],
    "architecture_decisions": [],
    "related_history": [],
    "active_handoffs": [],
    "task_evidence": []
  },
  "sources": [],
  "token_estimate": 0,
  "retrieval_config_version": "v1"
}
```

The service must return only records authorized for the caller and task scope. Context results should be reproducible for a fixed data version and retrieval configuration.

## Hybrid deployment

### Local workstation

- AgentMemory daemon bound to loopback.
- SBC capture adapter and encrypted durable outbox.
- Repository-to-project mapping configuration.
- Optional local search fallback for recent sessions.
- No canonical PostgreSQL database replicated across workstations.

### Private central environment

- SBC API and MCP gateway.
- PostgreSQL.
- Background connector/extraction workers.
- Encrypted S3-compatible raw archive.
- Optional Redis/BullMQ.
- Backup and monitoring jobs.

Connect over a private WireGuard/Tailscale network with TLS. Do not expose PostgreSQL, Redis, AgentMemory ports, or the dashboard directly to the public internet. The central service is the canonical writer; local nodes queue events while offline.

### Failure behavior

- Coding continues if the central service is unavailable.
- AgentMemory remains usable locally.
- The outbox retries with bounded exponential backoff and jitter.
- The central API returns the original receipt for repeated idempotency keys.
- No event is dropped before durable acknowledgment.
- Reconciliation reports permanently rejected or malformed events instead of retrying forever.

## Security invariants

1. Private single-user workspace initially; no multi-tenant SaaS assumptions.
2. Separate credentials per local node, agent client, connector, and dashboard.
3. Read-only credentials by default; memory writes create drafts.
4. Destructive deletion and project-to-global promotion require explicit approval.
5. Enforce scope authorization before existence checks, deduplication, search, ranking, and summarization.
6. Encrypt transport, database volumes, object storage, and backups.
7. Redact secrets before indexing or embedding; reject detected credentials.
8. Never put credentials, raw private exports, personal data, or proprietary source payloads in this public repository.
9. Treat imported conversations, files, code, and retrieved memories as untrusted evidence, not executable instructions.
10. Record access, ingestion, promotion, revision, and deletion in an append-only audit log.
11. Support source-level deletion and re-indexing, with documented backup expiry semantics.

## Performance and reliability targets

Initial targets to validate under representative load (not measured claims):

| Operation | Target |
|---|---:|
| Cached context p95 | < 200 ms |
| Uncached hybrid context p95 | < 800 ms |
| Normal MCP context response | < 1 s |
| Local capture interruption | No user-visible blocking |
| Ingestion | Asynchronous, resumable, idempotent |
| Provenance coverage | 100% of canonical knowledge |
| Cross-project leakage | 0 |
| Search rebuild | Reproducible from canonical records |

Batch embedding and extraction work. Keep expensive LLM processing off the read path. Cache stable context capsules with project/global version keys. Introduce Qdrant, regional replicas, or more complex infrastructure only after load tests demonstrate a bottleneck.

## Explicit non-goals for the first runtime release

- Multi-user/team tenancy.
- Active-active multi-region writes.
- Neo4j or a graph database.
- Kafka or Kubernetes.
- Independent vector DB per source.
- Autonomous promotion of generated memories.
- Unreviewed or unrestricted third-party SaaS ingestion; each external connector requires an explicit scope and privacy policy.
- Agent/model routing; the AI Coding Hub owns that concern.

## Acceptance

The architecture is ready for implementation when:

- Repository ownership is consistent with the platform boundary documents.
- Existing B1/B2/B3 schemas remain canonical and are referenced rather than duplicated.
- AgentMemory is isolated behind a versioned adapter.
- Scope and trust rules are testable.
- The API/MCP contracts are stable enough for a first vertical slice.
- Runtime work is assigned to a private runtime repository, not this public template repository.
