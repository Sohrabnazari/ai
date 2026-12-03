# Global Brain contracts (B5-B8)

Status: offline contract slice for milestones B5-B8. It defines behavior and validation rules for project isolation, reviewed promotion, versioned registries and the retention, export and deletion lifecycle. It does not implement a storage engine, retrieval index or runtime service.

Implementation: `tools/brain_contracts.py` (stdlib only, no network, no credentials, no clock; every timestamp is passed in). Tests: `tests/platform/test_brain_contracts.py`.

Normative inputs: `docs/platform-roadmap.md` rows B5-B8, `docs/brain-taxonomy.md` (scope, type and trust are separate dimensions), `docs/brain-ingestion-contract.md` (immutable, scope-bound records), `docs/second-brain-core-architecture.md` (review-gated promotion, append-only audit, explicit approval for deletion), `docs/llm-wiki-knowledge-compounding.md` (promotion is a reviewed copy, never a silent move), `docs/graphrag-brain-retrieval.md` (scope resolved before ranking).

## Deliverables by milestone

| Milestone | Deliverable | Schema / fixture | Code |
|---|---|---|---|
| B5 Project Brain contract and isolation | Project Brain descriptor, explicit read grants, scope-first authorization | `schemas/project-brain.schema.json`, `tests/platform/fixtures/brain/project-brain.json` | `project_brain`, `grant_read`, `authorize`, `authorize_global_read` |
| B6 Reviewed knowledge harvesting and promotion | Promotion record and state machine: candidate, reviewed, promoted, rejected, superseded | `schemas/knowledge-promotion.schema.json`, `tests/platform/fixtures/brain/knowledge-promotion.json` | `propose`, `review`, `reject`, `promote`, `revise`, `supersede`, `verify_content_hash` |
| B7 Versioned skill, agent and template registries | Registry entry with semantic version, content hash, supersedes link and dependency pins | `schemas/brain-registry-entry.schema.json`, `tests/platform/fixtures/brain/brain-registry-entry.json` | `registry_entry`, `register`, `latest`, `verify_entry_content` |
| B8 Backup, export, retention and deletion lifecycle | Retention policy by record class, export manifest with hashes, deletion request, execution and tombstone, legal hold | `schemas/brain-retention-policy.schema.json`, `registry/brain-retention-policy.example.json`, `tests/platform/fixtures/brain/brain-retention-policy.json` | `validate_retention_policy`, `evaluate_retention`, `build_export_manifest`, `verify_export_manifest`, `request_deletion`, `execute_deletion` |

## Invariants

### B5 isolation
- A Project Brain has exactly one owning project and one owner. Both are mandatory.
- Records in `project` scope are readable and writable only by the owning project. Another project gets read access only through an explicit grant made by the owner. Grants are read-only.
- A record whose `project_id` differs from the brain's project is refused, even for the owning project.
- `private` records are never reachable from a project brain.
- `global` records cannot be written from a project brain. They are readable only when promoted, with sensitivity `public` or `internal`, and hash-verified.
- Identities (owners, grantees, requesters, proposers, reviewers, executors) are normalised (NFKC, trimmed, casefolded) before comparison. Blank, missing or non-string identities are refused, and a blank or missing requester is denied even when a grant exists.
- Authorization is decided on `scope` and owner fields before any content is used. Folder names, path prefixes and tags never grant access.

### B6 promotion
- Candidates enter only with a proposer, a source project, at least one source reference (`id` plus sha256 `digest`), and `public` or `internal` sensitivity. Private and restricted content is refused at proposal.
- Review is by a human (`reviewer_is_agent` is refused) who is not the proposer. Self-review is refused, including name variants that normalise to the proposer's identity.
- `reject`, `review`, `promote` and `supersede` all verify the content hash first, so tampered content cannot be rejected, promoted or superseded.
- `supersede` requires the successor version to be greater than the superseded version, and verifies both records.
- Promotion requires state `reviewed`, a human reviewer distinct from the proposer, `redaction_checked: true`, at least one source reference, and a content hash that verifies. It changes `scope` from `project` to `global`. The source record is not moved or edited.
- `content_hash` is sha256 of the content. Any alteration after recording is detected and blocks review, rejection, promotion and revision.
- Promoted content is immutable. `revise` produces a new candidate with `version + 1` and a `supersedes` link. `supersede` marks an older promoted record as superseded only when a promoted successor names it.

