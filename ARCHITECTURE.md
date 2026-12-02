# Architecture

This repository is the reusable distribution plane for shared AI engineering instructions, contracts, capability packs, provider projections, project templates, and safe project-template installation. It is not a project checkout, personal Brain data dump, or remote runtime deployment.

## Repository layers

| Layer | Path | Owns |
|---|---|---|
| Core | core/ | Shared provider-neutral rules, contracts, workflows |
| Providers | providers/ | Native provider loading and configuration examples |
| Packs | packs/ | Reusable capabilities and explicit dependencies |
| Skills | skills/ | Distributable skill instructions |
| Installer | installer/ | Safe staging, ownership tracking, compatibility entrypoint |
| Documentation | docs/ | Architecture decisions, provider contracts, orchestration and roadmap |
| Target project | User's checkout | Project-specific architecture, commands, Project Brain and local overrides |
| Separate Hub runtime | Separate repository preferred | Live tasks, users, workers, gateway, database, dashboard and runtime artifacts |

Terra, Sol and Luna are roles, not providers. Shared engineering rules have one canonical source: core/instructions/AGENTS.md.

## Configurable platform operation

Monitoring, orchestration, and hybrid are operating modes. Supervised, semi-autonomous, and highly autonomous are independent policy presets. Provider selection is separate. Policies resolve across organization, project, workflow, task, and session scopes.

See docs/universal-ai-development-platform.md and docs/autonomy-policy-and-execution.md.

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

The manager supports plan, dry-run install, explicit install --apply, status and rollback. It rejects path traversal, duplicate destinations, unknown packs, dependency cycles, unowned existing files, and locally modified or symlinked managed paths. A conflict aborts before any write. Apply uses temporary files, backups and atomic replacement.

Rollback is also drift-aware: it checks the transaction's installed lockfile hash, each installed file hash and each backup hash before restoring anything. A post-install local edit blocks the entire rollback instead of being overwritten or partially restored.

## Deliberate installer boundary

The manager does not yet edit root AGENTS.md, CLAUDE.md, provider-native settings, MCP configuration or arbitrary project files. It stages managed vendor content only. Native provider wiring, managed-block updates, structured JSON merges and migration of legacy installation behavior require separate strategies and tests.

The compatibility installer remains available:
- ./copy-into.sh /path
- ./copy-into.sh /path review-loop

Do not claim these legacy commands are lockfile-aware. Do not remove a file from a target merely because it disappears from a newer manifest.

## AI-native engineering system boundary

The integrated system architecture is documented in docs/ai-native-engineering-system-architecture.md.

- Global Brain owns reusable knowledge and standards.
- BrainSystem owns indexing, retrieval and context assembly.
- Project Brain owns project-specific knowledge in the target project.
- Engineering OS owns task state, dependencies, approvals and evidence.
- AI Coding Hub owns runtime orchestration, sessions, provider adapters and workspaces.
- Remote infrastructure owns deployment and operational security.

The seven existing repository phases remain unchanged. The Global Brain, Engineering OS, dashboard and orchestration are cross-cutting architecture concerns, not an eighth release phase. See docs/ai-native-engineering-roadmap.md for the dated phase snapshot.

At target-project level, .ai/ is the intended canonical project AI configuration boundary. This repository's core/instructions/AGENTS.md remains the canonical shared instruction template. Provider-specific files are adapters/projections and must be validated against each provider's actual loading behavior.

## Remote AI hub boundary

The remote coding hub is a separate runtime product. Its architecture and staged delivery plan are documented in docs/remote-ai-hub-architecture.md and docs/remote-ai-hub-implementation-plan.md. The hub consumes pinned versions of this kit; it owns runtime users, projects, tasks, workspaces, workers, secrets, approvals, usage and artifacts. Those records do not belong in this template repository.

Prefer a separate server repository so the kit's release cadence remains independent from database migrations, server deployments and worker images. If a monorepo is later chosen, isolate runtime code and its CI/release lifecycle from core, providers and packs.

## Repository rules

1. No product-named directories.
2. No project-specific commands in shared core instructions.
3. No duplicated source of truth for shared rules or task lifecycle.
4. No silent overwrite of project-owned files.
5. Provider, core and pack changes remain isolated.
6. Placeholder packs are not registered.
7. Skills CLI installation remains separate from pack installation.
8. Do not add private Brain exports, live Hub state, credentials or server deployment secrets.
9. Do not claim runtime functionality from architecture documents alone.
