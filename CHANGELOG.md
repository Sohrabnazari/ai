## Unreleased — H0-03 deployment, identity, and secrets proposal\n\n- Added ADR-H0-004 with a conservative single-user, VPN-only, OIDC, secret-isolation, trusted-repository, and hardened-worker proposal.\n- Added a machine-readable deployment profile and schema; every recommendation remains proposed or owner-input-required, with owner approval and H1 authorization explicitly false.\n- Kept all target-server facts, provider eligibility, identity-provider selection, retention, RPO/RTO, and resource limits unknown until inspected or approved.\n- Added CI validation for the profile's shape and safety invariants. No server, firewall, credentials, provider account, or deployment was changed.\n\n## Unreleased — H0 deployment ADR owner constraints

- Recorded the owner-confirmed self-hosted, semi-autonomous, and unified-orchestration constraints separately from unapproved deployment details.
- Kept the deployment profile and H1 authorization false until host inventory, identity, secret storage, provider, worker, retention, and recovery evidence are reviewed.
- Added schema validation and regression coverage so confirmed product constraints cannot silently drift.

## Unreleased — H0 redacted host inventory collector

- Added a standard-library, read-only inventory utility for OS/kernel/architecture, CPU/RAM, allowlisted storage mount points, Docker availability/version, and installed provider CLI versions.
- Added a strict inventory schema, synthetic example, and regression tests for environment-secret exclusion, version redaction, ambiguous Cursor command avoidance, and exclusive owner-only output creation.
- Documented the H0-03 mapping and explicit limits: no authentication, provider execution, worker isolation test, network request, or service mutation is performed.
- H0 remains incomplete until real provider and worker evidence and owner decisions are recorded.

# Changelog

## Unreleased — Brain ingestion, ownership, and H0 spike contracts

- Added immutable source-ingestion event schema with idempotency, raw/normalized digests, scope boundaries, revision links, and quarantine disposition.
- Defined content-addressed write-once storage, scope-aware deduplication, source revisioning, and ingestion security requirements.
- Added Engineering OS ownership-claim schema and concurrency policy covering path overlap, atomic multi-path acquisition, leases, and fencing tokens.
- Added a pure path normalization/conflict helper and unit tests; it is not a distributed scheduler.
- Added H0 evidence schema and repeatable provider/worker spike protocol. Example evidence is explicitly marked `not_run`; no runtime results are claimed.
- Expanded contract fixtures and cross-record validation; updated the roadmap to six active contract milestones.

## Unreleased — Brain ingestion, ownership, and H0 spike contracts

- Added immutable source-ingestion event schema with idempotency, raw/normalized digests, scope boundaries, revision links, and quarantine disposition.
- Defined content-addressed write-once storage, scope-aware deduplication, source revisioning, and ingestion security requirements.
- Added Engineering OS ownership-claim schema and concurrency policy covering path overlap, atomic multi-path acquisition, leases, and fencing tokens.
- Added a pure path normalization/conflict helper and unit tests; it is not a distributed scheduler.
- Added H0 evidence schema and repeatable provider/worker spike protocol. Example evidence is explicitly marked `not_run`; no runtime results are claimed.
- Expanded contract fixtures and cross-record validation; updated the roadmap to six active contract milestones.

## Unreleased — Brain ingestion, ownership, and H0 spike contracts

- Added immutable source-ingestion event schema with idempotency, raw/normalized digests, scope boundaries, revision links, and quarantine disposition.
- Defined content-addressed write-once storage, scope-aware deduplication, source revisioning, and ingestion security requirements.
- Added Engineering OS ownership-claim schema and concurrency policy covering path overlap, atomic multi-path acquisition, leases, and fencing tokens.
- Added H0 evidence schema and repeatable provider/worker technical-spike protocol. Example evidence is explicitly marked `not_run`; no runtime results are claimed.
- Expanded contract fixtures and cross-record validation; updated the roadmap to six active contract milestones.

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
