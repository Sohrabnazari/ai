# Laravel Database Performance: Video Metadata, Sorting, and Indexing

**Status:** reusable implementation guidance; examples require adaptation and query-plan verification in the target application.  
**Audience:** Laravel backend engineers, database architects, implementation agents, QA and code reviewers.

## 1. Purpose

This guide covers a common video-library requirement:

- store video dimensions and duration as numeric metadata;
- sort by resolution and then duration;
- select independent short- and long-video result sets;
- design indexes around real predicates and ordering;
- verify plans and measured performance before claiming an improvement.

Examples use a videos table and Laravel migrations, Query Builder, and Eloquent. They are not migrations to run blindly. Inspect the target schema, database engine/version, existing indexes, data volume, query frequency, and compatibility requirements first.

## 2. Metadata model

Prefer explicit, numeric, unit-bearing fields:

| Column | Suggested type | Meaning |
|---|---|---|
| width | unsigned integer, nullable | Encoded frame width in pixels |
| height | unsigned integer, nullable | Encoded frame height in pixels |
| duration_seconds | unsigned integer, nullable | Duration in whole seconds |
| bitrate_bps | unsigned big integer, nullable | Bitrate in bits per second, if reliably available |
| codec | bounded string, nullable | Codec identifier, if needed by product behavior |

For ordinary video-library sorting, height and duration_seconds are the useful baseline. Store dimensions rather than labels such as 4K, 2K, 1080p, or Full HD. A height of 2160 is numerically sortable and independent of display-label wording.

Height is not a complete measure of visual quality. Videos with the same height can differ in codec, bitrate, frame rate, HDR, compression, and source quality. Add those fields only when the application needs to filter or rank by them.

Use duration_seconds rather than a formatted string such as 12:30 or a floating-point number of minutes. Integer seconds make threshold predicates exact: 20 minutes is 1,200 seconds. If sub-second precision is a real requirement, define an explicit integer millisecond field instead; do not mix units.

Unknown metadata should be NULL, not a fabricated zero. Decide explicitly whether unknown dimensions/duration sort first or last.

### Laravel migration example

Adapt this to the actual table and migration history:

~~~php
Schema::table('videos', function (Blueprint $table) {
    $table->unsignedInteger('width')->nullable();
    $table->unsignedInteger('height')->nullable();
    $table->unsignedInteger('duration_seconds')->nullable();
    $table->unsignedBigInteger('bitrate_bps')->nullable();
    $table->string('codec', 32)->nullable();
});
~~~

If the table is new, define these columns in its create migration. If it already contains a quality label or formatted length, plan a backfill and compatibility period. Do not drop old fields until all writers, readers, jobs, APIs, and reports have migrated and the backfill has been verified.

## 3. Sort by resolution, then duration

For highest resolution first and shortest duration first within each resolution:

~~~php
use App\Models\Video;

$videos = Video::query()
    ->orderByDesc('height')
    ->orderBy('duration_seconds')
    ->orderBy('id') // stable tie-breaker for deterministic pagination
    ->paginate(24);
~~~

The equivalent Query Builder expression:

~~~php
$videos = DB::table('videos')
    ->orderByDesc('height')
    ->orderBy('duration_seconds')
    ->orderBy('id')
    ->paginate(24);
~~~

Numeric sorting avoids string-specific FIELD() expressions. If the product requires a curated quality rank rather than literal pixel height, model that rank explicitly (or use a documented CASE expression); do not encode business ranking accidentally in labels.

For nullable metadata, specify the desired NULL behavior. It differs by database engine and sort direction. A portable explicit CASE expression can be used when necessary, but verify its effect on index usage:

~~~php
->orderByRaw('CASE WHEN height IS NULL THEN 1 ELSE 0 END')
->orderByDesc('height')
~~~

Use a deterministic final tie-breaker such as the primary key when paginating. Without it, rows with equal sort values can move between pages.

## 4. Independent short and long video limits

With duration_seconds:

- short: duration_seconds < 1200
- long: duration_seconds >= 1200

Keep the result sets separate when the UI needs separate sections and separate limits:

~~~php
$shortVideos = Video::query()
    ->where('duration_seconds', '<', 20 * 60)
    ->orderByDesc('height')
    ->orderBy('duration_seconds')
    ->orderBy('id')
    ->limit(10)
    ->get();

$longVideos = Video::query()
    ->where('duration_seconds', '>=', 20 * 60)
    ->orderByDesc('height')
    ->orderBy('duration_seconds')
    ->orderBy('id')
    ->limit(5)
    ->get();
~~~

This produces up to 10 short and up to 5 long videos. It does not guarantee both groups contain their full limit; each group may contain fewer matching rows.

Avoid assuming that UNION ALL preserves the order of its component queries. If a single combined result is required, apply ordering to an outer query and define a group discriminator/order explicitly. Keep per-group limits inside correctly scoped subqueries, and verify generated SQL on the actual database engine. Separate queries are usually clearer for two UI sections.

## 5. Index design starts from the query

An index is not a generic speed switch. It costs storage and adds work to inserts, updates, and deletes. Choose indexes from frequent, measured query shapes and existing indexes.

### Candidate index for sorting

For queries that commonly order by height DESC, duration_seconds ASC, evaluate a composite index on those columns:

~~~php
Schema::table('videos', function (Blueprint $table) {
    $table->index(
        ['height', 'duration_seconds'],
        'videos_height_duration_idx'
    );
});
~~~

