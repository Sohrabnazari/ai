# Capability pack contract

## Manifest

Every registered pack has a `manifest.json` whose normative structure is defined by [`schemas/pack.schema.json`](../schemas/pack.schema.json). The standard-library validator enforces the repository's current manifest and dependency contract.

| Field | Meaning |
| --- | --- |
| `id` | Stable lowercase kebab-case identifier matching the directory |
| `name` | Human-readable capability name |
| `version` | Pack semantic version |
| `description` | Short statement of what it installs |
| `dependencies.core` | Required shared-core version |
| `dependencies.packs` | Other packs whose files or behavior this pack consumes |
| `dependencies.skills` | Separately installable skills required by the workflow |
| `providers` | Provider adapters for which the pack has usable instructions/configuration |
| `install` | Current supported installation command |
| `readsFromFrontend` | Explicit path contract for the existing review-loop/frontend coupling |

## Dependency rules

1. Dependencies must point to registered packs or skills.
2. Pack dependency graphs must be acyclic.
3. A pack may not consume another pack's files without declaring the dependency.
4. Shared instructions are supplied by core; do not declare core as a pack.
5. Provider names must exist in `registry/providers.json`.
6. Skills must exist in `registry/skills.json` and contain `SKILL.md`.
7. Avoid a dependency solely to reuse a few lines of prompt text; move genuinely shared content into core or a shared contract.
8. The manifest describes actual support, not aspirational support. Do not list a provider until its workflow is usable with that provider.

## Current dependency graph

```text
core
 ├── frontend
 │    └── review-loop
 └── provider adapters
```

The review-loop pack currently reuses frontend agents and ticket project metadata. That coupling is explicit in its manifest. The installer does not yet resolve dependencies automatically; install frontend before review-loop.

## Independence and future migration

The target design is for each pack to be independently selectable, with dependencies resolved by the installer and installed files tracked in the project lockfile. Phase 4 defines and validates the pack contract; the safe dependency-aware installer and lockfile belong to Phase 5.

Do not duplicate the frontend agent files into review-loop as a shortcut. That creates two sources of truth and causes drift. Either retain the declared dependency or later extract truly shared agents into a neutral pack/core location with a migration plan.

## Compatibility

Keep the existing `copy-into.sh` invocations working until a replacement is tested against fresh and preconfigured temporary projects. Manifest changes must not silently change existing target-project files.