### B7 registries
- `kind` is one of skill, agent or template. `name` is lowercase kebab-case. `version` is strict `MAJOR.MINOR.PATCH`.
- The registry stores a content hash, not content. Content lives in the template repository.
- Registering an identical record under an existing version is a no-op. Different content under an existing `(kind, name, version)` is refused. Same content with different metadata (dependency pins, supersedes link, registrant or timestamp) is also refused as a conflict, so a retry must repeat the exact record. Versions never overwrite silently.
- Names, versions and digests are matched with full-string matching, so a trailing newline cannot create a shadow version.
- `supersedes` must name an older registered version of the same kind and name.
- Every dependency pin must already be registered at the time the dependent entry is added. The graph is therefore acyclic by construction.
- `latest` returns the highest semantic version for a kind and name.

### B8 lifecycle
- Retention is evaluated per record class. A policy must cover every record class; an incomplete or unknown policy fails closed. `retention_days: null` means indefinite retention. `audit_event` and `promoted_knowledge` must always be null; a policy that sets a number for them is invalid. Timestamps must be timezone-aware ISO 8601; naive or malformed values raise `LifecycleError`.
- Legal hold overrides expiry. While a hold is active, evaluation returns `hold`, deletion requests are refused, and execution is refused even if the hold was placed after the request.
- An export manifest lists each item's id, record class, sha256 and byte count, carries an `item_count`, and carries a `manifest_hash` over its body including `item_count`. Verification reports missing content, hash mismatches, unlisted content, duplicate row ids, an `item_count` that does not match the rows, and a tampered manifest body. Content is never embedded in the manifest.
- A deletion request requires an audit entry whose action, target, timestamp and actor match the request. Execution requires a matching `deletion_executed` audit entry. The contract does not persist the audit entry; the caller must append it to the append-only log.
- Execution requires a non-blank `executor`, which is recorded in the tombstone with the target id, record class, deletion time, sha256 of the former content, request id and audit entry id. The tombstone holds no content.

## Decisions where the roadmap was silent

These are minimal choices. They can be tightened later without changing the milestone text.

- Source references are required at proposal time, and promotion checks them again. The docs state that promotion requires a source reference but do not say when it must be present; requiring it earlier is the stricter reading.
- Reviewers are single humans. No quorum, delegation or review SLA is modeled.
- Sensitivity levels are not enumerated in the brain docs; they only require a sensitivity field. This contract uses `public` and `internal` as the only promotable and globally readable levels; `private` and `restricted` are never promoted or read globally. The names are this contract's own vocabulary and should be reconciled with the policy owner.
- Identity normalisation (NFKC, trim, casefold) is a conservative choice: it treats case and width variants of one name as the same identity. Real account identifiers still need an authenticated source; the contract does not verify identities.
- The promotion digest covers only `content`. `scope` and `state` are protected by the transition functions and by storage access control, not by the hash.
- Retention classes are the six classes named in this contract. The example periods (source records 5 years, raw imports 1 year, project learnings 3 years, promoted knowledge and audit events indefinite) are placeholders for the policy owner, not recommendations.
- The export manifest and tombstone have no JSON Schema in this slice. The deliverable list named four schemas; these two shapes are documented here and checked in code.
- Private-scope exports are representable in a manifest, but whether an owner may export them is a policy decision outside this contract.

## Not included

- No storage engine: no database, object store, file layout or backup job. The contract validates records and manifests; it does not write them.
- No retrieval index: no embeddings, graph projection, search or ranking. Derived indexes are rebuildable by policy and are not a record class here.
- No runtime service: no API, daemon, scheduler, notifier or UI. Human review and audit appends happen in the caller.
- No encryption, key management, or actual payload deletion from storage.
- No cross-project sharing beyond read grants. No automatic promotion, and no conflict resolution between competing promoted versions.
- No live verification that a reviewer is a real person. The `reviewer_is_agent` flag is an asserted input, not an authenticated identity.
