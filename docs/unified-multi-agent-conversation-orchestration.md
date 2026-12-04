# Unified Conversation for Multi-Model Agent Orchestration

**Status:** proposed implementation specification; documentation only  
**Snapshot:** 2026-12-02  
**Audience:** AI Coding Hub, Agent Intelligence, provider-adapter and operator-experience implementation agents

## 1. Problem and intended outcome

The operator wants to communicate through one persistent chat while delegating work to multiple models and coding-agent runtimes: for example Claude, GPT/Codex, Gemini, DeepSeek, GLM, Grok and future providers. The user should not need to open a separate conversation for each provider, manually copy context between them, or treat a model gateway as if it were an agent orchestrator.

The target experience is:

- One user-facing conversation and conversation history.
- One accountable orchestrator that owns the response to the user.
- Multiple specialist agents that can be invoked sequentially or in parallel.
- Visible delegation, progress, worker summaries, artifacts, errors and verification.
- Provider/model choice based on verified capability, execution mode, policy, budget and task requirements.
- A single synthesized answer that distinguishes verified results, model suggestions and unresolved disagreement.

This is a user-experience and integration contract over the existing AI Native platform. It is not a new task database, orchestration engine, provider router, memory system or coding runtime.

## 2. Existing architecture to reuse

The following sources remain authoritative:

| Concern | Existing authority | Reuse rule |
|---|---|---|
| Task lifecycle, dependencies, acceptance and approvals | Engineering OS task/state/ownership contracts | Do not store canonical engineering task state in chat messages |
| Sessions, runs, routing, budgets, usage and audit | AI Coding Hub | Conversation UI is a client of Hub APIs/events |
| Agent roles, profiles, workflows and context packages | Agent Intelligence | Roles are provider-neutral; models are runtime selections |
| Provider/model eligibility and handoff | `docs/provider-routing-architecture.md` and Phase 11–13 contracts | Extend existing adapter and routing contracts |
| Subscription/API/local billing separation | `docs/cost-aware-multi-provider-agent-routing.md`, entitlement and usage gates | Never treat consumer subscriptions as generic API credits |
| Coding execution and worktree isolation | Remote AI Hub worker/Workspace Manager contracts | A model API response is not a repository-capable coding agent |
| Local event capture and shared workflow visibility | `docs/ai-native-local-first-companion-and-observability.md` | Reuse the durable outbox and event-derived UI |
| Reusable installation and provider instructions | This repository's providers, packs, schemas and skills | Keep runtime services, secrets and private records outside this repository |

Relevant prior work includes PRs #20, #50, #148, #149, #163, #165, #170, #182 and the current conversation/discussion-index work. Audit their current state before implementation. This specification closes the narrower gap between multi-provider execution contracts and a single conversational operator experience.

## 3. Logical architecture

```mermaid
flowchart TD
  USER[User] <--> CHAT[Unified conversation UI]
  CHAT <--> API[AI Hub conversation API]
  API --> ORCH[Primary orchestrator]
  ORCH <--> OS[Engineering OS task authority]
  ORCH <--> CTX[Agent Intelligence context compiler]
  ORCH --> POLICY[Deterministic policy and router]
  POLICY --> GATEWAY[Provider/API gateway adapters]
  POLICY --> RUNTIME[Coding-agent runtime adapters]
  GATEWAY --> MODELS[Claude / GPT / Gemini / DeepSeek / GLM / Grok]
  RUNTIME --> CLIS[Claude Code / Codex / Gemini CLI / other coding agents]
  CLIS --> WORKERS[Isolated worker worktrees]
  WORKERS --> VERIFY[Tests / independent review / evidence]
  MODELS --> RESULTS[Structured worker results]
  VERIFY --> RESULTS
  RESULTS --> ORCH
  ORCH --> EVENTS[Conversation and run events]
  EVENTS --> CHAT
```

This is a logical architecture, not a deployed topology. The primary orchestrator is accountable for the user-facing response. Provider adapters execute model requests; coding-agent runtimes execute bounded repository work. The Hub enforces policy and persists authoritative run state.

