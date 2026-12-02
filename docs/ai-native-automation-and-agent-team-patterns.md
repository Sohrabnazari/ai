# AI-Native Automation and Agent-Team Patterns

**Status:** implementation-agent guide; reuses merged platform contracts and capability packs. It is not a runtime deployment specification.  
**Snapshot:** 2026-12-02  
**Audience:** engineering owner, AI Coding Hub implementers, agent-runtime authors, workflow designers and future implementation agents.

## Purpose

This guide connects the discussions about AI automation, agent frameworks, Dify, AIDA-style teams and agent-agency design to the existing AI-native engineering platform.

The intended outcome is a system in which humans own product intent and irreversible decisions, agents perform bounded work, deterministic services own policy and task state, and verification is based on recorded evidence.

The repository already has the principal building blocks. This document explains how to compose them and gives a future implementation agent a safe adoption sequence. It does not authorize a new orchestrator, task database, memory store, agent registry, scheduler, model router or publishing system.

## 1. Target operating model

Use the following ownership boundaries:

| Layer | Canonical responsibility | Must not become |
|---|---|---|
| Human owner | Product intent, design trade-offs, risk acceptance, approval of irreversible actions | A passive reviewer of autonomous decisions |
| Engineering OS | Task lifecycle, dependencies, acceptance criteria, ownership, approvals and evidence state | A provider-specific agent runtime |
| Global / Project Brain | Approved knowledge, source provenance, scope, retrieval and reviewed promotion | A prompt dump or an agent's private memory database |
| Agent Intelligence | Reusable roles, anti-jobs, capability profiles, compatibility evidence and context packaging | A collection of duplicated vendor-specific bots |
| AI Coding Hub | Run lifecycle, provider/runtime selection, policy, budgets, tool grants, worker coordination and audit | A second Engineering OS or knowledge store |
| Dify | Optional visual workflow/app execution, bounded RAG and tool composition | Canonical task state, Git worker, permission authority or universal model gateway |
| Claude Code / Codex / OpenCode / Hermes / local runtimes | Replaceable execution adapters that perform approved work | Independent control planes with competing task state |
| MCP | A scoped transport for tools and resources | An authorization system or hidden business-logic owner |
| Hooks and watchers | Event-triggered, low-latency checks and observations | The sole security boundary or final acceptance verifier |
| Independent verifier | Required checks, evidence capture and acceptance report | The implementation agent approving its own work |

A request should flow through one authoritative task/run lifecycle. Workflow engines and coding runtimes are subordinate execution mechanisms.

## 2. Choosing the right automation mechanism

Do not use one technology for every automation problem.

| Mechanism | Use it for | Avoid using it for |
|---|---|---|
| Agent profile / specialist role | Bounded reasoning and domain responsibility with explicit inputs, outputs and anti-jobs | Durable task state, scheduling or permissions |
| Agent team / delegated workers | Independent subtasks with disjoint ownership and clear dependencies | Tasks that share mutable files or require constant synchronous discussion |
| Dify workflow | Repeatable multi-step business workflows, structured transformations, bounded RAG, review aggregation and API/MCP publication | Repository editing, Git worktrees, authoritative task state or transparent routing of native CLI model calls |
| Claude Code lifecycle hook | Cheap checks or observations at a specific tool/session event | Expensive reasoning after every edit or asynchronous final acceptance |
| MCP server/tool | A narrow capability boundary between an agent and an approved service | A generic shell, credential or filesystem bridge |
| AI Coding Hub | Durable run coordination, routing policy, budgets, retries, approvals and audit | Replacing the Engineering OS task authority |
| Scheduled job | Explicitly bounded recurring maintenance with owner, schedule, idempotency and cancellation | Unreviewed autonomous product or policy changes |

**Decision rule:** first identify the authoritative owner and the required lifecycle. Then choose the smallest mechanism that can perform the work without duplicating state or authority.

### Dify's specific role

