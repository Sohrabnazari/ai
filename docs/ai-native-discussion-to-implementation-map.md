# AI-Native Engineering Discussion-to-Implementation Map

**Status:** implementation-agent guidance; architecture synthesis, not a runtime specification  
**Snapshot:** 2026-12-02  
**Audience:** engineering owner, architecture advisor, coordinator, implementation agents and reviewers

## Purpose

This document connects the recent AI Native Software Engineering discussions to the repository's existing architecture and implementation work. It explains why each capability matters, where it belongs, what already exists, and what a future implementation agent should do next.

It is a traceability map, not a second roadmap or source of truth. The canonical architecture, task state, Brain, provider routing, usage, entitlement and runtime contracts linked below take precedence. Do not create a parallel orchestrator, memory database, provider router, agent registry, scheduler or task store to implement these ideas.

## 1. The target operating model

The target is a design-led, feedback-controlled engineering system:

1. A human owns product intent, architecture trade-offs, risk acceptance and irreversible approvals.
2. An advisor challenges assumptions, asks focused design questions and proposes alternatives.
3. A coordinator turns the approved design into a dependency-aware task graph with explicit file ownership.
4. Specialist agents execute bounded tasks in isolated worktrees using the best verified runtime available.
5. Deterministic tools and policy enforce permissions, budgets, task state, tests and acceptance.
6. An independent verifier and reviewer record evidence.
7. A human approves merge, release and deployment.
8. Reusable learning is proposed to the Brain with provenance and review state.

The goal is not maximum autonomy or agent count. It is more accepted engineering outcomes with less rework, lower coordination cost, measurable quality and no loss of security or delivery control.

## 2. Discussion-to-platform traceability

| Discussion area | Capability needed | Canonical owner / existing work | Engineering benefit | Future-agent action |
|---|---|---|---|---|
| Design-first engineering and video-derived principles | Design interview, explicit assumptions, domain glossary, contracts, acceptance examples | [Design-first playbook](design-first-ai-native-engineering-playbook.md), [control plane](ai-native-engineering-control-plane.md), PR #156 and PR #164 | Reduces ambiguity, rework and agent interpretation drift | Implement the D2 templates in the existing skill/pack system; do not create a new workflow engine |
| Model, skill and agent routing articles (MindStudio, NHI, AI Hero, Addy Osmani, vudovn, SkillsRouter/SkillRouter paper, Brian Jenney) | Multi-dimensional task classification; independent skill retrieval and full-body loading; role/capability selection; hard eligibility gates; cost-aware model routing; escalation and telemetry | [Model and skill routing architecture](model-skill-routing-architecture.md), [provider routing](provider-routing-architecture.md), [routing evaluation plan](model-routing-evaluation-plan.md), merged PR #64 (skill routing) and PR #87 (Agent Router) | Better task-to-skill/model fit, fewer irrelevant prompts, safer fallback, measurable cost and quality per accepted task | Extend the existing classifier/registry/router contracts; benchmark on sanitized golden tasks; do not add a second router or skill store |
| Second Brain upgrade | Source-preserving knowledge, project/global scope, retrieval, provenance, governed promotion | [Second Brain Core](second-brain-core-architecture.md), [Brain taxonomy](brain-taxonomy.md), [Second Brain API and adapter contract](second-brain-core-api-contract.md), PR #156 | Better context reuse, fewer repeated investigations, traceable decisions and less context waste | Extend the existing Brain contracts and local-first capture path; preserve canonical source ownership |
| Workstation HDD/SSD and source preservation | HDD originals, SSD application/index/cache, guarded stable links, non-destructive migration, incremental processing | [Workstation storage runbook](second-brain-core-workstation-storage.md), [Second Brain Core architecture](second-brain-core-architecture.md), merged PR #56 | Keeps source files durable while making agent retrieval fast; prevents accidental writes to missing disks or destructive migration | Implement only the documented read-only discovery, mount guard, verified copy/symlink, provenance and incremental ingestion steps; obtain private host evidence before changing a workstation |
| Jev + AvalAI | Typed decision signals and provider-neutral model access | PR #163; Jev/AvalAI decision contract and schemas on `feat/jev-avalai-decision-routing-2026-12-02` | Separates classification/risk/decision support from execution; enables provider choice without binding the platform to one model vendor | Complete the bounded adapter and shadow evaluation only after contract review; never let Jev override deterministic policy |
| Agent-framework comparison | A replaceable runtime adapter behind stable task, context and tool contracts | [Agent Intelligence](agent-intelligence-architecture.md), [orchestrator](ai-development-orchestrator.md), [Agent Intelligence architecture](agent-intelligence-architecture.md) and [AI development orchestrator](ai-development-orchestrator.md) | Avoids framework lock-in and makes quality/cost/reliability comparisons possible | Benchmark candidate runtimes on the same golden tasks before adopting one |
| AIDA-inspired specialist engineering team | Specialist roles, explicit anti-jobs, coordinator-led DAG delegation, bounded context, action-bound approvals and measurable team operations | [Agent architecture and safe operations](ai-native-agent-architecture-and-safe-operations.md), merged PR #48, PRs #20/#21/#46 | Gives agents clear responsibilities without creating a swarm of overlapping agents or duplicating task state | Reuse Agent Intelligence role, workflow, policy and evaluation contracts; implement enforcement in the existing Hub/worker host rather than prompts |
| Dify workflow use cases | Optional visual workflow runtime for deterministic task routing, evidence-based PR review, authorized Brain search and verified-change summaries | PRs #39 (architecture/pack) and #67 (four DSL prototypes); Engineering OS and Hub remain authoritative | Makes repeatable non-coding workflows inspectable and portable while separating workflow logic from coding-agent execution | Validate DSL imports against a pinned disposable Dify instance; only then consider the existing Hub adapter plan; do not deploy a second orchestrator |
| Event-driven MCP automation | Trigger only relevant, bounded MCP tools from lifecycle events; coalesce work and record freshness/failure evidence | [Claude event-driven MCP automation](claude-code-event-driven-mcp-automation.md); control plane PR #156; original draft PR #166 is closed unmerged and consolidated here | Reduces manual tool invocation while avoiding noisy calls, hidden side effects and duplicated task acceptance | Discover actual server tool schemas, then pilot one idempotent Graphify/Nx action; keep Engineering OS/Hub acceptance authoritative |
| Hermes Agent assessment | Optional execution runtime for parallel work, independent review, persistent sessions/skills and scheduled maintenance | Existing Hermes adapter/benchmark work and Agent Intelligence contracts | May improve parallel throughput and persistent work, if quality and coordination gains exceed overhead | Keep Hermes optional; use isolated worktrees and compare against native Claude Code/Codex/OpenCode workflows |
| Herdr multi-agent terminal workspace | Mouse-first, persistent terminal workspaces for supervising existing coding agents, task-scoped panes, agent-state visibility and approved SSH sessions | [Herdr operator guide](herdr-multi-agent-terminal-workspace.md); official Herdr docs | Gives the operator one visible surface for concurrent agent sessions without moving task state or permissions out of Engineering OS/Hub | Keep Herdr optional and UI/runtime-only; use canonical task contracts and isolated worktrees; agents do not commit/push; only approved company machines; personal Herdr skill stays personal; plugins require review and pinned revisions |
| Supervised local execution worker | Claude-led task contracts delegated to a local coding runtime through a bounded controller; isolated worktrees, lifecycle tools, local inference evidence and independent verification | [Supervised local execution worker](supervised-local-agent-execution-worker.md), PRs #42, #53, #61, #87, #96 and #156 | Moves bounded implementation to local compute without losing task ownership, policy, review or evidence; can reduce cloud usage for eligible tasks | Implement the fake-runner contract first in the AI Hub runtime; add local runtime adapters only after P8 smoke-test and golden-task evidence |
| Agent-team workspace and operations website | Project-centred Software Agency workbench: customizable role teams, project setup, task graph, handoffs, artifacts/previews, approvals and event-derived activity | [Software Agency Department blueprint](software-agency-department-blueprint.md), merged [multi-agent orchestration pack](../packs/multi-agent-orchestration/README.md), [team operating model](../packs/multi-agent-orchestration/team-operating-model.md), [local-first companion and observability](ai-native-local-first-companion-and-observability.md), PRs #20 and #156 | Gives engineers and stakeholders one inspectable place to understand who is doing what, why a task is waiting, what artifacts exist and what evidence supports completion | Treat the website as a UI over Engineering OS and Hub APIs/events; deliver read-only visibility first, then validated team configuration and action-bound approvals; do not create another task store, scheduler, agent registry or memory database |
| Claude Code hooks and automatic after-action checks | Lifecycle-triggered formatting, targeted tests, file-change observation, diff-grounded plain-language change summaries and final verification | [Control plane hook guidance](ai-native-engineering-control-plane.md), [agent architecture and safe operations](ai-native-agent-architecture-and-safe-operations.md), Claude provider configuration and PR #156 | Fast feedback after edits and a trustworthy explanation for non-developer reviewers, while keeping expensive acceptance checks at task boundaries | Use PostToolUse for Write/Edit checks; FileChanged or Hub watcher for external changes; derive summaries from the exact staged/outgoing diff and actual test evidence; keep hooks non-mutating and preserve a separate blocking acceptance gate |
| Account-aware provider use | Separate authentication, billing mode, plan evidence, runtime capability, entitlement, usage, capacity and policy eligibility | Phase 11–13 contracts; P7/P8/P9/P13 and PRs #153–#154, #163, #165 | Prevents false assumptions about premium tiers, hidden API billing, concurrency and unsafe dispatch | Consume the canonical inventory/evidence/usage/capacity owners; unknown or stale evidence must fail closed |