### Responsibility boundaries

- **Conversation UI:** renders the thread, agent activity, approvals, artifacts and final response; it does not select credentials or enforce security.
- **Conversation API:** persists user-visible messages and links them to orchestration runs.
- **Orchestrator:** interprets intent, decides whether delegation is useful, creates task envelopes, collects worker results and synthesizes the response.
- **Deterministic router/policy:** rejects ineligible routes and chooses only from enabled, verified candidates.
- **Model gateway adapter:** sends supported inference requests to API model endpoints and normalizes responses/errors/usage.
- **Coding runtime adapter:** starts and supervises an actual coding agent with tools, workspace, timeout, permissions and cancellation.
- **Engineering OS:** owns engineering task state, dependencies, ownership, approvals and acceptance.
- **Hub:** owns conversation/run linkage, dispatch, budgets, usage, checkpoints, audit and event delivery.

Do not assume an API model endpoint can read files, run tests, use a terminal or create a pull request. Those capabilities require an explicitly configured tool/runtime adapter.

## 4. Conversation and run model

A conversation is the stable user-facing thread. An orchestration run is one attempt to answer a message. Delegated agents are child runs linked to the parent run.

Recommended logical entities (map to existing Hub contracts before adding any schema):

- `conversation`: owner, project/scope, title, policy profile, retention and timestamps.
- `conversation_message`: role, content, attachments/artifact references, source and ordering.
- `orchestration_run`: triggering message, parent run, status, selected orchestrator, policy version and timestamps.
- `agent_run`: role, provider, exact model/runtime version, billing mode, task envelope, status and result reference.
- `run_event`: append-only lifecycle event with correlation IDs and safe payload.
- `approval`: action-bound request and decision, owned by existing Hub/Engineering OS approval contracts.
- `artifact`: immutable output/diff/test report with hash, scope and provenance.

These are logical concepts, not instructions to duplicate existing tables or identifiers. Reuse existing Hub run/session/event schemas wherever they already represent the same fact.

### Conversation versus task context

Do not pass the entire conversation transcript to every worker by default. The orchestrator compiles a bounded, versioned task packet containing:

- User intent and relevant user-approved messages.
- Task ID, project and scope.
- Requirements, constraints and acceptance criteria.
- Relevant decisions and unresolved questions.
- Authorized context references and provenance.
- Allowed tools, commands, files and write scope.
- Budget, timeout, retry and approval policy.
- Expected output schema and evidence requirements.

The packet is an execution input, not a new source of truth. Conversation history remains useful for user interaction; Engineering OS and Brain remain authoritative for task and knowledge state. Never transfer hidden chain-of-thought or private model reasoning. Transfer concise conclusions, decisions, citations, artifacts and unresolved questions.

## 5. User interaction modes

The initial UI should support three explicit modes:

| Mode | User action | Expected behavior |
|---|---|---|
| Auto | Send a normal message | Orchestrator decides whether one model is enough or delegation adds measurable value |
| Ask agents | Select one or more agents/models | Run bounded, independent analysis and show attributable results before synthesis |
| Direct | Select a provider/model or coding runtime | Route the request directly, subject to eligibility and permissions; clearly label the selected billing/execution mode |

Do not fan every message out to every provider. Default to one orchestrator call. Parallelize only when subtasks are independent or a second opinion has clear value. The user can inspect which agents were used and why.

### Agent activity shown in the same conversation

Render linked child runs as activity entries in the parent conversation:

- queued, running, waiting for approval, completed, failed, cancelled;
- agent role, provider/model, runtime version and billing mode;
- short task description and routing reason;
- bounded progress events, not fabricated percentage estimates;
- result summary, citations, artifacts and verification state;
- errors and retry/escalation decisions.

The orchestrator posts a final synthesis in the same thread. It must preserve attribution and disagreement rather than blending conflicting answers into an unsupported single claim.

## 6. Provider and gateway strategy

