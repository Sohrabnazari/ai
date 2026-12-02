## Unreleased — GraphRAG knowledge-graph retrieval guidance

- Added an implementation-ready GraphRAG architecture guide for the existing Global Brain and Project Brains, covering hybrid retrieval, ontology-constrained extraction, provenance-bearing assertions, entity resolution, community summaries, query routing, scope isolation and evidence-grounded answers.
- Updated the discussion-to-implementation map and README navigation; reused the existing Brain taxonomy and B3 ingestion contract rather than introducing a second memory system or graph database authority.
- Defined an evidence-led adoption plan and evaluation gates; this is documentation only and does not claim a running GraphRAG service or measured quality improvement.

## Unreleased — Spec-driven coding-agent workflow detail

- Extended the existing design-first engineering playbook with decision-frontier interviews, repository fact-finding versus human-owned decisions, glossary disambiguation, disposable prototypes, explicit specification test seams, context-bounded vertical tickets, dependency-aware parallel implementation, independent two-axis reviews, reviewer-first PR evidence and merge-danger analysis, and governed retrospectives.
- Kept the workflow provider-neutral and reused existing Engineering OS, Agent Intelligence, AI Coding Hub, worker, issue-tracker and approval authorities; no parallel task store, skill registry, scheduler or autonomous merge path was introduced.
- Treated the approximately 150k-token context figure as a heuristic, not a universal model limit; implementation must use verified runtime context capability and measured task size.
- Added skill lifecycle guidance: progressive disclosure where supported, concise entrypoints, explicit boundaries, context-budget accounting, provider compatibility, and owner-reviewed retirement when native capabilities make a skill redundant.
- Documentation-only; runtime workflow implementation and productivity improvements are not claimed.

## Unreleased — Software Agency commercial and client-safety boundaries

- Extended the AI-Native Automation and Agent-Team Patterns guide with qualification/proposal acceptance gates, versioned commercial artifacts, change-request authority and action-bound client communication approvals.
- Added client/project isolation requirements, synthetic identity tests, secret-handling and owner-reviewed reuse of client-derived knowledge.
- Kept Personal Visibility OS as a separate domain and data scope; no second agency blueprint or product-specific data store is introduced.

## Unreleased — Local inference hardware decision record

- Extended the supervised local-worker guide with the discussed single-model 32B Q4 hardware scope and a dated Mac mini M5 Pro 64 GB versus RTX 3090 workstation comparison.
- Marked the historical price and throughput figures as planning estimates, not current quotes or verified benchmarks; requires an exact-host, end-to-end golden-task benchmark before procurement.
- Preserved the replaceable local inference/runtime boundary and avoided a premature multi-GPU or 128 GB+ workstation requirement.

## Unreleased — Herdr multi-agent terminal workspace guide

- Added an operator guide positioning Herdr as an optional, human-facing terminal workspace for the existing Engineering OS / AI Coding Hub architecture.
- Mapped Herdr workspaces, panes, agent status and SSH sessions to existing project/task/worktree ownership without creating another orchestrator, scheduler, task store or agent registry.
- Documented the project constraints: one writer per file, mandatory worktree guard, no permission bypass, company-managed machines only for company repositories, and no agent commits or pushes.
- Verified product naming, supported-agent behavior, CLI/agent automation, persistence/SSH and plugin trust boundaries against official Herdr documentation.
- Kept the Herdr skill personal/global and excluded it from the public repository; no Herdr plugin, runtime integration, installation or pilot is claimed.

# Changelog

## Unreleased — Phase 13 provider-neutral capacity integration

- Added a P8 + Q5 + P13 adapter that joins account entitlement, run-scoped provider usage, and runtime capacity evidence without creating duplicate ledgers.
- Requires an explicitly verified P8 parallel-session capability and source-matrix-approved authoritative usage evidence; manual UI attestation remains human-review-only.
- Extended capacity contracts to provider-specific slots for ChatGPT, Codex, Claude Code, Grok, Cursor and Gemini Apps.
- Preserves provider-native usage windows, separates API billing, blocks Free/unknown/unverified plan scaling, and keeps dispatch authorization with P9.
- Added synthetic fixtures, regression tests, CI integration and operator documentation. No live account adapter or real account data is claimed.