Links in this table are navigation hints. If a named path is absent on the selected base, find its canonical equivalent through the authority documents rather than creating a duplicate.


## 2.1 Model, skill and agent routing: classify independently, execute deterministically

The November 28 routing-article review and December 2 Anthropic guidance converge on a hybrid router. Routing is not a single model-name lookup and must not collapse task, skill, agent role and provider into one decision.

1. **Task classification:** identify domain, task type, difficulty, risk, scope, autonomy level and verification burden. Preserve dimensions and reasons; a weighted score is a ranking hint, never authorization.
2. **Skill retrieval:** retrieve candidates from task intent/domain and registry metadata, then load the selected skill's actual instructions before execution. Metadata-only routing may shortlist candidates but is not sufficient context for a specialist worker. Record candidate/selected skills, versions and which skill bodies were loaded.
3. **Agent-role selection:** choose a role profile such as Architecture Advisor, Repository Analyst, Implementation Worker, Test Verifier, Independent Reviewer or Operations Monitor. Roles are provider-neutral; do not define a role as “the Opus agent” or “the Grok agent.”
4. **Runtime/model selection:** select an authenticated, healthy runtime/model that satisfies role, capability, context, quality, latency, privacy, budget and subscription/entitlement constraints. Use measured capability evidence, not popularity or a tier label.
5. **Execution and escalation:** dispatch only after hard eligibility checks. Verification failure, uncertainty, policy conflict or unsupported capability creates a bounded new attempt or human escalation; fallback must not bypass permissions, budget or approval.

### Existing ownership and execution order

The [Model and skill routing architecture](model-skill-routing-architecture.md) owns classification, skill retrieval, difficulty/risk, hard filters, model selection, telemetry and escalation. The [provider routing architecture](provider-routing-architecture.md) owns provider adapters, authentication, runtime compatibility, usage/budget and cross-provider handoff. The [Agent Intelligence architecture](agent-intelligence-architecture.md) owns reusable agent role/capability profiles. Engineering OS owns task state and approvals; AI Coding Hub owns routing decisions and immutable run attempts.

- Build a bounded context package from approved task scope, repository facts, project conventions and relevant Brain evidence.
- Classify the task and retrieve skills independently from model selection; load full selected skill content and only the context required.
- Apply hard gates first: authentication, runtime health, exact model/tool availability, task permissions, data policy, account entitlement, usage/budget, concurrency and approval.
- Rank only eligible candidates using measured capability fit, comparable-task success, latency, reliability and verified cost.
- Record requested and actual provider/runtime/model, skill versions and load evidence, routing-policy version, reason codes, usage provenance, retries, verification and human acceptance.
- On failure, preserve the task contract and create a new immutable run attempt. Escalate to a stronger model/role or human only according to existing policy.

A provider or model change must never silently change approved task scope, role, file ownership, permissions, context scope, acceptance criteria or billing mode.

### Practical routing profile

The project may configure Claude Opus for architecture decisions and independent review, Claude Sonnet or an approved Grok subscription runtime for bounded implementation/debugging/testing, and a lightweight model for exploration/classification. These are examples of a versioned policy profile, not hard-coded role identities or a guarantee that a given account/runtime exposes a model. Exact provider set, subscription evidence, CLI versions, model discovery and task eligibility remain operator-configured runtime facts. Do not silently substitute paid API billing for subscription execution.

Prefer a configured eligible subscription runtime over paid API execution. If none exists, stop, request approval or use an explicitly approved local runtime; do not silently incur API charges or switch identities/accounts. A premium tier does not prove exact model, tool, quota, context or concurrency access.

### Evaluation and success evidence

Reuse the existing routing evaluation plan and golden-task harness. Compare fixed-model and routed execution under equivalent constraints, including skill-loaded versus metadata-only context, one worker versus bounded parallel workers, and stronger-model use at plan/review gates versus every step. Record task class/difficulty/risk, base revision, acceptance criteria, candidate/selected/loaded skills and versions, role, provider/runtime/model, CLI and policy versions, hard-gate outcomes, route reasons, attempts, retries, escalations, concurrency, latency, provider-reported usage/cost, test and independent-review outcomes, human rework, regressions and final acceptance.

