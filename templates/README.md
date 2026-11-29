# Project templates

Project templates compose the repository's existing capability packs into a repeatable AI engineering setup. They are not a second pack registry or installer.

## Ownership

- `registry/project-templates.json` is the template catalog.
- `schemas/project-template.schema.json` defines its contract.
- `packs/` remains the source of reusable capability content.
- `installer/manage.py` remains the only capability-pack installation engine.
- `installer/project.py` detects a target project, resolves a template, delegates pack installation to the safe manager, and writes the project selection record.
- The target repository owns `.ai/project.json` and all project-specific context.

The generated project record is metadata and a bootstrap contract. It does not claim that planned roles, workflows, provider projections, or MCP integrations are already installed.

## Commands

Run from any checkout of this repository:

```bash
python3 installer/project.py list
python3 installer/project.py inspect frontend
python3 installer/project.py plan /absolute/path/to/project frontend
python3 installer/project.py apply /absolute/path/to/project frontend
python3 installer/project.py apply /absolute/path/to/project frontend --provider codex
```

`plan` is read-only. `apply` is the explicit write operation. The command refuses to overwrite an existing `.ai/project.json`. Capability packs are installed through `installer/manage.py`, preserving dependency resolution, lockfile ownership, conflict checks, backups, and rollback.

## Catalog status

Available now:
- `generic`: project manifest and detected-stack bootstrap, no pack.
- `frontend`: delegates to the registered frontend pack.
- `frontend-review`: delegates to review-loop, which resolves frontend as a dependency.

Planned, deliberately non-installable:
- `backend`
- `fullstack`
- `monorepo`
- `microservices`
- `ai-native-production`

A template becomes available only after its required capability packs, provider compatibility, safe install mappings, and tests exist. Do not change a status to available merely because its catalog entry exists.

## Six implementation phases

1. **Contract and catalog** — schema, versioned template definitions, composition and status rules.
2. **Project discovery and planning** — detect repository markers and produce a read-only installation plan.
3. **Safe generation** — delegate pack installation to the existing manager and write project metadata without overwriting local state.
4. **Provider projections** — add explicit tested merge strategies for AGENTS.md, Claude, Codex, Cursor, Gemini, Grok, and MCP configuration.
5. **Lifecycle and upgrades** — template pins, diff, migration, drift reporting, selective updates and rollback.
6. **Evaluation and release** — fixtures across representative stacks/providers, end-to-end tests, compatibility matrix and versioned releases.

Phases 1–3 are the initial implementation scope. Phases 4–6 remain planned; the existing installer boundary intentionally prevents unsafe native provider file edits.
