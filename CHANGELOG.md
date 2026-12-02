## Unreleased

### Phase 8 — Production Engineering capability pack

- Promotes the reserved production-engineering directory into a registered capability pack.
- Adds 20 specialist roles across eight departments, with Sol and Luna documented as coordination identities.
- Adds seven workflows, five policies, three evidence/role contracts, and five project/engineering/operations templates.
- Integrates the pack with the safe installer and registry.
- Keeps the Remote AI Hub server, workers, secrets, and production runtime outside this template repository.

# Changelog

## Unreleased — Universal AI Development Platform

- Added monitoring, orchestration, and hybrid operating modes, independently configurable from supervised, semi-autonomous, and highly autonomous policies.
- Added organization/project/workflow/task/session policy inheritance, capability-level decisions, immutable execution snapshots, and payload-bound approvals.
- Added external coding-agent integration contracts for managed, observed, and attached sessions, including local companion and normalized event ingestion.
- Added platform API, logical storage, task lifecycle, SSE, and dashboard metric contracts.
- Added execution profile schema, reusable presets, and standard-library validation.
- Extended the machine-readable roadmap with eight universal-platform phases (U1–U8).

## Unreleased — AI Native platform integration

- Added integrated boundaries for Global Brain, BrainSystem, Project Brain, Engineering OS, AI Coding Hub, remote infrastructure and target projects.
- Preserved the existing seven-phase repository roadmap; documented the 2026-11-29 branch/PR progress snapshot.
- Added specialized agent role and orchestration contracts, including task states, immutable runs, scoped workspaces, approvals and evidence gates.
- Added Engineering OS dashboard specification with traceable size-weighted progress calculations.
- Clarified that .ai/ is the intended canonical target-project AI configuration boundary while core/instructions/AGENTS.md remains this repository's shared instruction source.
- Recorded that the dashboard, Brain services and Hub runtime are not implemented in this template repository.
- Added ADR 0003 to prevent duplicated registries, task ledgers and knowledge stores.

## 0.3.0

### Phase 6 — Regression hardening

- Expanded installer integration coverage from 6 to 11 tests.
- Added idempotent re-installation, upgrade rollback, post-install file drift, lockfile drift and symlink-path regression tests.
- Made rollback verify transaction lockfile, installed file hashes and backup hashes before restoring any file.
- Made rollback abort without partial restoration when project files changed after installation.
- Removed the installer-created lockfile when rolling back a first-time installation.
- Added a provider-by-provider runtime smoke-test matrix with evidence requirements for Claude Code, Codex, Cursor, Gemini CLI and Grok Build.
- GitHub Actions passed provider validation, pack validation and all 11 installer tests on the Phase 6 branch.

### Phase 5 — Safe installer foundation

- Added dependency-aware pack resolution.
- Added explicit per-file install mappings to pack manifests.
- Added installer/manage.py with plan, dry-run, apply, status and rollback commands.
- Added project lockfile ownership records and SHA-256 drift detection.
- Added backup/restore and path traversal protections.
- Added temporary-repository integration tests.
- Kept legacy copy-into.sh behavior intact during migration.
- Limited the new manager to .ai/vendor/; native provider wiring and managed project files remain out of scope until their merge strategies are separately tested.

### Phase 4 — Capability pack contracts

- Added a Draft 2020-12 JSON Schema for pack manifests.
- Documented pack boundaries, dependencies, supported providers and installation expectations.
- Added a standard-library validator for the registered pack catalog, dependencies, cycles, provider/skill references and pack file mappings.
- Kept production-engineering unregistered until it has reusable content and a tested installation path.


## Unreleased — Claude-first routing and AI runtime efficiency

- Added an 11-phase plan for Claude subscription-first usage optimization, capability-aware routing, bounded orchestration, worktree isolation, cross-provider handoff, benchmarks, and observability.
- Added a model-routing policy with Haiku/Sonnet/Opus task classes, Fable disabled pending runtime verification, two-worker/two-retry limits, and explicit external-provider approval.
- Added schemas for AI usage events, routing decisions, and provider handoff packages.
- Separated measured usage, billable API cost, API-equivalent estimates, and subscription allowance observations.
- Runtime collectors, adapters, orchestration, benchmark execution, and dashboard remain planned.