This is a candidate, not a universal prescription. The requested mixed sort direction, NULL ordering, database engine/version, and predicates determine whether the optimizer can use the index for the full ordering. Some engines support descending index key parts; Laravel's portable schema shorthand may not express every engine-specific direction. Use a reviewed engine-specific migration only when measurements justify it.

### Candidate index for duration filtering

If duration-only range filtering is frequent and selective, test a separate index:

~~~php
$table->index('duration_seconds', 'videos_duration_idx');
~~~

Do not add this automatically. A composite index beginning with height generally cannot serve arbitrary duration-only lookups through the leftmost-prefix rule. Conversely, a duration-leading index may help the range predicate but may not satisfy ordering by height after a range condition.

### Composite-index rules

For a B-tree index, column order matters. Equality predicates on leading columns, range predicates, and requested sort order interact. An index on (height, duration_seconds) is not equivalent to (duration_seconds, height). A range on duration can prevent later columns from satisfying an unrelated global ordering. The optimizer may still choose a scan plus sort if that is cheaper.

Do not create individual indexes and every possible composite combination by habit. Inspect existing indexes first, avoid redundant prefix indexes unless workload evidence supports them, and consider write amplification and table size.

## 6. Verify with the database query planner

Capture the actual SQL and bindings generated by Laravel, then inspect the plan using the target engine's tools:

- MySQL / MariaDB: EXPLAIN; use EXPLAIN ANALYZE only where supported and safe.
- PostgreSQL: EXPLAIN (ANALYZE, BUFFERS) in a representative non-production environment, or carefully controlled production diagnostics.
- SQLite: EXPLAIN QUERY PLAN.

Check whether the intended index is selected, estimated versus actual rows, rows scanned, sort/temp operations, selectivity, and execution time. An index being selected does not by itself prove the query is faster. Compare before/after on representative data and the same query parameters.

Laravel can help inspect SQL during development:

~~~php
DB::listen(function ($query) {
    logger()->debug('SQL query', [
        'sql' => $query->sql,
        'bindings' => $query->bindings,
        'time_ms' => $query->time,
    ]);
});
~~~

Enable query logging selectively. Avoid logging sensitive bindings or enabling verbose SQL logging indiscriminately in production.

## 7. Metadata ingestion

Extract metadata from the actual encoded asset using a trusted media probe/transcoding pipeline (for example, a vetted FFprobe integration already used by the project). Do not trust client-supplied dimensions or duration as authoritative.

Define which stream is authoritative when a container has multiple video/audio streams, alternate renditions, or variable frame rate. Record the selected stream's dimensions and duration consistently. Validate ranges and handle probe failures explicitly. Metadata extraction should be retryable and idempotent; do not mark a video ready until required metadata is available if product behavior depends on it.

## 8. Safe migration and backfill sequence

1. Inspect schema, engine/version, existing indexes, table size, writers/readers, and deployment constraints.
2. Add nullable metadata columns in a backward-compatible migration.
3. Deploy a writer that stores normalized integer metadata for new uploads.
4. Backfill existing records in bounded batches using the approved media metadata source.
5. Track failed, missing, and ambiguous records; do not silently invent values.
6. Add candidate indexes only after reviewing write impact and deployment locking behavior.
7. Compare query plans and latency before/after on representative workloads.
8. Switch readers and API/resource serialization after data coverage is acceptable.
9. Remove legacy fields only in a separately approved cleanup migration.
10. Prepare rollback and recovery steps; production schema execution requires explicit human approval.

For large tables, assess online/concurrent index creation support for the target engine/version. Do not assume a Laravel migration is non-blocking simply because it runs through a migration framework.

## 9. AI-agent implementation contract

Before changing code, the implementation agent must:

- inspect README, AGENTS.md, architecture/ADR, migrations, models, upload pipeline, API resources, tests, database engine/version, and package/runtime versions;
- identify the actual query shape, expected sort semantics, unknown-metadata behavior, and per-group limits;
- search for existing duration/dimension fields, indexes, media probes, and similar query scopes before adding anything;
- propose a migration/backfill/rollback plan and identify production locking/data-loss risks;
- implement only approved files and preserve compatibility;
- add tests for 4K/2160, 1440, 1080, 720 and unknown metadata; exact 1,199/1,200-second boundaries; independent short/long limits; tie ordering; and empty groups;
- verify generated SQL and query plans on the real database engine where available;
- report exact commands, exit codes, plan evidence, before/after measurements, and unverified assumptions.

The agent must not execute production migrations, delete legacy data, or alter production infrastructure without explicit human approval. A migration file or passing unit test is not evidence that a production index was built successfully.

## 10. Acceptance criteria

- Resolution and duration are stored in numeric, unit-explicit columns.
- Display labels are not used as the canonical sort representation.
- Short and long boundaries are exact and tested.
- Each group has its own limit and deterministic ordering.
- Indexes are justified by observed query patterns and existing index inventory.
- Query plans and representative measurements are recorded; no unmeasured speedup is claimed.
- Migration/backfill is compatible, bounded, observable, and reversible where feasible.
- Production operations remain human-approved.

## 11. Known limits

- Height alone is not perceptual quality.
- A composite index does not guarantee that filtering and mixed-direction sorting are both index-only.
- UNION ALL does not promise result ordering.
- EXPLAIN estimates and production behavior can differ with data distribution, cache state, concurrency, and parameter values.
- The examples are generic and must be adapted to the project's Laravel version and database engine.
