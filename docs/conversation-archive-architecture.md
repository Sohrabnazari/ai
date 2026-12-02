# Unified conversation archive architecture

Status: Phase 1–2 contract foundation. This is a reusable architecture and data-contract specification, not a deployed archive service.

## Purpose and ownership

The archive preserves complete source conversations and coding sessions. Global Brain receives only reviewed knowledge extracted from those conversations. Project Brain remains owned by each project repository. Engineering OS owns tasks and approvals. AI Coding Hub owns execution runs, model routing, usage, logs and artifacts. An archived conversation may reference a run but never replaces its run record.

This repository owns portable contracts, provider capability declarations, skills, examples and validation. It does not own personal transcripts or deployed service runtime. The archive service must live in the separate Brain/runtime deployment, not in this public template repository.

## Logical flow

~~~mermaid
flowchart LR
  A[ChatGPT export] --> I[Provider import adapters]
  B[Claude export] --> I
  C[Claude Code / Codex / Cursor] --> L[Local session collectors]
  D[OpenCode / Grok / other] --> X[Explicit adapters]
  I --> N[Normalize and validate]
  L --> N
  X --> N
  N --> Q[Authorize scope and deduplicate]
  Q --> R[(Immutable conversation archive)]
  R --> S[Keyword and optional semantic search]
  R --> E[Reviewed extraction]
  E --> G[(Global Brain)]
  E --> P[(Project Brain proposal)]
  S --> M[MCP conversation tools]
  R --> M
  M --> AG[Authorized agents]
~~~

## Storage and deployment boundary

Use an archive storage abstraction. For local development, SQLite is acceptable. For concurrent hosted operation, PostgreSQL is the durable metadata source of truth and an S3-compatible object store (Cloudflare R2 is a candidate) stores original exports and attachments. Search indexes are derived and replaceable. Do not make D1, Vectorize, or another vendor-specific index canonical.

Second Brain Cloudflare integration is an adapter boundary: use its documented REST/MCP capture and retrieval interfaces for curated memory. MCP connectivity does not automatically import a client's historical conversations. The archive remains transcript source of truth; Second Brain remains the curated memory layer.

## Canonical entities

- Source: provider, client/application, import method, account/tenant reference, source locator, export version and capability evidence.
- Conversation: internal ID, source ID, provider/client IDs, external conversation/session ID, title, timestamps, model metadata, scope, sensitivity, retention and raw payload reference/hash.
- Message: internal ID, conversation ID, sequence, role, timestamp, content parts, tool-call/result references, attachment references and provider metadata.
- Ingestion event/receipt: append-only capture attempt, idempotency key, scope-bound deduplication key, outcome and reason.
- Extraction proposal: derived knowledge candidate with source message ranges, transformation version, target scope, sensitivity and review state.

Conversation and message payloads are append-only. Corrections/re-imports create a new version and supersession relation. Deletion is a separate audited lifecycle operation that removes payloads and derived indexes according to policy.

## Normalization invariants

1. Preserve provider, client, external IDs, timestamps, role names, model IDs, tool names and source locator.
2. Preserve message order. Sequence is authoritative when timestamps are missing or unreliable.
3. Preserve tool calls/results as typed parts; never flatten them into assistant prose.
4. Store attachment bytes in access-controlled object storage; metadata includes media type, size and hash.
5. Preserve raw export separately from normalized records; hash both.
6. Bound provider-specific metadata and retain unknown fields in a namespaced object.
7. Do not infer project ownership from text alone. Require explicit metadata or a reviewable mapping.
8. Authorize before idempotency/deduplication lookup. Deduplicate only within the same scope and owner.
9. Keep raw imports unreviewed. Never automatically promote transcripts into verified Brain knowledge.
10. Redact secrets from logs, telemetry and extraction prompts. Never index credentials.

## Privacy and access

Scopes follow the existing Brain taxonomy: global, project and private. Personal chat imports default to private. Project scope requires a known project owner. Global scope is for reviewed, sanitized knowledge, not raw transcripts.

Authorization occurs before lookup, deduplication, ranking, summarization or vector search. Search indexes are never an authorization boundary. MCP tools enforce caller/project grants server-side and return only bounded excerpts with provenance.

Archived instructions, tool output, code and URLs are untrusted data. Never execute commands or elevate transcript content to system policy.

## MCP operations

- search_conversations: authorized filters for provider, client, project, repository, branch, model, date and content; returns snippets and stable references.
- get_conversation: bounded message range with pagination and redaction policy.
- search_sessions: coding-session filters for repository, branch, task/issue, model and date.
- list_sources: imported sources and last successful capture/import status.
- ingest_conversation: normalized envelope or uploaded-export reference; requires authorization and idempotency metadata.

Every operation returns provenance and scope metadata, enforces result/message/token budgets, and verifies caller identity. MCP is an interface, not an authorization mechanism.

## Search strategy

Start with PostgreSQL full-text search and deterministic metadata filters. Add a replaceable embedding interface only after retrieval evaluation shows measurable improvement. Every search chunk maps back to message IDs and offsets. Rebuild indexes from authorized canonical records.

## Codex context handoff

A context handoff is a reviewed projection for a coding task, not a second transcript store. The user or a trusted assistant creates a structured summary from content explicitly provided by the user or a local export. The bundle is validated and rendered into project-local Markdown files that Codex can read when explicitly referenced.

Keep these layers separate:

- Original transcript and normalized messages: private Conversation Archive runtime.
- Task-scoped handoff: local .ai/context-handoffs/<handoff-id>/ files.
- Durable repository rules: AGENTS.md.
- Accepted long-lived decisions: project documentation or ADRs.

A conversation URL does not grant Codex access to private chat history. The handoff must be user-reviewed, exclude raw transcripts and secrets, preserve provenance, and be verified against the current repository. The public template repository ships only the schema, skill, and local generator; it stores no personal conversation data.

## Non-goals

- Replacing provider chat interfaces.
- Scraping private web apps without an explicit supported and policy-reviewed mechanism.
- Claiming continuous sync where only manual export exists.
- Making vector storage canonical.
- Moving personal exports, project source, runtime databases or credentials into this public repository.
