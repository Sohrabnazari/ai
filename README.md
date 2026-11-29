# AI templates and skills

This folder is a generic kit. Copy it into another project when you want to test it there. It does not contain a folder per product. `copy-into.sh` generates the ticket files in the project you pass.

The session model is Sonnet. The advisor is Opus. Sub-agents are Haiku. ChatGPT uses Terra, Sol, and Luna. Grok uses `grok` for every role, with review in a fresh read-only pass. `applications` in the agent config is a default list. Replace it from the target repo.

## Structure

Four layers. A change in one layer does not replace another. The rules are in [ARCHITECTURE.md](ARCHITECTURE.md).

```text
README.md                         this file
ARCHITECTURE.md                   ownership rules; read this before moving files
copy-into.sh                      wrapper; the script is installer/copy-into.sh
core/instructions/AGENTS.md       shared rules, one copy
providers/claude/                 Claude settings, hook, CLAUDE.md pointer
providers/codex/                  Codex reads AGENTS.md; no config file in this kit
providers/cursor/                 Cursor rules, including the Terra / Sol / Luna workflow
providers/gemini/                 Gemini settings and GEMINI.md
providers/grok/                   Grok workflow and the rules pointer
packs/frontend/                   frontend pack
packs/review-loop/                review-loop pack; declares a dependency on frontend
skills/                           skills for npx skills add; not copied into every pack
installer/                        copy-into.sh and the ownership notes
registry/                         pack, provider, and skill index
```

Running the review-loop on a target generates this inside that project. These paths are not product folders in this repo:

```text
<target>/
  .claude/agents/ticket-explorer.md
  .claude/agents/ticket-worker.md
  .claude/agents/ticket-reviewer.md
  .claude/agents/ticket-test-runner.md
  .claude/skills/review-loop/SKILL.md
  .claude/settings.json
  .cursor/agents/read-only-explorer.md
  .cursor/agents/module-worker.md
  .cursor/agents/code-reviewer.md
  .cursor/agents/verifier.md
  .cursor/rules/review-loop.mdc
  providers/claude.md
  providers/chatgpt.md
  providers/grok.md
  prompts/orchestrator.md
  prompts/ticket-worker.md
  tickets/SE-PLAN.md
  tickets/BOARD.md
  tickets/PROJECT.md
  tickets/TICKET.template.md
  tickets/evidence.template.json
  tickets/evidence.template.md
  tickets/<id>.evidence.json
  AGENTS.md
  CLAUDE.md
  GEMINI.md
  GROK.md
```

## Apply

```bash
./copy-into.sh /absolute/path/to/the/project
./copy-into.sh /absolute/path/to/the/project review-loop
```

Use `pnpm` when the target project's packageManager starts with pnpm. Existing instructions and project files are not overwritten by the compatibility installer.

## Workflow

Brainstorm, plan, lock owner_files, implement in one worktree per ticket, test, run a read-only review, collect exit-code evidence, and request human approval before PR publication. Parallel tasks must have disjoint write scopes.

## AI Native Software Engineering platform

The target system connects five independently owned planes: Global Brain, per-project Brains, Engineering OS, AI Coding Hub, and isolated remote workers. This repository remains the reusable distribution plane for contracts, templates, skills, provider adapters, capability packs, and safe installation.

- [Integrated platform blueprint](docs/platform-integration-blueprint.md)
- [End-to-end roadmap and delivery chart](docs/platform-roadmap.md)
- [Platform data model and ownership](docs/platform-data-model.md)
- [Implementation boundaries](docs/platform-implementation-boundaries.md)
- [Machine-readable roadmap](registry/platform-roadmap.json)
- [Brain taxonomy and scope policy](docs/brain-taxonomy.md)
- [Canonical task state machine](docs/task-state-machine.md)

The repository roadmap and phase counts are tracked separately from the focused orchestrator workstream. See the machine-readable registry and roadmap before changing platform milestone states.

The remote AI hub is a separate runtime product. Keep server code, secrets, databases, and worker images out of this reusable template repository.

## Brain agent workforce, learning, and content

- [Brain Agent Workforce architecture](docs/brain-agent-workforce-architecture.md)
- [Agent role registry](registry/brain-agent-workforce.json)
- [Durable Brain workflows](registry/brain-workflows.json)

Phase 10 provides reusable role definitions and workflow contracts. It is not a deployed Brain runtime or automatic publishing service.

## AI-assisted development orchestrator

A lightweight, contract-first foundation for AI-assisted coding with four separate modules:

- [Architecture and module boundaries](docs/ai-development-orchestrator.md)
- [Six-phase implementation plan and progress chart](docs/ai-development-orchestrator-plan.md)
- [Machine-readable module registry](registry/ai-development-orchestrator.json)
- [Workspace Manager conformance suite and evidence contract](docs/workspace-manager-conformance.md)

The operating defaults are Claude Code Opus as the primary advisor and Claude Code Haiku for every delegated task worker. The four modules are Agent Router, DAG Scheduler, Agent Runtime, and Workspace Manager. They reuse the existing Engineering OS task/evidence contracts and task state machine.

The conformance suite specifies seven Workspace Manager runtime scenarios. All seven remain unexecuted; the checked-in fixture is deliberately marked not_run. Runtime implementation belongs in the separate AI Coding Hub repository. Jira integration and a dashboard remain deferred.
