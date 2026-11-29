# Capability packs

A pack is a versioned, independently selectable set of engineering capabilities installed into a target repository. The pack repository remains generic: generated project plans, commands, tickets, and local configuration belong in the target checkout.

## Current catalog

| Pack | Purpose | Dependencies | Status |
|---|---|---|---|
| frontend | Frontend workflow, agents, prompts, and ticket templates | Core; frontend-workflow skill | Implemented |
| review-loop | Independent review, verification, and evidence workflow | Core; frontend pack; review-loop skill | Implemented with declared frontend dependency |
| architecture-learning-lab | Guided architecture education, project-generation templates, and PHP/Node.js legacy analysis | Core; review-loop pack; architecture-learning-lab skill | Initial reusable content; target-project validation pending |
| production-engineering | Future full engineering-team workflow | Not declared | Not implemented; intentionally excluded from registry |

The machine-readable catalog is registry/packs.json. Each registered pack must have a manifest.json.

## Pack boundaries

- Core instructions and contracts are shared dependencies, not copied pack-by-pack.
- Provider adapters describe how a tool loads instructions; a pack declares which providers it supports.
- Skills are separately distributed by the skills CLI. A pack manifest may declare a skill dependency, but installing a skill does not install the pack.
- A pack must not read another pack's files unless it declares that pack in dependencies.packs.
- A pack must not silently overwrite files owned by another pack or by a target project.
- Pack-specific generated state belongs in the target repository, never in this template repository.
- Do not register a placeholder directory as an implemented pack.

## Install behavior

The safe manager stages reusable content under .ai/vendor/packs/, resolves declared dependencies, records hashes in .ai/lock.json, and supports plan, dry-run, apply, status, and rollback.

For the architecture learning lab, install the skill separately and preview the pack plan before applying it. The pack does not install application source code; the skill generates the target-specific lab after the user confirms the target repository/path.

## Validation

Run from the repository root:

    python3 tests/packs/validate.py

The validator checks registered manifests, schema-compatible fields, provider and skill references, declared pack dependencies, dependency cycles, and pack file mappings. It uses only Python's standard library.

## Adding a pack

1. Create a generic directory under packs/<pack-id>/.
2. Add real reusable content and a manifest.json; do not add a product-named directory.
3. Declare the core version, pack dependencies, skill dependencies, and supported providers.
4. Keep installation behavior honest: do not advertise a command the installer cannot execute.
5. Add the pack ID and manifest path to registry/packs.json.
6. Add fixtures or validation for any cross-pack file contract.
7. Update this catalog and documentation.
8. Test installation into a temporary project before calling it fully implemented.

A pack is not complete merely because its manifest exists. It needs reusable files, a valid dependency contract, a working installation path, and tests.
