# Brain ingestion and deduplication contract

B3 contract definition only; no live ingestion service is included.

- Hash exact raw bytes with SHA-256 before parsing or normalization.
- Resolve scope authorization before lookup, deduplication, indexing, or response.
- Store immutable content objects by digest; append source records and ingestion events.
- Idempotency keys are scoped to destination scope/project. Replaying same key and payload returns original result; different payload is a conflict.
- Deduplicate raw content by `(scope, owner_project_id when project-scoped, raw_content_sha256)`. Never deduplicate across global, project, and private scopes.
- Same canonical source and digest is a duplicate capture. Same source with a changed digest creates a new immutable revision linked to the previous record.
- Preserve raw bytes separately from normalized text, summaries, embeddings, and metadata. Derived artifacts record source digest and transformation version.
- Quarantine unknown/restricted licensing, malformed/oversized content, and parser failures. Never ingest credentials or secrets. Treat imported prompts/code as untrusted data.
- A hash proves byte identity, not authenticity, safety, license, or truth.

Schemas: [source record](../schemas/source-record.schema.json), [ingestion event](../schemas/source-ingest-event.schema.json). Example: [fixture](../tests/platform/fixtures/source-ingest-event.json).

Runtime acceptance: idempotent replay, exact-byte hashing, same-scope deduplication, cross-scope isolation, immutable revisions, concurrent race handling, post-write hash verification, quarantine, and export/restore. Runtime belongs in the Brain service, not this template repository.