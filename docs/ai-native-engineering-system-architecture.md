# AI-Native Software Engineering System Architecture

Status: proposed integrated architecture. This extends the existing seven-phase template roadmap and Phase 7 remote-hub specification. It does not claim that the Brain, Engineering OS, dashboard, or remote services have been implemented.

## 1. Goals

Create a reusable AI-native engineering system that works across repositories, coding agents, model providers, and local/remote execution.

It must keep reusable knowledge separate from project knowledge; provide repeatable project AI configuration; coordinate specialized agents through one durable task lifecycle; require evidence before accepting work; enforce human approval at consequential boundaries; provide a unified project/task view; and preserve local execution without requiring the remote hub.

## 2. Ownership boundaries

| System | Owns | Must not own |
|---|---|---|
| Global Brain | Reusable knowledge, engineering standards, skills, templates, curated decisions | Application source code or active project task state |
| BrainSystem | Indexing, retrieval, context assembly, knowledge links and registries | A second task ledger or competing knowledge copy |
| Project Brain | Project requirements, domain concepts, architecture, decisions and project context | Duplicated editable copies of global standards |
| Engineering OS | Task lifecycle, dependencies, approvals, execution records, evidence and progress | Model inference or provider credentials |
| AI Coding Hub | Control plane, orchestration, provider adapters, sessions, workspaces and execution | Canonical reusable knowledge or application source |
| Remote infrastructure | Hosts, network, storage, containers, secret integration, observability and recovery | Agent policy hidden in infrastructure scripts |
| This template repository | Shared instructions, contracts, provider adapters, packs, schemas and installer | Personal Brain data, server secrets or live Hub state |
| Target project | Application code, project configuration, Project Brain and generated provider projections | Global Brain content or central Hub secrets |
| Model providers | Inference and provider-side usage | Engineering OS task state |

These are logical boundaries; they do not require one microservice per box.

## 3. Knowledge architecture

Use three knowledge classes:

1. Global knowledge: durable, reusable standards and engineering knowledge.
2. Project knowledge: facts and decisions true only for one repository/product.
3. Execution knowledge: task plans, run attempts, logs, approvals, test results and evidence.

Global Brain domains should include engineering principles, coding standards, architecture patterns, provider/agent knowledge, reusable skills and playbooks, Coding-Craft, and curated career/publishing knowledge where relevant.

Project Brain should contain project overview, domain glossary, architecture, boundaries, setup and commands, testing strategy, security constraints, decisions, integrations and operational notes.

BrainSystem retrieves only task-relevant context. It should return source references and distinguish verified facts, assumptions and stale information. Do not inject the entire Global Brain into every prompt.

## 4. Canonical project AI configuration

The shared instruction source in this repository remains core/instructions/AGENTS.md. At target-project level, .ai/ is the canonical project AI configuration and manifest boundary.

A target project may eventually contain:

    .ai/
      project.yaml
      instructions/
      agents/
      workflows/
      packs/
      context/
      generated/
      lock.json
    AGENTS.md
    CLAUDE.md
    GEMINI.md
    GROK.md
    .codex/
    .cursor/
    .claude/
    .gemini/
    .grok/

AGENTS.md, CLAUDE.md, GEMINI.md, Grok instructions, Cursor rules, Codex instructions and native agent files are provider-specific projections/adapters. Their exact loading behavior must be validated; do not assume every product reads the same files or supports the same hooks, agents, permissions, MCP or routing.

This is a target-project design, not a claim that the current installer creates these paths. The current safe installer stages packs under .ai/vendor/ and tracks .ai/lock.json. Expanding ownership requires separate manifests, safe merge strategies, migration behavior, tests, backups and rollback.

## 5. Specialized agent roles

A role describes responsibility, not model identity. Provider/model selection is replaceable policy based on capability, privacy, budget, latency and task complexity.

| Role | Responsibility | Default permission |
|---|---|---|
| Project Manager / Coordinator | Milestones, task decomposition, dependencies, reporting | Read state; propose tasks |
| Architect / Engineering Advisor | Architecture, trade-offs, high-impact decisions | Read-only |
| Researcher / Explorer | Codebase and documentation discovery | Read-only |
| Planner | Acceptance criteria, file ownership, implementation plan | Read-only; propose plan |
| Frontend Developer | UI and client implementation | Scoped workspace write |
| Backend Developer | API and service implementation | Scoped workspace write |
| Database Developer | Schema and data layer | Scoped write; migrations gated |
| DevOps Engineer | CI/CD and deployment configuration | Scoped write; infra actions gated |
| QA / Verifier | Run checks and collect results | Read-only by default |
| Code Reviewer | Independent diff and architecture review | Read-only |
| Security Reviewer | Threat and permission review | Read-only; escalation |
| Documentation / Knowledge Agent | Update docs and curate reusable learnings | Scoped documentation write |
| Release Manager | Prepare release artifacts and checklist | No publish/deploy without approval |

