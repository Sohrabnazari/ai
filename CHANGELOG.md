## Unreleased — H0 redacted host inventory collector

- Added a standard-library, read-only inventory utility for OS/kernel/architecture, CPU/RAM, allowlisted storage mount points, Docker availability/version, and installed provider CLI versions.
- Added a strict inventory schema, synthetic example, and regression tests for environment-secret exclusion, version redaction, ambiguous Cursor command avoidance, and exclusive owner-only output creation.
- Documented the H0-03 mapping and explicit limits: no authentication, provider execution, worker isolation test, network request, or service mutation is performed.
- H0 remains incomplete until real provider and worker evidence and owner decisions are recorded.

# Changelog

## Unreleased

### Architecture Learning Lab — Phase 2
- Added a traditional Fastify/TypeScript monolith backed by PostgreSQL 16.
- Added initial schema migration, deterministic product seeder, health/products/orders/payment/cancel/report endpoints, and persisted idempotency.
- Added transaction-based inventory reservation, immutable order-line snapshots, fake payment attempts, and paid-only sales aggregation.
- Added PostgreSQL integration tests for all 16 shared behavioral scenarios and CI typecheck/test steps.
- Added Phase 2 architecture notes and updated the roadmap progress to 19.8% ticket workflow progress; no phase or architecture variant is marked verified until CI and review gates pass.

### Architecture Learning Lab — Phase 1
- Added the approved generic Order Management System reference project under examples/architecture-learning-lab/.
- Added domain invariants, order state machine, idempotency, transaction, consistency, and error rules.
- Added OpenAPI 3.1 contract, 16 language-neutral behavioral scenarios, deterministic fixtures, architecture matrix, and ADR-0001.
- Added dependency-free contract validation and a GitHub Actions validation step.
- Added progress board and chart data; Phase 1 is in review, with no architecture implementation or benchmark claimed complete.
- Clarified the approved educational-example exception while keeping reusable core/providers/packs/skills generic.

### Phase 8 — Architecture Learning Lab capability
- Added reusable architecture-learning-lab capability pack and skill.
- Added eight-phase roadmap, architecture advisor, legacy PHP/Node.js analyst, project templates, comparison record, and benchmark CSV schema.
- Kept real legacy source, credentials, customer data, and target-specific artifacts out of reusable kit directories.

## 0.3.0

### Phase 6 — Regression hardening
- Expanded installer integration coverage from 6 to 11 tests.
- Added idempotent re-installation, upgrade rollback, post-install file drift, lockfile drift, and symlink-path regression tests.
- Made rollback verify transaction lockfile, installed file hashes, and backup hashes before restoring.
- Made rollback abort without partial restoration when project files changed after installation.
- Added provider-by-provider runtime smoke-test matrix for Claude Code, Codex, Cursor, Gemini CLI, and Grok Build.
- GitHub Actions passed provider validation, pack validation, and all 11 installer tests on the Phase 6 branch.

### Phase 5 — Safe installer foundation
- Added dependency-aware pack resolution, per-file install mappings, lockfile ownership, SHA-256 drift detection, backup/restore, path traversal protections, and temporary-repository tests.
- Kept legacy copy-into.sh behavior intact; new manager stages .ai/vendor only.

### Phase 4 — Capability pack contracts
- Added pack manifest schema, catalog validator, dependency checks, and provider/skill reference validation.
- Kept production-engineering unregistered until it has reusable content and a tested installation path.
