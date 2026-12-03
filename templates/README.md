# Project templates

Project templates compose the repository's existing capability packs into a repeatable AI engineering setup. They are not a second pack registry or installer.

## Ownership

- `registry/project-templates.json` is the template catalog.
- `schemas/project-template.schema.json` defines its contract.
- `packs/` remains the source of reusable capability content.
- `installer/manage.py` remains the capability-pack installation engine.
- `registry/provider-projections.json` defines native instruction/config projections and safe merge strategies.
- `installer/project.py` detects a target project, resolves a template, delegates pack installation to the safe manager, projects selected provider instructions, and writes the project selection record.
- The target repository owns `.ai/project.json` and all project-specific context.

The generated project record is metadata and a bootstrap contract. Provider projections currently install shared `AGENTS.md` plus provider instruction bridges. They do not claim that every declared role, agent, workflow, MCP server, or provider runtime capability is installed.

## Commands

Run from any checkout of this repository:

```bash
python3 installer/project.py list
python3 installer/project.py inspect frontend
python3 installer/project.py plan /absolute/path/to/project frontend
python3 installer/project.py apply /absolute/path/to/project frontend
python3 installer/project.py apply /absolute/path/to/project frontend --provider codex
```

`plan` is read-only. `apply` is the explicit write operation. The command refuses to overwrite an existing `.ai/project.json`. Capability packs are installed through `installer/manage.py`. Provider files use `create-if-missing`; Gemini settings use additive `merge-json`, preserving existing keys and array entries. Existing provider files are not overwritten. Select providers with repeated `--provider` flags; when omitted, the template's supported provider set is selected. Example: `--provider codex --provider gemini`.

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
4. **Provider projections** — shared AGENTS.md and Claude, Codex, Cursor, Gemini, and Grok instruction loading; tested create-if-missing and additive JSON merge behavior. Implemented in the current draft PR.
5. **Lifecycle and upgrades** — template pins, diff, migration, drift reporting, selective updates and rollback.
6. **Evaluation and release** — fixtures across representative stacks/providers, end-to-end tests, compatibility matrix and versioned releases.

Phases 1–4 are included in the current draft PR. Phases 5–6 remain planned.

## Application capability and stack planning

- [Reusable application capability catalog](../docs/application-capability-catalog.md)
- [Application technology support matrix](../docs/application-technology-support-matrix.md)
- [Application Platform Engineering implementation plan](../docs/application-platform-implementation-plan.md)