## Unreleased — Phase 12 P9 tier-aware entitlement dispatch evaluator

- Added a deterministic local evaluator that combines P8 account authentication, active subscription, plan provenance, exact runtime model aliases and P7 authoritative usage evidence.
- Added `eligible`, `needs_human`, `paused`, and `blocked` decisions with explicit reason codes; stale/unknown evidence fails closed.
- Kept API and external-provider fallback disabled; Fable requires a separate usage signal and cannot reuse Claude Code quota.
- Made the P9 output explicitly decision-only: `dispatch_authorized=false`, `capacity_check_required=true`, and Phase 13 is named as the capacity authority. P9 does not set concurrency or scale up.
- Added a strict decision schema, synthetic decision fixture, regression tests and CI steps. Hub runtime dispatch and live account verification remain pending.

## Unreleased — Phase 12 P9 Fable 5.2 feature-usage gate

- Added separate, timestamped Fable feature-usage evidence; ordinary Claude `/usage` cannot stand in for the Fable weekly allowance.
- Added Claude Code v2.1.321 minimum-version and exact `claude-fable-5-2` alias enforcement plus tier-specific gates: Max/Ultra/Team Premium use a separate weekly allowance; Pro/Team Standard require enabled usage credits and explicit spend approval after the promotion window.
- Added freshness, source-confidence, near-limit, exhausted-limit, and billing-mode decisions with regression coverage.
- Hardened account snapshots with capture provenance and private template writes; P9 remains a decision evaluator only and does not dispatch sessions.


## Unreleased — P9 advisor/worker model constraints

- Ported strict advisor-to-Opus and worker-to-Haiku requirements into the canonical P9 evaluator policy.
- Added optional role-aware decisions and regression coverage for mismatches, unknown roles, and disabled downgrade behavior.
- Kept P9 free of concurrency fields and dispatch authorization; Phase 13 remains the capacity authority.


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

## Unreleased — Claude Code MCP SDK 2.0 / protocol 2026-07-28

- Added a versioned compatibility registry and schema for the Claude Code 2.1.321 MCP SDK 2.0 runtime and MCP 2026-07-28 negotiation.
- Documented runtime selection thresholds, automatic legacy fallback, Streamable HTTP preference, deprecated SSE, conditional Tasks support, elicitation, channels, and the later 2.1.331 Skills-over-MCP requirement.
- Audited the existing eight-server stdio template without claiming protocol support before local runtime evidence.
- Added an offline validator, ten regression tests, and a dedicated GitHub Actions workflow.
- Preserved the existing MCP server configuration and kept global legacy negotiation disabled; live workstation/server verification remains pending.

## Unreleased — AI Native Engineering Control Plane integration

- Extended the discussion-to-implementation map with Codex plan-tier attestation (PR #153), provider-neutral run usage (PR #154), and the P8 + Q5 + P13 capacity integration (PR #165), keeping plan, authentication, feature entitlement, usage, runtime capacity and dispatch as separate evidence.
- Added implementation-agent acceptance rules for private plan evidence, manual-only provider sources, explicit parallel-session entitlement, synthetic-only fixtures and P9 dispatch authority.
- Linked the agent architecture/safe-operations and supervised local-worker guides from the README.

- Added an integrated implementation guide that composes existing Brain, Engineering OS, AI Coding Hub, Agent Intelligence, multi-agent orchestration and Claude setup contracts without duplicating their state owners.
- Documented the Second Brain's five maturity levels: routed source files, indexed notes, hybrid retrieval, relational knowledge graph, and always-on capture with governed memory promotion.
- Added the Idea-to-MVP workflow, Claude Code instructions/skills/hooks/MCP/plugins/LSP/worktree responsibilities, test-impact analysis, observability and human approval gates.
- Added a read-only modernization and rollback plan for provider, CLI, MCP, skills, plugins, hooks, LSP, project runtimes and agent orchestration.
- Added a machine-readable integration map, schema, standard-library validator, regression tests and CI workflow.
- Runtime services, private Brain data, credentials, live provider account inspection and autonomous merge/deployment remain out of scope.
