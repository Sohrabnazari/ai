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

## AI-assisted development orchestrator contracts

The focused four-module design is documented in [docs/ai-development-orchestrator.md](docs/ai-development-orchestrator.md). Its provider-neutral contracts live under `core/contracts/`, with machine-readable execution-plan and registry schemas under `schemas/` and `registry/`.

This repository defines the reusable module boundaries and validation fixtures. Agent Router, DAG Scheduler, Agent Runtime, and Workspace Manager runtime code remains in the separate AI Coding Hub/runtime repository. The implementation sequence and progress are tracked in [docs/ai-development-orchestrator-plan.md](docs/ai-development-orchestrator-plan.md).

## Repository rules

1. No product-named directories.
2. No project-specific commands in shared core instructions.
3. No duplicated source of truth for shared rules or task lifecycle.
4. No silent overwrite of project-owned files.
5. Provider, core, and pack changes remain isolated.
6. Placeholder packs are not registered.
7. Skills CLI installation remains separate from pack installation.
8. Runtime secrets, private Brain data, and project source do not belong here.


## Optional workflow framework boundary

LangGraph.js is an optional execution-graph adapter candidate, not a new platform control plane.

- Engineering OS owns task status, dependencies, acceptance criteria, and approvals.
- AI Coding Hub owns run attempts, usage, artifacts, and audit.
- The custom orchestrator owns model/provider routing, budgets, MCP policy, and execution profiles.
- The worker manager owns workspace and path-scoped write grants.
- LangGraph may own resumable graph execution and checkpoint state only.
- The current Claude Code CLI executor remains the default; API-backed model integrations are not the default and require a separate credential/budget approval.
- The custom SQLite workflow engine remains the baseline and fallback.

Checkpoints must not duplicate task state. Every resumed run revalidates approval hashes, base SHA, policy snapshot, and workspace lease. Side effects must be idempotent, retries create new immutable run attempts, and merge/deployment remain disabled in the initial pilot.

See [LangChain / LangGraph assessment](docs/langchain-adoption-assessment.md), [workflow contract](docs/langgraph-workflow-contract.md), and [adoption roadmap](docs/langgraph-adoption-roadmap.md).
