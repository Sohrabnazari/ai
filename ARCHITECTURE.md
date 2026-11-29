# Architecture

This repository is the source for shared AI instructions and reusable engineering capability packs. It is not a project checkout, and it is not copied wholesale into a target.

A change belongs to one layer. Editing that layer does not replace the others.

## Layers

| Layer | Path | Owns | Does not own |
| --- | --- | --- | --- |
| Core | `core/` | Shared rules and role contracts | Provider settings, pack agents, a target project's `AGENTS.md` |
| Providers | `providers/` | Claude, Codex, Cursor, Gemini, and Grok files in the format that tool actually reads | Another provider's files, shared rules copied into those files |
| Packs | `packs/` | Independently selectable capabilities with declared dependencies | Each other's files unless a dependency is declared |
| Skills | `skills/` | Skill text for `npx skills add` | A second copy of the same skill inside a pack |
| Project | the target checkout | Commands, apps, architecture, and any file that already exists | Nothing in this repository |

Terra, Sol, and Luna are roles. They are not providers. Their Cursor rule is `providers/cursor/rules/workflow.mdc`. Codex has no config file here. Codex reads `AGENTS.md` in the target.

## Capability pack contract

Every registered pack has a `manifest.json` validated against `schemas/pack.schema.json`. The catalog is `registry/packs.json`. Pack dependencies, skill dependencies, supported providers, and install entrypoints are explicit.

A pack must not consume another pack's files without declaring that dependency. Dependency graphs must be acyclic. See [the pack authoring contract](docs/pack-authoring.md) and [the pack catalog](packs/README.md).

Current pack status:

- `frontend`: implemented.
- `review-loop`: implemented; it declares a dependency on frontend because it reuses frontend agents and ticket project metadata.
- `production-engineering`: placeholder only; not registered and not installable.

The compatibility installer does not yet resolve dependencies automatically. Install frontend before review-loop. Dependency resolution and lockfile ownership belong to the installer phase.

## Install ownership

`copy-into.sh` is the working installer. It lives at `installer/copy-into.sh`. The root file only calls it.

| Strategy | Current behavior |
| --- | --- |
| create-if-missing | `AGENTS.md`, `GEMINI.md`, `GROK.md`, `.gemini/settings.json`, `.cursor/rules/agents-md.mdc`, `.grok/rules/agents-md.md`, ticket board and plan when absent, `ai.config.json` and `.mcp.json` when absent |
| managed-block | `@AGENTS.md` once at the top of `CLAUDE.md`. Review-loop markers in `CLAUDE.md` and `AGENTS.md` are replaced in place, not appended again |
| pack-owned replace | Agent, prompt, and skill files that belong entirely to a pack are copied over on install |
| never merged | `providers/claude/settings/user.settings.json` and `project.settings.json` |

Do not add a second installer that copies with `cp -f` until it uses these strategies. Do not delete a file in a target because a pack no longer lists it.

`packs/review-loop/` still reads Claude agents and `tickets/PROJECT.md` from `packs/frontend/`. That dependency is declared in `packs/review-loop/manifest.json`. Do not copy those files into the review-loop pack.

## Rules

1. No product-named directories.
2. No project-specific commands in `core/instructions/AGENTS.md`. The target `package.json` fills those commands.
3. Shared rules have one copy: `core/instructions/AGENTS.md`. Provider files point at it.
4. No unconditional replacement of a target file the project already owns.
5. No silent edit of a provider while changing a pack, or of a pack while changing a provider.
6. Every registered pack has a manifest and reusable files. A placeholder is not a pack.
7. `npx skills add Sohrabnazari/ai` stays the skill install. It does not plant agents or tickets.
8. The public repository https://github.com/Sohrabnazari/ai is the distribution source.

## Not done yet

Diff, backup, rollback, a lockfile, and per-file hashes are not implemented. Dependency resolution is validated but not automatically applied. Do not describe those features as working. The next installer change has to keep `./copy-into.sh /path` and `./copy-into.sh /path review-loop` working, and a second run must not duplicate `@AGENTS.md`.