Report median and p90 latency/cost, first-pass success, final acceptance, escalation/retry rate, rework and cost per accepted task. Use repeated golden-task runs sufficient to account for variance; do not claim improvement from one successful demo.

### Existing work and future-agent boundary

- Merged PR #64 supplies model/skill routing evaluation and contract foundations; merged PR #87 supplies Agent Router Phase 4 work. Verify the current main branch and linked contracts before editing.
- Do not create another model router, skill registry, skill database, task classifier, provider adapter registry or usage ledger.
- Project-specific technology profiles and skills belong to the target Project Brain/repository. Keep public examples generic and synthetic.
- A routing dashboard or Routing Explorer is a later operator view over canonical decision/usage telemetry, not a new source of truth.

This hybrid design improves task-to-skill/model fit without hard-coded provider personas and makes every routing choice explainable, reproducible and independently evaluable.


## 3. Second Brain: useful memory without another source of truth

The Second Brain should be a governed knowledge capability, not a free-form dump of prompts or an autonomous memory writer.

### Recommended boundaries

- Original documents, source files, ADRs and project notes remain the authoritative content.
- Global Brain owns reviewed reusable knowledge; each project owns its Project Brain and private project context.
- Engineering OS owns task state, dependencies, ownership claims and approval state.
- AI Coding Hub owns sessions, orchestration runs, provider routing, budgets and durable execution state.
- The Brain service owns canonical memory metadata, ingestion, retrieval and context assembly.
- Local capture tools and AgentMemory are adapters; they do not become competing canonical stores.
- Public repository changes contain reusable schemas, contracts, synthetic fixtures, templates and validators—not personal Brain content, account data or runtime secrets.

### Maturity and implementation sequence

| Level | Capability | State recorded by the existing architecture |
|---|---|---|
| 1 | Routed Markdown and original source files | Available as repository/project conventions |
| 2 | Stable IDs, indexes, backlinks and topic maps | Available as documentation conventions |
| 3 | Hybrid lexical/semantic retrieval and token-budgeted context | Architecture defined; runtime evidence required |
| 4 | Typed entities and bounded relationships | Relational-first design defined; runtime evidence required |
| 5 | Always-on capture, durable outbox and reviewed memory proposals | Runtime unverified |

PostgreSQL is the initial canonical metadata and relational store; pgvector is the planned initial vector extension when retrieval evaluation justifies it. Keep raw source archives in the designated object-storage layer. Do not add Qdrant, Neo4j or a second local SQLite knowledge database before a measured benchmark demonstrates a gap. The earlier Markdown-first discussion is compatible with this: preserve Markdown/source files as the human-readable source layer and add structured retrieval incrementally, not as an early replacement.

AgentMemory can capture local sessions and hook events, but it must submit through the supported Brain ingestion boundary. Do not read or write its private SQLite database directly, duplicate summarization, or expose a second competing full MCP surface.

### Benefits

- Context is reusable across sessions without copying private data into every prompt.
- Source provenance and project boundaries remain visible.
- Retrieval can be measured against golden queries instead of judged by anecdotes.
- Memory promotion becomes reviewable and reversible.
- The system can begin with files and indexes, then add retrieval and graph capabilities only when evidence supports them.

### Workstation storage: preserve originals, optimize the working set

The November 28 storage discussion is already implemented as a reusable Phase 1 contract/runbook in merged PR #56. Treat that work as canonical rather than creating another storage design.

- **HDD:** authoritative local archive for imported originals and large source data. Original files are read-only to agents by default.
- **SSD:** application workspace, PostgreSQL data, extracted text and document structure, indexes, embeddings, durable outbox and disposable cache.
- **Stable access:** expose HDD originals through a configured SSD-visible symbolic link. Validate canonical paths and reject traversal or symlink escapes; a link is not a security boundary.
- **Mount safety:** every writer checks the exact mount point, filesystem and configured UUID before writing. If the disk is absent or the wrong disk is mounted, fail closed; never write into the empty mount-point directory.
- **Migration:** inventory and copy first, verify file counts and SHA-256 hashes, switch the link only after verification, retain the source through the acceptance window, and require separate approval plus an independent backup before cleanup. Do not default to `mv` or `rsync --delete`.
- **Ingestion:** preserve source hashes and locators, separate extraction from canonical metadata, and incrementally invalidate/rebuild derived content when a source changes. Do not infer deletion from a temporarily unavailable mount.
- **Agent interfaces:** REST, MCP and CLI are adapters over the same domain services; they must not duplicate search, authorization or ingestion rules.
- **Cloud processing:** local discovery/extraction comes first. Cloud upload is denied by default for private/restricted data until the exact operation, payload and provider are authorized. A consumer subscription is not evidence of API entitlement.

The runbook's paths are placeholders. A future implementation agent must first use read-only discovery and operator-provided host configuration; it must not guess disk UUIDs, edit `/etc/fstab`, format devices, move files, or change ownership recursively. The public repository contains contracts and testable helpers, not personal source files, filesystem identifiers or credentials.

This storage boundary is an AI-native engineering concern, not just disk housekeeping: agents need fast derived context without owning or mutating the source of truth. Keeping originals immutable and derived indexes rebuildable makes ingestion, retrieval, re-indexing, provenance and rollback safer.

## 4. Jev and AvalAI: decision support is not execution authority

PR #163 already defines the first Jev + AvalAI contract slice. It uses AvalAI native System One as the initial Jev transport and keeps the OpenAI-compatible Decisions API as a separate surface.

The integration boundary should remain:

- **Jev:** typed classification, scoring, risk and advisory decision signals.
- **AvalAI:** provider access/transport for Jev; it is not the platform's canonical task orchestrator.
- **Deterministic policy and existing router:** authoritative for model registration, permissions, account eligibility, budgets, tool access, concurrency and dispatch.
- **Coding agents:** perform the approved work.
- **Independent verifier:** checks the actual result.

Jev must not grant shell/Git/PR/deployment permissions, invent model IDs, bypass approval, or make spend decisions. Unknown or malformed responses fail closed. Keep independent questions in one System One request only when they evaluate the same state; dependent decisions require a separate call.

The PR #163 plan has six phases: provider facts/contracts; schemas/fixtures/offline tests; bounded runtime adapter; router integration; labeled benchmark/shadow mode; supervised opt-in rollout. The first two are documented as artifacts; the remaining phases require implementation and evidence. Do not describe this as a live AvalAI integration or production routing.

### Benefits

- The policy engine remains explainable and deterministic.
- Decision models can be replaced or compared without rewriting execution.
- A model's confidence becomes evidence for a policy decision, not an authorization token.
- Shadow evaluation can expose bad recommendations before they affect real dispatch or cost.

## 5. Agent frameworks and Hermes: choose by evidence, not popularity

The repository should own provider-neutral agent roles, task contracts, context, ownership, permissions, run state and acceptance evidence. Claude Code, Codex, OpenCode and Hermes are execution runtimes/adapters—not separate platform control planes.

