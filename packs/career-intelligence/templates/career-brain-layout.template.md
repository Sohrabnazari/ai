# Private Career Brain workspace

This is a logical workspace layout. Store it only in the user's private Brain, never in this public repository after adding personal data.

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
```

Rules:
- Keep raw sources immutable; new versions create new source records.
- Keep extracted facts staged until user review.
- Store only opaque content references and checksums in indexes.
- Every normalized record links to source refs and has a review state.
- Keep all records in private scope with a private owner.
- Exports include source files, normalized records, provenance, relationships, and checksums.
- Deletion includes raw objects, derivatives, indexes, caches, and connector copies.
