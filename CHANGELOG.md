# Changelog

## Unreleased — Claude Code 2.1.321+ release compatibility (Phase C8)

- Added a 16-feature release capability registry and Draft 2020-12 schema for Fable 5.2, cloud environment setup, storage cleanup, usage recommendations, idle compaction, model-switch summaries, queued-message recovery, one-turn ultrathink, and auto-mode setup.
- Added tier-aware Fable policy using P8/P9 evidence: exact `claude-fable-5-2` model visibility and separate Fable usage are required; promotional windows are date-bounded and never treated as permanent entitlement.
- Added safety policy for model-invisible API-key forms, domain approvals, dirty worktree deletion, approved CLAUDE.md diffs, idempotent queued-message restoration, and narrow auto-mode allowlists.
- Extended the Claude Ultra pack, install manifest, skill, and validator. Runtime implementation remains owned by Claude Code and the separate AI Coding Hub.
- C8 contract artifacts: 12/12 subphases; runtime feature verification: 0/16. CI and review pending.


## Unreleased — Claude Ultra Engineering Efficiency (Phase C1)

- Added a seven-phase Claude Ultra subscription-only efficiency workstream under Agent Intelligence.
- Added normalized Claude Code usage-event and efficiency-benchmark JSON Schemas.
- Added synthetic fixtures and a standard-library validator; fixtures make no real-world productivity or quota claims.
- Added a Claude-only capability pack and installable skill for model routing, context/cache efficiency, and bounded concurrency.
- Documented subscription/API billing separation, explicit allowance-observation provenance, and the prohibition on inferring quota from token counts.
- Kept runtime collectors, orchestration, storage, and dashboards in the separate AI Coding Hub boundary.
- C1 contract foundation is complete; C2–C7 remain planned. Runtime implementation remains 0/7 phases.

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
