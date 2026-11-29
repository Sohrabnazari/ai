## Unreleased

### Claude Opus-led parallel engineering workflow

- Makes Opus the actual Claude Code main-session model; removes reliance on the non-native `advisorModel` setting.
- Forces all Claude Code subagents to Haiku and adds an isolated `ticket-worker` subagent for one approved task per worktree.
- Adds dependency-aware scheduling, bounded default concurrency, locked file ownership, and shared-side-effect conflict checks.
- Adds independent verification/review against the exact task worktree and commit, evidence-backed completion, and one PR per task under Opus coordination.
- Adds the configurable 15-stage software engineering lifecycle and expands Jira-like task/board templates.
- Updates pack manifests, legacy installer model merging, documentation, and pack validation.

## Unreleased

### Phase 8 — Production Engineering capability pack

- Promotes the reserved production-engineering directory into a registered capability pack.
- Adds 20 specialist roles across eight departments, with Sol and Luna documented as coordination identities.
- Adds seven workflows, five policies, three evidence/role contracts, and five project/engineering/operations templates.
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
- Added a provider-by-provider runtime smoke-test matrix with evidence requirements for Claude Code, Codex, Cursor, Gemini CLI, and Grok Build.\n- GitHub Actions passed provider validation, pack validation, and all 11 installer tests on the Phase 6 branch.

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
