# AI templates and skills

This repository is a generic, reusable AI engineering kit with one explicitly approved educational reference application. It is not a production product checkout. Install selected packs into target projects; product-specific tickets, commands, and local configuration belong in those targets.

## Architecture

Read ARCHITECTURE.md for ownership and installation boundaries.
- Core: core/ — provider-neutral rules, engineering standards, workflows, contracts.
- Providers: providers/ — Claude, Codex, Cursor, Gemini, and Grok loading/configuration.
- Packs: packs/ — independently selectable capabilities.
- Skills: skills/ — distributable skill instructions.
- Installer: installer/ — compatibility installer and safe pack manager.
- Examples: examples/ — explicitly approved generic educational projects, never production application code.

The canonical shared instruction file is core/instructions/AGENTS.md.

## Remote AI server and coding hub

The remote control plane, persistent isolated coding workers, model/provider access, task orchestration, usage accounting, and approval gates are a separate runtime product.
- Architecture: docs/remote-ai-hub-architecture.md
- Implementation plan: docs/remote-ai-hub-implementation-plan.md
- Provider execution matrix: docs/provider-execution-matrix.md

The hub consumes pinned kit versions. Keep runtime code, secrets, databases, and worker images outside this repository unless a separate monorepo decision is approved.

## Architecture Learning Lab

Two independent deliverables:
1. Reusable capability: packs/architecture-learning-lab/ and skills/architecture-learning-lab/.
2. Approved reference application: examples/architecture-learning-lab/.

The sample uses one Order Management System domain and shared contracts to compare monolith, layered, hexagonal, CQRS, event-driven, modular monolith, combined patterns, and microservices. TypeScript/Node.js is primary; PHP/Laravel and plain-PHP legacy exercises are in Phase 8.
- Specification: docs/architecture-learning-lab.md
- Eight-phase plan: docs/architecture-learning-lab-plan.md
- Sample app: examples/architecture-learning-lab/README.md
- Progress and chart data: examples/architecture-learning-lab/docs/PROGRESS.md and PROGRESS-CHART.json
- Phase 2 architecture and runbook: examples/architecture-learning-lab/docs/PHASE-2-TRADITIONAL-MONOLITH.md

The in-repository example is the approved exception; it is not installed into user projects. Phase 2 currently has a review branch with a PostgreSQL-backed Fastify monolith and a shared-scenario integration suite.

## Core workflow

brainstorm → plan → implement → TDD → review → verify → document → branch completion

## Capability packs

- frontend: frontend workflows and templates.
- review-loop: independent review, verification, evidence.
- architecture-learning-lab: architecture education and legacy backend analysis.
- production-engineering: planned only, not registered/installable.

See packs/README.md and docs/pack-authoring.md. Validate packs with `python3 tests/packs/validate.py`.

## Safe pack installation

The safe manager stages managed content under .ai/vendor/packs/, resolves dependencies, records hashes in .ai/lock.json, refuses unowned or modified conflicts, and supports backups and rollback.

```bash
python3 installer/manage.py plan /absolute/path/to/project review-loop
python3 installer/manage.py install /absolute/path/to/project review-loop
python3 installer/manage.py install /absolute/path/to/project review-loop --apply
python3 installer/manage.py status /absolute/path/to/project
python3 installer/manage.py rollback /absolute/path/to/project
```

The manager does not rewrite root instructions or native provider settings. Legacy copy-into.sh remains available and is not lockfile-aware.

## Skills

```bash
npx skills add Sohrabnazari/ai --skill frontend-workflow -y -a claude-code
npx skills add Sohrabnazari/ai --skill review-loop -y -a claude-code
npx skills add Sohrabnazari/ai --skill architecture-learning-lab -y -a claude-code
```
Skill installation and pack installation are separate.
