# AI Native Software Engineering Platform

Status: integrated target architecture and repository boundary. This document connects the reusable kit, Global Brain, Project Brains, Engineering OS, and the self-hosted AI Coding Hub. It does not claim that the Brain services or remote hub runtime already exist.

## Product objective

Build a reusable, semi-autonomous software-engineering system that can operate across independent repositories and AI providers. It should preserve knowledge between sessions, provision consistent project environments, coordinate bounded parallel work, verify results with evidence, and require human approval for consequential actions.

The system is composed of five independently versioned planes:

1. **Knowledge plane — Global Brain and Project Brains.** Global Brain owns reusable knowledge, policies, skills, agent definitions, templates, and cross-project learnings. Each project has its own Brain containing repository-specific architecture, decisions, conventions, domain context, and operational knowledge.
2. **Engineering plane — Engineering OS.** Owns project/task lifecycle, dependency graphs, ownership scopes, plans, acceptance criteria, evidence, approvals, and delivery state.
3. **Execution plane — AI Coding Hub.** Owns sessions, orchestration, model/provider routing, MCP access policy, budgets, and run coordination.
4. **Compute plane — Remote workers.** Owns isolated persistent project workspaces and disposable task worktrees/containers. Workers execute code; they do not own durable business state.
5. **Distribution plane — this repository.** Owns provider-neutral engineering contracts, provider adapters/examples, capability packs, skills, schemas, registries, and safe project-template installation.

## System context

```mermaid
flowchart TB
  U[Developer / Operator] --> UI[Engineering OS UI and CLI]
  UI --> OS[Task lifecycle, approvals, evidence]
  OS <--> BRAIN[Global Brain]
  OS <--> PB[Project Brain]
  OS --> HUB[AI Coding Hub]
  HUB --> GW[Model and Provider Gateway]
  HUB --> ORCH[Durable Orchestrator]
  ORCH --> WORKERS[Isolated Coding Workers]
  WORKERS <--> REPO[Project Git Repository]
  WORKERS --> ART[Logs, patches, test evidence]
  HUB --> AUDIT[Usage and append-only audit]
  TEMPLATE[Sohrabnazari/ai: contracts, packs, templates] --> OS
  TEMPLATE --> WORKERS
  HUB --> GW
```

The diagram is logical, not a deployment topology. Global Brain and Project Brain may initially be files plus Git; they do not require a vector database or a separate service before retrieval needs justify one.

## Ownership and source-of-truth rules

| Data or capability | Canonical owner | Consumers |
|---|---|---|
| Reusable engineering standards, skills, agent recipes, templates | Global Brain / this template repository | All projects and agents |
| Project architecture, decisions, domain terms, local conventions | Project Brain in or linked to that project | Agents working on that project |
| Source code, tests, migrations, releases | Project Git repository | Workers and developers |
| Task state, dependencies, approvals, evidence index | Engineering OS | UI, orchestrator, agents |
| Sessions, run attempts, model routing, MCP policy, budgets | AI Coding Hub | Engineering OS and workers |
| Workspace filesystem and task worktrees | Worker manager | One isolated task at a time |
| Logs, patches, test reports, artifacts | Hub artifact store, with references in task evidence | Reviewers and operators |
| Provider-native projections | Generated project `.ai/` plus provider adapter | Claude, Codex, Cursor, Gemini, Grok |

No component should maintain a competing copy of another component's authoritative data. Derived indexes and caches must be rebuildable.

## Global Brain and Project Brain

### Global Brain

Global Brain is the reusable source of knowledge and engineering capability. Organize it by stable concepts rather than by a copy of every project:

- Knowledge: engineering principles, architecture patterns, decision records, verified research.
- Skills: reusable procedures with inputs, outputs, preconditions, and safety boundaries.
- Agents: role definitions independent of model/provider identity.
- Policies: security, approval, data handling, tool and command boundaries.
- Templates: project archetypes and composable AI capability packs.
- Evaluations: fixtures, expected behavior, regression cases, and quality metrics.
- Sources: provenance, confidence, freshness, and review state for ingested material.

