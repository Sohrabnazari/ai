# AI templates and skills

This repository is a generic, reusable AI engineering kit, not a product checkout. Install selected capability packs into a target project; generated project plans, commands, and local configuration belong in that target.

## Architecture
Read [ARCHITECTURE.md](ARCHITECTURE.md) for ownership and installation boundaries.
- [Core](core/README.md): provider-neutral instructions, standards, workflows, and contracts.
- [Providers](providers/): Claude, Codex, Cursor, Gemini, and Grok loading/configuration.
- [Packs](packs/README.md): independently selectable capabilities.
- [Skills](skills/): distributable skills.
- [Installer](installer/): compatibility installer and safe pack manager.

The canonical shared instruction file is [core/instructions/AGENTS.md](core/instructions/AGENTS.md). Provider files should point to it rather than maintain competing copies.

## Production engineering team
The [production-engineering pack](packs/production-engineering/README.md) defines Sol and Luna plus 20 specialist roles across product, architecture, frontend, backend, quality, platform, security, and operations. It includes project, feature, bug-fix, security, release, incident, and maintenance workflows; policies; contracts; and templates. It is a reusable project capability pack, not a running server. It does not provision infrastructure, install monitoring, access production secrets, or autonomously deploy.

## Remote AI server and coding hub
The broader architecture includes a self-hosted control plane, persistent isolated coding workers, provider access, task orchestration, usage accounting, and human approval gates. This is a separate runtime product.
- [Remote hub architecture](docs/remote-ai-hub-architecture.md)
- [Remote hub implementation plan](docs/remote-ai-hub-implementation-plan.md)
- [Provider execution-mode matrix](docs/provider-execution-matrix.md)
The hub consumes pinned versions of this kit. Keep server runtime code, secrets, databases, and worker images out of this template repository.

## Safe pack installation
```bash
python3 installer/manage.py plan /absolute/path/to/project production-engineering
python3 installer/manage.py install /absolute/path/to/project production-engineering
python3 installer/manage.py install /absolute/path/to/project production-engineering --apply
```
Review the plan before applying. The manager stages under `.ai/vendor/packs/`, records versions and hashes in `.ai/lock.json`, refuses unowned or modified conflicts, and supports rollback. Legacy `copy-into.sh` remains a compatibility entrypoint for existing packs.

## Core workflow
brainstorm → plan → implement → TDD → review → verify → document → branch completion