Hermes was considered for parallel coding, independent review, persistent sessions/skills, scheduled maintenance and Brain access. The risks identified were overlap with existing skills/orchestration, coordination conflicts, additional token/compute cost, and security/isolation requirements. Therefore Hermes should remain an optional adapter until a fair benchmark proves value.

### Evaluation protocol

Use the existing benchmark harness and golden-task design rather than inventing a second evaluation system. Compare:

1. Single native agent execution.
2. Coordinated native agent team.
3. Hermes-backed execution.
4. Other candidate runtimes only where they can satisfy the same task and evidence contract.

For every run, record the task class, base revision, runtime/model/version, tools, concurrency, context budget, wall time, retries, token/usage/cost evidence, test outcomes, reviewer findings, escaped defects and human acceptance. Run equivalent tasks with comparable constraints. Report medians and failure distributions, not just the best run.

A proposed Hermes proof of concept used one Opus coordinator and three isolated workers. Treat that as an experiment configuration, not a permanent role assignment or approved production topology. Start with a small concurrency limit and stop if conflict rate, rework, cost or security risk outweighs quality/lead-time improvement.

### Benefits

- Avoids framework lock-in.
- Preserves the existing Engineering OS and Hub as the control plane.
- Makes framework adoption reversible.
- Prevents parallel-agent count from becoming a misleading productivity metric.

## 6. Hooks and event-driven verification

Hooks automate deterministic, local feedback. They are not a substitute for the orchestrator, a security sandbox, or the final acceptance gate.

| Event / mechanism | Appropriate responsibility | Important limitation |
|---|---|---|
| PreToolUse | Reject prohibited commands/paths and enforce scoped action policy | Command hooks run with the user's permissions; not a sandbox |
| PostToolUse on Write/Edit | Format changed files and run cheap, targeted checks | Does not observe every file changed by Bash or external processes |
| FileChanged / Hub watcher | Observe selected or general filesystem changes from scripts and external tools | Watch scope and event volume must be bounded |
| Async hook | Advisory checks whose results can be consumed later | Cannot block the action that already completed |
| SubagentStop | Validate structured worker output and required evidence references | Does not replace independent verification |
| TaskCompleted / Stop verifier | Run the required synchronous acceptance checks before task completion | Must use project-specific test-impact metadata |
| SessionEnd / WorktreeRemove | Emit safe lifecycle telemetry and bounded cleanup | Never discard uncommitted work automatically |

Recommended sequence:

1. After a Write/Edit, run formatting and inexpensive changed-file checks.
2. For changes made by Bash or external processes, use FileChanged for an explicit watch list or a Hub watcher.
3. At the task boundary, derive required tests from project metadata and dependency impact.
4. Run a synchronous verifier; capture exact command, working directory, tool version, exit code and report reference.
5. Keep asynchronous checks advisory and visibly pending until their result arrives.
6. A worker cannot mark the canonical task complete merely because its own command succeeded.
7. Use a synchronous Stop / TaskCompleted gate when implementation, configuration or test files changed: require independent review and test-generation checks, execute required tests, and return exact evidence before allowing completion. A model-generated statement that tests passed is not evidence.
8. Bound stop-hook continuations (maximum eight retries in the discussed profile), detect repeated unchanged failures, and escalate rather than creating an infinite hook loop.
9. Prefer command hooks for deterministic policy/enforcement and prompt/agent hooks for contextual assessment. A prompt hook is not a permission boundary.
10. Validate hook names and payloads against the installed Claude Code version before enabling them. The reviewed lifecycle surface includes session/prompt, tool pre/post/failure, subagent start/stop, task/teammate, compaction/model-switch, worktree create/remove, stop/failure and session-end events; unsupported events remain disabled.


### Benefits

- Developers get immediate feedback without running the full suite after every edit.
- External file changes are not silently missed.
- Slow checks run at the correct boundary.
- Completion is based on observed evidence, not model self-report.

## 7. Provider/account eligibility and cost controls

A provider must be evaluated across separate dimensions:

1. Installed runtime.
2. Authenticated identity/session.
3. Billing mode (subscription, API, managed workspace or local).
4. Operator-attested plan evidence.
5. Runtime-discovered model/tool capability.
6. Feature-specific entitlement and freshness.
7. Authoritative remaining usage and reset evidence, where available.
8. Project/task policy permission and human approval.

A plan name alone does not prove model access, tool access, context size, concurrency, remaining quota or reset time. Keep subscription usage separate from API-equivalent estimates and API billing. Prefer a verified, already configured eligible subscription. Paid API use remains opt-in, budgeted and explicitly approved. No silent API fallback, quota pooling, identity switching, account rotation to evade limits or automatic upgrade.

The existing P7 usage/recovery authority remains responsible for remaining allowance and pause/resume. P8 supplies entitlement evidence. P9 evaluates eligibility. Existing routing/budget owners make the final deterministic dispatch decision. Do not create another usage ledger or router.

### Provider-neutral usage gate: contract-to-runtime handoff

PR #154 adds the missing Phase 13 Q5 artifact: a provider-neutral, run-scoped usage decision contract and offline evaluator. Treat it as a contract boundary, not a claim that all providers expose machine-readable subscription quotas.

**Canonical ownership**

| Concern | Authoritative owner | What an implementation agent must not do |
|---|---|---|
| Account alias, authentication, subscription and plan entitlement | P8 account snapshot / entitlement contracts | Re-discover identity or infer plan from CLI presence |
| Current allowance, native window, freshness and pause/continue decision | P7 usage-gate contract; provider-neutral extension proposed in PR #154 | Create another usage ledger or reuse a previous run's decision |
| Runtime capability and tested concurrency | P6 runtime evidence and P13 capacity evidence | Infer concurrency from a premium tier or quota multiplier |
| Task eligibility, budget, permissions and dispatch | P9 and existing router / Hub policy | Let a usage observation or model decide authorize execution |
| Provider source support | Official source matrix and documented provider interfaces | Scrape private account pages, reverse-engineer endpoints or invent CLI/API capabilities |

The PR #154 contract keeps these dimensions separate:

- Provider and product identity, with an opaque local account reference.
- Billing mode (subscription, included, API-metered, managed-workspace, local, unknown).
- Run/task/attempt identity so a decision cannot silently authorize a different attempt.
- Usage state, provider-native window, observation timestamp, source, confidence and availability.
- Optional remaining ratio/reset time and an opaque shared-pool reference.
- Explicit fail-closed decision and privacy assertions.

**Decision rule:** only a fresh, authoritative, available signal from a documented provider API or provider CLI, combined with subscription/included billing, can produce continue. Unknown, unavailable, stale, future-dated, estimated or operator-attested evidence requires human review or pause. A manual UI observation is useful operational evidence but is not automatically authoritative. Preserve native windows; never compare or sum raw quota units across providers.

**Important implementation boundaries**

