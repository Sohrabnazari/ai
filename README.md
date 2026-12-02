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

## AI-native engineering system

The seven-phase template roadmap is extended by a cross-cutting architecture for Global Brain, Project Brain, BrainSystem, Engineering OS, specialized agents, task orchestration, a project dashboard and the Remote AI Coding Hub. These are separate ownership boundaries, not a new competing phase sequence.

- [Integrated system architecture](docs/ai-native-engineering-system-architecture.md)
- [Seven-phase roadmap and progress snapshot](docs/ai-native-engineering-roadmap.md)
- [Agent orchestration contract](docs/agent-orchestration.md)
- [Engineering OS dashboard specification](docs/engineering-os-dashboard.md)
- [Architecture decision: Brain / Engineering OS / Hub boundaries](docs/decisions/0003-brain-engineering-os-and-hub-boundaries.md)

The target project's .ai/ directory is the intended canonical project AI configuration boundary. This repository's core/instructions/AGENTS.md remains the canonical shared instruction template. Provider-native files are generated or maintained as provider-specific projections only after their real loading behavior and safe merge strategy are validated. The current installer does not yet implement this complete project configuration model.

## Remote AI server and coding hub

The broader architecture requires a self-hosted remote control plane, persistent isolated coding workers, centralized model/provider access, task orchestration, usage accounting and human approval gates. This is a separate runtime product, not another capability pack.

- [Remote hub architecture](docs/remote-ai-hub-architecture.md)
- [Remote hub implementation plan](docs/remote-ai-hub-implementation-plan.md)
- [Provider execution-mode matrix](docs/provider-execution-matrix.md)
- [H0 discovery runbook](docs/h0-discovery-runbook.md): reproducible provider, worker-isolation, and deployment decision protocol.

The hub should consume pinned versions of this kit. Keep server runtime code, secrets, databases and worker images out of this template repository unless a separate monorepo decision is made.

## Core workflows

For non-trivial engineering tasks, use:

brainstorm -> plan -> implement -> TDD -> review -> verify -> document -> branch completion

The detailed, provider-neutral workflows live in [core/workflows](core/workflows/README.md). Security, coding, testing, Git and engineering principles are in [core/instructions](core/README.md).

## Capability packs

- frontend: frontend workflow, agents, prompts and ticket templates.
- review-loop: independent review, verification and evidence workflow; depends on frontend.
- production-engineering: planned only; not installable and not registered.

See [the pack catalog](packs/README.md) and [the pack authoring contract](docs/pack-authoring.md). Validate with python3 tests/packs/validate.py.

## Safe pack installation

The new safe installer stages reusable content under .ai/vendor/packs/. It resolves pack dependencies, records versions and hashes in .ai/lock.json, refuses unowned or locally modified file conflicts and creates backups for rollback.

\`\`\`bash
# Preview
python3 installer/manage.py plan /absolute/path/to/project review-loop

# Dry run (no writes)
python3 installer/manage.py install /absolute/path/to/project review-loop

# Apply after reviewing the plan
python3 installer/manage.py install /absolute/path/to/project review-loop --apply

# Inspect ownership or roll back the latest transaction
python3 installer/manage.py status /absolute/path/to/project
python3 installer/manage.py rollback /absolute/path/to/project
\`\`\`

This new manager deliberately stages content instead of editing root instructions or native provider settings. The legacy ./copy-into.sh /path and ./copy-into.sh /path review-loop commands remain available during migration; they retain their existing behavior and do not yet use the lockfile manager.

## Skills

\`\`\`bash
npx skills add Sohrabnazari/ai --skill frontend-workflow -y -a claude-code
npx skills add Sohrabnazari/ai --skill review-loop -y -a claude-code
\`\`\`

Skill installation and pack installation are separate operations.

## AI Native Software Engineering platform

The target system connects five independently owned planes: Global Brain, per-project Brains, Engineering OS, AI Coding Hub, and isolated remote workers. This repository remains the reusable distribution plane for contracts, templates, skills, provider adapters, capability packs, and safe installation.

- [Integrated platform blueprint](docs/platform-integration-blueprint.md)
- [End-to-end roadmap and delivery chart](docs/platform-roadmap.md)
- [Platform data model and ownership](docs/platform-data-model.md)
- [Implementation boundaries](docs/platform-implementation-boundaries.md)
- [Machine-readable roadmap](registry/platform-roadmap.json)

| File | Role |
| --- | --- |
| `skills/frontend-workflow/template/ai.config.example.json` | Checks on. The no-storybook example is the same file. |
| `skills/frontend-workflow/template/ai.config.json` | Checks off. Copied as `ai.config.quiet.json`. |
| `skills/frontend-workflow/template/mcp.json` | Docs, graphify, Playwright, Chrome DevTools, Next DevTools, Ant Design, Context7, and breaking-changes. No `nx-mcp` server. |
| `packs/frontend/claude.settings.json` | Nx plugin and the `/tmp/.nx` sandbox. Applied only when the target has `nx.json`. |
| `packs/frontend/worktrees.md` | One checkout per ticket. |
| `packs/review-loop/software-engineering-plan.md` | The ten engineering steps, the completion contract, and the review rounds, copied to `tickets/software-engineering-plan.md` when the project has no plan yet. |
| `packs/review-loop/tickets/BOARD.md` | Status weights. Progress is `sum(size × weight) / sum(size)`. |

## Remote AI Hub implementation plans

Reusable, project-agnostic implementation plans for the H0 readiness work are in [`docs/h0-implementation-plans/`](docs/h0-implementation-plans/README.md). They cover provider CLI execution, isolated workers and Git workspaces, and deployment/identity/secrets. Use them when onboarding a new project; fill project-specific discovery and decision records in that project rather than copying environment-specific assumptions into this toolkit.


## Closed pull request plan archive

Historical design notes for closed or superseded implementation PRs are indexed in [docs/pr/](docs/pr/README.md). Each archived PR has its own folder and README documenting scope, changes, validation, closure reason, and canonical successor. These are historical records, not proof of current runtime readiness.
