# AI templates and skills

This repository is a generic, reusable AI engineering kit. It is not a project checkout and contains no product-specific directories. Install a selected pack into a target project; generated tickets, project commands, and local configuration belong in that target.

## Architecture

Read ARCHITECTURE.md for ownership and installation boundaries. Before a stable release, complete docs/provider-smoke-tests.md.

- Core: core/ — provider-neutral instructions, engineering standards, workflows, and contracts.
- Providers: providers/ — Claude, Codex, Cursor, Gemini, and Grok-specific loading and configuration.
- Packs: packs/ — independently selectable capabilities and dependency contracts.
- Skills: skills/ — distributable skills for npx skills add.
- Installer: installer/ — compatibility installer and safe pack manager.

The canonical shared instruction file is core/instructions/AGENTS.md. Provider files should point to it rather than maintain competing copies. Role contracts are separate from provider/model configuration.

## Remote AI server and coding hub

The broader architecture also requires a self-hosted remote control plane, persistent isolated coding workers, centralized model/provider access, task orchestration, usage accounting, and human approval gates. This is a separate runtime product, not another capability pack.

- Remote hub architecture: docs/remote-ai-hub-architecture.md
- Remote hub implementation plan: docs/remote-ai-hub-implementation-plan.md
- Provider execution-mode matrix: docs/provider-execution-matrix.md

The hub should consume pinned versions of this kit. Keep server runtime code, secrets, databases, and worker images out of this template repository unless a separate monorepo decision is made.

## Architecture Learning Lab

The Architecture Learning Lab is a reusable skill and capability pack for learning software architecture against one consistent Order Management System, then applying the concepts to legacy PHP and Node.js backends.

- Specification: docs/architecture-learning-lab.md
- Eight-phase implementation plan: docs/architecture-learning-lab-plan.md
- Pack catalog: packs/README.md

Install the skill and pack separately:

    npx skills add Sohrabnazari/ai --skill architecture-learning-lab -y -a claude-code
    python3 installer/manage.py plan /absolute/path/to/target architecture-learning-lab
    python3 installer/manage.py install /absolute/path/to/target architecture-learning-lab --apply

The skill inspects the target repository and asks for a target path before generating application code. The sample application, project tickets, and benchmark results belong in that target repository, not in this generic kit.

## Core workflows

For non-trivial engineering tasks, use:

brainstorm → plan → implement → TDD → review → verify → document → branch completion

The detailed, provider-neutral workflows live in core/workflows/. Security, coding, testing, Git, and engineering principles are in core/instructions/.

## Capability packs

- frontend: frontend workflow, agents, prompts, and ticket templates.
- review-loop: independent review, verification, and evidence workflow; depends on frontend.
- architecture-learning-lab: architecture education and legacy backend analysis; depends on review-loop.
- production-engineering: planned only; not installable and not registered.

See packs/README.md and docs/pack-authoring.md. Validate with python3 tests/packs/validate.py.

## Safe pack installation

The safe manager stages reusable content under .ai/vendor/packs/. It resolves pack dependencies, records versions and hashes in .ai/lock.json, refuses unowned or locally modified file conflicts, and creates backups for rollback.

Preview:

    python3 installer/manage.py plan /absolute/path/to/project review-loop

Dry run:

    python3 installer/manage.py install /absolute/path/to/project review-loop

Apply after reviewing the plan:

    python3 installer/manage.py install /absolute/path/to/project review-loop --apply

Inspect ownership or roll back:

    python3 installer/manage.py status /absolute/path/to/project
    python3 installer/manage.py rollback /absolute/path/to/project

The new manager stages managed vendor content and does not rewrite root instructions or native provider settings. Legacy copy-into.sh commands remain available during migration and are not lockfile-aware.

## Skills

    npx skills add Sohrabnazari/ai --skill frontend-workflow -y -a claude-code
    npx skills add Sohrabnazari/ai --skill review-loop -y -a claude-code
    npx skills add Sohrabnazari/ai --skill architecture-learning-lab -y -a claude-code

Skill installation and pack installation are separate operations.
