# Global Brain source ingestion contract (B3)

Status: Phase 9 contract and validation slice. This defines immutable ingestion behavior; it does not implement a running ingestion service.

## Goals

- Preserve each imported or observed source as an immutable, scope-bound record.
- Make retries idempotent through a caller-supplied idempotency key and a deterministic deduplication key.
- Deduplicate content only inside the same access scope. Identical bytes in two projects are not evidence that the projects may see each other's records.
- Keep raw payloads outside this public template repository. Store a content reference and SHA-256 digest, not private source contents.
- Record accepted, duplicate, and rejected decisions as append-only receipts.

## Ingestion sequence

1. Resolve and authorize the target scope before reading or ranking content.
2. Capture canonical source URI, source type, capture time, content digest, and payload reference.
3. Derive a deduplication key from scope identity plus normalized content digest. Project scope includes the project ID; private scope includes the private owner.
4. Check the idempotency key first. Repeating the same request returns the original receipt and does not create another source record.
5. If the scoped deduplication key already exists, append a duplicate receipt pointing to the canonical source/event. Do not overwrite the existing record.
6. Otherwise append the immutable source record and accepted receipt.
7. Keep imported content raw/unreviewed until a separate review process changes its trust state.

## Invariants

- Source records and ingestion events are append-only. Corrections create a new event/version and a supersession relation; they do not mutate historical evidence.
- A deduplication key is unique within its scope, never globally across all scopes.
- Project-scoped records require a project owner. Private records require a private owner.
- Authorization is checked before deduplication lookup to avoid cross-scope existence leaks.
- Content hashes are integrity identifiers, not authorization tokens.
- Payload references must resolve through an access-controlled store. Public URLs are not acceptable for private or project-restricted content.
- A failed or rejected ingestion must retain a receipt and reason code without persisting unauthorized payload data.
- Retrieval/index records are derived and rebuildable; the source record remains canonical.

## Contract files

- Schema: ../schemas/ingestion-event.schema.json
- Receipt schema: ../schemas/ingestion-receipt.schema.json
- Fixtures: ../tests/platform/fixtures/ingestion-event.json and ingestion-receipt.json

## Acceptance

B3 contract readiness requires schema/fixture validation, scope-aware deduplication tests, idempotent retry tests, immutable-record tests, and proof that authorization precedes deduplication lookup. A schema passing is not evidence that a live ingestion service exists.
