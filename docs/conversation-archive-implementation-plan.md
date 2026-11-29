# Unified conversation archive implementation plan

Status: implementation roadmap. The repository currently contains reusable contracts and guidance only. No archive API, importer, collector, database, MCP server, dashboard or provider synchronization is claimed as implemented.

## Eight delivery phases

| Phase | Scope | Exit criteria | State |
|---|---|---|---|
| 1 | Repository discovery and architecture boundaries | Ownership, source-of-truth, security and service placement reviewed against platform docs | Complete |
| 2 | Canonical contracts and provider capability registry | Schemas, fixtures, provider matrix, roadmap, validator and CI check pass | In progress in this PR |
| 3 | Archive storage and ingestion vertical slice | Storage adapters, immutable records, idempotency, scope-first authorization, receipts, migrations and integration tests | Planned |
| 4 | Historical importers | ChatGPT and Claude export importers with fixtures, resumability, deduplication, attachment references and import reports | Planned |
| 5 | Local/live session collectors | Verified adapters for Claude Code, Codex CLI, Cursor, OpenCode and Grok; graceful fallback and documented limitations | Planned |
| 6 | Search and MCP access | Authorized keyword search, bounded retrieval, coding-session filters, provenance and access-control tests | Planned |
| 7 | Brain extraction and project handoff | Reviewable extraction proposals, source spans, project mapping, private-by-default and human approval for global promotion; reviewed local Codex context handoff | In progress — local Codex handoff slice delivered; Brain extraction remains planned |
| 8 | Operations, analytics and dashboard | Retention/deletion/export, backup/restore, observability, usage analytics, quality evaluation and operator UI | Planned |

## Dependencies

~~~mermaid
flowchart TD
  P1[1 Discovery and boundaries] --> P2[2 Contracts and provider registry]
  P2 --> P3[3 Storage and ingestion]
  P3 --> P4[4 Historical importers]
  P3 --> P5[5 Session collectors]
  P4 --> P6[6 Search and MCP]
  P5 --> P6
  P6 --> P7[7 Reviewed Brain extraction]
  P7 --> P8[8 Operations and dashboard]
~~~

Phases 4 and 5 can run in parallel after Phase 3. Phase 7 cannot bypass authorization or human review. Phase 8 uses real ingestion/retrieval metrics, not synthetic progress.

## Initial provider matrix

All adapters start as planned until code, versioned fixtures and repeatable tests exist. A provider's export UI or local session format can change; record the verified product/version and date in implementation evidence.

| Source | Historical path | Ongoing path | Initial status |
|---|---|---|---|
| ChatGPT Web | Official user-requested ZIP/JSON export | Manual import; no assumed public stream | Planned |
| Claude Web | Official user-requested export | Manual import; no assumed public stream | Planned |
| Claude Code | Local session format, after verification | Lifecycle hook/event after verification | Planned |
| Codex CLI | Local session format, after verification | Supported event/hook after version verification | Planned |
| Cursor | Export/local session access only if verified | Supported extension/event path after verification | Planned |
| OpenCode | Local session store/API if verified | Plugin/event adapter | Planned |
| Grok Web | User-provided export if available | Manual import; no private-site scraping | Planned |
| Grok via CLI/router | Router/API event | Invocation-boundary capture | Planned |
| Gemini CLI | Local session/export path after verification | Supported lifecycle integration if available | Planned |

Existing provider manifests describe instruction/configuration compatibility, not conversation capture. No existing Claude/Codex/Cursor transcript collector is assumed.

## Phase 2 acceptance

- [x] Separate transcript archive from curated Brain knowledge.
- [x] Reuse global/project/private scope taxonomy and B3 immutable-ingestion principles.
- [x] Define conversation and message contracts with source provenance.
- [x] Declare source support and evidence status without overstating integrations.
- [x] Define MCP operations and authorization requirements.
- [x] Define eight phases, dependencies and progress semantics.
- [ ] New validator passes in CI.

## Phase 3 decisions

1. Choose standalone archive service versus module in the separately deployed Brain runtime.
2. Use SQLite for single-user local development and PostgreSQL for concurrent hosted operation; keep storage interfaces portable.
3. Select S3-compatible storage for raw exports and attachments; R2 is a candidate, not a hard dependency.
4. Define encryption, key ownership, backup, retention, deletion and export before importing personal archives.
5. Add upload limits, MIME validation, archive path traversal and zip-bomb protections, parser sandboxing.
6. Enforce scope authorization before any deduplication lookup.
7. Decide whether Second Brain capture receives curated knowledge only or restricted source references. Do not assume it is a transcript archive.
8. Verify provider terms, export formats and versioned fixtures before each adapter.

## Phase 7 initial delivery: Codex context handoff

The first Phase 7 slice is a local, user-reviewed handoff for continuing work in Codex. It includes a versioned JSON schema, standard-library validator/renderer, Codex provider guidance, a reusable skill, synthetic fixtures, and CI tests. It does not implement Brain extraction, a ChatGPT API connection, an account-export parser, or continuous synchronization.

The generated files are task-scoped context. AGENTS.md remains the durable instruction file. The handoff defaults to private scope, rejects raw transcripts, requires explicit user review and sensitive-data review, preserves source provenance, refuses to overwrite an existing output directory, and never edits the target project's files other than creating the selected output directory.

## Progress semantics

The machine-readable source is registry/conversation-archive-roadmap.json. Counts are phase counts, not effort-weighted completion. A phase becomes complete only when exit criteria and evidence are recorded. Do not report a runtime implementation percentage from this documentation/contract PR.
