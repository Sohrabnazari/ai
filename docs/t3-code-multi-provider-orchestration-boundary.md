# T3 Code as a Multi-Provider Coding-Agent Supervisor

**Status:** implementation-agent architecture and delivery specification; documentation only  
**Snapshot:** 2026-12-03  
**Scope:** local T3 Code workflows, provider-native coding CLIs, capability-aware routing, and the boundary with the AI Coding Hub

## 1. Purpose

Define how T3 Code can remain the developer's primary coding conversation while delegating bounded repository tasks to the best eligible coding-agent runtime: Claude Code, Codex CLI, Gemini CLI, Grok Build, OpenCode, Cursor Agent, or future compatible tools.

The intended experience is:

- The developer gives one task to a T3 Code lead.
- The lead inspects the repository and prepares a plan before implementation.
- A deterministic capability-aware router selects an eligible coding-agent runtime for each bounded task.
- Independent tasks may run concurrently in isolated Git worktrees.
- A separate reviewer and deterministic checks verify the work.
- The lead integrates results and reports evidence and remaining work.
- Publishing branches or pull requests, merging, releasing, deploying, permission changes, and destructive operations remain approval-gated.

This document does not propose another general-purpose orchestrator, task database, provider registry, skill registry, usage ledger, or memory system.

## 2. Existing implementation to reuse

The repository already contains most of the building blocks:

