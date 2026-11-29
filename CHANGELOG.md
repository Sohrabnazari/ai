# Changelog

## Unreleased — Project template engine

- Added a provider projection registry and schema for Claude Code, Codex, Cursor, Gemini CLI, and Grok.
- Project bootstrap now creates shared AGENTS.md and selected native instruction bridges without overwriting existing files.
- Added additive Gemini settings merge that preserves existing keys and array values; malformed or incompatible settings fail during planning.
- Recorded provider projection actions and file hashes in the project-owned `.ai/project.json`.

- Added a versioned project-template catalog and JSON Schema.
- Added generic, frontend, and frontend-review templates that compose the existing safe capability-pack installer.
- Added visible but non-installable backend, fullstack, monorepo, distributed-systems, and AI-native production archetypes.
- Added project stack marker detection, read-only planning, explicit apply, and a project-owned `.ai/project.json` record.
- Refused to overwrite existing project metadata and preserved the single safe pack installer.
- Added template CLI tests and documented the six-phase delivery plan.
- Provider-native file projections, template upgrades, and cross-stack evaluations remain planned.

## Unreleased — AI Native platform integration

- Added the integrated Global Brain / Project Brain / Engineering OS / AI Coding Hub architecture and explicit ownership boundaries.
- Added the platform data model, including task/run/approval/usage/audit and knowledge provenance entities.
- Added a 37-milestone machine-readable roadmap, dependency graph, and milestone-state chart.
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


## Unreleased — Claude-first routing and AI runtime efficiency

- Added an 11-phase plan for Claude subscription-first usage optimization, capability-aware routing, bounded orchestration, worktree isolation, cross-provider handoff, benchmarks, and observability.
- Added a model-routing policy with Haiku/Sonnet/Opus task classes, Fable disabled pending runtime verification, two-worker/two-retry limits, and explicit external-provider approval.
- Added schemas for AI usage events, routing decisions, and provider handoff packages.
- Separated measured usage, billable API cost, API-equivalent estimates, and subscription allowance observations.
- Runtime collectors, adapters, orchestration, benchmark execution, and dashboard remain planned.
