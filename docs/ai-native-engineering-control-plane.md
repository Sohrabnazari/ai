# AI Native Software Engineering Control Plane

**Purpose:** one implementation-oriented integration map for the existing Global Brain, Project Brains, Engineering OS, AI Coding Hub, provider adapters, and worker runtime.

**Repository boundary:** this public repository distributes contracts, schemas, skills, hooks, provider setup, MCP compatibility, examples, and validation. The private Brain data, Hub services, credentials, databases, workers, and deployment stay outside this repository.

This document consolidates the existing architecture. It does not introduce a second orchestrator, Brain database, task state machine, skill registry, provider router, or runtime.

## 1. Architecture and authority

The system has five independently owned planes:

| Plane | Authority | Owns | Must not own |
|---|---|---|---|
| Global Brain | Second Brain Core | Reusable, reviewed knowledge; global policies; source provenance; cross-project learning | Task status, provider runs, worker files |
| Project Brain | Project repository | Project architecture, ADRs, domain knowledge, local rules and project learning | Global personal data or Hub run state |
| Engineering OS | Engineering OS | Initiatives, tasks, dependency DAGs, acceptance criteria, file ownership, approvals and evidence state | Provider execution, model usage, raw transcripts |
| AI Coding Hub | Hub control plane | Sessions, run attempts, model/provider routing, budgets, dispatch, MCP policy, retries, usage and audit | Canonical Brain knowledge or project source code |
| Worker runtime | Isolated worker/worktree | Repository checkout, task changes, tool execution, tests, logs, patches and evidence artifacts | Hub credentials, task database, other task worktrees |

The repository is the distribution plane, not a sixth runtime plane.

### Canonical state rules

- Brain owns knowledge and provenance.
- Engineering OS owns task lifecycle and approvals.
- Hub owns run/session/usage/audit state.
- Project repositories own their code and project-specific source documents.
- Workers own only their isolated execution workspace and task artifacts.
- MCP servers own their external domain data, not the engineering workflow.
- Hooks, skills, plugins, LSP, and subagents are capabilities; none becomes a source of truth.

Use the existing [platform integration blueprint](platform-integration-blueprint.md), [platform data model](platform-data-model.md), [task state machine](task-state-machine.md), [Second Brain architecture](second-brain-core-architecture.md), and [Remote AI Hub architecture](remote-ai-hub-architecture.md) as the detailed authority documents.

The [local-first developer companion and workflow observability specification](ai-native-local-first-companion-and-observability.md) defines how native local agents, the existing durable outbox, optional personal capabilities, the shared Hub, and an event-derived real-time workflow UI fit these authorities. It does not introduce a second task/run owner or runtime.

## 2. How Claude Code capabilities compose

Claude Code's capabilities solve different problems. Do not use one as a substitute for another.

| Layer | Responsibility | Correct use | Not its responsibility |
|---|---|---|---|
| AGENTS.md / CLAUDE.md / rules | Persistent project facts, constraints, conventions and security policy | Short, stable instructions with links to deeper material | Large procedures, live task state or secret storage |
| Skills | Reusable procedures and domain expertise, loaded when relevant | Review, test, release, migration, repository audit and domain workflows | Durable task orchestration or policy enforcement |
| Subagents | Bounded specialist work in separate context | Read-only exploration, implementation, test verification and independent review | Shared mutable state or overlapping write ownership |
| Hooks | Deterministic lifecycle automation and guard checks | PreToolUse policy checks, PostToolUse formatting/targeted checks, Stop/TaskCompleted verification, session context | The only security boundary or canonical task status |
| MCP | Scoped access to external tools, resources and services | GitHub/Jira/Brain/docs/build-system integrations with least privilege | Workflow state, agent scheduling or hidden approval |
| Plugins | Optional packaging of skills, agents, hooks and MCP servers | Install a reviewed, versioned bundle as one unit | Automatic installation of every available extension |
| LSP/code intelligence | Language-aware diagnostics, symbol navigation and references | Fast feedback while exploring and editing | Build, test, type-check or acceptance evidence |
| Git worktrees | Filesystem and Git isolation for parallel changes | One implementation task per worktree, explicit base SHA and ownership scope | Task scheduling or approval state |

### Instructions and skills

Keep AGENTS.md/CLAUDE.md concise. Store stable repository facts there and link to skills for procedures. Skills should use progressive disclosure:

1. Short frontmatter/description makes a skill discoverable.
2. The SKILL.md body loads when the skill is used.
3. Supporting references, scripts and assets load only when needed.

Use explicit invocation controls for destructive or infrequent procedures. A skill is not a permission grant: tool permissions and host policy still apply.

### Hooks: automatic after-action behavior