Avoid permanently running one agent per role. Keep reusable role definitions and instantiate only roles required by a task. A model may serve multiple roles, but implementation and independent review must use separate execution contexts.

Every role contract defines mission, anti-responsibilities, inputs, outputs, tools, allowed paths, permissions, isolation, autonomy, escalation conditions and evidence requirements.

## 6. Engineering OS and orchestration

Engineering OS is authoritative for task state. The dashboard is a view over this state, not another task system.

    REQUESTED -> DISCOVERY -> PLANNED -> APPROVAL_REQUIRED
      -> READY -> IN_PROGRESS -> VERIFYING -> REVIEWED
      -> APPROVED -> PR_READY -> PR_OPENED -> MERGED -> RELEASED

Exceptional states: BLOCKED, FAILED, RETRY_PENDING, CANCELLED, REJECTED.

The orchestrator enforces transitions. Each task records project/repository, base revision, task ID, acceptance criteria, dependencies, allowed paths, assigned role, provider/model policy, workspace/branch, budget, timeout, required checks, approval policy and evidence references.

Each execution attempt is immutable. Retries create new attempts. Agent reports are claims; evidence is collected from command exit codes, Git commits/diffs, CI, test reports and independent review.

Parallel work is allowed only when write scopes do not overlap, or a merge coordinator explicitly serializes conflicting work. Use one task-specific branch/worktree per independent task.

## 7. Approval and security boundaries

Default autonomy is semi-autonomous: agents may explore, plan, edit within an approved scope, run allowlisted checks and prepare a proposed change.

Require explicit human approval before scope expansion, protected-path changes, secrets/external access, non-allowlisted dependency installation or commands, branch publication, PR creation when configured, merge, release, deployment, destructive data operations, production access, material budget/provider changes, or infrastructure/security changes.

Approval is bound to the exact action payload. If the payload changes, request approval again. Silence is never approval.

Enforce controls through workspace isolation, filesystem permissions, command policy, network egress, scoped credentials, resource quotas, audit events and approval checks. Prompts are not a security boundary.

## 8. Remote AI Coding Hub

The existing remote-ai-hub-architecture.md remains the runtime foundation. This document adds its relationship to Global Brain, Project Brain and Engineering OS.

- Control plane: users, projects, task APIs, approvals, orchestration and audit.
- Execution plane: worker manager, provider adapters, containers, persistent workspaces and Git worktrees.
- Inference plane: provider APIs, model gateway, routing, budgets and usage.
- Knowledge plane: Global Brain/Project Brain retrieval and versioned context snapshots.

The Hub consumes pinned versions of this kit. It does not replace this template repository. Prefer a separate runtime repository. Start with a single hardened host and Docker Compose only after discovery and approval. Keep control plane separate from worker execution. Workers run non-root, without host Docker socket, database credentials or unrestricted provider secrets.

Local execution remains first-class. Workspace types may include local, persistent remote and ephemeral sandbox.

## 9. Dashboard and reporting

The Engineering OS dashboard reads the task ledger and shows project health, milestones, weighted progress, blockers, Kanban, dependencies, agent sessions, provider/model, workspace, cost, changed files, commits, PRs, CI, test evidence, reviews, pending approvals and audit history.

Progress is calculated from task states and size/weight policy, never from agent self-reported percentages. See engineering-os-dashboard.md.

## 10. Repository boundary

Implement reusable architecture contracts, role/workflow templates, schemas, provider capability descriptions, documentation and validation here. Implement the running dashboard, task database, orchestration API, worker manager and server deployment in a separate Hub runtime repository.

Do not add a product-specific application folder, personal Brain export, live server configuration, credentials or user task data to this public repository.

## Related specifications

- remote-ai-hub-architecture.md
- remote-ai-hub-implementation-plan.md
- agent-orchestration.md
- engineering-os-dashboard.md
- ai-native-engineering-roadmap.md
- provider-execution-matrix.md
