## Unreleased — Phase 10 Personal Visibility Agency

- Added a reusable personal-visibility capability pack and distributable skill.
- Added six specialist role definitions, profile-audit, weekly-content, and community-engagement workflows.
- Added publishing/engagement approval policy, task board, ticket template, content brief, and profile audit templates.
- Added social content and account-audit schemas with synthetic fixtures and validation gates.
- Added AI Employees, OpenCompany, GitHub Squad, YouTube Agency, and GitHub topic research evaluation.
- Added an optional OpenCompany employee-runtime assessment and adapter contract covering delegation, scoped memory, Temporal schedules, browser/tool boundaries, social connector gaps, exact-payload approvals, self-hosting, and maturity.
- Added a versioned OpenCompany capability fixture and extended Personal Visibility validation with runtime-specific system-of-record, approval, browser and connector safety assertions.
- Added optional runtime adapter instructions to the Personal Visibility installer manifest; OpenCompany remains optional and is not installed by the pack.
- Added Phase 10 roadmap, data model, and platform integration documentation. No live account access or publication is claimed.

# Changelog

## Unreleased — Phase 10 Agent Intelligence & Compatibility

- Added provider-independent Agent Intelligence architecture, keeping AgentMemory canonical and separating roles from provider/model routing.
- Catalogued the seven supplied prompt/agent research repositories as untrusted, metadata-only research inputs; no prompt corpus is vendored.
- Added research provenance, license-review, quarantine, and human-promotion governance.
- Added JSON Schema contracts for research sources, agent profiles, and compiled context packages.
- Added a standard-library validator and synthetic research-source fixtures.
- Added an eight-milestone Phase 10 roadmap track and progress charts; G1 is in progress and G2–G8 remain planned.
- Reconciled Phase 9 roadmap registry states for B3, E3, and H0 with the Phase 9 documentation.
- No live context compiler, AgentMemory schema migration, provider adapter runtime, prompt ingestion service, or evaluation engine is claimed.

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


## Unreleased — Phase 10 Agent Intelligence

- Add provider-neutral agent definition, context manifest, and workflow DAG schemas.
- Add seven bounded agent profiles, anti-job and approval policies, context compilation guidance, and reusable profile/workflow templates.
- Register the `agent-intelligence` capability pack and add validation for profile permissions, workflow dependencies, context isolation, and runtime compatibility declarations.
- Document Phase 10 milestones, data, charts, and the explicit boundary between reusable contracts and unimplemented Hub/Engineering OS runtime services.