Global Brain must distinguish verified knowledge from raw imports, generated summaries, and unreviewed agent observations. Every harvested item records source, timestamp, project scope, confidence, and review status. Project-private information must not be promoted to global scope without explicit approval and sanitization.

### Project Brain

Each project has an independent context boundary. It contains or references:

- Project purpose, stack, package manager, commands, and repository map.
- Architecture and domain glossary.
- Local coding standards and test strategy.
- ADRs, constraints, known risks, and integration contracts.
- Current initiatives and task links (not a second task database).
- Project-specific agent/tool permissions and environment requirements.
- Verified learnings harvested from completed work.

The project repository owns the project brain's durable source files. The hub may index them, but an index is not the source of truth. Cross-project retrieval is opt-in and filtered by access policy.

## Engineering OS

Engineering OS is the workflow and governance layer, not another coding agent. Its minimum domain includes:

- Project and initiative registry.
- Task graph with explicit dependencies and non-overlapping write scopes.
- Plan/acceptance criteria and advisor review.
- Run/evidence references and required-check policy.
- Approval inbox bound to an exact action payload.
- Kanban/roadmap views derived from task state.
- Knowledge-harvest proposals from completed work.

Use the existing `core/contracts/task-contract.md` and `core/contracts/evidence-contract.md` as the initial provider-neutral contracts. The OS stores lifecycle state; the project repo stores source and project context; the hub stores execution records.

## AI Coding Hub

The hub is a separate runtime product. It provides:

- Authenticated API and operator UI/CLI.
- Durable orchestration and retryable task/run state.
- Model gateway with aliases, budgets, routing, and usage attribution.
- Provider adapters that preserve provider-specific capabilities and limitations.
- MCP gateway/registry with project-scoped allowlists and per-tool approval policy.
- Workspace manager and isolated workers.
- Artifact, audit, and observability pipelines.

The current remote-hub architecture and H0-H6 plan remain the implementation authority for this runtime. The first release is a single-user or explicitly scoped deployment until identity and tenant-isolation requirements are confirmed.

## Agent roles and model routing

Roles are stable capabilities, not model names:

| Role | Responsibility | Default access |
|---|---|---|
| Advisor | Challenge requirements and approve plans/completion | Read-only; no direct edits |
| Coordinator | Break work into tasks, resolve dependencies, dispatch workers | Orchestration only |
| Explorer | Inspect code and return paths, constraints, and evidence | Read-only |
| Implementer | Change only approved owner files | Scoped write |
| Reviewer | Inspect diff and report findings | Read-only, separate context |
| Verifier | Run allowlisted checks and capture exit codes | Read-only source; command execution allowed |
| Release operator | Prepare gated delivery actions | No push/merge/deploy without approval |

Model aliases such as fast, balanced, and reasoning map to provider/model versions through policy. The resolved provider and model are recorded per run. The previous Opus-advisor / Sonnet-builder / Haiku-worker preference is a routing profile, not a hard-coded architecture dependency. Provider selection must respect user entitlements, credentials, licensing, data handling, budget, and measured capability.

## Project template generation

The canonical project AI configuration is `.ai/`. The first project template CLI is documented in [templates/README.md](../templates/README.md) and exposed through `python3 installer/project.py`. A versioned template composes:

- Core instructions and workflow contracts.
- One or more capability packs.
- Provider projections for `AGENTS.md`, `CLAUDE.md`, `.agents/`, `.claude/`, `.codex/`, `.cursor/`, `.gemini/`, and `.grok/` where supported.
- MCP server declarations and policy references.
- Project-specific context bootstrap and validation commands.

The existing safe installer remains the only pack installer. Do not add a second copy engine. Preserve its dry-run, ownership hashes, conflict detection, backups, and rollback model. Provider-native configuration merges must be added as explicit, tested strategies before the installer writes them.

