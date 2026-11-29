## Unreleased — Second Brain Core P1.7 offline-first outbox

- Defined offline-first vault ownership: local Markdown/JSON remains canonical; private, shared, and published roots stay distinct.
- Added an age-v1 ciphertext-only SQLite outbox reference with idempotent enqueue, transactional leases, crash recovery, receipt-gated acknowledgement, bounded retry, and dead-letter handling.
- Added an outbox record schema, synthetic fixture, and offline regression tests; no provider/API/network dependency is required for capture or queueing.
- Preserved the existing Claude Pro + Grok subscription-only online expansion path via PR #27; no API billing, local inference, or GPU dependency is introduced.
- Production sync, vault integration, and real provider-account verification remain pending in the private runtime; SBC runtime completion remains 0/6.

## Unreleased — Second Brain Core P1.1 storage discovery

- Added a read-only Ubuntu storage discovery helper for block devices, filesystem/mount identity, exact mount-point detection, and capacity.
- UUID output is opt-in; default output omits filesystem UUIDs, and the helper never mounts, unmounts, edits configuration, or mutates files.
- Added mocked-command regression tests and CI coverage. Actual workstation evidence remains pending; runtime completion is unchanged at 0/6.

## Unreleased — Second Brain Core workstation storage foundation

- Added the Ubuntu ext4 HDD / SSD workspace placement contract and non-destructive mount/migration runbook.
- Added a reusable storage configuration schema, generic example, and read-only HDD mount/UUID preflight script.
- Expanded existing SBC Phase 1 with storage discovery, stable mount, safe symlink, fail-closed writes, and encrypted outbox work packages.
- Expanded ingestion planning to cover documents, media, databases, archives, source code, and datasets with source-specific locators.
- Defined multi-provider cloud AI routing with deny-by-default uploads, secret scanning, and explicit private/restricted-data policy.
- Runtime completion remains 0/6; this change adds public contracts and runbooks, not a live storage service or host configuration.

# Changelog

## Unreleased — Second Brain Core architecture and delivery plan

- Added the private hybrid Second Brain Core architecture, explicitly aligned with the existing Global Brain and Project Brain ownership contracts.
- Defined AgentMemory as a replaceable local session-capture adapter, not the canonical knowledge store.
- Added REST/MCP, connector, retrieval, context assembly, hybrid deployment, security, migration, and operational contracts.
- Added a seven-phase machine-readable delivery plan and progress validator.
- Progress is reported separately: 1/1 design phase delivered; 0/6 private runtime phases complete. No runtime service or deployment is claimed.



## Unreleased — Phase 9: Brain ingestion, concurrency, and H0 preflight

- Added immutable Brain ingestion event and append-only receipt schemas with scope-aware idempotency/deduplication contracts.
- Added Engineering OS ownership-lease schema with normalized path claims, expiry, and fencing tokens.
- Added a ten-scenario provider/worker H0 experiment evidence schema and protocol; fixtures explicitly state that no live experiments have run.
- Added contract fixtures and a standard-library validator for digest linkage, scope ownership, path safety, write conflicts, and H0 evidence gates.
- Updated the roadmap to 7 active contract milestones, 17 planned milestones, and 1 merged + 6 stacked draft-PR milestones.
- No live ingestion service, distributed scheduler, provider adapter runtime, or worker deployment is claimed.

## Unreleased — Brain and Engineering OS contracts

- Added the Global Brain knowledge taxonomy, scope/trust lifecycle, and source-of-truth policy (B1).
- Added JSON Schema contracts for knowledge items, immutable source records, projects, initiatives, engineering tasks, and task transition events (B2/E1/E2).
- Added a machine-readable Engineering OS task state machine with explicit approval gates and terminal-state rules.
- Added representative fixtures and a standard-library contract validator to CI.
- Updated roadmap milestone states and chart: B1, B2, E1, and E2 are in progress on the implementation branch.
- No Brain ingestion service, Engineering OS database/API, scheduler, or remote worker runtime is claimed as implemented.

## Unreleased — AI Native platform integration

- Added the integrated Global Brain / Project Brain / Engineering OS / AI Coding Hub architecture and explicit ownership boundaries.
- Added the platform data model, including task/run/approval/usage/audit and knowledge provenance entities.
- Added a 31-milestone machine-readable roadmap, dependency graph, and milestone-state chart.
- Added a standard-library roadmap validator and CI coverage.
- Documented the separate runtime repository boundary and preserved the existing safe installer and remote-hub H0-H6 plan.

## 0.3.0

### Phase 6 — Regression hardening

- Expanded installer integration coverage from 6 to 11 tests.
- Added idempotent re-installation, upgrade rollback, post-install file drift, lockfile drift, and symlink-path regression tests.
- Made rollback verify the transaction lockfile, installed file hashes, and backup hashes before restoring any file.
- Made rollback abort without partial restoration when project files changed after installation.
- Removed the installer-created lockfile when rolling back a first-time installation.
- Added a provider-by-provider runtime smoke-test matrix with evidence requirements for Claude Code, Codex, Cursor, Gemini CLI, and Grok Build.

### Phase 5 — Safe installer foundation

- Added dependency-aware pack resolution.
- Added explicit per-file install mappings to pack manifests.
- Added installer/manage.py with plan, dry-run, apply, status, and rollback commands.
- Added project lockfile ownership records and SHA-256 drift detection.
- Added backup/restore and path traversal protections.
- Added temporary-repository integration tests.
- Kept legacy copy-into.sh behavior intact during migration.
- Limited the new manager to .ai/vendor/; native provider wiring and managed project files remain out of scope until their merge strategies are separately tested.

### Phase 4 — Capability pack contracts

- Added a Draft 2020-12 JSON Schema for pack manifests.
- Documented pack boundaries, dependencies, supported providers, and installation expectations.
- Added a standard-library validator for the registered pack catalog, dependencies, cycles, provider/skill references, and pack file mappings.
- Kept production-engineering unregistered until it has reusable content and a tested installation path.
