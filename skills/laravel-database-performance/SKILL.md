---
name: laravel-database-performance
description: Design and verify Laravel database schemas, migrations, numeric media metadata, query ordering, composite indexes, and query-plan-based performance improvements. Use when implementing or reviewing Laravel/Eloquent/SQL data access and indexing.
---

# Laravel database performance

Use this skill for Laravel database modeling, migration, indexing, query optimization, and performance review. Prefer measured, workload-specific improvements over adding indexes by intuition.

## Read first

1. Read the target repository's README, AGENTS.md, architecture decisions, and database conventions.
2. Identify Laravel/PHP versions, database engine and version, schema, existing indexes, data volume, and relevant query call sites.
3. Inspect the model, upload/ingestion pipeline, API resources, jobs, tests, and deployment migration policy.
4. Reuse existing patterns and media metadata extraction dependencies. Do not add a new dependency without a concrete need.
5. Consult the repository's version-matched Laravel and database documentation for version-sensitive behavior.

The reusable guide is in docs/backend-engineering/laravel-database-performance.md. It covers numeric video metadata, resolution/duration sorting, independent duration buckets, index design, query plans, safe backfills, and agent acceptance criteria.

## Non-negotiable rules

- Inspect before changing. Do not assume table names, field names, database engines, query frequency, or data shape.
- Store quantities in numeric columns with explicit units. For video duration, prefer integer seconds; for resolution, store pixel dimensions such as width and height. Keep presentation labels separate.
- Do not treat pixel height as the only measure of visual quality. Codec, bitrate, frame rate, HDR, and compression may matter when product requirements say so.
- Treat missing metadata explicitly (NULL or a documented state); do not invent zero values.
- Use deterministic ordering, including a stable tie-breaker for pagination.
- Define range boundaries exactly. For a 20-minute threshold with seconds as the unit, short is < 1200 and long is >= 1200.
- Keep per-group limits in their own query scope. Do not assume UNION/UNION ALL preserves inner ordering.
- Design composite indexes from the actual predicates and ORDER BY clauses. Respect leftmost-prefix behavior, equality/range interaction, sort direction, selectivity, NULL semantics, and engine/version differences.
- Do not index every column or claim an index makes a query faster without checking the plan and representative measurements.
- Account for index storage, write amplification, table size, and online/concurrent index-build support.
- Production migrations, destructive backfills, and production index creation require explicit human approval.
- Never read or expose secrets, production credentials, or sensitive query bindings in logs.

## Workflow

1. Understand the required result ordering, filters, group limits, and expected data quality.
2. Inspect schema, current indexes, query SQL, ingestion sources, and target database engine/version.
3. Write a short design with compatibility, migration, backfill, index, rollback, and operational risks.
4. Implement the smallest approved change using project conventions.
5. Add boundary, NULL, ordering, pagination, and group-limit tests.
6. Run project-defined formatting, static analysis, tests, and migration checks.
7. Capture the generated SQL and compare query plans before/after on representative data.
8. Have an independent reviewer inspect correctness, index usefulness, migration safety, and evidence.
9. Report actual commands/results, changed files, measured impact, and remaining uncertainty.

## Video metadata baseline

- height: unsigned integer pixels (e.g. 2160, 1440, 1080, 720).
- width: unsigned integer pixels when needed.
- duration_seconds: unsigned integer seconds.
- Short: duration_seconds < 1200.
- Long: duration_seconds >= 1200.
- Example sort: ORDER BY height DESC, duration_seconds ASC, id ASC.
- Candidate sort index: (height, duration_seconds); verify mixed sort direction and engine behavior.
- Consider a separate duration index only if duration-only filters are frequent/selective and EXPLAIN demonstrates value.

These are defaults for a video-library use case, not mandatory columns or indexes for every application.

## Completion evidence

Return:
- task ID and concise summary;
- changed paths and migration/backfill details;
- database engine/version and exact query shape;
- commands run and exit codes;
- before/after EXPLAIN evidence and representative latency/row-count measurements;
- test results and independent review findings;
- rollback plan, risks, and unresolved assumptions.

Do not claim complete or faster based only on writing a migration or seeing an index name in the schema.