- A plan/tier is entitlement evidence, not remaining-usage evidence and not a concurrency grant.
- API-metered usage, managed-workspace billing and local execution are not subscription allowance.
- Grok and Cursor may refer to the same X Subscription pool through an opaque reference; this does not permit quota aggregation, transfer, parallelization or identity rotation.
- The synthetic Grok CLI fixture is contract-test data only. It does not establish that xAI publishes a supported CLI usage interface.
- The current source register does not establish five verified provider-neutral usage adapters. Keep unsupported provider signals unknown until an official, documented, terms-compliant read-only source is verified.
- No account IDs, emails, credentials, cookies, raw account HTML, private usage exports or real account snapshots belong in the public repository.

**Next implementation sequence (not a new Phase 13 work package)**

| Order | Work item | Current state | Dependency / acceptance evidence |
|---|---|---|---|
| 1 | Review and stabilize PR #154 schema/evaluator against P7 semantics | Draft PR #154 | P7 contract-owner review, offline tests, explicit compatibility mapping and accepted PR |
| 2 | Integrate provider-neutral decisions into the existing P13 capacity adapter | Implemented as an artifact in draft PR #165; not accepted or live-verified | Preserve Claude compatibility; require verified P8 parallel-session entitlement and source-matrix approval; consume fresh run/task/attempt evidence; keep P9 as dispatch authority |
| 3 | Add provider adapters only for officially documented read-only usage surfaces | Not implemented; 0/5 verified | Source URL/version, supported fields, freshness semantics, terms review, negative tests and provenance |
| 4 | Verify local account evidence with operator authorization | Not performed | Sanitized local report; no private account data committed; explicit unknowns retained |
| 5 | Validate concurrency and dispatch through existing gates | Not performed | P6 runtime evidence, P9 policy, one-session baseline, bounded canaries, independent quality checks and operator approval |

PR #165 is stacked on PR #154 and adds tools/provider_usage_capacity_adapter.py, synthetic P8/P13/Q5 fixtures, regression tests and a CI workflow extension. It keeps all real provider sources at manual_capture_only, requires a separately verified P8 parallel_sessions capability, and leaves every result with dispatch_authorized=false. Its workflow runs ended in startup_failure before jobs were created (zero jobs), so no test pass is claimed. Do not create another capacity-integration branch unless a fresh audit identifies a specific missing requirement not covered by #165.

Do not skip directly from a passing synthetic fixture to live provider execution. Contract coverage, verified source adapters, real account evidence, runtime concurrency evidence and dispatch authorization are separate acceptance states.

### Benefits

- Avoids unexpected spend and incorrect premium-tier assumptions.
- Prevents a provider label from being treated as runtime capability.
- Makes unknown/stale account evidence visible and safe.
- Allows multi-provider execution without leaking credentials or private account data.
- Prevents a stale usage decision from being reused across tasks or attempts.
- Gives future agents a concrete integration order while preserving P7/P8/P9/P13 ownership.
- Makes the difference between a documented source, an offline contract, a verified adapter and live operational evidence measurable.

## 8. Implementation-agent execution contract

A future agent using this document must:

1. Read `ARCHITECTURE.md`, the control-plane guide, the playbook and the linked canonical owner documents before editing.
2. Audit current `main`, all relevant branches and open/stacked PRs. Record the audit date and exact PR/branch references.
3. Classify each requirement as already implemented, contract-only, planned, runtime-unverified, or genuinely missing.
4. Reuse the existing canonical owner and implementation branch whenever possible. Do not create a second source of truth to make a task appear complete.
5. Separate architecture decisions from experiments and user-approved decisions. Record unresolved choices as open questions.
6. Create one bounded branch/PR per distinct change, with explicit base, dependencies, file ownership, tests, rollback and review focus.
7. Use synthetic fixtures in the public repository. Keep credentials, private Brain data, local account inventory and real usage exports outside Git.
8. Run offline validators and focused tests locally. Report exact outputs. A workflow that starts no jobs is not a passing test.
9. Keep runtime and provider integration disabled until the operator supplies credentials locally and approves the exact paid/externally visible action.
10. Keep PRs draft and do not merge, release or deploy without the owner's explicit approval.

### Adoption order

This map intentionally reuses the D1–D7 adoption roadmap in the design-first playbook. It does not add a second phase counter.

- **First:** complete the audit and confirm canonical ownership.
- **Next:** implement design brief, glossary, decision log and contract templates in existing skills/packs.
- **Then:** add bounded hook enforcement and independent verification using existing task/worktree contracts.
- **In parallel only where dependencies allow:** finish the Jev adapter contract-to-runtime path and evaluate candidate agent runtimes using the existing benchmark harness.
- **After that:** implement the Brain vertical slice with local-first capture, scope checks, provenance and reviewed promotion.
- **Finally:** run a supervised pilot, measure accepted outcomes, cost, reliability and safety, and ask the owner to approve rollout.

Do not run parallel implementation tasks against shared contracts until the contract owner has approved the interface and file ownership.

## 9. Success measures

Measure the system against a pre-change baseline using equivalent task classes:

- Intake-to-accepted-PR lead time.
- First-pass acceptance and rework ratio.
- Escaped defects and reviewer finding severity.
- Required-check pass rate and evidence completeness.
- Parallel conflict rate, retries and recovery success.
- Retrieval precision/recall and context tokens per accepted task.
- Cost/usage per accepted outcome, separated by subscription and API billing.
- Policy denials, unauthorized-scope attempts and approval bypass attempts.

The system is successful when it improves accepted outcomes and engineering quality without increasing unsafe actions, hidden spend or unreviewable complexity. Agent count, lines of code and raw token volume are not success metrics.

## 10. Existing work to reuse

