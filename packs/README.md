# Capability packs

A pack is a versioned, independently selectable set of engineering capabilities installed into a target repository. The pack repository remains generic: generated project plans, commands, tickets, and local configuration belong in the target checkout.

## Current catalog

| Pack | Purpose | Dependencies | Status |
| --- | --- | --- | --- |
| `frontend` | Frontend workflow, agents, prompts, and ticket templates | Core; `frontend-workflow` skill | Implemented |
| `review-loop` | Independent review, verification, and evidence workflow | Core; `frontend` pack; `review-loop` skill | Implemented with a declared frontend dependency |
| `production-engineering` | End-to-end engineering team, backend architecture guidance, migration workflows, policies, and templates | Core only | Phase 8 capability pack; backend reference extension in this branch |

The machine-readable catalog is [`registry/packs.json`](../registry/packs.json). Each registered pack must have a `manifest.json`.

## Production engineering

See the [production-engineering pack](production-engineering/README.md), [Phase 8 delivery plan](production-engineering/PHASES.md), and [backend architecture guide](production-engineering/guides/backend-architecture-fundamentals.md). The pack defines 20 specialist roles across eight departments, seven workflows, five policies, evidence contracts, and reusable project/task/release/runbook/incident templates. The backend extension adds Clean Architecture and DDD-lite guidance plus an Express-to-Hono migration reference. It is a reusable project capability pack, not the Remote AI Hub runtime.

## Pack boundaries

- Core instructions and contracts are shared dependencies, not copied pack-by-pack.
- Provider adapters describe how a tool loads instructions; a pack declares which providers it supports.
- Skills are separately distributed by the skills CLI. A pack manifest may declare a skill dependency, but installing a skill does not install the pack.
- A pack must not read another pack's files unless it declares that pack in `dependencies.packs`.
- A pack must not silently overwrite files owned by another pack or by a target project.
- Pack-specific generated state belongs in the target repository, never in this template repository.
- Do not register a placeholder directory as an implemented pack.

## Install behavior today

The existing compatibility installer supports:

```bash
./copy-into.sh /absolute/path/to/project
./copy-into.sh /absolute/path/to/project review-loop
```

This is not yet a general dependency resolver. The review-loop installer currently consumes shared files from the frontend pack; its manifest declares that dependency. Until the installer phase adds dependency resolution, install frontend before review-loop when using separate invocations.

## Validation

Run from the repository root:

```bash
python3 tests/packs/validate.py
python3 tests/backend-migration/validate.py
```

The validators check registered manifests, dependencies, install mappings, the production-engineering role/workflow inventory, and the example backend migration roadmap. They use only Python's standard library.

## Adding a pack

1. Create a generic directory under `packs/<pack-id>/`.
2. Add real reusable content and a `manifest.json`; do not add a product-named directory.
3. Declare the core version, pack dependencies, skill dependencies, and supported providers.
4. Keep installation behavior honest: do not advertise a command the installer cannot execute.
5. Add the pack ID and manifest path to `registry/packs.json`.
6. Add fixtures or validation for any cross-pack file contract.
7. Update this catalog and documentation.
8. Test installation into a temporary project before calling the pack implemented.

A pack is not complete merely because its manifest exists. It needs reusable files, a valid dependency contract, a working installation path, and tests.


## Personal Visibility OS

The personal-visibility-os pack provides reusable workflows for personal brand, career opportunity discovery, relationship management, community discovery, and personal storytelling. Its runtime data belongs in a private target application; this public repository contains reusable contracts, instructions, and empty/example templates only.