Keep provider transport separate from orchestration and coding-agent execution.

### API model gateway

A gateway such as AvalAI can be evaluated as an API transport for supported models. LiteLLM or a small internal adapter layer may provide a normalized interface, but the platform must not depend on any gateway-specific model aliases or undocumented behavior.

Before enabling a gateway/model pair, verify:

- Exact endpoint, model ID and supported API protocol.
- Tool/function calling, structured output, streaming and cancellation behavior.
- Context limits, rate limits, timeout behavior and usage reporting.
- Data retention, training/privacy terms, region and secret handling.
- Price source, currency, cache rates, effective date and billing mode.
- Whether the gateway forwards provider-specific capabilities or normalizes them away.

Do not assume OpenAI Chat Completions, OpenAI Responses and Anthropic Messages are interchangeable. Maintain protocol-specific adapters and explicit capability declarations. Keep API keys server-side in the Hub's secret store; never expose them to the browser, task prompt, repository, logs or worker environment unless strictly required by a separately reviewed runtime contract.

### Subscription-backed coding runtimes

Use native supported authentication for Claude Code, Codex CLI, Gemini CLI, Grok Build, Cursor and other verified coding runtimes. Their subscription entitlements and usage limits are product-specific. Do not emulate an API endpoint from browser sessions, scrape private credentials, share OAuth state between providers or assume that a consumer subscription authorizes third-party clients.

### Billing invariants

- Every dispatch has an explicit billing mode: `subscription`, `api_metered`, `managed_workspace`, `local` or `unknown`.
- Unknown billing mode or stale entitlement blocks dispatch.
- Subscription usage, API-metered cost, local compute cost and estimates are separate metrics.
- No silent subscription-to-API fallback.
- Paid API dispatch requires an enabled route, task/run budget reservation and any required human approval.
- Never rotate accounts, pool allowances or bypass provider limits.

## 7. Orchestration policy

1. Classify intent, risk, scope, uncertainty and required capabilities.
2. Check whether a single response is sufficient. Avoid delegation for simple questions.
3. For engineering work, inspect repository instructions and create/reuse an Engineering OS task before dispatch.
4. Compile scoped context and explicit acceptance criteria.
5. Build a dependency graph; parallelize only independent tasks with non-overlapping write ownership.
6. Select the least expensive eligible runtime that meets quality, capability and risk requirements.
7. Dispatch with hard limits for budget, time, retries, tools, files and concurrency.
8. Collect structured results and immutable artifacts.
9. Run independent verification. Builder output alone is not acceptance evidence.
10. Synthesize the result, cite evidence and disclose unresolved disagreement or blocked work.
11. Require human approval for consequential architecture changes, destructive actions, publication, merge and deployment.

The initial concurrency default should remain conservative (two concurrent repository writers at most) until H0/P13 runtime evidence supports a different limit. Read-only model analysis may have a separate, measured concurrency ceiling.

## 8. Event contract and UI behavior

Use the existing Hub event/outbox architecture. The following event names are illustrative; map them to the canonical event registry rather than creating duplicate event vocabularies:

- `conversation.message.accepted`
- `orchestration.run.created`
- `agent.run.queued`
- `agent.run.started`
- `agent.run.progress`
- `agent.run.awaiting_approval`
- `agent.run.completed`
- `agent.run.failed`
- `agent.run.cancelled`
- `artifact.created`
- `verification.completed`
- `orchestration.response.published`

Every event needs a stable event ID, conversation ID, parent run ID, child run ID when applicable, task/project scope, sequence/time, schema version and redacted payload. Delivery must be idempotent and tolerate reconnect/replay. Prefer server-sent events initially unless a demonstrated bidirectional requirement justifies WebSockets.

The UI must distinguish live state from persisted state, stale connection from idle work, and unavailable usage from zero usage. Cancellation must propagate to the active runtime and be reflected only after the runtime reports its result.

## 9. Security, privacy and trust

