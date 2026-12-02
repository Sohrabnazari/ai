# N2 — Private Career Brain and evidence lifecycle

Status: N2 contract and workflow slice. The live private Brain runtime, encrypted storage, authorization middleware, and export execution are not implemented in this public template repository.

## Purpose

N2 turns the N1 career schemas into a traceable private knowledge workflow. It does not create a second Brain database. It reuses the existing Global Brain source, ingestion, knowledge, scope, and provenance contracts, with career-specific record types and stricter private-scope rules.

## Ownership and storage

- Canonical owner: the user's private Brain.
- Scope: always `private`; every source and career record is bound to a `private_owner_id`.
- Sensitivity: career payloads default to `restricted`; a sanitized shareable derivative is separately reviewed, never a change to the source record.
- Raw CVs, offer letters, employment records, recruiter details, interview notes, and generated documents live in encrypted private object storage. PostgreSQL stores metadata and references.
- Public Git contains schemas, synthetic fixtures, blank templates, and workflows only. Never add actual CVs, job histories, personal identifiers, salary data, work authorization records, recruiter contacts, or interview content.

## Reuse of existing Brain contracts

| Existing contract | N2 use |
|---|---|
| `source-record.schema.json` | One immutable source record per imported CV, portfolio item, certificate, user note, or work artifact. Use `scope=private`, a generic source type, and `metadata.domain=career`. |
| `ingestion-event.schema.json` | Capture event with `scope=private`, `private_owner_id`, opaque encrypted `payload_ref`, content hash, and owner-scoped idempotency/deduplication keys. |
| `ingestion-receipt.schema.json` | Append-only accepted/duplicate/rejected decision. |
| `knowledge-item.schema.json` | Career-specific types with private scope, restricted sensitivity, source IDs, provenance, and review state. |
| `career-record-envelope.schema.json` | Domain envelope pinning record type, owner, private scope, encrypted content reference, checksum, source refs, and lifecycle state. |
| `career-profile.schema.json` / `career-achievement.schema.json` | Typed payload contracts stored behind the encrypted `content_ref`; they are not public fixture data. |

Authorization must be checked before deduplication lookup, source retrieval, or search. Deduplication keys must be scoped by owner; never reveal whether another user's private record already exists.

## Career record types

- `career_profile`: canonical role history, skills, education, preferences, and user-confirmed constraints.
- `career_achievement`: context, scope, actions, measurable result, attribution, confidence, and evidence references.
- `career_resume_variant`: versioned output pinned to one profile version, target role/job, locale, achievement set, document checksum, and review state.
- `career_interview_story`: STAR-style narrative linked to verified achievements and source records.

The envelope contains metadata and opaque references only. The actual payload stays encrypted. The generic Brain knowledge item is the searchable metadata projection; it is rebuildable from the canonical private record and source provenance.

## Import and update workflow

1. **Capture** — user selects a source or explicitly grants a connector access. Record source type, canonical locator, captured/ingested timestamps, content hash, and private owner.
2. **Ingest** — store raw bytes in encrypted object storage; create immutable source record, ingestion event, and append-only receipt. Do not overwrite a source when a new CV version arrives.
3. **Extract** — parse candidate facts into a staging record. Preserve source page/section/locator where available. Every extracted claim carries source refs and confidence.
4. **Normalize** — propose updates to the profile and achievement bank. Keep original wording and normalized wording separately. Do not infer missing dates, metrics, seniority, language level, work authorization, or salary expectations.
5. **Review** — user approves, edits, or rejects each material fact. Only approved facts become `verified`; AI-generated summaries never self-verify.
6. **Link** — attach approved achievements to roles, skills, resume variants, and interview stories. Preserve attribution and measurement context.
7. **Version** — create a new profile or resume version; never mutate a previously approved application artifact in place. Record `supersedes_ref` and content checksum.
8. **Export / delete** — export a manifest plus raw sources, normalized records, resume variants, provenance, and checksums. Deletion covers blobs, database rows, indexes, caches, generated derivatives, and connector copies.

## Evidence rules

- A claim is verified only when a user has approved it and the source is retained or an explicit evidence exception is recorded.
- Quantified outcomes retain baseline, metric unit, measurement window, and individual/team attribution.
- A resume claim must cite one or more achievement refs; a resume variant cannot be approved while any included claim is pending or rejected.
- Interview stories reuse achievement evidence; they must not become a separate untraceable source of truth.
- Confidential employer/customer details are sanitized only in a derivative. The original evidence remains private.
- A source URL is a locator, not proof that the content was authored by the user. Record authorship and contribution separately.

## Private workspace layout

```text
career-brain/
  index.json
  sources/                 encrypted originals and immutable source metadata
  records/
    profile/
    achievements/
    interview-stories/
  resumes/
    variants/
  exports/
    manifests/
  README.md
```

This is a logical layout for a private store, not a requirement to expose files to a public repository. Keep the index free of document contents; use stable record refs and checksums.

## Export manifest contract

An export is a point-in-time package containing schema versions and export timestamp; private owner and scope; record IDs/types; source IDs, canonical locators, content checksums, and encrypted object refs; relationship edges; included derivatives and checksums; deletion/retention notes; and a completeness report.

The export must be decryptable by the owner without relying on an external AI provider. A backup that contains database metadata but not source objects is incomplete.

## N2 acceptance gates

- Career records and source events require private scope and owner binding.
- Authorization is checked before deduplication and retrieval.
- Import is idempotent and preserves immutable originals.
- Every normalized claim has provenance and review state.
- Resume variants pin profile/evidence versions and all claims are evidence-linked.
- Export/import round-trip preserves IDs, relationships, source hashes, and versions.
- Deletion covers source and derived data.
- Tests use synthetic records only; private user data is never committed.

## Explicit non-goals for this PR

No live API, database migration, object-storage deployment, connector credentials, document parser, OCR, resume generator, or export executor is implemented here. This PR defines the contracts and workflow needed before a private runtime is built.
