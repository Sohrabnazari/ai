# Architecture

This repository is the reusable distribution plane for shared AI engineering instructions, contracts, capability packs, provider projections, and safe project-template installation. It is not a project checkout, personal Brain data dump, or remote runtime deployment.

## Repository layers

| Layer | Path | Owns |
|---|---|---|
| Core | `core/` | Shared provider-neutral rules, contracts, workflows |
| Providers | `providers/` | Native provider loading and configuration examples |
| Packs | `packs/` | Reusable capabilities and explicit dependencies |
| Skills | `skills/` | Distributable skill instructions |
| Schemas / registries | `schemas/`, `registry/` | Validated manifests and machine-readable catalogs |
| Installer | `installer/` | Safe staging, ownership tracking, compatibility entrypoint |
| Target project | User's checkout | Project-specific architecture, code, commands, Project Brain, local overrides |

Terra, Sol, and Luna are roles, not providers. Shared engineering rules have one canonical source: `core/instructions/AGENTS.md`.

## Platform ownership

The complete platform has five planes:

1. **Knowledge:** Global Brain owns reusable knowledge, policies, skills, agents, templates, and evaluations. Each project repository owns its Project Brain.
2. **Engineering workflow:** Engineering OS owns initiatives, tasks, dependencies, ownership claims, approvals, and evidence state.
3. **Orchestration:** AI Coding Hub owns sessions, run attempts, model/provider routing, MCP policy, budgets, and durable orchestration.
4. **Compute:** Remote workers own isolated workspaces and task worktrees; workers are not the source of truth for task state.
5. **Distribution:** This repository owns reusable contracts, provider adapters/examples, packs, skills, schemas, and generators/installers.

Read [the integrated platform blueprint](docs/platform-integration-blueprint.md), [the delivery roadmap](docs/platform-roadmap.md), [the data model](docs/platform-data-model.md), and [implementation boundaries](docs/platform-implementation-boundaries.md).

## Pack catalog and dependencies

The registry is `registry/packs.json`. Every registered pack has a manifest validated by `schemas/pack.schema.json` and `tests/packs/validate.py`.

- frontend: reusable frontend workflows and templates.
- review-loop: review and evidence workflows; declares frontend as a dependency.
- production-engineering: registered, installable engineering organization, workflows, policies, contracts, and templates. Backend framework guides are delivered through this pack; framework-specific external skills remain separately installed.

The dependency graph is acyclic. The safe installer resolves dependencies recursively and installs dependencies before dependents.

The Production Engineering pack includes a framework-independent backend operating model and optional stack profiles such as NestJS. See the [technology and language capability catalog](docs/frontend-engineering/technology-capability-catalog.md) and [NestJS backend guide](packs/production-engineering/guides/nestjs-backend-engineering.md). Guidance does not imply a runtime, dependency, service, or provider integration has been installed or tested.

## Safe installer ownership model

The safe manager is `installer/manage.py`. It is intentionally separate from the legacy `copy-into.sh` during migration.

| Strategy | Behavior |
|---|---|
| create-if-missing | Never overwrites an existing destination |
| replace-if-unmodified | Updates only when the current SHA-256 matches the lockfile's last installed hash; otherwise reports conflict |

Pack files are staged under `.ai/vendor/packs/<pack-id>/`. The project lockfile is `.ai/lock.json`; backups are stored under `.ai/backups/<UTC timestamp>/`.

The manager supports plan, dry-run install, explicit install --apply, status, and rollback. It rejects path traversal, duplicate destinations, unknown packs, dependency cycles, unowned existing files, and locally modified or symlinked managed paths. A conflict aborts before any write. Apply uses temporary files, backups, and atomic replacement.

Rollback checks the transaction lockfile, installed file hashes, and backup hashes before restoring anything. A post-install local edit blocks the entire rollback instead of being overwritten or partially restored.

## Remote AI hub boundary

The remote coding hub is a separate runtime product. Its architecture and H0-H6 implementation plan are documented in `docs/remote-ai-hub-architecture.md` and `docs/remote-ai-hub-implementation-plan.md`. The hub consumes pinned versions of this kit; it owns runtime users, projects, tasks, workspaces, workers, secrets, approvals, usage, and artifacts. Those runtime records do not belong in this template repository.

