## Unreleased

### Backend architecture and Express-to-Hono migration reference

- Extends the production-engineering pack with a beginner-friendly guide to Clean Architecture, use cases, repositories, dependency injection, DDD-lite, SOLID, and Hono/NestJS trade-offs.
- Adds an Express-to-Hono reservation migration case study, an eight-phase reference roadmap, a per-module migration record, and a domain-rules catalog.
- Adds explicit backend lead/developer guidance for dependency direction, thin routes, ports/adapters, and evidence-based migration.
- Keeps the database and ORM undecided until legacy models, queries, relationships, and transaction requirements are inspected.
- Adds standard-library validation for roadmap status counts and progress; no reservation application implementation is claimed.

### Phase 8 — Production Engineering capability pack

- Promotes the reserved production-engineering directory into a registered capability pack.
- Adds 20 specialist roles across eight departments, with Sol and Luna documented as coordination identities.
- Adds seven workflows, five policy documents, three evidence/role contracts, and five project/engineering/operations templates.
- Integrates the pack with the safe installer and registry.
- Keeps the Remote AI Hub server, workers, secrets, and production runtime outside this template repository.

# Changelog

## 0.3.0

### Phase 6 — Regression hardening

- Expanded installer integration coverage from 6 to 11 tests.
- Added idempotent re-installation, upgrade rollback, post-install file drift, lockfile drift, and symlink-path regression tests.
- Made rollback verify the transaction lockfile, installed file hashes, and backup hashes before restoring any file.
- Made rollback abort without partial restoration when project files changed after installation.
- Removed the installer-created lockfile when rolling back a first-time installation.
- Added a provider-by-provider runtime smoke-test matrix with evidence requirements for Claude Code, Codex, Cursor, Gemini CLI, and Grok Build.
- GitHub Actions passed provider validation, pack validation, and all 11 installer tests on the Phase 6 branch.

### Phase 5 — Safe installer foundation

- Added dependency-aware pack resolution.
- Added explicit per-file install mappings to pack manifests.
- Added `installer/manage.py` with plan, dry-run, apply, status, and rollback commands.
- Added project lockfile ownership records and SHA-256 drift detection.
- Added backup/restore and path traversal protections.
- Added temporary-repository integration tests.
- Kept legacy `copy-into.sh` behavior intact during migration.
- Limited the new manager to `.ai/vendor/`; native provider wiring and managed project files remain out of scope until their merge strategies are separately tested.

### Phase 4 — Capability pack contracts

- Added a Draft 2020-12 JSON Schema for pack manifests.
- Documented pack boundaries, dependencies, supported providers, and installation expectations.
- Added a standard-library validator for the registered pack catalog, dependencies, cycles, provider/skill references, and pack file mappings.
- Kept production-engineering unregistered until it has reusable content and a tested installation path.