Use hooks for deterministic automation, but choose the event based on what must be observed:

| Event | Recommended role |
|---|---|
| SessionStart | Load safe repository status, active task reference and non-sensitive environment facts |
| PreToolUse | Reject prohibited paths/commands and enforce task write-scope checks |
| PostToolUse on Write/Edit | Format the changed file and run cheap, targeted checks |
| FileChanged | Observe selected files changed by scripts or external processes; its matcher is a literal watch list, not a general regex |
| PostToolUse async | Run non-blocking checks whose result can be delivered on the next conversation turn |
| SubagentStop | Validate the worker's structured result and evidence references |
| TaskCompleted / Stop | Run or request the final verification gate before a task is treated as complete |
| SessionEnd / WorktreeRemove | Emit safe lifecycle telemetry and perform bounded cleanup |

**Do not run the entire test suite after every file write.** Use a cheap formatter/linter or changed-file check after edits, then run the test-impact-selected checks at task verification. An asynchronous hook cannot block the action that already happened; its result arrives later and is not a substitute for the final synchronous acceptance gate.

PostToolUse on Write/Edit does not observe files rewritten by Bash or an external process. Use FileChanged for specifically watched files or a Hub-side filesystem watcher for general change tracking.

Command hooks execute with the user's permissions. Review their scripts, restrict matchers, use workspace trust, and never treat hooks as a sandbox. Non-interactive/SDK sessions have different trust behavior; do not run project hooks from an untrusted checkout without an explicit review.

### MCP, plugins and LSP

- MCP supplies tools/resources; the Hub authorizes them by project, task, action and data sensitivity.
- Claude Code MCP SDK 2.0 / protocol 2026-07-28 behavior and its compatibility gates are documented in [Claude Code MCP v2 readiness](claude-code-mcp-v2-readiness.md).
- Plugins package optional components. Measure context, startup process, permissions and usage cost before installing them broadly.
- LSP code intelligence can improve navigation and diagnostics, but tests, compiler/type-check, lint, builds and runtime acceptance remain separate evidence.

Official Claude Code references:
- Hooks: https://code.claude.com/docs/en/hooks
- Skills: https://code.claude.com/docs/en/skills
- Plugins: https://code.claude.com/docs/en/plugins/overview
- MCP: https://code.claude.com/docs/en/mcp
- Agentic loop: https://code.claude.com/docs/en/how-claude-code-works

## 3. Second Brain maturity: five levels, one governed system

The levels describe increasing retrieval and relationship capability. They are not five separate products and do not require replacing the previous level.

| Level | Capability | Existing design decision | Runtime status |
|---|---|---|---|
| 1 | Routed Markdown and source files | Keep original documents, ADRs, project notes and instructions canonical; route through project/global indexes | Available |
| 2 | Wiki and indexed notes | Add stable IDs, metadata, backlinks, topic maps and source references without moving ownership | Available |
| 3 | Hybrid semantic retrieval | PostgreSQL full-text + pgvector, exact filters, reciprocal rank fusion, reranking and token-budgeted context | Architecture defined; runtime pending |
| 4 | Entity and relationship graph | Typed entities and bounded relationships stored relationally in PostgreSQL first | Architecture defined; runtime pending |
| 5 | Always-on capture and governed memory | Agent/session capture, durable local outbox, async extraction and proactive context proposals | Runtime unverified |

### Retrieval and knowledge graph rules

1. Authorize scope before search, ranking, deduplication, relationship expansion or summarization.
2. Preserve source IDs, revision, provenance, trust state, timestamps and sensitivity.
3. Search exact identifiers and lexical content alongside semantic candidates.
4. Combine ranked result lists with reciprocal rank fusion; tune freshness/authority adjustments against a golden query set.
5. Expand only a bounded number of relevant relationships.
6. Return source-backed results with confidence, freshness, omissions and retrieval configuration version.
7. Keep new memories in draft/unreviewed state. A worker cannot approve its own extracted knowledge.
8. Promote project learning to Global Brain as a reviewed copy; never silently move or broaden its scope.
9. Keep raw archives separate from normalized knowledge and derived indexes.
10. Do not add Neo4j or Qdrant before evaluation demonstrates that PostgreSQL's relational graph and pgvector retrieval are insufficient.

**Availability note:** Levels 1–2 are available as repository/project documentation and local-file conventions, not as a claim that a centralized Second Brain service is running. Levels 3–5 remain architecture-defined or runtime-unverified as shown above.

### Level 5 is not autonomous write permission

Always-on means capture, indexing, scheduled checks and context proposals can continue between sessions. It does not mean an agent may silently change canonical memory, cross project boundaries, rotate provider accounts, send messages, merge PRs or deploy.

