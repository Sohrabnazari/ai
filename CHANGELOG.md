# Changelog

## Unreleased — Media Production Pipeline

- Extended the existing media-production capability with a Node.js + FFmpeg + Docker execution specification.
- Documented container reproducibility, non-root execution, codec verification, safe process invocation, input isolation, resource limits, cancellation, ffprobe validation, and independent test evidence.
- Updated the media-production skill, integration contract, pack manifest, and README to make the execution profile discoverable and installable.
- The new material is documentation and implementation guidance only; no Docker image, Node adapter, FFmpeg runtime, or live media-processing integration is claimed as implemented or tested.

## Unreleased — Phase 11 Media Production Pipeline

- Added a provider-neutral media-production capability pack and agent skill for optional OpenMontage, HyperFrames, and VoiceStudio workflows.
- Added production-brief and run-evidence schemas, templates, fixtures, and validation.
- Added tool responsibility, license, consent, approval, architecture, and integration-boundary documentation.
- Added a six-phase roadmap and an Ahriman 60-second cinematic pilot brief.
- Updated the platform roadmap to 45 milestones and added Phase 11 progress data/charts.
- No upstream applications, adapters, API keys, model weights, or rendered media are claimed as installed or tested.

## Unreleased — Phase 10 Agent Intelligence & Compatibility

- Added provider-independent Agent Intelligence architecture, keeping AgentMemory canonical and separating roles from provider/model routing.
- Catalogued the seven supplied prompt/agent research repositories as untrusted, metadata-only research inputs; no prompt corpus is vendored.
- Added research provenance, license-review, quarantine, and human-promotion governance.
- Added JSON Schema contracts for research sources, agent profiles, and compiled context packages.
- Added a standard-library validator and synthetic research-source fixture.
- Added an eight-milestone Phase 10 roadmap track and progress charts; W1 is in progress and W2–W8 remain planned.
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