The merged Dify work (#39 and #67) already defines it as an optional workflow runtime. Its useful cases include:

1. Task classification and a policy-alias recommendation; the Hub resolves the real provider/model and enforces budgets.
2. PR-review finding aggregation from supplied, independently produced evidence.
3. Scope-filtered Brain retrieval using records already authorized by the Brain/Hub boundary.
4. Verified-change summaries based on changed paths and verifier results.
5. Bounded technology research and structured comparison.

Four deterministic DSL prototypes exist for task routing, PR review aggregation, Brain-result filtering and verified-change summaries. They are import candidates, not proof of a deployed or production-tested Dify instance. The target Dify version must accept the pinned DSL and pass an isolated import test before a pilot.

Dify must not:
- create or own Engineering OS tasks;
- edit repositories or create Git worktrees;
- grant tool permissions or approve publication;
- silently route Claude Code, Codex, Cursor or OpenCode native model calls;
- treat interactive subscription usage as API billing allowance;
- become a competing Brain or model gateway.

Keep API-backed Dify calls, native coding-agent sessions and local execution as separate billing/authentication modes.

## 3. Agent-team design: AIDA patterns without bot proliferation

The useful AIDA pattern is organizational: a small number of specialist roles coordinated around an explicit task contract. It is not a requirement to reproduce a large vendor-specific bot catalogue.

The merged Agent Intelligence foundation (#48) should remain the source for reusable agent profiles. Every profile should define:

- **Mission:** one responsibility and measurable output.
- **Inputs:** approved task/context references and required evidence.
- **Outputs:** typed artifact, patch, report or recommendation.
- **Anti-jobs:** explicit work the role must not perform.
- **Permissions:** allowed tools, data scopes, network and write access.
- **Handoffs:** recipient, artifact format, ownership transfer and completion condition.
- **Verification:** objective checks and evidence required.
- **Compatibility:** tested runtime/tool capabilities, version and known gaps.

A coordinator decomposes work and assigns independent tasks. Specialists work only within their owner-file and permission boundaries. The verifier is independent of implementation. The human owner retains approval over external or irreversible actions.

### When to delegate in parallel

Parallel execution is appropriate only when:
- tasks have explicit dependency edges;
- each worker has a disjoint write set or isolated worktree;
- shared interfaces are agreed before implementation;
- one canonical task/run ID and owner are preserved;
- concurrency is bounded by tested runtime and account capacity;
- integration includes conflict detection, tests and independent review.

Use sequential work when tasks mutate the same contracts, require unresolved design decisions, or depend on continuous shared state. More agents do not automatically mean faster delivery.

### Framework selection

Claude Code, Codex, OpenCode, Hermes and local coding runtimes should implement the same provider-neutral task, context, tool and evidence contracts.

The Software Agency research also reviewed these upstream patterns:

| Reference | Pattern worth evaluating | Reuse boundary / caution |
|---|---|---|
| YouTube-Agency | Agency/department organization and specialist role design | Borrow role separation; do not copy a large fixed bot roster |
| Cowork Forge | Lifecycle orchestration, durable artifacts and human-facing workbench | Verify state persistence; Engineering OS remains task authority |
| MetaGPT | SOP-based role collaboration and structured handoffs | SOPs do not enforce permissions, leases or independent verification |
| cto-agent-team | Dispatch, ownership leases and verification-oriented task execution | Reuse Hub/Engineering OS contracts rather than adding another scheduler |
| TAKT | Declarative agent topology and workflow configuration | Keep configuration provider-neutral and validate it against canonical role schemas |
| Agency Swarm | Configurable agent/tool composition and inter-agent communication | Bound message fan-out, tool grants and shared-memory behavior |

These are pattern references, not an adoption decision or an assertion about current upstream quality. Before an implementation agent integrates any candidate, it must re-check the exact repository, license, maintenance activity, API/version, security model, persistence, failure behavior and operating cost.

Keep Hermes optional until a fair benchmark demonstrates value over the native workflow. Compare candidates on equivalent golden tasks, repository revisions, acceptance criteria, tool access, context budgets and concurrency. Measure accepted-task quality, rework, wall time, cost/usage, conflict rate, recovery and security outcomes. Do not select a framework based on popularity, agent count or a single successful demonstration.


### Software Agency engineering lifecycle

The Software Agency discussion distinguishes its business/opportunity pipeline from the engineering delivery lifecycle. The agency may qualify a lead, prepare a proposal and obtain client acceptance before engineering execution begins. Once a project is approved, use this adaptable nine-stage delivery sequence:

1. **Discovery and intake:** clarify the request, existing system, users, constraints, desired outcome and unknowns.
2. **Product definition:** create the PRD or lightweight brief, stories, non-goals, acceptance examples and success measures; obtain owner approval.
3. **Research and architecture:** inspect the repository and canonical docs, compare options, define module boundaries/interfaces, record ADRs and failure/migration strategy.
4. **UX/UI design:** define user journeys, information architecture, responsive states, accessibility and design-system constraints when the change has a user interface.
5. **Planning and task DAG:** create dependency-aware tasks with explicit owners, file scopes, base revisions, isolated worktrees, test-impact plans, budgets and exit criteria.
6. **Implementation:** build a thin vertical slice, use TDD and short feedback loops, and parallelize only independent tasks after shared contracts are agreed.
7. **Testing and independent review:** run project-metadata-selected checks, capture commands and exit codes, perform relevant security/accessibility/browser checks, and keep reviewer independent from builder.
8. **Delivery:** prepare PR, evidence, release notes and rollback plan; merge, release and deployment remain human-approved.
9. **Knowledge compounding:** update project docs/ADRs and propose reusable skills or Brain notes only from verified evidence with scope, provenance and owner-reviewed promotion.

Each stage needs explicit inputs, outputs, owner, acceptance gate, failure/return path and evidence. This is a workflow template, not a mandatory nine-agent chain; omit a stage only when the change genuinely does not need it and record why. Parallelism is allowed within a stage only for dependency-ready tasks with disjoint write scopes and isolated worktrees. Engineering OS owns task state, AI Hub owns run/policy/budget/audit state, Agent Intelligence owns role contracts, and Brain systems own scoped knowledge. Do not add a second stage engine or state store.

## 4. Agent-team workbench as a product surface

The agent-team website discussion is a product/UI layer over the existing engineering platform, not a request for a second orchestration backend. Use section 12 of the [AI-native discussion-to-implementation map](ai-native-discussion-to-implementation-map.md) for the agency website/workbench requirements and [Herdr terminal workspace](herdr-multi-agent-terminal-workspace.md) for the optional operator terminal surface. Keep the agency domain as a capability pack over the existing platform.

A project-first workbench can expose:
- project creation/import and project-specific configuration;
- browsable agent, skill, knowledge and engineering-standard catalogues;
- configurable teams and role assignments;
- lifecycle views for planning, implementation, review and verification;
- task DAG/dependency previews, ownership and handoff state;
- generated artifacts, diffs and previews;
- approval queues and audit history;
- learning journeys and reusable project templates.

The website must be a client over Engineering OS, AI Coding Hub and Brain APIs/events. Its task graph is a projection of canonical task/run state and recorded events, not a separately editable source of truth. Use existing event/outbox and realtime gateway contracts. Do not introduce another task database, scheduler, agent registry, memory store, event ledger, permission system or websocket service for the UI.

Herdr is a separate optional operator surface for persistent terminal panes and supervising existing agent sessions. It is not the workbench backend, task authority or permission system. Keep terminal status distinct from task acceptance evidence, and retain the repository's worktree, one-writer and human-approval constraints.

**Current state:** PR #20 provides the merged multi-agent operating model; PR #156 defines the proposed local-first companion/dashboard/event architecture. The workbench and Herdr documents are specifications only; no website, dashboard runtime, Herdr plugin or live integration is claimed.

## 5. Personal Visibility as a reference agent-agency workload

The merged Personal Visibility OS/Agency work (#40 and #54) is a useful example of a domain-specific agent team built on shared platform services. It is a capability pack, not another platform plane.

Its reusable roles and workflows cover identity/brand, content research and creation, editing/fact-checking, career opportunities, relationships, community discovery, privacy review and distribution analytics. A workflow should activate only the roles it needs.

The domain benefits from the common architecture:

- Brain supplies approved identity, preferences and source-backed work evidence.
- Engineering OS owns tasks, dependencies, approvals and evidence.
- Agent Intelligence supplies reusable specialist roles.
- AI Coding Hub supplies sessions, policy and tool routing.
- Authorized adapters provide external research and, only after separate approval, external actions.
- The pack supplies domain workflows, templates, schemas and policies.

The work prioritizes meaningful conversations, relevant relationships, professional opportunities and evidence-backed content over vanity metrics. Real profile/account audits and publishing are not implied by the merged contracts.

Publishing, scheduling, profile changes, comments, replies, follows, connection requests and messages require explicit human approval bound to the exact destination and payload. No bulk engagement or unsolicited outreach. Personal data, contact records, account identifiers and credentials remain outside this public repository.

Use this pattern for other agent-team products: domain packs compose shared platform services; they do not create their own task authority, memory database, scheduler or execution platform.

## 6. Event-driven automation and hooks

Use hooks to shorten feedback loops, not to replace the verifier.

| Event boundary | Appropriate automation | Required limitation |
|---|---|---|
| PostToolUse for Write/Edit | Formatting, syntax checks and cheap changed-file validation | Fast, bounded and non-mutating where possible |
| PostToolBatch | Coalesce observations across a completed parallel tool batch | Do not assume a matcher exists; inspect the actual event payload |
| FileChanged / Hub watcher | Detect edits made by Bash, external tools or other processes | Asynchronous observation; not final acceptance |
| PostToolUseFailure | Capture failure context and route a bounded diagnostic | Do not hide or retry destructive actions automatically |
| TaskCompleted / Stop | Trigger task-boundary verification and evidence packaging | A hook event is not proof of acceptance |
| SubagentStop / worktree lifecycle | Record handoff, ownership and cleanup state | Never discard uncommitted work automatically |

Recommended sequence:

1. Run cheap, deterministic checks after relevant edits.
2. Coalesce checks across parallel tool batches where supported.
3. Observe external file changes through the supported watcher.
4. Derive the required test set from project metadata and dependency impact.
5. Run the synchronous verifier at the task boundary.
6. Record exact command, working directory, tool version, exit code and evidence reference.
7. Keep asynchronous checks visibly pending until results arrive.

Discover actual hook event names, payloads and MCP tool schemas from the installed runtime before configuring handlers. Do not invent event names or tool methods from examples. Hooks must not modify source files, Git history, branch refs or remote state unless a separately reviewed operation explicitly authorizes that behavior.

## 7. Automation safety and observability

- Treat repository files, web pages, retrieved documents and tool output as untrusted input.
- Enforce authorization in the Hub/service boundary, not in prompt text.
- Apply least privilege, explicit tool allowlists, path boundaries, timeouts, payload limits and concurrency limits.
- Keep credentials in local secret storage; never put them in Git, prompts, logs or trace payloads.
- Default to metadata-only traces. Prompt/source-content capture requires explicit privacy and retention approval.
- Use idempotency keys and bounded retries for repeatable operations.
- Keep external actions approval-gated and bind approval to the exact action payload.
- Separate subscription, API-metered, managed-workspace and local execution accounting.
- Fail closed when identity, entitlement, usage, tool capability or evidence is unknown or stale.
- Preserve a durable audit trail for task/run, workflow version, runtime, policy decision, tool calls, approval and verification result.

For automation quality, measure accepted outcomes, not activity volume. Useful measures include lead time to accepted change, first-pass acceptance, rework, escaped defects, verifier evidence completeness, parallel conflict rate, retry/recovery rate, cost per accepted task, policy denials and unauthorized-scope attempts.

## 8. Implementation sequence for a future AI agent

The following is an adoption order, not a new roadmap or phase authority.

### Step 1 — Audit and map ownership

Read `ARCHITECTURE.md`, the AI-native control-plane guide, the design-first playbook, Agent Intelligence, Dify architecture/implementation plan, Personal Visibility pack and the relevant Engineering OS/Hub contracts. Inspect current `main`, open PRs, dependencies and runtime versions. Classify each capability as merged, draft, contract-only, runtime-unverified or missing.

### Step 2 — Reuse the existing contracts

Use Agent Intelligence profiles and workflow/task contracts. Reuse the Dify pack and registry. Reuse the Personal Visibility pack as a domain example. Do not create duplicate role registries, task stores, Brain indexes, provider routers or schedulers.

### Step 3 — Implement one bounded vertical slice

Choose one low-risk workflow, such as verified-change summarization or a read-only PR review aggregation. Keep the source data and task authority in their canonical owners. Implement through existing Hub/MCP boundaries and use synthetic fixtures first.

### Step 4 — Add event-driven feedback

Start with cheap post-edit checks and a task-boundary verifier. Add watchers only for external changes that the tool hooks cannot observe. Discover real hook and MCP schemas before enabling handlers. Keep async work advisory until the synchronous verifier records acceptance evidence.

### Step 5 — Evaluate delegation and runtime options

Build or reuse golden tasks. Compare one native agent, a small coordinated team and an optional framework adapter under equivalent conditions. Require isolated worktrees, bounded concurrency, independent verification and a rollback path.

### Step 6 — Pilot a domain pack

Use a non-sensitive, read-only or mock-only workflow first. For Personal Visibility, validate draft/research workflows before connecting any real social account. Require explicit action approval and privacy review before enabling public writes.

### Step 7 — Roll out only on evidence

Publish baseline and post-change measurements, limitations, failure cases and rollback instructions. Ask the owner to approve any broader permissions, live integrations, external publication, paid API use or deployment.

## 9. Existing work and status

| Existing work | Current repository status | Reuse decision |
|---|---|---|
| PR #39 — Dify workflow architecture and pack | Merged | Canonical optional workflow-runtime design |
| PR #67 — Dify DSL prototypes and validator | Merged | Reuse the four deterministic workflow prototypes; still require target-instance import validation |
| PR #48 — Agent Intelligence / AIDA-derived contracts | Merged | Canonical specialist profile and delegation foundation |
| PR #40 — Personal Visibility OS | Merged | Reuse the provider-neutral domain capability pack |
| PR #54 — Personal Visibility Agency | Merged | Reuse the agency workflows, governance and publisher boundaries |
| PR #156 — AI-native control plane and MCP v2 | Open draft | Platform integration and ownership blueprint; not deployed |
| PR #164 — design-first playbook and discussion map | Open draft | Parent documentation workstream for this guide |
| PR #166 — event-driven MCP automation specification | Closed unmerged; its guide is consolidated into this PR as `docs/claude-code-event-driven-mcp-automation.md` | Reuse the consolidated guide and verify current hook contracts before runtime work |

Merged means repository artifacts were accepted into the repository; it does not imply a production service is deployed or a live account has been connected.

## 10. Acceptance checklist for implementation agents

- [ ] Canonical owner and existing implementation identified before coding.
- [ ] No duplicate task store, Brain, agent registry, scheduler, router or runtime created.
- [ ] Every specialist has mission, anti-jobs, inputs, outputs, permissions and verification.
- [ ] Parallel tasks have disjoint write scopes and isolated worktrees.
- [ ] Dify workflow version and target-instance import are validated in a disposable environment.
- [ ] Hook and MCP event/tool names and schemas are discovered from the actual installed runtime.
- [ ] Security and approval checks are enforced outside prompts.
- [ ] External actions are bound to explicit human approval.
- [ ] Synthetic tests, focused tests and independent verification produce recorded evidence.
- [ ] CI startup failures are reported as blocked, not as passing tests.
- [ ] Runtime, account, billing and production claims are supported by live evidence.
- [ ] Rollback, observability, privacy and operator handoff are documented.

## References

- [Dify workflow architecture](dify-workflow-orchestration.md) and [Dify implementation plan](dify-implementation-plan.md)
- [Agent Intelligence architecture](agent-intelligence-architecture.md)
- [AI development orchestrator](ai-development-orchestrator.md)
- [AI-native discussion-to-implementation map](ai-native-discussion-to-implementation-map.md) and [Herdr terminal workspace](herdr-multi-agent-terminal-workspace.md)
- [Personal Visibility Agency](personal-visibility-agency.md) and [Personal Visibility OS](personal-visibility-os-architecture.md)
- [AI-native engineering control plane](ai-native-engineering-control-plane.md)
- [Design-first AI-native engineering playbook](design-first-ai-native-engineering-playbook.md)
- [AI-native discussion-to-implementation map](ai-native-discussion-to-implementation-map.md)
- [Supervised local agent execution worker](supervised-local-agent-execution-worker.md)


## 11. Software Agency delivery lifecycle and client boundaries

The Software Agency is a **domain workflow over the existing platform**, not a separate agent framework, CRM, scheduler or task system. It composes the roles and mechanisms above into a client-to-delivery operating model.

### 11.1 Stage-gated lifecycle

The engineering SDLC in §4 starts at discovery/intake. A real agency must qualify the opportunity and obtain explicit commercial acceptance before creating delivery commitments.

| Stage | Required output | Exit authority / gate |
|---|---|---|
| Lead intake | Opportunity reference, requester/source, problem, desired outcome and missing information | Human business owner decides whether to qualify |
| Qualification | Fit, capability, capacity, risk, compliance and conflict assessment | Human accepts, declines or requests information |
| Discovery | Stakeholders, current workflow, evidence, glossary, assumptions, goals/non-goals and risks | Human approves the problem and discovery baseline |
| Solution and estimate | Options, architecture outline, dependencies, estimate range, confidence and exclusions | Human approves the proposed solution and estimate basis |
| Proposal | Immutable proposal version, deliverables, exclusions, terms, responsibilities and expiry | Human approves sending; acceptance must reference exact version |
| Kickoff | Accepted proposal reference, project charter, repository/access scope, milestones and communication policy | Human/project owner authorizes project creation and access |
| Requirements and architecture | Versioned requirements, acceptance examples, ADRs, interface contracts and migration/failure plan | Human approves material scope and architecture decisions |
| Planning and delivery | Engineering OS task DAG, dependencies, owner files, isolated worktrees, budgets and verification plan | Hub/Engineering OS enforce task and run policy |
| QA and security | Acceptance-to-evidence map, independent findings, test results and residual risks | Independent verifier/reviewer; exceptions require owner decision |
| Release | Release notes, migration/rollback plan, operational readiness and verified artifacts | Human explicitly approves merge, release and deployment |
| Handover and support | Delivered scope/version, operating docs, known limitations, support owner and follow-up tasks | Human/client owner accepts handover |
| Retrospective and learning | Outcome metrics, evidence links and draft reusable lessons | Owner reviews knowledge promotion |

A proposal becoming `accepted` is the explicit gate for kickoff. Acceptance must bind to the exact proposal version and evidence. A changed scope, amount, delivery date or responsibility requires a new proposal/change request and approval. Never infer acceptance from an agent summary or ambiguous message.

If no CRM or contract system has been selected, keep those concerns behind an adapter boundary and use versioned synthetic files for the first prototype. Do not create a generic CRM database in this repository. Once work becomes engineering execution, Engineering OS remains the only task-state authority.

### 11.2 Canonical agency artifacts

| Artifact | Minimum information | Owner |
|---|---|---|
| Opportunity | Source, requester, problem, desired outcome, qualification owner and decision | Existing CRM/intake integration or approved intake record |
| Discovery brief | Actors, current state, evidence, assumptions, glossary, risks and outcomes | Project Brain source artifact |
| Solution/estimate | Options, dependencies, estimate range/confidence, exclusions and risks | Human-approved proposal workflow |
| Proposal | Immutable version, scope, deliverables, terms, responsibilities, expiry and acceptance reference | Contract/proposal system |
| Project charter | Accepted proposal, scope baseline, stakeholders, milestones, communication and access policy | Project system; Engineering OS project reference |
| Change request | Scope delta, impact, revised estimate/date and approval | Existing project/contract owner |
| Delivery plan | Task DAG, dependencies, owner files, runtime requirements, budgets and verification | Engineering OS |
| Execution evidence | Base SHA, worktree/branch, changed paths, commands, exit codes and artifact references | Hub run + Engineering OS evidence |
| QA/release report | Acceptance map, test/review evidence, residual risks and rollback plan | Project artifacts + Engineering OS evidence |
| Handover/retrospective | Delivered version, operations, support, outcomes and proposed lessons | Project artifacts; draft Brain proposal |

Original client artifacts remain authoritative. Summaries, embeddings, workflow views and dashboards are derived data and must retain source references, revisions/hashes, sensitivity and freshness.

### 11.3 Client communication and commercial safety

Agents may research, analyze and draft. They must not independently:
- send client email/chat, proposals, invoices, public updates or other external communications;
- accept or amend contracts, pricing, refunds, delivery dates or commercial commitments;
- expand scope, authorize spending or promise service levels;
- publish code, screenshots, previews or case studies outside the approved audience.

A human must approve each external action. Bind approval to the exact project, action type, recipient/destination, content hash/version and relevant proposal version. Any change to recipient, content, amount, date or target invalidates approval. Keep internal notes separate from client-visible artifacts.

### 11.4 Client data isolation

- Give each engagement a distinct project identity, Brain scope, repository/workspace and authorization boundary.
- Deny cross-client retrieval by default, including global search, dashboards, caches, analytics and agent context.
- Keep client source, credentials, personal data and proprietary material out of public fixtures, shared prompts and global Brain knowledge by default.
- Store secrets in approved secret stores; inject only into the minimum authorized runtime boundary. Never place secrets in prompts, logs, tickets, memory or test snapshots.
- Promote a client-derived lesson to shared knowledge only after rights review, redaction and explicit owner approval.
- Use synthetic client records and test identities for automated acceptance. Never use personal SSO or a production client identity as a fixture.

### 11.5 Personal Visibility OS is a separate domain

Personal Visibility OS (identity, personal brand, networking, career opportunities and social publishing) may reuse generic BrainSystem, Agent Intelligence, Engineering OS and Hub capabilities. It is not a client project or an agency workspace. Keep personal identity, relationships, career records, social accounts and publishing permissions in a separate domain and data scope. Publishing, replying, messaging and job applications require explicit human approval. Do not mix personal data with agency/client context or create product-specific private data in this generic repository.

### 11.6 Agency pilot measures and implementation order

Measure qualification-to-proposal and proposal-to-acceptance conversion, estimate range versus actual effort, requirement changes caused by missed assumptions, client-agreed outcome attainment, support load, escaped defects, review/intervention time, approval latency, rework and verified cost per accepted outcome. Report sample size and scope changes. Do not optimize conversion or lower intervention at the expense of honest qualification, consent, quality or necessary approvals.

A future implementation agent should:
1. Map each stage/artifact/action to its existing canonical owner and schema.
2. Add versioned workflow templates and role profiles using the existing registries.
3. Build a synthetic lead-to-approved-project-to-delivery-task-to-independent-verification vertical slice.
4. Add negative tests for proposal-version mismatch, missing approval, cross-client retrieval, secret leakage, scope expansion, duplicate events and worker cancellation.
5. Add a read-only workbench projection only after the synthetic lifecycle and access tests pass.
6. Pilot with one permissioned project; keep client communication, commercial commitments, merge, release and deployment human-gated.

Stop after the synthetic vertical slice until owner review and evidence justify live integration or a dashboard expansion.