The private SBC service remains the canonical memory owner. AgentMemory is a replaceable capture/session adapter. The local outbox is a delivery queue, not another knowledge database. The public repository contains only contracts and examples.

See [Second Brain Core architecture](second-brain-core-architecture.md), [implementation plan](second-brain-core-implementation-plan.md), [API and adapter contracts](second-brain-core-api-contract.md), [Brain taxonomy](brain-taxonomy.md), and the existing B3/B4 contracts.

## 4. Idea-to-MVP execution lifecycle

The control plane turns an idea into a reviewable delivery through one auditable path:

~~~mermaid
flowchart TD
  A[Idea / request] --> B[Project and repository audit]
  B --> C[Spec, scope and acceptance criteria]
  C --> D[Task DAG and ownership claims]
  D --> E[Opus advisor review + human plan approval]
  E --> F[Scoped Brain context + skill selection]
  F --> G[Provider/model route + isolated worktrees]
  G --> H[Implementation + hooks + MCP tools]
  H --> I[Test impact + independent verification]
  I --> J[Read-only review + evidence bundle]
  J --> K[Draft pull request]
  K --> L{Human merge / release approval}
  L -->|Approved| M[Merge and monitor]
  L -->|Rejected / changes| H
  M --> N[Draft knowledge extraction]
  N --> O[Owner review and promotion]
~~~

### Stage contracts

| Stage | Owner | Required output |
|---|---|---|
| Intake | Engineering OS | Initiative, project scope, requester, outcome, risk and constraints |
| Audit | Hub + read-only agents | Repository inventory, architecture, versions, tests, runtime and known gaps |
| Specification | Engineering OS + advisor | Non-goals, acceptance criteria, edge cases, dependencies and risk |
| Planning | Engineering OS | Acyclic task DAG, owner files, concurrency plan, budgets and approvals |
| Context | Brain / Agent Intelligence | Authorized context package with source references, trust, revision and token budget |
| Dispatch | Hub | Verified role-to-model route, immutable run config and task worktree |
| Implementation | Worker | Small patch, tests, logs, changed paths and structured result |
| Verification | Independent verifier | Test/type/lint/build results, exit codes, acceptance mapping and evidence |
| Review | Separate read-only reviewer | Findings, severity, confidence and required fixes |
| Delivery | Human | Approval tied to exact commit/action; merge and deployment stay gated |
| Learning | Brain | Draft learning with provenance; owner approves promotion |

### Role and model separation

Roles are stable responsibilities; model aliases are runtime configuration.

- **Advisor / architect:** Opus for plan review, architectural trade-offs and high-risk decisions.
- **Task worker:** Haiku for bounded delegated work where local preflight evidence supports it.
- **Specialist roles:** Explorer, implementer, test verifier, reviewer and operations monitor.
- **Provider adapters:** Claude Code first; Codex, OpenCode, Cursor, Gemini, Grok or API-backed providers remain optional adapters selected only when configured and verified.

The Hub resolves roles to actual model aliases from fresh runtime evidence. A plan label or static alias does not prove account access. Subscription-first execution is allowed; no API PAYG account, API billing fallback, quota pooling or account rotation is required by this architecture.

Start with bounded concurrency and one worktree per implementation task. Increase concurrency only after measured success, conflict, latency and cost evidence. Reviewer and verifier contexts are read-only and separate from the implementer.

## 5. Verification, test impact and observability

### Test-impact analysis

Use the repository's actual build graph and test metadata rather than asking an agent to guess:

1. Capture the base SHA and changed paths.
2. Resolve changed files to Nx projects/targets when an Nx workspace exists.
3. Include direct dependents and shared-library consumers where the graph requires it.
4. Select unit, integration, contract, type-check, lint and end-to-end checks from declared targets and risk.
5. Run required full-suite checks for protected paths, high-risk changes or missing dependency evidence.
6. Store command, working directory, exit code, duration, test report reference and base/head SHA.
7. If no test target exists, record that gap; do not mark verification as passed.

For an Nx repository, use the repository's pinned Nx version and configured affected targets. A typical command shape is:

~~~bash
pnpm nx affected -t lint test typecheck --base=<base-sha> --head=<head-sha>
~~~

Only use targets that exist in that workspace. Do not invent a typecheck target or assume all projects have the same scripts.

### Evidence and telemetry

Correlate events with stable task, run, project, workspace and artifact IDs. Record provider/model alias, skill/version, MCP server/tool, hook event, duration, retries, token/usage data where available, policy decision, changed files, command exit codes, test results, review findings and approval state.

Use OpenTelemetry-compatible traces and metrics for runtime observability. Redact credentials, OAuth tokens, prompt secrets, private source content and personal identifiers. Logs are evidence references, not a second task database.