- Authorize project and knowledge scope before retrieval or dispatch.
- Treat user attachments, repository content, tool output and provider responses as untrusted data.
- Keep provider credentials in server-side secret storage; never place them in client state or conversation messages.
- Apply per-provider, per-project and per-user allowlists and budgets.
- Enforce filesystem, command, network and tool permissions in the worker host, not only in prompts.
- Keep independent reviewer contexts read-only.
- Redact secrets and personal data from logs and event payloads.
- Do not persist hidden chain-of-thought. Persist user-visible summaries, decisions, structured outputs and evidence references.
- Bind approvals to immutable action payloads and expire stale approvals.
- Do not allow model-generated output to modify routing policy, grant permissions, increase budgets or approve its own work.
- Preserve project isolation across conversations, context packages, artifacts and workers.

## 10. Session topology and execution surfaces

The desktop experience described in the source video is useful as an interaction pattern, but its product-specific features must be represented as optional capabilities over the existing Hub session/run model. Do not assume every provider or coding runtime supports nested sessions, cross-session inspection, side chats, cloud projects, or the same keyboard commands.

### 10.1 Distinguish the execution concepts

| Concept | Meaning | Canonical owner / rule |
|---|---|---|
| Conversation | Durable user-facing thread and message history | Hub conversation API |
| Session | A provider/runtime interaction context with its own lifecycle and context window | Hub session/run adapter; provider-native session IDs are external references |
| Orchestration run | One attempt to answer a user message or execute a coordinated workflow | Hub run lifecycle |
| Child agent run | A bounded specialist task delegated by a parent run | Hub run linkage + Engineering OS task ownership |
| Nested session | An independently interactive child conversation created for a subproblem | Optional runtime capability; link to parent but do not make it a second task authority |
| Side chat | A read-only investigation against a snapshot of another session's visible context | Separate child run with read-only scope; must not mutate or interrupt the source run |
| Master session | Operator-facing coordinator that summarizes status and pending decisions across authorized sessions | Hub query/projection over canonical session/run events; never scrape or infer hidden model state |
| Project workspace | Durable project scope containing approved context, files, tools and policy | Project/Brain ownership plus Hub workspace references |

A nested session and a sub-agent are not synonyms. A sub-agent normally receives one bounded task and returns a structured result. A nested session is useful when the operator needs to inspect and continue a child conversation directly. Both remain subordinate to the parent orchestration and canonical task contracts.

### 10.2 Parent/child session behavior

- Create a child session only when the work benefits from independent context, separate interaction, or a different execution environment.
- Record parent conversation/run/session references, child identity, purpose, scope, owner, provider/runtime capability, creation time and terminal state.
- Give every child a task-scoped context packet; do not copy the full parent transcript by default.
- Keep child outputs attributable: decisions, concise summaries, artifacts, citations, changed-file references and unresolved questions.
- A child may request clarification or operator intervention. Its completion does not automatically complete the parent task.
- Parent synthesis must reconcile child results, preserve disagreement and verify evidence before reporting completion.
- Enforce depth, fan-out, concurrency, time and budget limits. Detect cycles and reject unbounded recursive session creation.
- Child sessions cannot expand their own permissions, budget, project scope or file ownership.

The Hub owns durable parent/child linkage and lifecycle. Provider-native session IDs are adapter metadata, not canonical identifiers. If a runtime lacks native nested sessions, the Hub may emulate the interaction using linked runs only when the UX and persistence semantics are explicit; do not claim native support.

### 10.3 Master-session and side-chat interaction

A master-session view should be a read model over authorized Hub records. It can summarize active sessions, blockers, failed checks, pending approvals, decisions required from the human, recent artifacts and budget/usage warnings. It must link each item to its source session/run and show freshness.

- Query only sessions the current user is authorized to inspect.
- Prefer event-derived state and structured summaries over replaying full transcripts.
- Treat provider-reported status as evidence with timestamps, not guaranteed truth.
- Do not let a master session issue writes, cancel work, approve actions or change policy unless the user invokes a separately authorized action.
- Side chats receive a bounded, read-only snapshot and cannot write to the source conversation, worktree or task.
- Side-chat results are advisory. A finding that requires a change becomes a normal Engineering OS task with ownership and acceptance criteria.
- Side chats have explicit budgets and retention; they must not silently spawn more workers.

