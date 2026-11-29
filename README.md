# AI templates and skills

This repository is a generic, reusable AI engineering kit. It is not a project checkout and contains no product-specific directories. Install a selected pack into a target project; generated tickets, project commands, and local configuration belong in that target.

## Architecture

Read [ARCHITECTURE.md](ARCHITECTURE.md) for ownership and installation boundaries. Before a stable release, complete the [provider runtime smoke-test matrix](docs/provider-smoke-tests.md).

- [Core](core/README.md): provider-neutral instructions, engineering standards, workflows, and contracts.
- [Providers](providers/): Claude, Codex, Cursor, Gemini, and Grok-specific loading and configuration.
- [Packs](packs/README.md): independently selectable capabilities and dependency contracts.
- [Skills](skills/): distributable skills for npx skills add.
- [Installer](installer/): compatibility installer and safe pack manager.

The canonical shared instruction file is [core/instructions/AGENTS.md](core/instructions/AGENTS.md). Provider files should point to it rather than maintain competing copies. Role contracts are separate from provider/model configuration.

## Remote AI server and coding hub

The broader architecture also requires a self-hosted remote control plane, persistent isolated coding workers, centralized model/provider access, task orchestration, usage accounting, and human approval gates. This is a separate runtime product, not another capability pack.

- [Remote hub architecture](docs/remote-ai-hub-architecture.md)
- [Remote hub implementation plan](docs/remote-ai-hub-implementation-plan.md)
- [Provider execution-mode matrix](docs/provider-execution-matrix.md)

The hub should consume pinned versions of this kit. Keep server runtime code, secrets, databases, and worker images out of this template repository unless a separate monorepo decision is made.

## Core workflows

For non-trivial engineering tasks, use:

brainstorm → plan → implement → TDD → review → verify → document → branch completion

The detailed, provider-neutral workflows live in [core/workflows](core/workflows/README.md). Security, coding, testing, Git, and engineering principles are in [core/instructions](core/README.md).

## Capability packs

- frontend: frontend workflow, agents, prompts, and ticket templates.
- review-loop: independent review, verification, and evidence workflow; depends on frontend.
- production-engineering: end-to-end engineering organization, workflows, policies, contracts, and templates; registered in Phase 8.

See [the pack catalog](packs/README.md) and [the pack authoring contract](docs/pack-authoring.md). Validate with python3 tests/packs/validate.py.

## Production engineering team

The [production-engineering pack](packs/production-engineering/README.md) provides Sol and Luna coordination roles plus 20 specialist roles across eight departments. It includes project, feature, bug-fix, security, release, incident, and maintenance workflows, plus reusable policies and templates. It includes the configurable 15-stage software engineering lifecycle and is a project-local capability pack, not the Remote AI Hub server. Installation does not provision infrastructure, install monitoring, access production secrets, or autonomously deploy.

## Safe pack installation

The new safe installer stages reusable content under .ai/vendor/packs/. It resolves pack dependencies, records versions and hashes in .ai/lock.json, refuses unowned or locally modified file conflicts, and creates backups for rollback.

```bash
# Preview
python3 installer/manage.py plan /absolute/path/to/project review-loop

# Dry run (no writes)
python3 installer/manage.py install /absolute/path/to/project review-loop

# Apply after reviewing the plan
python3 installer/manage.py install /absolute/path/to/project review-loop --apply

# Inspect ownership or roll back the latest transaction
python3 installer/manage.py status /absolute/path/to/project
python3 installer/manage.py rollback /absolute/path/to/project
```

This new manager deliberately stages content instead of editing root instructions or native provider settings. The legacy ./copy-into.sh /path and ./copy-into.sh /path review-loop commands remain available during migration; they retain their existing behavior and do not yet use the lockfile manager.

## Skills

```bash
npx skills add Sohrabnazari/ai --skill frontend-workflow -y -a claude-code
npx skills add Sohrabnazari/ai --skill review-loop -y -a claude-code
```

Skill installation and pack installation are separate operations.