Prefer a separate `ai-hub` server repository so the kit's release cadence remains independent from database migrations, server deployments, and worker images. Private Global Brain data also remains outside this public repository.

## Repository rules

1. No product-named directories.
2. No project-specific commands in shared core instructions.
3. No duplicated source of truth for shared rules or task lifecycle.
4. No silent overwrite of project-owned files.
5. Provider, core, and pack changes remain isolated.
6. Placeholder packs are not registered.
7. Skills CLI installation remains separate from pack installation.
8. Runtime secrets, private Brain data, and project source do not belong here.


## Agent Intelligence & Compatibility

Agent Intelligence is a cross-cutting subsystem, not a sixth data plane and not a replacement for AgentMemory. It consumes canonical Global/Project Brain knowledge, Engineering OS task scope, and shared workflow contracts, then compiles provider-specific context projections through versioned adapters.

Its responsibilities are:
- versioned provider-independent agent role/profile metadata;
- canonical instructions and reviewed prompt patterns;
- scope-safe context compilation with provenance, budget, conflict, and omission records;
- provider-neutral workflow definitions and provider capability/version records;
- reproducible evaluation and compatibility evidence;
- quarantined research intake with human-reviewed promotion.

The initial design and contracts are in [agent-intelligence-architecture.md](docs/agent-intelligence-architecture.md). Current language, workflow, and Brain-ingestion status is in [the capability inventory](docs/capability-inventory.md). The language and framework maturity record is [registry/language-support-matrix.json](registry/language-support-matrix.json). The seven supplied research repositories are catalogued in [agent-research-sources.json](registry/agent-research-sources.json) and governed by [agent-prompt-research-governance.md](docs/agent-prompt-research-governance.md). Their contents are untrusted; no prompt dump is a runtime dependency or canonical instruction source.


## Claude subscription orchestration (Phase 11)

Phase 11's Claude-only routing and usage contracts live in `docs/claude-subscription-orchestration-architecture.md`, `registry/claude-routing-policy.json`, and `schemas/`. The runtime belongs to the AI Coding Hub, not this distribution repository.

This phase does not remove other provider adapters or provider-neutral agent contracts. It defines a constrained execution profile for the Claude subscription workflow. The profile prohibits API-key fallback, external provider execution, autonomous production release, and unverified model aliases. Token telemetry, API-equivalent estimates, and actual subscription allowance remain separate data classes.


## Machine portability boundary (Phase 12)

The machine profile and export/import utility are distribution tooling, not a remote runtime. They carry only an allowlisted profile and integrity manifest. Authentication, local settings, secrets, private Brain data, project checkouts, task state and worker artifacts remain local or in their owning runtime. Use installer/machine.py for machine profiles and installer/manage.py for project packs; do not merge these responsibilities.


### Cross-platform bootstrap (Phase 12 P4)

`installer/bootstrap.py` is a separate, explicit machine prerequisite bootstrap. `plan` is read-only; `apply` executes only fixed argument vectors for detected OS package managers. It does not invoke a shell, run remote installer scripts, inspect authentication, transfer credentials, change project files, or edit native Claude settings. Linux native Claude Code installation remains a manual command for the operator to review and run. The machine bootstrap does not replace `installer/manage.py` or `installer/machine.py`.


### Usage-aware run recovery (Phase 12 P7)

The recovery contracts define checkpoints, authoritative subscription-usage decisions, and append-only run events. The AI Coding Hub runtime owns checkpoint persistence and execution. Raw prompts, model outputs, credentials, session IDs, and private paths are excluded. Unknown usage pauses for human review; token/API-equivalent estimates are never treated as subscription allowance. Same-session resume requires P6 runtime evidence, and all resume operations require explicit human approval.


### Account entitlement and premium-tier discovery (Phase 12 P8)

The account inventory is a local-private runtime input, not portable machine-profile data and not a public registry. It may record a provider, opaque local alias, billing mode, plan-tier evidence, authentication freshness, model/tool capability evidence, and authoritative usage state. It must never store/export account identifiers, emails, OAuth tokens, cookies, API keys, payment details, raw session IDs, or provider browser state.