| Existing asset | Reuse |
|---|---|
| `packs/agentic-dev` (merged PR #145) | T3 Code lead workflow, capability discovery, worktree isolation, specialist prompts, collaboration patterns |
| `packs/claude-multi-model` (merged PR #148) | Subscription-aware provider preflight, bounded external workers, worktree lifecycle, quota-aware fallback and usage ledger |
| `docs/provider-execution-matrix.md` | CLI execution modes, structured output, session continuity, permission controls and live validation requirements |
| `docs/provider-routing-architecture.md` | Provider-neutral routing, eligibility gates, adapters, policy and billing separation |
| `docs/cost-aware-multi-provider-agent-routing.md` | Task-class routing, cost/quality trade-offs, subscription/API separation and evidence-based escalation |
| `docs/agent-intelligence-architecture.md` | Provider-neutral roles, context compilation, workflow and compatibility contracts |
| `docs/ai-development-orchestrator.md` and `docs/agent-orchestration.md` | Router/runtime/scheduler/workspace boundaries, task envelopes and state ownership |
| `docs/unified-multi-agent-conversation-orchestration.md` | One user-facing conversation with delegated child runs and synthesized results |
| `registry/providers.json`, `registry/agents.json`, `registry/agent-workflows.json`, `registry/model-routing-policy.json` | Existing provider, role, workflow and routing metadata |
| `registry/skills.json`, `skills/`, and technology capability catalog | Task-relevant skill and language/framework guidance |

Before implementation, inspect these assets and their validators on the current base branch. Also inspect any open work, especially the Agent Intelligence capability-resolution workstream (currently represented by PR #245 at this snapshot). Extend its contracts instead of creating parallel registries.

## 3. Architectural decision: distinguish the local lead from the platform control plane

T3 Code can be the primary lead for a local developer session. That does not make it the authoritative control plane for the entire AI Native platform.

There are two supported deployment modes:

### Mode A — Local T3 Code supervision

Use this for a developer working in one local repository.

- T3 Code owns the user-facing lead conversation, local task decomposition and integration.
- The local capability router selects from installed and verified coding-agent CLIs.
- Each writing worker receives one bounded task and one isolated Git worktree.
- T3 Code collects worker reports and verification evidence.
- The local pack does not require a remote Hub service.

### Mode B — AI Coding Hub supervision

Use this for persistent, multi-project, remote, scheduled or multi-user execution.

- The Hub owns durable orchestration runs, dispatch policy, budgets, usage, checkpoints, audit and worker lifecycle.
- Engineering OS remains authoritative for engineering task state, dependencies, approvals and acceptance.
- T3 Code is a user interface or client that submits intent and renders Hub events; it must not independently schedule the same task.
- The Hub invokes provider adapters and isolated workers.

**Do not run two independent coordinators over the same task or worktree.** A task has one orchestration authority. A local T3 lead may hand a task to the Hub, but after handoff the Hub owns execution state until the run returns.

The local T3 pack and the Hub share role, task-envelope, provider-capability and evidence contracts. They do not share mutable runtime state by copying local files or credentials.

## 4. Logical local architecture

```mermaid
flowchart TD
  DEV[Developer] <--> T3[T3 Code lead conversation]
  T3 --> PLAN[Repository inspection and task plan]
  PLAN --> ROUTER[Capability-aware local router]
  CAP[Local capability discovery and preflight] --> ROUTER
  SKILLS[Skill and technology resolver] --> CONTEXT[Bounded task context]
  PLAN --> CONTEXT
  ROUTER --> DISPATCH[Provider CLI adapter]
  CONTEXT --> DISPATCH
  DISPATCH --> CLAUDE[Claude Code]
  DISPATCH --> CODEX[Codex CLI]
  DISPATCH --> GEMINI[Gemini CLI]
  DISPATCH --> GROK[Grok Build]
  DISPATCH --> OTHER[OpenCode / Cursor / future adapters]
  CLAUDE --> WT[Task-specific worktrees]
  CODEX --> WT
  GEMINI --> WT
  GROK --> WT
  OTHER --> WT
  WT --> VERIFY[Tests, typecheck, lint, build]
  WT --> REVIEW[Independent read-only review]
  VERIFY --> EVIDENCE[Evidence bundle]
  REVIEW --> EVIDENCE
  EVIDENCE --> T3
  T3 --> HUMAN[Human approval for publication and release]
```

This is a logical flow, not a claim that every adapter is implemented or validated.

## 5. Roles are independent of providers and model names

Use stable roles and assign providers at run time.

| Role | Responsibility | Default permission |
|---|---|---|
| Lead / Coordinator | Understand intent, inspect, plan, delegate, integrate and synthesize | No concurrent edits to worker-owned files |
| Advisor | Challenge design, surface risks and review plan/completion | Read-only |
| Explorer | Inspect code and return references/evidence | Read-only |
| Implementer | Deliver one approved task | Write only within assigned paths |
| Test / Verifier | Run allowlisted checks and record actual results | Read-only source by default; command allowlist |
| Reviewer | Independently inspect the diff and report findings | Read-only |
| Knowledge Curator | Propose reusable lessons with provenance | No automatic memory promotion |

A role is not a model alias. For example, an Implementer may run on Codex CLI for one task and Gemini CLI for another, provided both pass the same task-specific eligibility checks. A reviewer should use a fresh session and, where practical, a different provider/model family from the builder.

## 6. Provider adapter and capability model

Treat a coding-agent CLI as an execution runtime, not merely as a model endpoint. A model API that returns text does not automatically have repository access, terminal execution, test-running, session management or safe write permissions.

Candidate runtimes:

| Runtime | Adapter considerations |
|---|---|
| Claude Code | Native CLI/Agent SDK; structured output/events, permissions, sessions and subagents |
| Codex CLI | `codex exec`, JSONL events, sandbox and approval modes, session/thread continuity |
| Gemini CLI | Headless JSON/streaming output, session support, approval mode and explicit sandbox configuration |
| Grok Build | Headless structured output, sessions, tool allow/deny lists and sandbox profiles |
| OpenCode | Provider OAuth and agent runtime capabilities must be probed; do not assume it is a separate subscription allowance |
| Cursor Agent | Headless execution and approval behavior must be tested; do not bypass denied approvals with force flags |

Use `docs/provider-execution-matrix.md` as the detailed reference and update it only with versioned evidence. The table above is a candidate inventory, not a statement that all tools are installed, authenticated, entitled or production-ready.

Each adapter should expose a normalized contract for:

- discovery and exact CLI/SDK version;
- authentication mode and billing mode;
- model/capability discovery where supported;
- execution, structured lifecycle events and output artifacts;
- session identifiers and resume support;
- tool permissions, sandbox and workspace write scope;
- timeout, cancellation, exit status and failure classification;
- usage/cost data with provenance where available;
- health/preflight and compatibility evidence.

Preserve provider-specific differences. Do not force every CLI into identical flags or pretend that all providers support the same non-interactive workflow.

### 6.1 Eligibility before ranking

The router must apply hard gates before choosing a preferred candidate. A candidate is ineligible when it is disabled, not installed, unauthenticated, not entitled for the requested feature, incompatible with the required task/tools, missing required structured output or cancellation, unable to honor workspace policy, over budget, or backed by stale/unknown evidence.

Only after eligibility should the router rank candidates using task-specific capability fit, measured acceptance quality, regression rate, latency, context limits, current capacity and cost.

If no candidate passes the gates, the task is blocked with an explicit reason. Do not silently downgrade security, switch billing mode, invent a model alias, or route to an unverified provider.

### 6.2 Subscription and API billing are separate

Record an explicit billing mode for every provider execution:

- `subscription`: supported first-party consumer product/runtime within its native allowance;
- `api_metered`: API key and metered billing;
- `managed_workspace`: organization-managed entitlement/billing;
- `local`: local inference with measured host cost;
- `unknown`: eligibility is blocked or requires operator review.

A consumer subscription is not generic API credit. Do not silently fall back from a subscription CLI to a paid API or third-party gateway. A model's presence in a provider catalog does not prove that the user's plan includes it. Verify the actual account, feature, region, CLI version and billing mode through supported local preflight and current evidence. Never scrape private account pages or read credential stores to infer quota.

## 7. Skill and language/framework selection

Provider routing and skill routing are separate decisions.

Use [the technology capability map](technology-capability-map.md), [the application technology support matrix](application-technology-support-matrix.md), [the detailed technology capability catalog](frontend-engineering/technology-capability-catalog.md), and `registry/skills.json` as the current discovery sources. The registry already includes reusable capabilities such as React frontend engineering, backend stack engineering, Hono/Bun microservices, Laravel database performance, NestJS BullMQ processing, authentication/authorization, polyglot application engineering, performance engineering, and review/development workflows. These are repository assets, not proof that each skill is installed in every target project or that every listed stack has a production-ready template. Respect the evidence labels and known specialization gaps in the support matrix; do not create duplicate skills merely to mirror each framework or library.

1. Inspect the repository to identify languages, frameworks, package managers, build systems, test runners and architecture conventions.
2. Resolve relevant skills from the existing skill registry and capability catalog.
3. Load only skills needed for the current task; respect dependencies and avoid unrelated context.
4. Select an eligible provider/runtime based on the task's execution requirements.
5. Compile the canonical project instructions, selected skills, task contract and relevant Brain references into a bounded context package.
6. Record the skill IDs/versions and context references used for the run.

Examples:

- React/Next.js UI work should load the relevant frontend, accessibility, testing and framework skills.
- Laravel/PHP work should load backend, Laravel, database and security skills where applicable.
- Bun/Hono/TypeScript services should load the Hono/Bun microservices and backend engineering guidance.
- Cross-language or polyglot work should use the existing polyglot application engineering capability and the project-specific technology profile.

Do not create a separate language-to-model mapping. Any eligible runtime can receive a language/framework task if it has the required capabilities and context. Skill recommendations are advisory inputs; deterministic policy and project standards remain authoritative.

## 8. Task execution and worktree safety

Every implementation task must have an immutable task envelope containing:

- task/run IDs and project/repository identity;
- base commit SHA and target branch;
- role, provider/runtime and resolved model policy;
- requirements, assumptions and acceptance criteria;
- explicit owner files or allowed write paths;
- dependencies and shared-file ownership;
- selected skills and versioned context references;
- allowed tools/commands, network and credential grants;
- budget, timeout, retry limit and cancellation policy;
- required verification commands and output schema;
- approval requirements.

Parallelism rules:

- One active writer per worktree.
- One implementation task per worktree/branch.
- Concurrent tasks must have non-overlapping write scopes.
- Shared files (lockfiles, manifests, generated indexes and global configuration) have one explicit owner or are changed in a serialized integration step.
- The lead must not edit files while a child owns them.
- Reviewers and explorers are read-only.
- Preserve failed worktrees and artifacts for diagnosis; never delete workspaces containing uncommitted or ignored user data.
- Integrate results only after checking base SHA, changed paths, tests and review evidence.

Start with a small configurable concurrency limit. Increase it only when measured accepted throughput improves without unacceptable merge conflicts, quality regressions or provider throttling.

## 9. Verification, approval and failure handling

An agent's completion message is not proof of completion.

The lead or Hub must independently collect:

- Git status, base/head SHA and diff;
- changed paths against the approved write scope;
- actual test, lint, type-check and build commands and exit codes;
- independent review findings and their resolution state;
- acceptance-criterion evidence;
- provider/runtime version and usage metadata where available;
- approvals for any consequential action.

Default to semi-autonomous operation. Require human approval for task-scope expansion, permission changes, secrets/external access, dependency installation outside the allowlist, branch publication, PR creation when policy requires it, merge, release, deployment, production access, destructive operations and budget expansion.

Failure handling must be explicit:

- Missing CLI/auth/entitlement: block that candidate and report the reason.
- Provider timeout or crash: preserve workspace and logs; retry only within the configured limit.
- Malformed structured output: reject the result and retain safe diagnostic metadata.
- Cancellation: stop the child process and descendants, preserve evidence and release leases.
- Conflicting write scopes: serialize or ask the lead to re-plan.
- No eligible provider: stop; do not silently change billing or safety policy.
- Reviewer disagreement: return the issue to the lead for adjudication; do not let the builder approve itself.

## 10. Delivery plan for future implementation agents

| Phase | Deliverable | Acceptance criteria |
|---|---|---|
| 0. Reconcile | Inspect and map existing packs, schemas, registries, open PRs and validators | No duplicate router, role registry, task store, skill registry or usage ledger; ownership decision recorded |
| 1. Local preflight | Extend existing capability discovery with exact versions, supported auth/billing mode and task-relevant runtime capabilities | Missing/unknown tools are not treated as verified; no credential reads or network login automation |
| 2. Router contract | Extend existing provider/agent routing contracts with role, capability, task requirements and deterministic reason codes | Hard eligibility gates precede ranking; unknown/stale evidence blocks dispatch |
| 3. Single-worker vertical slice | T3 lead dispatches one bounded task to one verified provider CLI in a clean worktree | Structured result, cancellation, exit status, changed-path scope and evidence are captured |
| 4. Independent verification | Add read-only cross-provider review and deterministic project checks | Reviewer cannot edit; required checks and acceptance evidence are independently collected |
| 5. Bounded parallelism | Dispatch disjoint tasks to separate worktrees and integrate results | Concurrency cap, write ownership, conflict handling, cleanup safety and retry behavior pass tests |
| 6. Hub handoff | Define T3 client behavior against existing Hub conversation/run/event APIs | Exactly one orchestration authority per task; no duplicate task state or provider credentials copied to T3 |

### Dependencies and risks

- Depends on existing provider, agent, skill, task, workspace, usage and approval contracts.
- CLI flags, model catalogs, subscription entitlements and quotas change; use pinned versions and fresh evidence.
- Subscription products may restrict third-party automation; follow documented supported paths and do not bypass product restrictions.
- Parallelism can increase conflicts and cost; prove benefit with equivalent golden tasks.
- T3 Code and the Hub can create split-brain orchestration if both schedule the same task.
- Provider adapters may have different permission and cancellation semantics; never assume parity.

### Required validation

- Unit tests for route eligibility, ranking, stale evidence, billing-mode separation and reason codes.
- Adapter contract tests for structured output, sessions, cancellation, timeouts, permission denial and non-zero exits.
- Disposable-repository integration tests for worktree isolation, allowed paths and cleanup.
- Installer idempotency and preservation tests for existing project configuration.
- Golden-task evaluation across equivalent providers with quality, rework, latency, usage and cost measured separately.
- Independent review of the implementation and the policy.
- CI evidence linked to the exact commit.

### Rollback

Disable the new routing profile or provider adapter without removing existing provider configuration. Preserve task worktrees and run evidence. Revert only pack-owned files through the safe installer/ownership mechanism. Do not delete user settings, credentials, worktrees or project data as part of rollback.

## 11. Non-goals

- Replacing T3 Code or provider-native coding CLIs.
- Creating a second orchestration engine beside the AI Coding Hub.
- Treating an LLM gateway as a coding-agent runtime.
- Installing every provider, skill, MCP server or framework globally.
- Hardcoding current model IDs, plan entitlements, quota values or token prices as permanent facts.
- Automatically granting permissions, pushing, merging, releasing or deploying.
- Moving runtime services, private project source, credentials, Brain records or usage databases into this public template repository.

## 12. Completion semantics

This document is a reusable design specification. It does not mean that multi-provider runtime routing, all provider adapters, live account entitlements, parallel execution across providers, or Hub integration are implemented or verified.

A future implementation agent must update the roadmap and evidence records only after executing the relevant tests and live preflight. Report contract/documentation delivery separately from runtime implementation and production verification.

## 13. Founder toolchain composition: issue management, voice input and work surfaces

The December 3 founder-toolchain transcript describes T3 Code alongside Linear, GitHub, Claude Code Desktop, Whisper Flow, OpenCode, model/provider subscriptions, a browser and a terminal. It is a partial demonstration rather than a complete architecture or installation guide. This section records the useful integration boundaries without treating every named product as a required dependency.

### 13.1 Tool responsibilities

| Tool or category | Intended responsibility | Canonical boundary |
|---|---|---|
| T3 Code | Local developer-facing conversation, provider selection, agent sessions, GitHub/terminal/browser work surfaces | Local supervisor only; it must not become a second Hub scheduler |
| Claude Code, Codex, OpenCode, Cursor Agent, Gemini CLI, Grok Build and other compatible agents | Execute bounded repository tasks using their native tools and permissions | Provider/runtime adapters; capability and entitlement must be probed |
| GitHub | Source control, branches, commits, reviews, PRs and repository automation | Authoritative source for code and review state |
| Linear | Product/project issue intake, prioritization, cycles and cross-team planning | Optional issue-management adapter; not a replacement for Engineering OS task/evidence contracts |
| Whisper Flow | Voice-to-text capture for developer intent, notes and task briefs | Input/capture layer only; transcript text is untrusted input until reviewed |
| Browser | Human-visible web application access, documentation and supported authenticated workflows | Browser session and website permissions remain explicit; do not extract or share session credentials |
| Terminal | Local commands, builds, tests, Git and provider-native CLIs | Local execution surface governed by project instructions, allowlists and approval gates |
| Inference.net or another model inference service | Potential model inference endpoint | Model inference is not automatically a coding-agent runtime; require a separately verified tool/execution adapter |
| “Rivana” (name as heard in transcript) | Unclear | Do not add an integration until the exact product, vendor, URL and intended role are identified |

The transcript does not explain Linear workflows, Whisper Flow data handling, Inference.net configuration, or what “Rivana” refers to. These are integration candidates, not verified capabilities or recommendations to install.

### 13.2 Issue management and engineering task ownership

Linear can be useful as the product-facing intake and prioritization surface. It should integrate through an adapter to the existing Engineering OS contracts rather than create a parallel task state machine.

Required behavior for a future adapter:

1. Import or link an issue with its stable external ID, URL, project/workspace identity and last-seen revision.
2. Translate the issue into a versioned engineering task envelope only after repository inspection and clarification of acceptance criteria.
3. Preserve the distinction between product status, engineering execution status, review status and release status.
4. Keep Engineering OS authoritative for dependencies, file ownership, execution leases, approvals, verification evidence and completion.
5. Keep GitHub authoritative for branch, commit, check, review and PR state.
6. Synchronize only explicitly mapped fields. Use idempotency keys, revision checks and conflict records; never silently overwrite a newer update from either system.
7. Make external writes approval-gated and record the actor, operation, target and result.

Do not require Linear for local development. A GitHub Issues-only or local task workflow must remain usable. Do not mirror every internal worker event into Linear; publish concise, meaningful status transitions and links to the evidence.

### 13.3 Voice input as a governed capture path

Whisper Flow may reduce the friction of creating issue descriptions, design briefs, acceptance criteria and engineering notes. It must not bypass the design-first workflow.

Proposed path:

`Voice capture ightarrow Transcript ightarrow Inbox ightarrow Review ightarrow Structured brief ightarrow Engineering task`

The future implementation should:

- Preserve the original transcript, capture time, source and language metadata when retention is authorized.
- Treat transcription as fallible: names, identifiers, code, numbers, negation and technical terms need review.
- Allow the user to correct the transcript before it becomes requirements or an external issue.
- Extract candidate goals, constraints, assumptions, acceptance criteria and open questions without inventing missing details.
- Require explicit confirmation before creating/updating Linear or GitHub records or starting code execution.
- Avoid storing raw audio or sensitive transcripts in the public template repository or generic Brain.
- Respect the selected transcription provider's retention, processing, regional and privacy controls; do not assume voice data is local or ephemeral.

Voice capture is an optional input method. Typed input and direct issue creation remain first-class alternatives.

### 13.4 Inference endpoints versus coding-agent execution

An inference endpoint can provide model responses, but it does not by itself provide repository inspection, filesystem access, terminal execution, browser interaction, Git worktrees, cancellation, structured lifecycle events or permission enforcement.

Before connecting an inference provider, require the existing provider-adapter contract to establish:

- Exact provider, endpoint, model identifier and version/date.
- Authentication and billing mode (subscription, API-metered, managed workspace, local or unknown).
- Supported context size, structured output and tool-calling behavior.
- Data handling, retention, region and network policy.
- Rate limits, timeout, cancellation, retry and usage provenance.
- Whether a separate, approved coding-agent runtime is responsible for repository operations.

Do not silently substitute an API endpoint for a subscription CLI, or treat a model listed by a gateway as an entitlement in a consumer subscription. Preserve the existing hard eligibility gates and billing-mode separation.

### 13.5 Browser, terminal and GitHub work surfaces

T3's integrated browser, terminal and GitHub viewer can reduce context switching, but they are presentation and interaction surfaces rather than new sources of truth.

- A PR displayed inside T3 remains a GitHub PR with GitHub permissions and status.
- A browser view does not grant permission to automate a protected application or bypass SSO.
- Terminal commands must still follow the target repository's package manager, scripts, command allowlist and approval policy.
- Agent output must be attributed to its provider/runtime and task; attempted actions must not be reported as successful changes without Git or tool evidence.
- A UI convenience must not weaken branch protection, review requirements, tests or human approval.

### 13.6 Adoption and implementation sequence

| Phase | Deliverable | Acceptance criteria |
|---|---|---|
| 0. Identify products | Confirm exact products, vendors, URLs, plans and intended roles for every named tool | Ambiguous names such as “Rivana” remain excluded until verified |
| 1. Local tool inventory | Record installed T3/provider CLI versions and supported features | Inventory distinguishes installed, authenticated, entitled and runtime-verified states |
| 2. Voice capture pilot | Evaluate a voice-to-text workflow using synthetic/non-sensitive test material | Transcript corrections, provenance, privacy and explicit confirmation are demonstrated |
| 3. Issue adapter design | Map Linear fields to existing task envelopes and state owners | Idempotent sync, revision conflict handling and GitHub/Engineering OS ownership tests pass |
| 4. Inference adapter evaluation | Evaluate any named model endpoint against the provider contract | Billing, privacy, structured output, tool boundary and failure behavior are evidenced |
| 5. End-to-end workflow | Link voice/intake, task planning, T3 supervision, isolated workers, GitHub PR and verification | One task has one orchestration authority; every transition has traceable evidence |

Each phase should be a separately reviewable change. Do not install a connector, plugin, desktop application, CLI or provider integration as a side effect of documenting it.

### 13.7 Skills and language/framework impact

This transcript provides no evidence for adding a programming language or framework skill. The toolchain is language-agnostic at the orchestration layer.

Reuse, without duplication:

- `registry/skills.json` for canonical skill IDs and dependencies.
- `docs/technology-capability-map.md` and `docs/application-technology-support-matrix.md` for language/framework maturity and gaps.
- `technology-stack-discovery` to identify the actual target repository stack.
- `polyglot-application-engineering` and existing specialist skills for task-specific implementation guidance.
- Existing provider execution and compatibility matrices for agent runtime support.

A provider's ability to run a task does not establish that the target language has a verified template. A registered skill does not prove that it is installed in Brain/AI or a project. Keep documented, registered, installed, reference-verified and target-verified states separate.

### 13.8 Non-goals and completion boundary

This extension does not select Linear over GitHub Issues, mandate voice input, endorse an unverified inference vendor, or make T3 the platform-wide control plane. It does not install or configure any named application, change local Brain/AI files, add provider credentials, or implement an issue/voice adapter.

The implementation agent must inspect current integration contracts and open PRs again before coding, then propose only the smallest adapter that closes a demonstrated gap. Require privacy/security review, contract tests, failure/retry tests, conflict tests and an operator-approved pilot before enabling external writes.