- [PR #156 — integrated control plane, Second Brain and MCP v2](https://github.com/Sohrabnazari/ai/pull/156)
- [PR #163 — AvalAI + Jev decision-engine contracts](https://github.com/Sohrabnazari/ai/pull/163)
- [PR #164 — design-first engineering playbook](https://github.com/Sohrabnazari/ai/pull/164)
- [PR #154 — provider-neutral subscription usage gate](https://github.com/Sohrabnazari/ai/pull/154)
- [PR #165 — provider-neutral usage to capacity integration](https://github.com/Sohrabnazari/ai/pull/165)
- [PR #153 — local-private Codex plan-tier attestation](https://github.com/Sohrabnazari/ai/pull/153)
- [PR #165 — provider-neutral usage-to-capacity integration](https://github.com/Sohrabnazari/ai/pull/165)
- Existing Hermes adapter and multi-agent benchmark work on their current branches/PRs.
- Existing Brain, Engineering OS, Agent Intelligence, task ownership, provider routing, usage and worktree contracts.

These are pointers to existing work, not a claim that every PR is merged or every runtime is operational. Check current GitHub state before implementation.


## 11. Supervised local implementation worker

The local-AI hardware and delegation discussions converge on one optional execution profile: a high-capability lead agent (Claude in the proposed setup) owns design and review, while a local model performs approved, bounded implementation tasks.

This is **not missing platform architecture**. PR #156 already specifies a local-first companion and shared Hub workflow; PR #96 already defines offline operation and local-model readiness; PR #42 and the orchestrator PRs define task/worktree ownership. What was missing was the explicit controller-to-local-runner execution contract that joins those pieces.

Use [Supervised Local Agent Execution Worker](supervised-local-agent-execution-worker.md) as the implementation blueprint. Its key boundaries are:

- The lead agent prepares the approved task contract; Engineering OS owns task state and AI Hub owns the immutable run attempt, policy, budget and audit.
- Workspace Manager supplies the worktree. The controller only bridges the Hub run to a replaceable local runtime.
- The first lifecycle surface is `local_agent.run/status/logs/cancel/result`, subject to reconciliation with the existing MCP server naming.
- OpenCode or another compatible coding runtime may call a local Ollama/llama.cpp inference endpoint. The discussed Qwen3 32B Q4 is an example candidate, not a required model or a verified performance claim.
- Local execution requires the existing P8 runtime/model discovery and successful smoke-test evidence. A model file or running endpoint alone is insufficient.
- No silent cloud/API fallback, credentials exposure, account switching, unrestricted network, shared-checkout editing, auto-merge or deployment.
- The local worker never verifies or approves its own output. An independent verifier and the lead agent review evidence; a human approves publication.

Implementation order: versioned contract and fake runner; controller lifecycle tests; local runtime smoke test; Workspace Manager/Hub integration; independent verification; then a supervised benchmark against native-agent execution. Keep the runtime implementation in the AI Hub product, not this reusable distribution repository.


## 12. Subscription plan evidence, run usage and capacity are separate gates

The December 2 account and capacity work makes the provider-account discussion more concrete. A future agent must not collapse these into a single “premium account available” boolean.

### Evidence ownership

| Dimension | Canonical evidence | What it proves | What it does not prove |
|---|---|---|---|
| Plan tier / subscription | P8 account snapshot; local-private Codex plan attestation in PR #153 | Operator-attested plan label and its source/freshness | OAuth login, subscription verification, Cloud entitlement, remaining quota or parallel-session capacity |
| Authentication | Provider-native CLI/session probe under P8 | A usable authenticated runtime identity at the time of the probe | Plan tier, billing mode or remaining usage |
| Feature entitlement | P8 feature-specific entitlement, e.g. `parallel_sessions` | Explicitly verified access to that named feature | That the feature is available now or that the provider's published cap is higher |
| Remaining usage | P7 / provider-neutral Q5 run-scoped decision in PR #154 | Fresh allowance state for one provider/product/account/run/task/attempt | Other runs, other accounts, concurrency or plan entitlement |
| Runtime/capacity | P6 runtime evidence and P13 capacity record; adapter in PR #165 | Tested runtime behavior and effective capacity under documented caps | Permission to dispatch |
| Dispatch | P9 and the existing Hub/router policy | Whether this exact task may run under current policy, budget and approvals | A guarantee that the worker will succeed |

### Codex plan attestation (PR #153)

PR #153 adds `account attest` and `account report` to the existing multi-model pack. It stores only provider, plan tier, source and timestamp in the user's XDG state directory; it does not store account email/ID, tokens, cookies or credential values.

The current policy distinguishes:
- Free and Go: limited local Codex CLI use; Codex Cloud is not enabled by this plan mapping.
- Paid plan labels: possible Codex Cloud eligibility remains conditional on the documented rollout and workspace settings; a plan label is not sufficient by itself.
- Plan attestation freshness: 30 days by default.
- Quota snapshot freshness: 6 hours by default, maintained separately.
- OAuth login, owner subscription verification, plan attestation and quota evidence are independent checks.

These are policy inputs in the PR, not a statement about the user's actual account. No real account was inspected or attested. A future adapter into P8 must be reviewed explicitly; do not copy the private XDG ledger into the public repository or create a second account inventory.

### P8 + Q5 + P13 capacity integration (PR #165)

PR #165 adds the missing provider-neutral adapter that joins:
1. One validated P8 account snapshot and explicit feature entitlement.
2. One Q5 usage decision scoped to the exact run/task/attempt.
3. P13 runtime evidence, documented provider caps and operator policy caps.

The effective capacity is the intersection of verified entitlement, tested runtime capacity and provider/operator limits. A premium tier alone cannot increase concurrency. The adapter is an ephemeral evaluation view, not a new account or quota ledger, and every result keeps `dispatch_authorized=false`; P9 remains the final dispatch authority.

Important current limitation: the source matrix still marks the reviewed consumer products `manual_capture_only`. The adapter therefore blocks real-provider capacity growth until an official, documented source is reviewed and graduated. Its positive-path test uses a test-only in-memory source-matrix promotion; it is not live provider evidence. No real account snapshots or live capacity canaries were used.

### Implementation-agent checklist

- [ ] Read PRs #153, #154 and #165 together with the P7/P8/P9/P13 owner documents.
- [ ] Keep plan, authentication, billing, feature entitlement, remaining usage, runtime capacity and dispatch as separate typed evidence.
- [ ] Map local-private plan attestation into the canonical P8 snapshot only through a reviewed adapter; do not create a second ledger.
- [ ] Require exact provider/product/account/run/task/attempt matching and freshness at every usage decision.
- [ ] Keep manual UI capture human-reviewed; do not promote it to an automatic authoritative source.
- [ ] Require explicit `parallel_sessions` evidence and runtime canaries before increasing concurrency.
- [ ] Keep provider and operator caps as reductions of effective capacity, never as entitlement grants.
- [ ] Preserve `dispatch_authorized=false` in the capacity adapter; P9 alone authorizes dispatch.
- [ ] Do not use account rotation, quota pooling, silent API fallback, automatic upgrade or credential scraping.
- [ ] Report synthetic contract coverage, verified provider sources, real account evidence and live runtime capacity separately.

**Current status:** PR #153 provides local-private Codex plan-attestation primitives; PR #154 provides the provider-neutral usage contract/evaluator; PR #165 stages the P8 + Q5 + P13 integration. All are draft/unmerged or otherwise require current GitHub-state verification before implementation decisions. No provider source is currently promoted to automatic live usage evidence by these artifacts.


## 13. Agent-team workspace and operations website

The earlier agent-team website discussion describes a **Software Agency workspace**, not a second orchestration backend. The detailed product and interaction requirements are in the [Agent-team Workbench product/UX blueprint](software-agency-department-blueprint.md). The UI should make the existing engineering team and lifecycle understandable and operable without owning canonical task, run, knowledge or permission state.

### Product surface

Use a project-centred workspace with these navigable areas:

- **Projects/workspaces:** project brief, current stage, architecture decisions, backlog, delivery health and links to the owning repository.
- **Team and agents:** human owners, role profiles, current assignments, capabilities, availability and anti-jobs. Display configured roles; do not instantiate a fixed number of bots.
- **Skills and standards:** versioned reusable procedures, project conventions, quality gates and policy references, sourced from the existing registries and project configuration.
- **Knowledge:** scoped project/global Brain references with provenance and access checks; show source and freshness rather than copying private knowledge into a dashboard database.
- **Tasks and handoffs:** dependency graph, owner, lease, worktree/branch, status, blockers, retry history, handoff summary and next action.
- **Artifacts and previews:** PRs, diffs, test reports, screenshots, build previews and other access-controlled artifact references.
- **Approvals and verification:** exact pending action, approver, policy reason, required checks, evidence, reviewer findings and final human decision.
- **Activity/workflow view:** live graph of actual task, run, decision, tool, retry, approval and verification events, including loops and failed paths.

### Lifecycle and role composition

The initial agency lifecycle is:

`idea → brief/PRD → architecture → UX/design → task decomposition → implementation → testing/review → delivery → knowledge proposal`

Tailor stages to the task. A documentation fix should not be forced through UX design; a cross-service feature should not skip architecture and interface review.

Use the existing role model: human owner, advisor/architect, coordinator, explorer, implementer, verifier, reviewer and knowledge curator. Domain specialists such as frontend, backend, QA, DevOps and security are capability profiles assigned only when the task needs them. The advisor challenges and reviews; the coordinator manages dependencies; implementers work within explicit file ownership; the verifier records actual check output; the reviewer is independent. No agent self-approves, changes its own scope or publishes an irreversible action.

### UI and runtime boundaries

- Reuse the merged [PR #20 multi-agent orchestration pack](https://github.com/Sohrabnazari/ai/pull/20) for provider-neutral roles, team operating sequence, worktree isolation, benchmark discipline and approval rules.
- Reuse [PR #156's local-first companion and observability specification](ai-native-local-first-companion-and-observability.md) for the local companion, shared dashboard, event envelope, event-derived graph, offline behavior and realtime updates.
- Reuse Engineering OS as the source of task ownership, dependencies, leases, approvals and evidence state; reuse AI Hub as the source of run/session, routing, policy, budget and audit state.
- The website is a read/write client only through authorized owner APIs. Its graph is a projection of recorded events and canonical state, not an independently editable workflow truth.
- Store artifacts in their existing local/Hub artifact stores and expose permission-checked references or previews. Do not duplicate source files or private Brain content into dashboard storage.
- Keep the team baseline usable with the existing supported coding agent and deterministic policy. Personal model providers, Jev, local-model preferences and advanced routing remain opt-in; a team member must not need a personal API key to use the standard workflow.
- Use the existing event/outbox and realtime gateway contracts. Do not add another event ledger, queue, scheduler or websocket service merely for the website.
- Show provenance and freshness for recommendations, model/agent capability, and usage. An attractive status badge must not turn unknown or unverified evidence into a fact.

### Future implementation sequence

1. Audit the AI Hub API, Engineering OS task/lease/approval contracts, Agent Intelligence registry, Brain scope API, artifact storage and the PR #156 event schema. Record which read/write operations already exist.
2. Produce page-level information architecture and role-based access matrix before selecting components or building screens.
3. Define typed UI view models as projections of canonical APIs/events; keep IDs and source references so each displayed state is traceable.
4. Build a read-only project/task/workflow explorer against synthetic event fixtures first, including retries, blocked approvals, failed checks, stale events, offline local runs and missing telemetry.
5. Add authorized mutations only for operations already supported by the owning API (for example, assign, request approval or cancel); bind approvals to the exact action payload and re-check policy server-side.
6. Add artifact previews with access control and redaction; never expose secrets, raw prompts or unrestricted logs by default.
7. Evaluate usability and operational value with engineers and reviewers before adding autonomous controls or more agent roles.

### Acceptance criteria

- [ ] A user can trace a project task from intake through PR and knowledge proposal without switching between disconnected status sources.
- [ ] Agent assignments, ownership leases, handoffs and blockers reflect Engineering OS/Hub state, not browser-local guesses.
- [ ] Workflow nodes and loops are reconstructed from real event IDs and correlation/parent relationships; unsupported telemetry is shown as unavailable.
- [ ] Every artifact, preview, decision and approval links to its canonical source and respects access policy.
- [ ] The UI distinguishes proposed, running, blocked, failed, verified and human-approved states.
- [ ] The baseline works without a personal API key, paid decision provider or remote worker.
- [ ] The UI cannot grant permissions, bypass policy, approve its own action, or merge/deploy without the existing human gate.
- [ ] No duplicate task store, run ledger, agent registry, knowledge store, scheduler or event ledger is introduced.

**Current status:** PR #20 supplies the merged reusable team operating model; PR #156 supplies the proposed local-first dashboard/event architecture. This section makes their relationship to the earlier Software Agency website concept explicit. It is a documentation bridge, not an implemented website or dashboard runtime.


## 14. Event-driven MCP automation: trigger the right capability at the right boundary

The operational specification is now included in [Claude Code event-driven MCP automation](claude-code-event-driven-mcp-automation.md). It extends the existing hook and MCP ownership model; it does not introduce another hook manager, MCP registry, task store, scheduler or acceptance authority.

The key engineering decisions are:

- MCP server configuration makes capabilities available; it does not automatically execute their tools.
- Use PostToolUse for cheap, narrow checks; PostToolBatch to coalesce a parallel tool batch; FileChanged/Hub watcher for external-process edits; and synchronous task acceptance for required verification.
- Discover each server's exact tool names, input schema, version, side effects and timeout behavior before enabling a hook. Never invent MCP tool names or infer behavior from a server label.
- Start with a single idempotent Graphify refresh or Nx impact-analysis action. Coalesce by change-set fingerprint, lock per worktree, exclude generated output, verify artifact freshness and preserve stale/failure status.
- Keep reasoning-oriented tools such as Context7, Ant Design, Playwright and browser diagnostics agent-invoked unless a bounded deterministic operation is demonstrated.
- Record operation reason, tool/version, input fingerprint, duration, result and evidence reference through existing Hub/Engineering OS records.
- Treat hooks as defense-in-depth, not a sandbox. Preserve least privilege, explicit approval for external/destructive actions, and human approval for merge/release/deployment.

### Implementation order

1. Audit current MCP configuration, hook registration, installer merge logic and server versions.
2. Discover actual tool contracts and classify side effects; add them to the existing compatibility/automation registry.
3. Implement tested change-set detection, coalescing, idempotency, locking, timeouts and structured evidence for one derived-artifact operation.
4. Add Nx impact analysis and other triggers only after their exact contracts and project metadata are verified.
5. Connect operation results to existing task acceptance; run a supervised pilot and measure latency, stale-artifact rate, failure rate and developer interruption.

The original standalone draft [PR #166](https://github.com/Sohrabnazari/ai/pull/166) was closed unmerged and its three-file change was not merged. Its guide is consolidated into this documentation branch to avoid leaving a second, stale PR stacked on an older revision of PR #164.


## 15. Herdr: supervised terminal operations, not another orchestrator

The Herdr discussion is captured as an operator guide in [Herdr multi-agent terminal workspace](herdr-multi-agent-terminal-workspace.md). Herdr provides persistent terminal panes, workspaces/tabs, agent-state visibility, mouse/keyboard interaction, SSH attachment and a CLI/socket/plugin surface. It is a replaceable operator surface for existing agents, not a canonical task or policy system.

The recommended composition is:
- Engineering OS and AI Coding Hub continue to own task identity, state, dependencies, assignment, permissions, budgets, verification and acceptance.
- The advisor and coordinator continue to own design, decomposition and task scheduling under the existing role contracts.
- Workspace Manager creates a distinct worktree per implementation task and enforces `owner_files`.
- Herdr presents the sessions and allows the operator to inspect agent panes, logs and blockers.
- Independent verification and human approval remain mandatory.

The operator guide records the specific project constraints: one writer per file, mandatory worktree guard, no permission bypass, company-managed machines only for company repositories, and no agent commits or pushes. It also distinguishes Herdr's observed terminal status from task completion evidence and explains why a blocked/idle/unknown pane must be inspected rather than treated as an authorization decision.

The Herdr skill is intentionally not vendored: it remains an optional personal/global agent skill. Plugins are treated as executable user-level code, reviewed and pinned before use. No custom plugin, runtime adapter, installer or Herdr configuration is implemented by this documentation update.

**Adoption state:** documentation only. H1–H6 in the Herdr guide remain planned until a supervised company-machine pilot records exact version, commands, results and acceptance evidence.


## 16. AI workflow automation and agent-team patterns

The November 28–29 discussions on AI automation, Dify use cases, AIDA integration, agent frameworks and Personal Visibility agency design converge on one composition rule: **Engineering OS owns work; Agent Intelligence defines roles; AI Coding Hub coordinates execution; Dify runs optional bounded workflows; coding runtimes execute approved tasks; hooks provide fast feedback; independent verification determines acceptance.**

Use [AI-Native Automation and Agent-Team Patterns](ai-native-automation-and-agent-team-patterns.md) as the implementation guide. It specifies the mechanism-selection matrix, Dify boundaries, agent-team design, event-driven hook use, safety requirements, implementation order and acceptance checklist.

### Existing artifacts to reuse

- **Dify:** merged PRs #39 and #67 provide the optional workflow architecture, pack, registry, four deterministic DSL prototypes and validator. They do not prove a Dify service has been deployed or the DSL imported into a target instance.
- **AIDA / Agent Intelligence:** merged PR #48 provides reusable specialist roles and delegated workflow contracts. Preserve role mission, anti-jobs, permissions, context, handoff and verification; do not clone a vendor-specific bot catalogue.
- **Personal Visibility:** merged PRs #40 and #54 provide domain-specific roles, workflows, schemas, templates and approval policies. Treat the agency as a capability pack over shared platform services, not a new platform plane.
- **Framework evaluation:** keep Hermes and other candidate frameworks as replaceable runtime adapters. Compare them on equivalent golden tasks, quality, rework, lead time, cost, conflicts and security.
- **Lifecycle automation:** use hooks for cheap event-scoped feedback and the Hub/Engineering OS verifier for authoritative task acceptance. Discover actual hook payloads and MCP schemas before enabling handlers.

### Implementation-agent decision

Before creating a branch, inspect the canonical pack, registry, schema, roadmap and current PR state. Implement only a missing vertical slice. Start with a read-only or synthetic workflow, retain existing state owners, and require owner approval for broader permissions, live accounts, paid API use, publication or deployment. The companion guide is prescriptive about boundaries; the linked architecture and runtime contracts remain authoritative if details conflict.


## 17. Software Agency department workflow

The Software Agency OS discussion is now specified as a reusable department profile in [Software Agency Department Blueprint](software-agency-department-blueprint.md). It composes existing Brain, Engineering OS, Agent Intelligence, Hub, worker and companion contracts into a gated lifecycle: lead intake → qualification → discovery → solution/estimate → human-approved proposal → kickoff → requirements/architecture → delivery → independent QA/security → human-approved release → handover/support → reviewed learning.

This is a domain workflow, not a new platform. The blueprint defines stage inputs/outputs and decision owners, specialist role profiles and anti-jobs, canonical artifacts, client-data boundaries, external-communication approvals, operator UI navigation, outcome metrics, a seven-phase implementation sequence and acceptance tests. It requires a thin synthetic vertical slice before building a dashboard or piloting with a client.

The Personal Visibility OS conversation is explicitly kept outside the agency domain. It may reuse generic BrainSystem capabilities, but identity, career, relationships, social accounts and publishing permissions require a separate scope and product boundary. Do not add personal-data schemas or product-specific folders to this generic repository.


## 15. Software Agency OS and stage-gated multi-agent SDLC

The detailed design is in [Software Agency OS and Multi-Agent SDLC](software-agency-os-and-multi-agent-sdlc.md). It consolidates the earlier YouTube-Agency, Cowork Forge, MetaGPT, cto-agent-team, TAKT and Agency Swarm research without adopting a second framework.

The document adds the missing implementation-level synthesis:
- Provider-neutral agency roles, responsibilities and anti-jobs, including product, architecture, project coordination, research, UX/UI, frontend, backend, QA, independent review, release and knowledge curation.
- The nine-stage lifecycle: discovery/intake, product definition, research/architecture, UX/UI, planning/task DAG, implementation, testing/independent review, delivery and knowledge compounding.
- Versioned stage/task contracts, exit gates, bounded parallelism, isolated worktrees, retry/cancellation and evidence requirements.
- Framework comparison criteria focused on state ownership, durable execution, DAGs, worktree isolation, provider neutrality, security, artifacts, observability, evaluation and operating cost.
- The Software Agency human-facing workspace: project overview, team, workflow graph, tasks, design artifacts, previews, test/review evidence, approvals and scoped knowledge.
- Optional local/cloud worker profiles, preserving the previously documented Claude-led local Qwen3 32B Q4 / OpenCode / Ollama-or-llama.cpp experiment as a benchmark candidate—not a required dependency. The €3,500 budget and single-model concurrency assumption are recorded as exploration constraints, not procurement approval or performance evidence.

### Ownership and implementation boundaries

- Engineering OS remains authoritative for task state, dependencies, ownership, leases and approvals.
- AI Coding Hub remains authoritative for runs, routing, policy, budgets, retries, usage and audit.
- Agent Intelligence remains authoritative for role profiles, context and evaluation.
- Brain systems remain authoritative for scoped knowledge and provenance.
- Workspace Manager and worker runtime remain responsible for isolated execution.
- The website is a read/write client over authorized APIs and a projection of canonical events; it is not a new workflow engine or state store.
- The existing [Supervised Local Agent Execution Worker](supervised-local-agent-execution-worker.md) remains the local execution contract.
- Existing D1–D7 adoption and platform milestone registries remain the only progress authorities; this addendum creates no new phase counter.

**Status:** documentation only. The agency dashboard, nine-stage automation and framework adapters are not claimed to be implemented. The future implementation agent must re-audit the default branch and all open/stacked PRs before starting runtime work.
