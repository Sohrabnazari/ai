# Career job discovery (N3) and content workflows (N4): offline adapters

Status: offline contracts, tools, synthetic fixtures and tests. No AIHawk process, LinkedIn access, account or real person data is used. Live evidence is **live evidence not collected**. Nothing here claims runtime quality or production readiness.

Source of requirements: `docs/career-intelligence-architecture.md` (AIHawk and LinkedIn Skills decisions, approval policy) and `docs/career-intelligence-roadmap.md` (N3, N4).

## N3: job discovery, deduplication, AIHawk adapter

| Piece | File |
|---|---|
| Import contract | `schemas/career-job-import.schema.json` wraps the existing `career-opportunity` record; it does not redefine it |
| Tool | `tools/career_jobs.py`: source registry, import, dedup, fit-score adapter interface, compatibility tracking |
| Fixtures | `tests/platform/fixtures/n3-*.json` |

Rules enforced and tested:

- A job record needs a `source_url` (http or https, normalized: lowercase host, tracking parameters and fragment dropped) and a `content_sha256` of the whitespace-normalized description. Missing or mismatched values are rejected.
- Sources come from a registry. Collection is `manual_import` or `fixture`; unattended crawling is refused.
- Duplicates share a canonical URL, or a content hash with the same company and title; a shared hash with a different company or title stays distinct and is flagged in `possible_duplicate_of`. Timestamps are timezone-aware. They collapse deterministically (earliest capture wins, ties by URL) regardless of input order; other URLs are kept in `alternate_source_urls`.
- `submission_state` is the constant `not_submitted`. `mark_submitted` always raises. A human submits and records any receipt outside this tool, in line with the architecture rule that a receipt is recorded or the submission is marked unconfirmed.
- Fit scores come from a `FitScoreAdapter`. The fake implementation is keyword overlap against a synthetic profile. A score is an untrusted suggestion; the assessment stays `not_assessed` and `pending`.
- Job text is flagged `untrusted_content` and is never treated as instructions.
- `track_compatibility` records, per AIHawk capability (discovery, fit scoring, form assistance, receipt capture), `fixture_only`, `live_verified` or `unsupported`. `live_verified` requires an evidence reference; otherwise the row carries the marker.

Assumption: the AIHawk interface is modelled as "raw job dicts in, suggestions out". The repository docs do not describe AIHawk's real output format; a real adapter must map it onto the import contract and add a live compatibility spike.

## N4: LinkedIn profile, story bank, content

| Piece | File |
|---|---|
| Draft contract | `schemas/career-content-draft.schema.json` |
| Tool | `tools/career_content.py` |
| Fixture | `tests/platform/fixtures/n4-content-drafts.json` |

- Story-bank interview: four fixed STAR questions; a story needs all four answers and is stored as a draft.
- Profile optimizer: deterministic checks (headline length, absent target keywords) returning draft suggestions with `applied: false`. It never edits a profile.
- Content calendar: deterministic dates from a topic list, start date and posts per week.
- Post, comment and reply drafts; comments and replies need a `parent_ref`.
- Approval is a record by a `human` approver bound to the SHA-256 of the exact body. Only draft or proposed items can be approved, and `edit` clears approval and publication. `record_published` only records that a human published manually; it is refused without a matching approval, so editing after approval invalidates it. `auto_publish` must be false. No scraping, connection requests or automated engagement exist.

## Not delivered

AIHawk integration, real fit-score quality, real job feeds, profile audits of a real account, LinkedIn Skills integration, any publishing. N3 and N4 remain open for live evidence and private-data acceptance.