Useful operational measures:

- Task success rate and accepted-PR rate.
- First-pass verification rate and escaped defects.
- Rework, retry and ownership-conflict rates.
- Context retrieval precision/recall on a golden set.
- Context tokens and cache reuse per accepted change.
- Provider/model latency, cost and budget utilization.
- MCP server startup/tool failure and timeout rates.
- Approval wait time and policy-denial counts.
- Worktree creation, cleanup and recovery outcomes.

## 6. Supervisor and modernization engine

Start with report-only automation. The supervisor may identify stale PRs, failed CI, dependency drift, missing evidence, broken MCP servers, expired capability evidence and overdue tasks. It can prepare a proposal or branch; it cannot merge, release, deploy, broaden permissions or change account billing automatically.

The modernization engine follows a read-only-first process:

1. Inventory CLI/provider versions, package managers, project runtimes, skills, agents, hooks, MCP servers, plugins, LSP integrations, permission settings, CI and test commands.
2. Compare each item with official changelogs and compatibility matrices.
3. Classify changes as safe, conditional, blocked or not relevant.
4. Record the reason, source URL, version range, migration, rollback and acceptance test.
5. Create a unique branch and one reviewable PR per coherent workstream.
6. Run validators, unit/contract tests, affected tests, security checks and provider smoke tests.
7. Keep unknown account/runtime evidence unknown; do not scrape OAuth files or browser sessions.
8. Human reviews and merges; production actions remain separately approved.

The detailed upgrade checklist is in [AI Native modernization plan](ai-native-engineering-modernization-plan.md).

## 7. Implementation order and phase progress

This integration overlays existing component plans; it does not replace their milestone registries.

| Phase | Scope | State | Exit evidence |
|---|---|---|---|
| I1 | Audit current README, architecture, Brain, OS, Hub, agent, provider and MCP assets | Complete | Existing owners and duplicate systems mapped |
| I2 | Integrate control-plane architecture and five-level Brain maturity model | Artifacts staged | This document and machine-readable authority map |
| I3 | Integrate Claude layers and MCP v2 compatibility | Artifacts staged | Provider setup, hooks/skills/plugin/MCP/LSP guidance and MCP compatibility matrix |
| I4 | Modernization, test impact, supervisor and Idea-to-MVP implementation plan | Artifacts staged | Read-only audit and rollback-first modernization runbook |
| I5 | Registry schema, validator, regression tests and CI | Artifacts staged; CI pending | Static contracts and workflow pass |
| I6 | Private runtime vertical slice and real workstation evidence | Planned | One project/task from intake through isolated execution, independent verification and human-approved PR |

**Artifact coverage: 5/6 phases (83.3%). Fully verified: 1/6 phases (16.7%). Accepted: 0/6 pending CI and owner review.** This is a phase-state count, not an effort-weighted implementation estimate.

The first runtime slice should prove one project, one approved task DAG, one authorized Brain context package, one verified Claude role/model route, one isolated worktree, one implementer, one independent verifier, one evidence bundle and one draft PR. Do not start by building every connector or a distributed multi-agent fleet.

## 8. Acceptance gates

- [ ] Existing Brain, task, orchestration and provider authorities remain single-source.
- [ ] No duplicate task database, Brain store, skill registry or provider router is introduced.
- [ ] All cross-scope retrieval is authorized before ranking.
- [ ] All worker writes are bounded by task-owned paths and isolated worktrees.
- [ ] Hooks and prompts are not treated as the sandbox/security boundary.
- [ ] MCP tool access is explicitly granted and audited.
- [ ] Required checks have exit-code evidence; agent assertions alone cannot complete a task.
- [ ] Human approval is required for merge, release, deployment, destructive actions and external writes.
- [ ] Memory extraction remains draft-first and provenance-backed.
- [ ] Live runtime claims are supported by local/provider evidence, not static configuration.

## Existing implementation authorities

- [Platform integration blueprint](platform-integration-blueprint.md)
- [Second Brain Core architecture](second-brain-core-architecture.md)
- [Second Brain Core implementation plan](second-brain-core-implementation-plan.md)
- [Agent Intelligence architecture](agent-intelligence-architecture.md)
- [Agent orchestration integration](agent-orchestration-integration.md)
- [AI development orchestrator](ai-development-orchestrator.md)
- [Remote AI Hub architecture](remote-ai-hub-architecture.md)
- [Claude subscription orchestration](claude-subscription-orchestration-architecture.md)
- [Claude Code 2.1.321 release adoption](claude-code-2.1.321-release-adoption.md)
- [Claude Code MCP v2 readiness](claude-code-mcp-v2-readiness.md)
