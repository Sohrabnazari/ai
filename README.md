# AI templates and skills

This repository is a generic, reusable AI engineering kit. It is not a project checkout and contains no product-specific directories. Install a selected pack into a target project; generated tickets, project commands, and local configuration belong in that target.

## Architecture

Read [ARCHITECTURE.md](ARCHITECTURE.md) for ownership and installation boundaries. Before a stable release, complete the [provider runtime smoke-test matrix](docs/provider-smoke-tests.md).

- [Core](core/README.md): provider-neutral instructions, engineering standards, workflows, and contracts.
- [Providers](providers/): Claude, Codex, Cursor, Gemini, and Grok-specific loading and configuration.
- [Packs](packs/): independently selectable capabilities and dependency contracts.
- [Skills](skills/): distributable skill instructions.
- [Installer](installer/): safe pack manager.

The canonical shared instruction file is [core/instructions/AGENTS.md](core/instructions/AGENTS.md). Provider files should point to it rather than maintain competing copies.

## AI Native Software Engineering platform

The target system connects five independently owned planes: Global Brain, per-project Brains, Engineering OS, AI Coding Hub, and isolated remote workers. This repository is the reusable distribution plane for contracts, templates, skills, provider adapters, capability packs, and safe installation. It is not the personal Brain data store or the hub runtime.

- [Integrated platform blueprint](docs/platform-integration-blueprint.md)
- [End-to-end roadmap and delivery chart](docs/platform-roadmap.md)
- [Platform data model and ownership](docs/platform-data-model.md)
- [Implementation boundaries](docs/platform-implementation-boundaries.md)
- [Machine-readable roadmap](registry/platform-roadmap.json)

The roadmap records the foundation as merged, Phases 2–7 as open draft PR milestones, and Global Brain / Engineering OS / hub runtime milestones as planned. CI validates the roadmap with `python3 tests/platform/validate_roadmap.py`.

## Remote AI server and coding hub

The self-hosted control plane, persistent isolated coding workers, centralized model/provider access, task orchestration, usage accounting, and human approval gates are a separate runtime product, not another capability pack.

- [Remote hub architecture](docs/remote-ai-hub-architecture.md)
- [Remote hub implementation plan](docs/remote-ai-hub-implementation-plan.md)
- [Provider execution-mode matrix](docs/provider-execution-matrix.md)

The hub consumes pinned versions of this kit. Keep server runtime code, secrets, databases, and worker images out of this template repository. The preferred boundary is a separate `ai-hub` runtime repository.

## Core workflows

brainstorm → plan → implement → TDD → review → verify → document → branch completion

Detailed workflows live in [core/workflows](core/workflows/README.md). Engineering standards live in [core/instructions](core/instructions/AGENTS.md).

## Capability packs

- frontend: frontend workflow, agents, prompts, and ticket templates.
- review-loop: independent review, verification, and evidence workflow; depends on frontend.
- production-engineering: planned only; not installable and not registered.

See [the pack catalog](packs/README.md) and [the pack authoring contract](docs/pack-authoring.md). Validate with `python3 tests/packs/validate.py`.

## Safe pack installation

The safe installer stages reusable content under `.ai/vendor/packs/`, resolves dependencies, records versions and hashes in `.ai/lock.json`, refuses unowned or locally modified file conflicts, and creates backups for rollback.

```bash
python3 installer/manage.py plan /absolute/path/to/project review-loop
python3 installer/manage.py install /absolute/path/to/project review-loop
python3 installer/manage.py install /absolute/path/to/project review-loop --apply
python3 installer/manage.py status /absolute/path/to/project
python3 installer/manage.py rollback /absolute/path/to/project
```

The manager deliberately stages content instead of editing root instructions or native provider settings. Legacy `copy-into.sh` commands remain available during migration and are not lockfile-aware.

## Skills

```bash
npx skills add Sohrabnazari/ai --skill frontend-workflow -y -a claude-code
npx skills add Sohrabnazari/ai --skill review-loop -y -a claude-code
```

Skill installation and pack installation are separate operations.
