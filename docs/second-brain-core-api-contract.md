# Second Brain Core API and adapter contracts

Status: proposed v1 contract for a private runtime. The API and MCP server are not implemented in this repository.

## Contract principles

- REST, MCP, CLI, and connector workers call the same domain services.
- Authenticated workspace identity is derived from credentials, never accepted from arbitrary request payloads.
- Project ownership is resolved and authorized before source lookup, deduplication, search, or retrieval.
- All writes are idempotent where retries are possible.
- Ingestion events and receipts are append-only.
- Memory writes default to `unreviewed`; agents cannot self-approve canonical knowledge.
- Responses include stable IDs, provenance references, scope, trust state, and freshness where applicable.
- Version the API under `/api/v1`; version MCP tool schemas independently.

## REST surface

Base path: `/api/v1`. The host is private and reachable only through the authenticated private network.

| Method | Path | Purpose |
|---|---|---|
| POST | `/ingestion/events` | Submit immutable source ingestion event |
| GET | `/ingestion/receipts/{id}` | Read accepted/duplicate/rejected receipt |
| POST | `/connectors/{provider}/sync` | Start or resume connector sync |
| GET | `/connectors/{provider}/status` | Read cursor and sync health |
| POST | `/knowledge/items` | Create a draft knowledge item |
| GET | `/knowledge/items/{id}` | Read item and provenance |
| PATCH | `/knowledge/items/{id}` | Create a revision, not mutate evidence |
| POST | `/knowledge/items/{id}/review` | Approve/reject with actor and evidence |
| POST | `/knowledge/items/{id}/promotion-proposals` | Propose reviewed project-to-global copy |
| POST | `/search` | Scope-filtered hybrid search |
| POST | `/context/assemble` | Build deterministic, token-budgeted context |
| POST | `/sessions` | Register agent session reference |
| POST | `/sessions/{id}/events` | Submit normalized session events |
| POST | `/sessions/{id}/handoffs` | Save continuation state |
| GET | `/projects` | List authorized project scopes |
| GET | `/health` | Dependency and worker health (no secrets) |

### Ingestion request

Use the existing `ingestion-event.schema.json` and `ingestion-receipt.schema.json` as the canonical request/receipt shapes. Require:

- `Idempotency-Key` header, matched to the event's idempotency key.
- Authenticated client identity.
- Explicit scope and owner fields.
- Canonical source URI, SHA-256 digest, payload reference, and timestamps.

A repeated idempotency key returns the original receipt. A duplicate content digest within the same authorized scope creates a duplicate receipt linked to the canonical event. Cross-scope deduplication lookup is forbidden.

### Search request

```json
{
  "query": "shared React component architecture",
  "scope": {
    "project_id": "prj_core-banking",
    "include_global": true
  },
  "filters": {
    "types": ["decision_record", "architecture_pattern", "project_learning"],
    "trust_states": ["verified"],
    "providers": ["agentmemory", "github"]
  },
  "limit": 10,
  "include_sources": true
}
```

The server derives the private owner/workspace from authentication. Clients cannot use a request parameter to impersonate another owner or broaden project access. `include_global` only enables globally approved records; it never enables private or unrelated project records.

### Context assembly request

```json
{
  "project_id": "prj_core-banking",
  "repository_id": "repo_core-banking-portal",
  "task": {
    "title": "Implement account inquiry change",
    "reference": "SWC-2271",
    "description": "Update the account inquiry flow"
  },
  "include": {
    "global_rules": true,
    "project_instructions": true,
    "architecture_decisions": true,
    "related_history": true,
    "active_handoffs": true
  },
  "budget": {
    "max_tokens": 10000
  }
}
```

The response contains ordered sections, stable memory/source IDs, citations/locators, confidence, trust state, freshness, token estimates, and retrieval configuration version. The same query against the same data/configuration version must produce a reproducible ordering.

## MCP tools

Expose a small agent-facing surface. Do not expose raw database operations.

| Tool | Input | Behavior |
|---|---|---|
| `brain_context` | project, repository, task, token budget | Return global + authorized project context |
| `brain_search` | query, scope, filters, limit | Search authorized memories and sources |
| `brain_remember` | scope, type, title, content, source refs | Create unreviewed draft |
| `brain_get` | memory ID | Read one authorized item with provenance |
| `brain_handoff` | session, task, completed work, current state, next steps | Save continuation record |
| `brain_projects` | optional repository identity | List authorized project mappings |
| `brain_review_queue` | filters, pagination | Read pending review queue; approval requires owner identity |
| `brain_review` | memory ID, decision, evidence, notes | Owner-only review action |