## Security and autonomy invariants

1. Project and tenant boundaries apply to Brain retrieval, workspaces, MCP tools, artifacts, and logs.
2. Workers are non-root and isolated; no host Docker socket, control-plane database credentials, or unrestricted host home mounts.
3. Secrets stay in a server-side secret store or explicit worker-local credential broker; never in Git, task prompts, logs, artifacts, or project config.
4. Every task has a base revision, write scope, budget, timeout, and acceptance criteria.
5. Parallel writes require disjoint ownership scopes or serialized merge coordination.
6. Review and verification use separate read-only contexts by default.
7. Evidence is based on tool outputs, changed files, and process exit codes, not agent claims.
8. Push, PR publication, merge, release, deploy, production access, destructive operations, and scope/budget expansion are approval-gated.
9. Approval binds to the exact action payload and expires when that payload changes.
10. Raw imports and agent-generated knowledge remain untrusted until provenance and review requirements are satisfied.

## Configurable operating modes and autonomy

The platform exposes three independent operating modes: monitoring (observe existing workflows without dispatch), orchestration (platform-managed execution), and hybrid (managed and external sessions together). Each project, workflow, task, and session can select a mode where permitted.

Autonomy is a separate preset: supervised, semi-autonomous, or highly autonomous. Agent/provider selection is a third independent setting. Policies bind at organization, project, workflow, task, and session scope. Effective permissions are capability-level least-privilege intersections; child scopes cannot exceed organization/project restrictions. Each run stores an immutable resolved policy snapshot. Monitoring remains observation-only regardless of autonomy preset.

Existing tools integrate through managed, observed, or attached control modes. External events and platform-dispatched runs normalize into one execution/evidence model. See [universal platform architecture](universal-ai-development-platform.md), [autonomy policy](autonomy-policy-and-execution.md), [external integrations](external-agent-integration.md), and [API/storage contracts](platform-api-and-storage-contracts.md).

## Repository boundaries

This repository remains the reusable distribution/template repository. It should not become the Global Brain's personal data dump or the hub's runtime monorepo by accident.

- Keep generic schemas, contracts, pack manifests, provider projections, validation, and template content here.
- Keep private personal notes, raw exports, and private knowledge in the user's Brain repository/storage.
- Keep project source and project-specific brain in each project repository.
- Prefer a separate `ai-hub` runtime repository for API, UI, database migrations, orchestrator, gateway, worker images, deployment, and secrets integration.
- The hub consumes pinned releases/commits of this repository and records the exact template version in each project/run.
- If a monorepo is deliberately chosen later, runtime code must have isolated package, CI, versioning, release, and deployment boundaries.

## Delivery strategy

Deliver one thin vertical slice before expanding scope: one project, one persistent workspace, one validated provider adapter, one bounded task, one read-only review, one verifier, one evidence bundle, and an approval-gated branch result. Build the broader Brain and OS capabilities around contracts and real workflows, not speculative infrastructure.

See [platform roadmap](platform-roadmap.md), [platform data model](platform-data-model.md), and the machine-readable [roadmap registry](../registry/platform-roadmap.json).


## Optional workflow runtime: Dify

Dify may be added as a workflow/application runtime behind the AI Coding Hub for bounded classification, model selection within a workflow, RAG, review aggregation, and MCP-published developer tools. It is not a sixth ownership plane and does not replace the Hub's durable orchestration.

- Engineering OS remains the owner of tasks, approvals, and evidence state.
- Hub remains the owner of sessions, run attempts, budgets, routing policy, MCP grants, and audit.
- Brain remains the owner of source records, provenance, and scope.
- Dify owns workflow definitions and executions only; its indexes are derived and rebuildable.
- Remote workers remain the only component that performs repository edits and project commands.

See [Dify workflow orchestration integration](dify-workflow-orchestration.md). The five-phase adoption plan starts with contracts; runtime integration remains gated on H0/H1 and a controlled pilot.
