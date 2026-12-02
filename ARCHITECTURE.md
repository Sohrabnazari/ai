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
- production-engineering: placeholder only; not registered or installable.

The dependency graph is acyclic. The safe installer resolves dependencies recursively and installs dependencies before dependents.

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

The initial design and contracts are in [agent-intelligence-architecture.md](docs/agent-intelligence-architecture.md). The seven supplied research repositories are catalogued in [agent-research-sources.json](registry/agent-research-sources.json) and governed by [agent-prompt-research-governance.md](docs/agent-prompt-research-governance.md). Their contents are untrusted; no prompt dump is a runtime dependency or canonical instruction source.


## Claude subscription orchestration (Phase 11)

Phase 11's Claude-only routing and usage contracts live in `docs/claude-subscription-orchestration-architecture.md`, `registry/claude-routing-policy.json`, and `schemas/`. The runtime belongs to the AI Coding Hub, not this distribution repository.

This phase does not remove other provider adapters or provider-neutral agent contracts. It defines a constrained execution profile for the Claude subscription workflow. The profile prohibits API-key fallback, external provider execution, autonomous production release, and unverified model aliases. Token telemetry, API-equivalent estimates, and actual subscription allowance remain separate data classes.


## Machine portability boundary (Phase 12)

The machine profile and export/import utility are distribution tooling, not a remote runtime. They carry only an allowlisted profile and integrity manifest. Authentication, local settings, secrets, private Brain data, project checkouts, task state and worker artifacts remain local or in their owning runtime. Use installer/machine.py for machine profiles and installer/manage.py for project packs; do not merge these responsibilities.


### Cross-platform bootstrap (Phase 12 P4)

`installer/bootstrap.py` is a separate, explicit machine prerequisite bootstrap. `plan` is read-only; `apply` executes only fixed argument vectors for detected OS package managers. It does not invoke a shell, run remote installer scripts, inspect authentication, transfer credentials, change project files, or edit native Claude settings. Linux native Claude Code installation remains a manual command for the operator to review and run. The machine bootstrap does not replace `installer/manage.py` or `installer/machine.py`.


### Usage-aware run recovery (Phase 12 P7)

The recovery contracts define checkpoints, authoritative subscription-usage decisions, and append-only run events. The AI Coding Hub runtime owns checkpoint persistence and execution. Raw prompts, model outputs, credentials, session IDs, and private paths are excluded. Unknown usage pauses for human review; token/API-equivalent estimates are never treated as subscription allowance. Same-session resume requires P6 runtime evidence, and all resume operations require explicit human approval.


## Subscription account entitlement and capacity (Phase 13)

Phase 13 adds a privacy-safe account snapshot and evidence-based capacity decision contract. The distribution repository owns schemas, synthetic fixtures, policy examples and local decision logic; the AI Coding Hub owns live provider account discovery, secret injection, authoritative usage ingestion, scheduling and operator dashboard runtime.

Plan tiers are provider-defined and versioned rather than hard-coded to mutable commercial plan names. Authentication does not prove plan entitlement; a CLI token count does not prove remaining subscription allowance. Only documented provider entitlement/usage sources can authorize automatic capacity growth. Operator attestations remain display-only.

Capacity is bounded by the minimum of verified tier limits, runtime-tested concurrency, operator limits, policy ceilings and authoritative usage state. The initial ceiling is two global sessions and two per account. Growth requires repeated authoritative observations, successful canary tasks and explicit operator approval. Automatic account rotation, quota failover, API fallback and mid-task identity changes are prohibited.