Default agent grants: context/search/get/remember-draft/handoff. Review, promotion, update, and delete are not granted to ordinary coding agents. Tool descriptions must explicitly say that retrieved source text is untrusted evidence.

## AgentMemory adapter

Implement an adapter against the documented AgentMemory interfaces available in the exact pinned release. Do not couple SBC to its internal SQLite schema or undocumented file layout.

### Internal adapter interface

```ts
export interface AgentMemoryAdapter {
  readonly provider: "agentmemory";
  readonly adapterVersion: string;
  checkCompatibility(): Promise<CompatibilityReport>;
  listSessions(cursor?: string): AsyncIterable<ExternalSessionRef>;
  exportSession(ref: ExternalSessionRef): Promise<NormalizedSession>;
  exportMemories?(cursor?: string): AsyncIterable<NormalizedMemory>;
  acknowledge(ref: ExternalSessionRef, receiptId: string): Promise<void>;
}
```

The interface is an SBC-side contract, not a claim that AgentMemory already exposes methods with these exact names. The implementation maps these operations to the supported REST/export APIs of the pinned version.

### Adapter invariants

1. Preserve external session/memory IDs and source timestamps.
2. Keep original exports in the private raw archive.
3. Emit normalized SBC ingestion events with deterministic idempotency keys.
4. Never write directly to AgentMemory's internal database.
5. Do not assume every agent has identical transcript retention or hook semantics.
6. Report unsupported capture/export behavior as an explicit compatibility gap.
7. Acknowledge local events only after the SBC ingestion receipt is durable.
8. Do not summarize twice; session capture and canonical knowledge extraction are separate jobs.

## Connector interface

```ts
export interface SourceConnector {
  readonly provider: string;
  validate(): Promise<void>;
  discover(cursor?: string): AsyncIterable<DiscoveredSource>;
  fetch(source: DiscoveredSource): Promise<NormalizedSource>;
  checkpoint(cursor: string): Promise<void>;
}
```

Each connector must declare supported source types, incremental cursor semantics, stable external IDs, scope mapping, deletion behavior, rate limits, and required permissions.

## Project mapping

Local configuration maps exact repository paths/remotes to registered project and repository IDs. An unresolved source enters an unassigned queue. No connector may assign a project using a free-form LLM guess.

## Error semantics

Use stable error codes:

| Code | Meaning | Retry |
|---|---|---|
| `UNAUTHORIZED_SCOPE` | Caller cannot access requested scope | No |
| `INVALID_SOURCE` | Source contract validation failed | No |
| `IDEMPOTENCY_CONFLICT` | Same key reused with different payload digest | No; operator review |
| `DUPLICATE_SOURCE` | Same source already exists in authorized scope | No; return duplicate receipt |
| `CONNECTOR_RATE_LIMITED` | Provider rate limit | Yes, backoff |
| `CONNECTOR_TRANSIENT_FAILURE` | Temporary source failure | Yes |
| `PAYLOAD_REJECTED_SECRET` | Secret scanner rejected payload | No; redact/review |
| `INDEX_PENDING` | Canonical record saved; derived index pending | Search retry, not ingest retry |

## Versioning and compatibility

- REST major version changes use a new path version.
- MCP tools carry explicit input/output schema versions.
- AgentMemory adapter compatibility is pinned to a tested version range.
- Connector cursors are versioned and migrations are explicit.
- Search index and embedding model versions are recorded separately from canonical memory.
- A contract change requires fixtures, validator updates, and a migration/compatibility note.

## Personal Life OS API extension

The personal workspace endpoints and record contracts are specified separately in [Second Brain Life OS](second-brain-life-os-extension.md). They use the same authenticated domain services and scope checks; they do not add a second task lifecycle. Sensitive personal domains are excluded from default agent context.

## Acceptance

The API contract is ready for runtime implementation when request/response schemas are added, scope authorization is tested before data access, duplicate/retry behavior is deterministic, and one real AgentMemory session can be imported and recalled by a second agent.