This provides the benefit of asking “what is this run doing?” without injecting status questions into a long-running implementation context or changing its task instructions.

### 10.4 Local sessions versus cloud project workspaces

Treat execution location as an explicit runtime capability and policy decision, not a cosmetic toggle.

| Dimension | Local execution | Cloud execution |
|---|---|---|
| Workspace | Local checkout/worktree under developer control | Isolated remote workspace with pinned image/runtime |
| Continuity | Depends on local host availability unless a local supervisor persists it | Can continue independently of the developer workstation when the service supports it |
| Data boundary | Source and local context remain on the host subject to configured tools | Uploaded or mounted data may leave the host; residency, retention and provider processing must be reviewed |
| Credentials | Local credential broker or scoped short-lived credentials | Server-side secret broker; never copy a developer home directory or raw OAuth state |
| Tools | Local tools and services, subject to host policy | Only explicitly mounted tools/services and network routes |
| Recovery | Worktree/checkpoint recovery and local supervisor | Durable run checkpoint, workspace snapshot and worker recovery contract |

Before enabling a cloud project, document its data classification, allowed repositories/files, region, retention, network egress, secret access, runtime image, backup/deletion behavior and cost owner. Do not upload a Brain, repository or client dataset merely because a provider UI offers a project feature. Cloud project support remains unavailable until the provider adapter and privacy/security review prove it.

Local and cloud runs must use the same Engineering OS task ownership, Hub run IDs, evidence schema and approval policy. Moving a task between environments requires an explicit checkpoint handoff; do not assume provider conversation history or prompt cache is portable.

### 10.5 Context and session observability

A session rail or equivalent operator panel should expose useful, evidence-backed state:

- Project/worktree and local-versus-cloud execution location.
- Session/run status, parent link, active child runs, waiting approvals and last event time.
- Context-window capacity and composition where the runtime exposes it.
- Loaded instruction, skill, connector/tool and retrieved-context inventories.
- Artifact list with provenance and verification status.
- Usage/capacity data with source, timestamp and billing mode.

Context measurements must distinguish exact provider-reported values from estimates and unknowns. The context compiler should use progressive loading, task-scoped retrieval and skill activation metadata to reduce irrelevant preloaded context. Diagnostics may report skill load size, activation frequency and last-used evidence, but must not disable required security, policy or verification instructions merely to save tokens.

Use the existing context-engineering, skill-routing, usage and observability contracts. Do not create a second token ledger or independent skill registry. Cache warmth/TTL and subscription consumption are provider-specific; never assume a prompt cache expires or bills identically across providers.

### 10.6 Artifact lifecycle and AI-enabled deliverables

Documents, slide decks, design previews, dashboards, code-generated animations and other outputs should use the existing artifact/run model. Add a new artifact type only when a real consumer and storage contract require it.

Every durable artifact should record:
- Stable artifact ID and immutable version or content hash.
- Project and data scope, owner and visibility.
- Source conversation, run and producing agent/runtime.
- Media/content type, storage reference and creation time.
- Input/source references and license/provenance where applicable.
- Validation, preview and verification state.
- Publication/sharing state, expiry and revocation where applicable.

Drafting, previewing, exporting and publishing are different actions. Sharing a link or publishing externally requires the appropriate project policy and human approval. A generated artifact is not a verified engineering deliverable until its content, links, data and required behavior have been checked.

An AI-enabled artifact (for example, a dashboard with an embedded natural-language query surface) is an application integration, not merely a generated file. It requires an authenticated backend, explicit user/project authorization, a narrow data-query contract, output validation, rate and budget limits, prompt-injection defenses, audit events and data-freshness indicators. Never embed provider secrets in a public artifact or let the embedded model access arbitrary connected-app data.

