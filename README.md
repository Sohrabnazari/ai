# AI templates and skills

This repository is a generic, reusable AI engineering kit. It is not a project checkout and contains no product-specific directories. Install a selected pack into a target project; generated tickets, project commands, and local configuration belong in that target.

## Architecture

Read [ARCHITECTURE.md](ARCHITECTURE.md) for ownership and installation boundaries.

- [Core](core/README.md): provider-neutral instructions, engineering standards, workflows, and contracts.
- [Providers](providers/): Claude, Codex, Cursor, Gemini, and Grok-specific loading and configuration.
- [Packs](packs/README.md): independently selectable capabilities and their dependency contracts.
- [Skills](skills/): distributable skills for `npx skills add`.
- [Installer](installer/): target-project installation entrypoints.

The canonical shared instruction file is [core/instructions/AGENTS.md](core/instructions/AGENTS.md). Provider files should point to it rather than maintain competing copies. Role contracts are separate from provider/model configuration.

## Core workflows

For non-trivial engineering tasks, use:

`brainstorm → plan → implement → TDD → review → verify → document → branch completion`

The detailed, provider-neutral workflows live in [core/workflows](core/workflows/README.md). Security, coding, testing, Git, and engineering principles are in [core/instructions](core/README.md). Packs can add domain-specific workflows without weakening core safety or evidence requirements.

## Capability packs

The current registered packs are:

- `frontend`: frontend workflow, agents, prompts, and ticket templates.
- `review-loop`: independent review, verification, and evidence workflow; currently depends on frontend pack files.
- `production-engineering`: planned only; not installable and not in the registry.

See [the pack catalog](packs/README.md) and [the pack authoring contract](docs/pack-authoring.md). Validate the registry and dependency graph with `python3 tests/packs/validate.py`.

## Install

The root script remains the supported compatibility entrypoint:

```bash
./copy-into.sh /absolute/path/to/the/project
./copy-into.sh /absolute/path/to/the/project review-loop
```

The first command installs the default frontend pack. The second selects review-loop. Review [the architecture](ARCHITECTURE.md) and inspect the target project's existing files before installation. The installer does not make the target project part of this repository.

## Skills

```bash
npx skills add Sohrabnazari/ai --skill frontend-workflow -y -a claude-code
npx skills add Sohrabnazari/ai --skill review-loop -y -a claude-code
```

Skill installation and pack installation are separate operations. Installing a skill does not automatically install agents, tickets, or provider settings.

## Current limitations

The installer currently uses create-if-missing, managed-block, and pack-owned replacement behaviors documented in [ARCHITECTURE.md](ARCHITECTURE.md). A complete lockfile, per-file hashes, preview/diff, backup, conflict resolution, and rollback flow are not yet implemented. Dependency resolution is documented and validated but is not yet automated by the installer; install frontend before review-loop. Do not assume those capabilities exist until the installer phase ships and is tested.
