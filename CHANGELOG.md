# Changelog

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

## Unreleased — Phase 10 Brain Agent Workforce

- Added provider-neutral specialist agent definitions and a machine-readable workforce registry.
- Added durable workflow contracts for research-to-knowledge, goal-to-learning, and knowledge-to-content.
- Added learning journey and source-grounded content brief schemas with representative fixtures.
- Added deterministic validation for agent permissions, workflow dependencies, approval gates, and fixtures; wired it into CI.
- Documented Phase 10 architecture, implementation subphases, repository boundaries, safety controls, and runtime work still outstanding.
- No live agent runtime, personal Brain data, publishing credentials, or external publishing integrations are included.

## Unreleased — Phase 12 Workspace-wide Agent and Brain Integration

- Added a machine-readable workspace orchestration policy and Draft 2020-12 schema.
- Defined Sol as advisor and Luna as runner with Claude Opus/Haiku mappings and user-configured model IDs for other providers.
- Added optional provider discovery rules, Git worktree isolation, task lifecycle requirements, and human approval gates.
- Added privacy-first Brain defaults: read-only access, allowlist indexing, sensitive-data exclusions, and relative-path-only inventory.
- Added a representative workspace inventory fixture and standard-library regression validator.
- Added a read-only workspace inventory CLI with Git/worktree discovery, optional bounded provider version probes, and an explicit allowlisted output path.
- Added temporary-workspace tests for repository discovery, worktree markers, generated-directory pruning, external symlink blocking, and output-path enforcement.
- Documented the six-phase rollout and separated contract progress from runtime verification.
- No private Brain content, local absolute paths, credentials, live provider execution, or orchestration runtime is included.

- Added a workspace-local JSON overlay for custom code/knowledge roots without changing tracked privacy, provider, Git, or approval policy.
- Added strict relative-path, traversal, duplicate-root, and config-symlink validation plus regression coverage and an overlay schema/fixture.