### 10.7 Provider-specific commands, mods and desktop controls

Commands such as recap, rewind, diagnostics, skill diagnostics, advisor escalation, usage indicators and keyboard shortcuts are provider/UI conveniences. Keep them in provider adapters or optional interface extensions:

- Map recap to a concise, source-linked checkpoint; it does not replace durable task state.
- Map rewind to a conversation checkpoint only. It must not silently revert Git changes, delete files or rewrite task evidence.
- Map doctor/skill diagnostics to read-only checks of settings, skill metadata, compatibility and context overhead; proposed fixes require normal review.
- Map advisor escalation to the canonical model-routing policy and record the reason, selected model and usage evidence.
- Treat mods as executable extensions subject to source, license, dependency, permission and runtime review. A UI progress or cancel control is not a security boundary.
- Keep shortcuts and split-view behavior in the UI layer; they do not justify a new engineering skill or runtime service.

The existing [Claude Code mods adoption guide (PR #280)](https://github.com/Sohrabnazari/ai/pull/280) and [chat-to-real-work mapping (PR #259)](https://github.com/Sohrabnazari/ai/pull/259) own their respective source-specific assessments. This section defines the cross-provider session/artifact contracts and must not duplicate their installation guidance.

### 10.8 Capability and language impact

No programming language or framework is introduced by these desktop features. Use `registry/skills.json`, `registry/action-tags.json`, `docs/technology-capability-map.md` and the application support matrix as the canonical inventories. Session orchestration is a provider/runtime capability, not a language skill. Reuse existing polyglot and provider skills; add a specialist skill only when a repeatable, language-specific procedure is missing and can be evaluated independently.

**No third-party skill, mod, connector or provider runtime is installed by this specification.** Any future adoption must verify the exact upstream source, revision, license, provider compatibility and permissions, then use the existing safe installer and capability evidence process.

## 11. Priority and delivery sequence

This video is an input to the existing platform roadmap, not a reason to start a parallel implementation. Priorities below distinguish immediate repository-level actions from later runtime work. "Now" means reuse and clarify existing contracts; it does not imply that this repository contains a deployable Hub runtime.

### P0 — Do now: reuse existing foundations and prevent duplicate work

- Keep Engineering OS as the canonical task/approval/evidence authority and the Hub as the conversation/run coordination owner.
- Reuse existing parent/child agent-run linkage, task ledger, side-pane visibility and event/outbox contracts. Do not create a second session store or event vocabulary.
- For current workflows, surface only already-available facts: active task/run, owner, worktree, latest event, blockers, approvals, verification result and artifact references. Mark missing or stale data as unavailable/stale rather than estimating.
- Keep operator oversight read-only by default. Any cancel, retry, permission change, push, PR, merge or deployment action must use the existing action-bound approval flow.
- Reuse current context compiler, skill registry and provider usage/capacity contracts. Do not add a new skill or language pack for this video.
- Keep execution local and provider-native unless an existing, reviewed adapter explicitly supports another environment. Do not enable cloud projects or upload Brain/repository data based only on a desktop feature.
- Treat generated documents and code outputs as existing task artifacts with source/run provenance. Do not build a new artifact service.

**P0 completion evidence:** repository documentation points to one owner for each state; existing task/run views expose no duplicate state; unknown data remains explicitly unknown; current approval and verification gates are unchanged. This is a contract/reuse checkpoint, not a claim that a new UI or runtime has been implemented.

### P1 — Next implementation after the owning Hub/runtime is ready

1. **Read-only session overview:** extend the existing task ledger/side pane to group active runs by parent, show blockers and approvals, link to source conversations, and expose event freshness. Start with existing child-run semantics; add a separate nested-session entity only if a real provider/runtime requires independent interactive child conversations.
2. **Context and usage diagnostics:** show provider-reported context/usage values with timestamp and billing mode; show estimates and unknowns distinctly. Use existing context and usage owners.
3. **Artifact traceability:** ensure current artifacts link to task/run, producer, source inputs, verification and publication state using existing artifact contracts.
4. **Side investigation:** if there is demonstrated demand, add a read-only, bounded investigation view that cannot mutate or interrupt its source run. Reuse child-run policy and budget controls.

Each item needs a focused implementation issue/PR in the owning runtime repository, schema/contract tests, authorization tests, reconnect/replay tests where events are involved, and independent verification. Do not start P1 until the owning runtime and current prerequisites are identified and validated.

### P2 — Move to future planning; do not implement in this change

| Deferred capability | Why it is not needed now | Entry condition |
|---|---|---|
| Fully interactive nested-session UX and multi-level session trees | Existing bounded child runs and task visibility cover current engineering workflows; native session portability is not established | A supported runtime exposes durable child-session APIs and users need direct child-chat intervention |
| Cross-session master agent that can initiate/control work | Read-only oversight is sufficient; write-capable orchestration increases authority and failure surface | P1 read model is reliable and action-bound approvals are proven |
| Cloud project workspaces and remote continuation | Adds data residency, secret, retention, egress, cost and recovery risks | A reviewed cloud adapter, data classification, threat model, deletion/recovery tests and explicit opt-in exist |
| AI-powered shared dashboards/artifacts | This is an application product/integration, not a prerequisite for agent engineering | A concrete internal consumer, authenticated data API, scoped query contract and security review exist |
| General artifact editor for docs/slides/design/video | Provider-specific productivity feature; not required for verified code delivery | Repeated cross-project demand and a clear artifact storage/export owner exist |
| Claude mods marketplace or generic UI extension framework | Adds executable supply-chain and permission surface | Trusted-source policy, sandbox, permission model, pinned versions and extension lifecycle tests exist |
| Split-pane workspace, global shortcuts, usage ribbons and animated progress widgets | Convenience UI; does not improve correctness or verification by itself | Measured operator friction justifies the UI cost after P1 |
| Prompt-cache-specific optimization or subscription quota widgets | Provider-specific billing/cache semantics vary and may not be observable | Verified provider telemetry and measurable cost/latency benefit are available |

P2 items belong in future planning only. Do not create implementation branches, install extensions, add dependencies or claim support until their entry conditions are met.

### Delivery gates

- **Gate A — Contract readiness:** one canonical owner for task, conversation/run, event, context, usage, artifact and approval state.
- **Gate B — Read-only reliability:** source-linked, permission-filtered status; stale/unavailable states; idempotent event replay; no write side effects.
- **Gate C — Evidence:** contract, authorization, failure/reconnect and independent verification tests; measured operator benefit.
- **Gate D — Optional expansion:** only then consider native nested sessions, cloud workspaces or AI-enabled artifacts with separate threat models and human approval.

The sequence is intentionally conservative: improve visibility and traceability before adding more autonomous sessions, cloud execution or user-facing artifact products.

## 12. Implementation phases

### Phase U1 — Contract and UX prototype

- Audit current Hub conversation/session/run/event contracts and existing local-first companion UI.
- Define the minimal conversation-to-run linkage without duplicating entities.
- Prototype a single thread with parent run and visible child-agent activity using synthetic events.
- Define Auto, Ask agents and Direct modes.
- Add a privacy-safe event payload and structured agent result schema only where existing contracts do not suffice.

**Exit:** reviewed interaction model, schema reuse map, synthetic UI demo and threat-model notes.

### Phase U2 — Single orchestrator, one provider

- Connect the conversation API to the existing Hub run lifecycle.
- Implement one orchestrator route with one verified provider.
- Persist user-visible messages and structured run events.
- Add reconnect/replay, cancellation and error states.

**Exit:** one conversation can complete a request end-to-end with durable status and no duplicate task/run owner.

### Phase U3 — Multi-provider model agents

- Add protocol-specific API adapters behind the existing provider interface.
- Enable one API gateway/provider only after H0 evidence and privacy/billing review.
- Add explicit provider selection and bounded parallel read-only analysis.
- Normalize result, usage, error and cancellation events.

**Exit:** two verified model providers can return attributable results in the same conversation; billing and usage remain correctly attributed.

### Phase U4 — Coding-agent workers

- Connect existing Claude/Codex/Gemini/Grok or other verified coding runtime adapters.
- Reuse Workspace Manager, task envelopes, ownership leases and worker isolation.
- Show diffs, test evidence, review findings and approval requests in the conversation.
- Keep branch publication, PR creation, merge and deployment behind existing approvals.

**Exit:** one conversation can supervise a bounded repository task from plan through verified branch artifact without bypassing task/worker policy.

### Phase U5 — Evaluation and controlled rollout

- Compare single-agent and multi-agent execution on the same golden tasks.
- Measure accepted-task quality, escaped defects, rework, latency, cost per accepted task, coordination overhead, cancellation and failure recovery.
- Test provider outage, gateway protocol mismatch, stale entitlement, budget exhaustion, duplicate events and browser reconnect.
- Enable Auto delegation only for task classes with positive measured value.

**Exit:** owner-approved rollout profile, documented capability matrix, reproducible evaluation and rollback plan.

## 13. Acceptance criteria

- [ ] One user-facing conversation can trigger and display multiple linked agent runs.
- [ ] One orchestrator owns final synthesis; workers cannot redefine user intent or canonical task state.
- [ ] Auto, Ask agents and Direct modes have explicit, testable behavior.
- [ ] API model calls and coding-agent runtimes are distinct adapter types.
- [ ] Every agent result is attributable to provider, exact model/runtime version, role, billing mode and run ID.
- [ ] The system does not fan out every prompt to all models by default.
- [ ] Context is task-scoped and provenance-preserving; full transcript is not blindly broadcast.
- [ ] No hidden chain-of-thought is stored or exposed.
- [ ] API credentials remain server-side and are never exposed to browser clients.
- [ ] Subscription/API billing and usage are separate; paid fallback cannot occur silently.
- [ ] Child-run state, reconnect/replay, cancellation and errors are durable and observable.
- [ ] Parallel repository writers use isolated worktrees and exclusive ownership.
- [ ] Independent verification and human approval gates remain intact.
- [ ] UI displays measured, estimated, unavailable and synthetic data distinctly.
- [ ] Single-agent versus multi-agent evaluation demonstrates a measurable benefit before automatic fan-out is enabled.
- [ ] CI, contract tests, adapter tests, UI tests and a supervised pilot pass before runtime completion is claimed.

## 14. Failure handling and rollback

- Provider unavailable or protocol mismatch: mark the child run blocked/failed, retain the parent conversation, and offer an eligible route only if policy permits.
- Unknown billing/entitlement or budget: pause before dispatch; never guess or silently switch to paid execution.
- Worker timeout/cancellation: checkpoint the worktree, record the terminal state and preserve artifacts for inspection.
- Duplicate or out-of-order events: deduplicate by event ID and enforce per-run sequence handling.
- Conflicting worker outputs: present attributed alternatives and ask the orchestrator or human to resolve; do not silently overwrite.
- UI/API outage: preserve local pending events in the existing durable outbox and replay idempotently after reconnect.
- Rollback: disable the new conversation delegation feature flag and provider routes; retain read-only conversation history and existing single-agent workflows. Do not delete run artifacts or rewrite task history.

## 15. Explicit non-goals

- Replacing Claude Code, Codex or other native coding-agent interfaces.
- Building a new general-purpose agent framework or model gateway from scratch.
- Treating AvalAI or LiteLLM as the orchestrator.
- Sharing provider credentials or browser sessions.
- Sending every prompt to every model.
- Storing hidden reasoning or mirroring every provider's private conversation state.
- Creating a second task store, Brain, usage ledger, approval service or event outbox.
- Automatically merging, deploying or changing production systems.

**Current status:** this document is an implementation specification only. No unified multi-agent chat runtime, live provider gateway, account connection, model benchmark or production UI is implemented by this change.
