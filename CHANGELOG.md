## Unreleased — Phase 10 account-aware social growth

- Added a private social-account inventory and growth-plan schema using opaque account references.
- Separated social subscription tiers, individual entitlements, and operational/API access evidence.
- Added an offline deterministic growth planner with explicit fit weights and fail-closed eligibility.
- Added synthetic account fixtures, regression tests, Q10 roadmap/task tracking, and account authorization blockers.
- Kept social-platform accounts separate from AI coding-provider subscription inventories; no real account or billing data is included.

## Unreleased — Phase 10 Personal Visibility Agency

- Added a reusable personal-visibility capability pack and distributable skill.
- Added six specialist role definitions, profile-audit, weekly-content, and community-engagement workflows.
- Added publishing/engagement approval policy, task board, ticket template, content brief, and profile audit templates.
- Added social content and account-audit schemas with synthetic fixtures and validation gates.
- Added AI Employees, OpenCompany, GitHub Squad, YouTube Agency, and GitHub topic research evaluation.
- Added Phase 10 roadmap, data model, and platform integration documentation. No live account access or publication is claimed.

# Changelog

## Unreleased — Personal Visibility operating contracts

- Added a timezone-aware recommended routine schedule with budgets, dependencies, pause/recovery behavior, and no automatic external actions.
- Added an append-only user correction and voice-learning policy with explicit precedence and immutable safety controls.
- Added a performance-review workflow, weekly report, voice profile, and correction-record templates.
- Registered all new artifacts in the Personal Visibility install manifest and extended role contracts and the task board.
- No schedules are activated and no social accounts are accessed or modified.


## Unreleased — Personal Visibility offline rehearsal

- Added an explicitly synthetic 30-day reporting fixture for LinkedIn, X, GitHub, and blog metrics.
- Added deterministic validation for date windows, platform-native metrics, privacy/credential exclusion, and zero external writes.
- Added CI coverage, reproducible Markdown reporting, and a charted dry-run report. Live profile auditing and publishing remain blocked pending explicit authorization.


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


## Unreleased — Phase 10 R10.5 private social-account capture

- Added an offline, operator-guided CLI to capture one or more social-platform accounts using opaque local references.
- Added strict schema validation, secret/email/handle/URL/numeric-ID rejection, and account-UI evidence requirements for verified plan tiers and individual premium entitlements.
- Added private file handling (0600 files, 0700 newly created parent directories), no-overwrite-by-default, explicit append, duplicate-alias rejection, and symlink-input rejection.
- Extended growth-plan output to preserve plan and premium-entitlement verification source/time; evidence expires after 30 days and stale features become unknown/conditional.
- Added Markdown/JSON reports showing account plan tier, evidence, eligibility, fit scores, premium dependencies, and a Mermaid chart.
- Added regression coverage for verified/unverified plan evidence, entitlement provenance, privacy, file permissions, and tier-neutral scoring.
- No real account was connected or inspected; live profile audit and growth experiments remain blocked pending explicit account authorization.
