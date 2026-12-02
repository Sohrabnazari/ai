## Unreleased — Phase 11 R3 Codex account authentication preflight

- Added a bounded Codex CLI preflight using codex --version and codex login status.
- Added sanitized account-record output with symbolic aliases, observed auth evidence, and explicit unknown plan/capability/usage fields.
- Added conservative status parsing, timeout/missing-CLI handling, private mode-0600 output, and no-overwrite behavior.
- Updated the provider inventory validator to accept provider_cli/observed authentication without treating it as verified plan, capability, or quota evidence.
- Added synthetic regression coverage and CI commands.
- Fixed an escaped-newline syntax defect in the inherited provider account report discovered during the branch test review.
- No real Codex login, ChatGPT plan, account identity, or usage quota was inspected.

# Changelog

## Unreleased — Phase 11 R3 provider account probes

- Added read-only Claude Code and Codex CLI authentication-status probes using fixed argument arrays and no shell.
- Persisted only sanitized auth state/method labels; raw CLI output, email, config paths, tokens and other response fields are discarded.
- Added explicit operator confirmation for binding a local CLI login to a symbolic account reference.
- Added official-account-portal plan-tier attestation while preserving provider-specific tier labels such as Max 5x/20x and Team Standard/Premium.
- Updated inventory reporting to distinguish account availability from routing readiness; dispatch requires verified auth, plan, capability and authoritative usage evidence.
- Added a synthetic Codex account slot, regression tests, CI checks and R3 A3 documentation. No real accounts were probed.

## Unreleased — Phase 10 Agent Intelligence & Compatibility

- Added provider-independent Agent Intelligence architecture, keeping AgentMemory canonical and separating roles from provider/model routing.
- Catalogued the seven supplied prompt/agent research repositories as untrusted, metadata-only research inputs; no prompt corpus is vendored.
- Added research provenance, license-review, quarantine, and human-promotion governance.
- Added JSON Schema contracts for research sources, agent profiles, and compiled context packages.
- Added a standard-library validator and synthetic research-source fixture.
- Added an eight-milestone Phase 10 roadmap track and progress charts; A1 is in progress and A2–A8 remain planned.
- Reconciled Phase 9 roadmap registry states for B3, E3, and H0 with the Phase 9 documentation.
- No live context compiler, AgentMemory schema migration, provider adapter runtime, prompt ingestion service, or evaluation engine is claimed.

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
