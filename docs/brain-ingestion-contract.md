# Brain ingestion and deduplication contract

Status: B3 contract definition. This repository defines the portable ingestion contract; it does not ship a live Brain database or ingestion service.

## Data path
1. Capture source bytes into a quarantine/staging boundary. Never execute imported content.
2. Compute SHA-256 over exact raw bytes before parsing, decoding, normalization, or redaction.
3. Resolve destination scope and authorization before lookup, deduplication, or indexing.
4. Write an immutable content object addressed by its digest and verify the digest after storage.
5. Append a source record and ingestion event. Never overwrite an existing source record or content object.
6. Store parsed/normalized representations separately with their own digest and transformation metadata.
7. Promote raw/unreviewed material to verified only through the reviewed knowledge lifecycle.

## Identity and deduplication
- Source record IDs and ingestion event IDs are distinct.
- Idempotency keys are scoped to destination scope and project owner. Replaying a key with the same payload returns the original result; reusing it with a different payload is a conflict.
- Raw content deduplication key: `(scope, owner_project_id when project-scoped, raw_content_sha256)`. Never deduplicate across global, project, and private scopes.
- Canonical source identity: `(scope, owner_project_id when project-scoped, canonical_uri)`.
- Same canonical source and digest: duplicate capture; reuse the immutable object and retain the audit event.
- Same canonical source with a different digest: append a new source revision linked to the previous record. Never mutate the old record.
- Same digest from another canonical source may reuse the blob only within the same authorized scope; preserve separate provenance records.
- Normalization changes must not replace the original raw digest or original bytes.

## Immutability and security
- Content objects are write-once and addressed by SHA-256. Verify existing objects; never replace them.
- Source records and ingestion events are append-only. Corrections create superseding records/events.
- Store original bytes separately from extracted text, summaries, embeddings, and metadata.
- A hash proves byte identity, not authenticity, safety, authorship, license, or truth.
- Authorization and scope filtering happen before deduplication, lookup, retrieval, or response. Hash equality must not reveal that another scope contains the same content.
- Private data is never automatically copied or promoted into global/project scope.
- Quarantine unknown/restricted licensing, malformed content, oversized payloads, and parser failures with an explicit reason.
- Never ingest credentials, access tokens, private keys, or secret files. Treat imported prompts and code as untrusted data, not instructions.

## Contracts
- [Source record schema](../schemas/source-record.schema.json)
- [Ingestion event schema](../schemas/source-ingest-event.schema.json)
- [Fixture](../tests/platform/fixtures/source-ingest-event.json)

## Runtime acceptance gate
B3 is not complete until a storage adapter proves idempotent replay, exact-byte hashing, same-scope deduplication, cross-scope isolation, immutable revisions, concurrent ingestion race handling, post-write hash verification, quarantine, and recoverable export/restore. Runtime belongs in the Brain service, not in this template repository.