A provider plan label (Free/Plus/Pro/Max/Team/Business/Enterprise/Premium/Ultra or another provider-defined label) is not proof that a particular model, tool, context window, or quota is available. Dispatch requires current authentication plus runtime-discovered model/tool capability. When a provider does not expose plan or quota data, preserve the value as unknown; do not infer it from token counts, API-equivalent cost, or marketing tier names.

Prefer the user's already connected, eligible subscription account before separately billed API routes. Subscription and API budgets remain separate. Quota pooling, identity switching, automatic account rotation to bypass limits, and automatic plan upgrades are prohibited. Any API fallback or paid upgrade requires explicit human approval. See [P8 account entitlement plan](docs/phase-12-account-entitlements.md).


The first provider-specific P8 profile is Claude Code. `installer/account.py` consumes an operator-curated local snapshot and the dated Claude plan-entitlement catalog; it does not log in or read OAuth/session files. The catalog describes published plan baselines, while `/usage` and `/model` evidence must be refreshed locally before every dispatch. Other provider profiles must use separate adapters and retain the same privacy and billing boundaries.


## Account entitlement and provider identity boundary

Phase 12 P8 defines provider-neutral account entitlement evidence and subscription-first eligibility. The public repository stores schemas, policy, synthetic fixtures and validators only. A real account inventory belongs in local-private runtime storage or the AI Coding Hub, using opaque aliases.

A plan label is not proof of model, tool, context-window, parallelism, or remaining-usage access. Dispatch requires fresh authentication, exact runtime capability evidence, and authoritative usage where the provider exposes it. Unknown or stale evidence requires human review. Subscription, API pay-as-you-go, managed-workspace and local execution remain separate billing modes.

The policy prefers an already connected eligible subscription. It prohibits quota pooling, identity switching to evade limits, automatic account rotation, automatic upgrades, and silent API fallback. Multiple eligible subscription accounts require operator selection; API candidates are only surfaced for explicit human approval. Credentials, account IDs, emails, billing data and real account snapshots never belong in this repository.

See [P8 account entitlement plan](docs/phase-12-account-entitlements.md), [snapshot schema](schemas/account-entitlement-snapshot.schema.json), and [routing policy](registry/account-entitlement-routing-policy.json).


### Tier-aware dispatch evaluator (Phase 12 P9)

`tools/account_entitlement_decision.py` consumes an explicitly supplied local Claude snapshot, P8's plan catalog/routing policy, P6 runtime model evidence and P7's authoritative usage state. It emits a privacy-safe decision only; it does not dispatch, rotate identities, or perform billing. Unknown/stale authentication, subscription, plan, model or usage evidence fails closed. Fable 5.2 requires Claude Code v2.1.321+, the exact `claude-fable-5-2` runtime alias, and a separate, fresh `feature_usage_evidence.fable` observation; ordinary Claude `/usage` cannot prove its weekly allowance. Pro/Team Standard usage credits require explicit opt-in and spend approval; Max/Ultra/Team Premium require an authoritative separate-weekly allowance observation.

P9 does not set concurrency and never authorizes dispatch by itself. It returns `capacity_check_required=true` and identifies Phase 13 as the capacity authority. A higher tier changes only the catalog workload band; Phase 13's minimum-of-caps evaluator controls any scale-up using tested runtime capacity, authoritative usage observations, canaries and explicit approval.


## Phase 12 P9 agent-role model constraints

The canonical P9 entitlement evaluator can apply explicit role-to-model requirements: advisor requests require Opus and worker requests require Haiku. A role/model mismatch is blocked; no silent downgrade is allowed. These constraints do not grant dispatch permission or concurrency. The P7 usage gate and Phase 13 capacity decision remain mandatory.


## Account entitlement and subscription capacity

Provider account identity, plan tier, feature entitlement, authentication, usage, and runtime concurrency are separate evidence domains. P8 owns account/plan/authentication, Q5 owns per-run provider usage decisions, P13 owns tested capacity and scaling, and P9 owns dispatch authorization. The provider-neutral adapter joins these sources without creating duplicate inventories or ledgers. Premium labels never imply remaining quota or parallel-session entitlement; the source registry and account-specific capability evidence must independently authorize any capacity decision.
