## Unreleased — Phase 13 Free-tier eligibility correction

- Treats a verified Free plan with `subscription_status=not_applicable` and `billing_mode=included` as account-eligible when authentication and model access evidence are present.
- Keeps dispatch blocked unless the account has a fresh, authoritative available-quota signal; Free plans are not treated as unlimited.
- Adds a guided-capture regression test for the Free account state and documents the eligibility rule.
- Does not inspect or commit any real provider account data.

## Unreleased — Phase 13 local provider CLI and plan-tier discovery

- Added an executable-presence-only doctor for OpenAI Codex, Claude Code, Grok, Cursor Agent, and Gemini CLI candidates; no provider command is executed.
- Added a guided capture flow for plan tier, exact plan label, subscription state, billing mode, self-reported authentication, and explicitly observed model access.
- Stores the inventory only under the local XDG config directory by default, with owner-only file permissions; repository paths, symlink destinations, and duplicate aliases are rejected unless explicitly replaced.
- Reports plan/account eligibility separately from dispatch eligibility; quota remains unknown and cannot be inferred from a paid tier or installed CLI.
- Added offline regression coverage and CI wiring. No real account, plan, credential, or quota was inspected.

## Unreleased — Phase 13 provider account entitlement discovery

- Added a provider-neutral, strict account entitlement inventory schema and empty local-private template.
- Separated observed plan tier, authentication status, explicit model/feature access, billing mode, and quota evidence.
- Added fail-closed account eligibility and dispatch eligibility checks; unknown, estimated, stale, or unavailable quota cannot authorize dispatch.
- Added an offline standard-library CLI for init, validate, and report; initialization refuses overwrite and writes owner-only files.
- Added synthetic fixtures, regression tests, and an isolated GitHub Actions workflow.
- Added six Phase 13 subphases to the machine-readable roadmap; five contract/tooling work packages have artifacts, while official provider account/quota adapters remain planned.
- No real user account, premium tier, credential, quota, or provider account API was inspected; no populated account inventory is committed.

# Changelog

## Unreleased — Phase 12 P8 offline-first mode

- Added an offline/online operation policy that distinguishes local repository work from remote inference, Git, search, MCP, and sync operations.
- Added read-only local runtime discovery for Ollama, llama.cpp, and LM Studio without network calls, server startup, model downloads, or credential inspection.
- Added an offline capability profile schema that separates operator-declared plan labels from authoritative entitlement evidence.
- Added fail-closed classification and local fallback gating; a local runtime and model artifact are insufficient without a successful smoke-test record.
- Kept Claude subscription inference network-dependent and API/external-provider billing fallback disabled.
- Added isolated CI validation and regression coverage. Real-host offline acceptance and local inference smoke evidence remain pending.

## Unreleased — Phase 12 P7 usage-aware recovery

- Added versioned checkpoint, authoritative subscription-usage gate, and append-only recovery-event schemas.
- Added a policy registry that bounds concurrency to two sessions and retries to two, prohibits API/external-provider fallback, and requires human approval for resume.
- Added synthetic checkpoint/usage/event fixtures, a standard-library consistency validator, and regression tests for unknown usage, estimated quota, invalid transitions, approval gates, and privacy exclusions.
- Reused the Phase 11 usage-event contract and Phase 12 P6 runtime capability ledger; no duplicate usage ledger or live scheduler is introduced.
- P7 contract work is in progress; runtime checkpoint storage and live pause/resume evidence remain pending.

## Unreleased — Phase 12 P6 Claude Code runtime compatibility evidence

- Added a versioned capability evidence schema and an explicitly unverified example for sessions, subagents, worktrees, cancellation, and structured output.
- Added a private local evidence ledger that captures only CLI version/host metadata and SHA-256 evidence digests; raw prompts, output, credentials, and private paths are never stored.
- Added a runbook with bounded operator-run test scenarios and exact CLI references.
- Reused PR #61's existing Haiku JSON preflight rather than duplicating its bounded edit test.
- Added standard-library regression tests and CI validation. Live authenticated runtime checks remain pending; P6 is in progress, not complete.

## Unreleased — Phase 12 Portable Claude Max machine kit

- Added a cross-platform prerequisite bootstrap planner for Linux package managers, Homebrew, and WinGet.
- Added read-only, install-method-specific Claude Code upgrade guidance; updates are never run automatically.
- Added read-only detection and dry-run planning plus an explicit apply command restricted to fixed package-manager argument vectors (no shell execution).
- Kept Linux native Claude Code installation as an operator-run step; no remote install script is executed by the bootstrap.
- Added cross-platform plan and execution-safety regression tests.
- Updated Phase 12 P4 state to in progress; real-machine smoke tests remain pending.

- Added a strict, versioned machine-profile schema and a Claude Code / Max profile that inherits model selection from local Claude Code settings.
- Added machine detection and doctor commands for Git and Claude Code prerequisites without inspecting authentication state.
- Added credential-safe profile export/import with SHA-256 verification, strict archive-member checks, overwrite protection and timestamped backups.
- Added regression tests for profile validation, secret rejection, archive integrity, unsafe archive entries and overwrite behavior.
- Kept project pack installation, provider-native settings and the remote AI Hub runtime within their existing ownership boundaries.
- No subscription credential transfer, API entitlement, quota pooling, cross-platform dependency bootstrap or live orchestration runtime is claimed.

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


## Unreleased — Phase 12 P8 account entitlement preflight

- Added a local-only Claude Ultra entitlement snapshot tool based on operator-observed account plan and Claude Settings > Usage data.
- Added fail-closed checks for non-Ultra/unknown plans, unverified Ultra status, stale usage observations, API-key/provider overrides, and Usage credits pay-as-you-go fallback.
- Kept snapshots under the user's private XDG config directory; the tool never reads OAuth/session credentials or uploads account data.
- Added synthetic fixtures, regression tests, and isolated CI validation.
