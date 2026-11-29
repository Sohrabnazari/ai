# Changelog

## Unreleased

### Phase 8 — Architecture Learning Lab

- Added a reusable architecture-learning-lab skill and capability pack.
- Specified an Order Management System domain for comparing monolith, layered, hexagonal, CQRS, event-driven, modular-monolith, and microservices implementations.
- Added an eight-phase target-project roadmap, architecture advisor and legacy PHP/Node.js analyst prompts, and project-generation templates.
- Defined shared domain invariants, evidence requirements, and reproducible benchmark data rules.
- Kept generated application source, target-specific tickets, and benchmark results outside this generic kit repository.
- Target-project generation and executable architecture implementations remain pending target repository selection.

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
