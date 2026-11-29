# Changelog

## Unreleased — Runtime evidence template validation and privacy fix

- Fixed the R5.1 template so it includes all schema-required billing provenance fields and validates before writing.
- Unknown feature, model, usage, and billing observations now retain null verification timestamps; non-unknown observations require real timestamps.
- Enforced mode-0700 parent directories, mode-0600 files, symlink rejection, repository-path rejection, and overwrite refusal.
- Added regression coverage for schema consistency, timestamp invariants, shared directories, and symlink paths.
- Limited the affected CI workflows to PR open/reopen/ready-for-review and manual dispatch; no per-commit push or synchronize runs.

## Unreleased — Phase 12 P8 account entitlement and premium-tier discovery

- Added a provider-neutral account entitlement snapshot schema and subscription-first routing policy.
- Added fail-closed eligibility checks for account state, authentication freshness, plan evidence, exact model capability, and authoritative usage freshness.
- Added account selection rules: one eligible subscription may be recommended; multiple eligible subscriptions require operator choice; API candidates are approval-gated and never selected automatically.
- Explicitly prohibited plan-tier-as-capability inference, quota pooling, identity switching, automatic rotation, automatic upgrades, and silent API fallback.
- Added an Anthropic/Claude plan catalog and operator-guided local evidence helper for /status, /usage, /model, and Settings > Billing. No provider login, private API call, or credential read is performed.
- Added synthetic Max/Ultra/unknown fixtures, privacy/freshness/selection regression tests, and a dedicated CI workflow that also re-runs inherited P7 recovery tests.
- P8 remains a draft contract slice: local-private inventory storage, provider-specific discovery adapters, and live Hub routing remain future runtime work.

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


## Unreleased — Phase 12 P8 account entitlement discovery

- Added a provider-neutral, privacy-safe account entitlement snapshot schema and a synthetic fixture.
- Added a tier-aware eligibility policy that prefers already connected eligible accounts but requires fresh authentication and runtime model/tool capability evidence.
- Explicitly disabled quota pooling, account identity switching, automatic account rotation, automatic plan upgrades, and unapproved API fallback.
- Added a standard-library contract validator, safety regression tests, and a dedicated GitHub Actions workflow.
- Real account inventory and provider entitlement adapters remain local-runtime work; no live account was queried and no real account details are committed.

- Added the first provider-specific Claude account profile, published-plan entitlement catalog, local doctor/template/validate/recommend commands, and synthetic Free/Max/Ultra/unknown fixtures. Verified Ultra behavior is gated by explicit verification; plan tier never raises the two-session concurrency cap.
- Added explicit active/trial/expired/suspended subscription status and fresh authentication evidence; stale authentication, expired/suspended plans, unknown status, stale usage, and unverified model access fail closed.
- Corrected Opus availability to follow the exact aliases observed through `/model`, including Pro accounts when the runtime reports Opus; plan tier is not used as a model-access proxy.
- Hardened template creation: home-directory expansion, refusal to write inside this public repository, mode `0600`, and no overwrite of an existing local snapshot.
- Wired Claude-specific recommendation tests into the dedicated P8 workflow, including auth freshness, Pro/Opus evidence, and private template creation.


## Unreleased — Claude Code 2.1.321 release adoption

- Added a versioned capability catalog and schema for cloud environment setup, storage cleanup, usage diagnostics, one-turn ultrathink, auto-mode trust setup, filesystem write boundaries, idle compaction, incremental prompt updates, queued-message restoration, and Fable 5.2.
- Added a release adoption plan with eight work packages, explicit CLI/Desktop/Cloud/Hub ownership, safety gates, runtime acceptance evidence, and progress reporting.
- Marked supplied release notes as unverified pending official-source cross-check and local runtime probes; no provider account was queried.
- Marked the Pro/Team Standard Fable promotion as expired after November 16, 2026; Fable access and reset eligibility still require account-specific evidence.
- Added standard-library catalog validation and regression tests; no live provider integration or account data is included.

- Expanded the 2.1.321 adoption contract with the exact `/storage` inactive-task and dirty-worktree behavior, `/usage` repair prompt/diff flow, configurable idle compaction, summarize-before-model-switch, Fable performance caveat, and 2.1.318 IDE extension behavior.
- Added an explicit account-by-account entitlement checklist: plan tier, billing mode, cloud setup access, exact model alias, current usage/reset evidence, and operational connectivity are independent checks.

- Cross-checked the Fable model and selected 2.1.314/2.1.318/2.1.321 changes against the official changelog; recorded unmatched desktop-newsletter claims as unverified and added Team/Enterprise organization-entitlement gates.

- Added a private P8-backed release account evaluator, explicit Fable credit/reset evidence gates, and expanded the Claude account entitlement helper's validation/tests.
- Verified Fable launch-offer dates and Team/Max/Ultra plan treatment against Anthropic's official help-center terms; per-capability release evidence now distinguishes documented from unverified desktop claims.

## Unreleased — Claude 2.1.321 account-aware runtime readiness

- Added an offline evaluator joining existing P8 account snapshots to separately captured Claude runtime evidence.
- Added versioned runtime evidence for CLI version, desktop/terminal/cloud surfaces, commands, effort levels, exact model aliases, feature availability, authoritative usage, and billing/reset status.
- Added fail-closed per-feature readiness checks for cloud environment setup, Fable 5.2, storage, usage, idle compaction, queued-message restoration, ultrathink, auto-mode trust, and other release capabilities.
- Required exact Team Premium plan labeling for the Fable reset path; a generic Team or similar label cannot inherit Premium entitlement.
- Added synthetic regression tests and wired schema validation plus account-aware tests into release CI. No live account was queried and no credentials or private snapshots were committed.

- Tightened dispatch provenance: operator-asserted-only authentication, plan, or runtime-version evidence cannot authorize cloud or Fable dispatch; provider/CLI/manual-import evidence must be observed and fresh.

- Added multi-account reporting by capability: each account is evaluated against its own paired runtime evidence, and multiple eligible accounts require operator choice without automatic selection or rotation.
- Tightened account/runtime provenance so operator-asserted-only authentication, plan, and runtime-version observations cannot authorize dispatch.

- Corrected runtime Fable gating: Pro/Team Standard require opted-in usage credits after the promotion, while Max/Ultra/Team Premium retain included Fable allowance; legacy resets are evaluated separately and expire by the official deadline.

- Added a secure local-only runtime evidence template command for Claude Code release readiness; unknown values remain ineligible until manually verified.
