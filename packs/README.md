# Capability packs

A pack is a versioned, independently selectable set of engineering capabilities installed into a target repository. The pack repository remains generic: generated project plans, commands, tickets, and local configuration belong in the target checkout.

## Current catalog

| Pack | Purpose | Dependencies | Status |
| --- | --- | --- | --- |
| `frontend` | Frontend workflow, agents, prompts, and ticket templates | Core; `frontend-workflow` skill | Implemented |
| `review-loop` | Independent review, verification, and evidence workflow | Core; `frontend` pack; `review-loop` skill | Implemented with a declared frontend dependency |
| `production-engineering` | Reserved full engineering-team workflow | Not registered in this branch; separate Phase 8 PR exists | Placeholder in this branch |
| `personal-visibility` | Profile audits, content production, community discovery, and analytics workflows | Core; `personal-visibility-agency` skill | Phase 10 review branch; pending CI and review |

The machine-readable catalog is [`registry/packs.json`](../registry/packs.json). Each registered pack must have a `manifest.json`.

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
```

The validator checks registered manifests, schema-compatible fields, provider and skill references, declared pack dependencies, dependency cycles, and the review-loop file contract. It uses only Python's standard library.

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


## Personal Visibility pack

The personal-visibility pack provides provider-neutral role definitions, profile/content/community workflows, human-approval policy, task templates, and schemas. It does not connect accounts, publish, or contain personal social data. See the [Phase 10 overview](../docs/personal-visibility-agency.md).
