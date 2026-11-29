# Architecture

This repository is the reusable distribution plane for shared AI engineering instructions, contracts, capability packs, provider projections, project templates, and safe project-template installation. It is not a project checkout, personal Brain data dump, or remote runtime deployment.

## Repository layers

| Layer | Path | Owns |
|---|---|---|
| Core | `core/` | Shared provider-neutral rules, contracts, workflows |
| Providers | `providers/` | Native provider loading and configuration examples |
| Packs | `packs/` | Reusable capabilities and explicit dependencies |
| Project templates | `templates/`, `registry/project-templates.json` | Versioned archetypes that compose existing packs |
| Skills | `skills/` | Distributable skill instructions |
| Schemas / registries | `schemas/`, `registry/` | Validated manifests and machine-readable catalogs |
| Installer | `installer/` | Safe pack staging, ownership tracking, project bootstrap CLI |
| Target project | User's checkout | Project-specific architecture, code, commands, Project Brain, local overrides |

Terra, Sol, and Luna are roles, not providers. Shared engineering rules have one canonical source: `core/instructions/AGENTS.md`.

## Platform ownership

The complete platform has five planes:

1. **Knowledge:** Global Brain owns reusable knowledge, policies, skills, agents, templates, and evaluations. Each project repository owns its Project Brain.
2. **Engineering workflow:** Engineering OS owns initiatives, tasks, dependencies, ownership claims, approvals, and evidence state.
3. **Orchestration:** AI Coding Hub owns sessions, run attempts, model/provider routing, MCP policy, budgets, and durable orchestration.
4. **Compute:** Remote workers own isolated workspaces and task worktrees; workers are not the source of truth for task state.
5. **Distribution:** This repository owns reusable contracts, provider adapters/examples, packs, skills, schemas, registries, and project template generation.

Read [the integrated platform blueprint](docs/platform-integration-blueprint.md), [the delivery roadmap](docs/platform-roadmap.md), [the data model](docs/platform-data-model.md), and [implementation boundaries](docs/platform-implementation-boundaries.md).

## Project template architecture

The catalog at `registry/project-templates.json` defines versioned archetypes. Each entry selects capability packs and declares the intended roles, workflows, and supported providers. The catalog is validated by `schemas/project-template.schema.json`.

`installer/project.py` is the project-level entrypoint:
- `list` and `inspect` expose the catalog.
- `plan` detects common repository markers and delegates pack planning to `installer/manage.py`.
- `apply` delegates pack installation to the existing safe manager and creates `.ai/project.json` in the target repository.
- Existing project metadata is never silently overwritten.
- Planned templates are visible but rejected by the installer until their packs and tests exist.

The project record is a pin and bootstrap contract, not a claim that every declared role or workflow has a generated provider-native agent. `registry/provider-projections.json` maps shared and provider-specific instruction files to native target paths. The project generator applies `create-if-missing` for instruction bridges and additive `merge-json` for Gemini context settings; it preserves existing provider files and rejects unsafe paths. Native settings, permissions, hooks, MCP servers, and agent definitions remain opt-in until separately reviewed and tested. Do not add a second pack copy engine.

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

The manager supports plan, dry-run, explicit install --apply, status, and rollback. It rejects path traversal, duplicate destinations, unknown packs, dependency cycles, unowned existing files, and locally modified or symlinked managed paths. A conflict aborts before any write. Apply uses temporary files, backups, and atomic replacement.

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


## Routing and telemetry boundaries

The routing policy is provider-neutral and capability-based. Claude Code subscription execution is the default; external providers require explicit per-task opt-in, a declared budget, and approval for billable API usage. The registry must not imply that a provider/model is available until the actual runtime verifies it.

Usage events separate measured token/latency data, billable charges, API-equivalent estimates, and subscription allowance observations. Events exclude raw prompts, source contents, secrets, and private Brain material by default. Live collectors, model adapters, orchestration, persistent event storage, and dashboards belong in the separate AI Coding Hub runtime.
