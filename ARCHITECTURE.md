# Architecture

This repository is the source for shared AI instructions and reusable engineering capability packs. It is not a project checkout and is not copied wholesale into a target.

## Layers

| Layer | Path | Owns |
|---|---|---|
| Core | core/ | Shared provider-neutral rules, contracts, workflows |
| Providers | providers/ | Native provider loading and configuration examples |
| Packs | packs/ | Reusable capabilities and explicit dependencies |
| Skills | skills/ | Distributable skill instructions |
| Installer | installer/ | Safe staging, ownership tracking, compatibility entrypoint |
| Remote hub docs | docs/remote-ai-hub-* | Separate self-hosted runtime architecture and plan |
| Target project | User checkout | Project-specific architecture, commands, local overrides |

Sol and Luna are organizational roles, not providers or model IDs. Shared engineering rules have one canonical source: `core/instructions/AGENTS.md`.

## Pack catalog
The registry is `registry/packs.json`; manifests are validated by `schemas/pack.schema.json` and `tests/packs/validate.py`.
- frontend: frontend workflows and templates.
- review-loop: review and evidence workflows; depends on frontend.
- production-engineering: generic engineering organization, workflows, policies, and templates; depends on core only.

The safe installer resolves dependencies and stages files under `.ai/vendor/packs/<pack-id>/`. The project lockfile is `.ai/lock.json`; backups are under `.ai/backups/`. It refuses unowned or locally modified conflicts and supports drift-aware rollback.

## Deliberate safety boundary
The installer does not edit root instructions, provider-native settings, MCP configuration, or arbitrary project files. Native provider wiring and managed-block updates require separate strategies and tests. Legacy `copy-into.sh` remains a compatibility path.

## Remote AI Hub boundary
The Remote AI Hub is a separate runtime product documented in `docs/remote-ai-hub-architecture.md` and `docs/remote-ai-hub-implementation-plan.md`. It owns runtime users, projects, tasks, workspaces, workers, secrets, approvals, usage, and artifacts. The production-engineering pack is a client-side capability pack consumed by target projects and potentially pinned by the hub; it does not implement the hub server.

Prefer a separate server repository so template releases remain independent of database migrations, worker images, and server deployments.

## Repository rules
1. No product-named directories.
2. No project-specific commands in shared core instructions.
3. No duplicated source of truth for shared rules.
4. No silent overwrite of project-owned files.
5. Provider, core, and pack changes remain isolated.
6. Placeholder packs are not registered.
7. Packs must not claim runtime capabilities they do not install.
