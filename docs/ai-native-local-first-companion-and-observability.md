# AI Native Local-First Developer Companion and Workflow Observability

**Status:** Proposed architecture and implementation specification  
**Audience:** Future implementation agents, platform maintainers, developer-experience owners  
**Scope:** Team-default local agent integration, optional personal capabilities, shared AI Hub visibility, and event-derived real-time workflow visualization  
**Repository boundary:** This document defines reusable contracts and runtime requirements. It does not implement or deploy the companion or AI Hub runtime.

## 1. Executive decision

Adopt a **hybrid, local-first architecture**:

- Coding agents execute on the developer's machine by default, using their existing supported subscription or local authentication.
- A lightweight local companion integrates supported agents with the team's standard workflow, captures structured lifecycle events, and buffers events durably.
- The central AI Coding Hub remains the shared coordination, policy, task/run, audit, and observability service.
- A shared web UI visualizes actual recorded workflow events, decisions, loops, retries, approvals, verification, and outcomes in near real time.
- Personal API providers and decision engines (including AvalAI Jev) are opt-in capabilities. Their absence must not reduce the usefulness of the team baseline.
- Remote isolated workers remain a separate execution mode for tasks that require managed remote compute. They are not a prerequisite for local development.

The local companion is an integration/runtime adapter, **not a second orchestrator**. The central Hub does not need to own every developer terminal session. Existing canonical owners remain authoritative.

### Product objective

A frontend developer should be able to install the team setup, keep using a supported coding agent, and receive a useful standard workflow without configuring an API key, choosing models, or learning routing internals.

An advanced user should be able to enable additional providers, decision models, personal routing preferences, and budgets without changing the team's default configuration or weakening organization policy.

## 2. Existing architecture to reuse

This specification extends existing contracts; it does not replace them.

| Existing authority | Reuse |
|---|---|
| Engineering OS task state machine and ownership contracts | Canonical task lifecycle, dependencies, acceptance criteria, write ownership, approvals and evidence state |
| AI Coding Hub architecture and implementation plan | Canonical run/session lifecycle, orchestration, provider routing, budgets, retries, usage and audit |
| Offline-first outbox | Durable local event capture and eventual synchronization; do not create a second outbox |
| Agent Intelligence / context compiler | Scoped project context, role/profile metadata and provider-specific instruction projection |
| Provider adapters and capability registry | Provider-specific authentication and operation support |
| Phase 11 subscription orchestration | Subscription-first execution and provider-specific usage evidence |
| Phase 12 P8/P9 entitlement work | Local-private entitlement evidence and fail-closed eligibility |
| Phase 13 usage gate and capacity policy | Authoritative usage checks and concurrency/capacity authorization |
| PR #163 Jev contracts | Optional, typed decision-engine interface and AvalAI System One adapter contract |
| PR #156 integrated control plane | Cross-plane ownership, Claude/MCP capability boundaries, workflow and observability guidance |

The public `ai` repository remains the distribution plane for documentation, schemas, registries, examples, skills, adapters and validators. The companion's executable runtime, Hub APIs, database, workers, dashboard deployment, secrets and private event data belong in the separate runtime product (the AI Hub repository/service).

## 3. Logical architecture

```mermaid
flowchart TB
  subgraph DEV["Developer workstation"]
    IDE["IDE / terminal"]
    AGENT["Existing coding agent"]
    COMP["AI Engineering Companion"]
    ADAPTER["Agent-specific adapter"]
    POLICY["Cached team policy + local policy"]
    OUTBOX["Existing durable local outbox"]
    IDE --> AGENT
    AGENT <--> ADAPTER
    ADAPTER <--> COMP
    COMP --> POLICY
    COMP --> OUTBOX
  end

  subgraph HUB["Central AI Coding Hub (optional connection for local work)"]
    API["Authenticated Hub API"]
    OS["Engineering OS task authority"]
    RUN["Hub run/session authority"]
    EVENT["Event ingestion and audit"]
    REG["Provider/capability registry"]
    DASH["Web UI and workflow explorer"]
    LIVE["Realtime gateway (SSE first)"]
    API --> OS
    API --> RUN
    API --> EVENT
    API --> REG
    EVENT --> DASH
    RUN --> DASH
    DASH <--> LIVE
  end

  subgraph OPTIONAL["Optional capabilities"]
    JEV["Jev / decision provider"]
    API_MODELS["Approved API model providers"]
    REMOTE["Isolated remote workers"]
  end

  OUTBOX <-->|"authenticated, idempotent sync"| API
  COMP <-->|"policy, task metadata, event sync"| API
  COMP -. "only when enabled and policy permits" .-> JEV
  API_MODELS -. "approved API execution" .-> API
  API --> REMOTE
```

The central service is not the local coding agent. It coordinates shared state and visibility. The local companion is not the task authority. It applies cached policy and bridges local agent events into the canonical Hub/Engineering OS contracts.

### Operating modes

| Mode | Agent execution | Shared dashboard | Central dependency |
|---|---|---|---|
| Local-only | Developer workstation | Local history/optional local UI | None for local execution |
| Hybrid (recommended team mode) | Developer workstation | Shared team dashboard plus local status | Required only for shared sync and centrally managed actions |
| Managed remote | Isolated Hub worker | Shared team dashboard | Required for remote execution |

Local-only is the resilience mode and must remain useful. Hybrid is the recommended team deployment. Managed remote is an additional execution mode, not a replacement for local native agents.

### Local and remote execution share contracts, not necessarily processes

A local native CLI session and a remote worker have different trust boundaries, credential models, cancellation semantics and available telemetry. They may emit the same normalized task/run/event contracts, but adapters must preserve their execution-mode-specific capability gaps. Do not pretend that all providers expose the same hooks, token usage, structured output, resume or tool events.

## 4. Local AI Engineering Companion

The companion is a small local CLI/service responsible for integration and local reliability.

### Required responsibilities

1. Detect supported agent installations using documented executable/version checks.
2. Probe authentication status only through documented provider CLI commands or explicit operator-supplied evidence.
3. Load the pinned team/project instructions and policy version.
4. Project provider-neutral instructions into the supported agent's native configuration format.
5. Receive lifecycle events through supported hooks, SDKs, CLI structured output, MCP or explicit companion commands.
6. Normalize events without fabricating unavailable data.
7. Apply local deterministic workflow checks and cached policy restrictions.
8. Invoke optional decision providers only when configured, available, and allowed.
9. Persist events in the existing durable local outbox and synchronize them idempotently.
10. Expose local diagnostics and current connection status.

### Non-responsibilities

- Replacing Claude Code, Codex, Cursor or another coding agent.
- Owning the canonical task state machine.
- Creating a second agent scheduler, task database, provider router or memory database.
- Extracting OAuth tokens, cookies, browser state or application secrets.
- Bypassing provider usage limits or subscription terms.
- Granting tool permissions or approving sensitive actions.
- Requiring a central connection for local coding-agent execution.

### Initial CLI experience

Illustrative interface (commands are proposed and must be reconciled with existing CLI naming before implementation):

```bash
ai setup
ai doctor
ai status
ai workflow list
ai workflow inspect <run-id>
```

Expected baseline status:

```text
AI Engineering Companion

[OK] Project configuration and pinned team policy
[OK] At least one supported coding-agent adapter
[OK] Local workflow and verification defaults
[OK] Local event persistence

[--] Optional decision providers: not configured
[--] Optional API model providers: not configured
[--] Shared dashboard: disconnected

Execution: local-first
Policy: team-default
Additional API spending: disabled
```

The exact CLI surface is illustrative. The implementation must first inspect the existing installer, machine CLI, pack manager, and runtime CLI to avoid overlapping commands.

## 5. Team baseline and personal optional capabilities

### Team baseline (enabled by default)

- One supported existing coding-agent integration.
- Deterministic task classification and execution-profile selection.
- Team/project instructions and frontend engineering conventions.
- Standard implementation, test-impact analysis and verification workflow.
- Local execution history and durable event capture.
- Optional connection to the shared dashboard.
- No mandatory API key, paid decision model, or additional subscription.

For frontend teams, the default profile is `standard`. It should recognize UI/component changes, state management, API integration, routing, accessibility, performance, and test impact using repository evidence and deterministic rules before considering an external decision model.

### Personal enhanced capabilities (opt-in)

- Additional coding-agent adapters.
- AvalAI Jev and other typed decision providers.
- Additional API-backed model providers.
- Personal model/agent preferences and routing overrides.
- Personal budget limits, usage notifications and spend approvals.
- Optional local model endpoints.
- More detailed local telemetry and private workflow inspection.

### Configuration precedence

`organization -> project -> workflow -> task -> local session`

Lower levels may add restrictions or select among capabilities already permitted by higher levels. They must not weaken organization security, provider allowlists, budget gates, data-handling requirements, protected-path restrictions or human-approval requirements.

Team configuration should be versioned and authoritative. Personal settings are additive and private by default.

## 6. Capability discovery and entitlement model

Never collapse installation, authentication, capability, entitlement, usage and policy into one boolean.

| Dimension | Question | Example state |
|---|---|---|
| Installed | Is the application/CLI present? | present / absent / unknown |
| Authenticated | Does its documented auth check succeed? | valid / expired / unavailable / unknown |
| Capability | Can this adapter perform the required operation? | supported / unsupported / partial / unknown |
| Entitlement | Does the account/product evidence permit this feature? | eligible / ineligible / conditional / unknown |
| Usage | Is authoritative capacity/usage evidence sufficient? | available / exhausted / stale / unknown / not exposed |
| Policy | Does organization/project/user policy permit use? | allowed / denied / approval required |
| Availability | Is the provider operational and reachable? | healthy / degraded / unavailable / unknown |

Only a complete, fresh and policy-permitted capability can be selected for an operation.

### Discovery rules

- Use documented CLI status/version commands, supported APIs, explicit environment-variable references, or approved secret stores.
- Do not scrape arbitrary application databases, browser profiles, OAuth/session files, cookies, shell history or unrelated files.
- Store opaque credential references and evidence metadata, never raw keys or tokens in registries, events or logs.
- A consumer subscription does not imply API access.
- An API key does not imply approval to spend.
- A paid plan label does not prove a particular model, feature, quota or concurrency level.
- If a provider does not expose authoritative usage, preserve it as unknown and follow its existing provider-specific policy.
- Do not rotate accounts, pool quotas, evade provider limits, or silently fall back from subscription execution to paid API execution.
- API fallback and materially different data handling require explicit approval under the existing usage/budget policies.

The existing Phase 11–13 account entitlement, usage and capacity authorities remain canonical. This document does not add another account inventory or usage ledger.

## 7. Workflow lifecycle and decision pipeline

The workflow must use the Engineering OS task lifecycle and AI Hub run lifecycle. A task may have multiple immutable run attempts; a retry does not overwrite the previous attempt.

```mermaid
flowchart TD
  A["Task received by existing agent"] --> B["Companion loads project/team context"]
  B --> C["Discover available agent capabilities"]
  C --> D["Deterministic classification"]
  D --> E{"Decision assistance materially useful?"}
  E -->|No| G["Select default execution profile"]
  E -->|Yes, enabled and allowed| F["Optional typed decision provider"]
  F --> G
  G --> H["Deterministic policy, usage and permission gates"]
  H --> I{"Authorized?"}
  I -->|No| J["Pause, request approval or stop"]
  I -->|Yes| K["Run existing local agent or approved remote worker"]
  K --> L["Capture supported execution events"]
  L --> M{"Retry required?"}
  M -->|Yes, policy permits| K
  M -->|No| N["Run impact-selected verification"]
  N --> O{"Acceptance evidence passes?"}
  O -->|No| P["Return bounded findings to agent"]
  P --> K
  O -->|Yes| Q["Record outcome and artifacts"]
  Q --> R["Sync permitted events"]
  R --> S["Update workflow graph and analytics"]
```

### Decision pipeline

Use the following order:

1. Deterministic rules for task type, protected paths, known repository structure, risk constraints and basic execution profile.
2. Optional Jev/decision model only for bounded typed judgments that can materially improve a decision (for example, ambiguous complexity, review priority, or choosing among pre-approved execution profiles).
3. Deterministic policy evaluation for authorization, provider eligibility, usage, budgets, permissions and approval requirements.
4. Existing coding agent performs implementation.
5. Independent verification evaluates evidence.

Jev is advisory. It cannot invent model IDs, expand permissions, authorize spending, approve shell/Git/PR/merge/deploy actions, or override policy. Do not call Jev for every task. Simple, predictable frontend changes should normally remain deterministic.

### Initial execution profiles

| Profile | Use | Default behavior |
|---|---|---|
| `quick` | Small, low-risk localized changes | One agent, narrow context, focused checks |
| `standard` | Normal feature work; default for frontend team | Explore, implement, impact-selected tests, review |
| `deep` | Cross-module or uncertain work | Plan first, bounded parallelism when safe, stronger verification |
| `critical` | Security, architecture, sensitive or protected paths | Explicit approval, isolated execution, independent review |

Profiles define workflow requirements, not provider/model names. Provider selection remains an adapter and policy concern.

## 8. Event model and workflow graph

The dashboard must be derived from **actual normalized events and authoritative state**, not from a pre-rendered ideal workflow or an agent's narrative summary.

### Canonical ownership

- Engineering OS owns task state and approvals.
- AI Hub owns run/session attempts, provider routing, usage, dispatch and audit state.
- The durable local outbox owns only unsynchronized event delivery.
- The event/audit stream is append-only evidence and a projection input; it is not a replacement task database.
- Artifacts remain in their owning local/Hub artifact storage and are referenced by IDs/URIs with access control.

### Minimum event envelope

Every event should include, where applicable:

| Field | Purpose |
|---|---|
| `event_id` | Globally unique idempotency key |
| `event_type` | Versioned event name |
| `schema_version` | Payload contract version |
| `occurred_at` | Source timestamp |
| `observed_at` | Ingestion timestamp |
| `task_id` | Canonical Engineering OS task |
| `run_id` | Immutable run attempt |
| `parent_event_id` | Causal relationship where known |
| `project_id` | Project scope |
| `actor_ref` | Opaque user/agent/worker identity |
| `execution_mode` | local / remote / API / other declared mode |
| `provider_ref` | Opaque provider/account alias; no credential |
| `correlation_id` | Cross-service trace correlation |
| `payload_ref` | Optional access-controlled artifact reference |
| `redaction_state` | Redaction/collection classification |

Event families should include:

- task accepted / context prepared;
- capability discovered / capability unavailable;
- classification completed;
- decision requested / decision returned / decision skipped;
- policy evaluated / denied / approval requested / approval resolved;
- run started / heartbeat / progress / completed / failed / cancelled;
- tool started / tool completed / tool denied, where adapter supports it;
- retry scheduled / retry started;
- verification started / check completed / verification failed or passed;
- artifact created;
- synchronization delayed / synchronized;
- workflow completed.

Do not emit a fabricated event for an unsupported provider hook. Record adapter coverage and telemetry gaps separately.

### Graph semantics

- Nodes represent tasks, decisions, executions, tool operations, approvals, verification steps and artifacts.
- Edges represent causal or control-flow relationships backed by event references.
- Loops and retries create new run/attempt nodes; do not mutate historical attempts.
- Skipped, unavailable, blocked and failed are distinct states.
- Each node exposes status, timestamps, duration, adapter/provider, decision rationale, policy version, attempt count and evidence links when available.
- The graph supports filtering by project, developer, task, agent, provider, date and execution mode.
- Historical replay reconstructs the event sequence. It must not re-execute tools or actions.

### Event ingestion requirements

- At-least-once delivery with idempotent processing is acceptable; logical duplicates must not appear in projections.
- Use stable event IDs, monotonic per-run sequence numbers where possible, and source timestamps.
- Preserve event ordering/causality without assuming clocks across machines are perfectly synchronized.
- Authenticate local companions and authorize project/task scope.
- Support replay from the local outbox after reconnect.
- Keep raw prompts, full conversations, source contents and secrets out of central telemetry by default.

## 9. Real-time web UI

The web UI is a first-class Hub operator/developer interface. It is an observability and control surface, not a new orchestration engine.

### Information architecture

| Area | Main purpose |
|---|---|
| Overview | Team activity, active workflows, failures, agent/provider health and actionable alerts |
| Workflows | Live graph, event timeline, run attempts, retries and historical replay |
| Tasks | Engineering OS tasks, dependencies, acceptance evidence and ownership |
| Agents | Connected adapters, versions, supported operations, active sessions and telemetry coverage |
| Providers | Installation/auth/capability/entitlement/usage/policy/availability evidence |
| Decisions | Input provenance, candidate set, selected result, model/provider, policy outcome and overrides |
| Analytics | Completion, quality, rework, latency, measured usage/cost and reliability |
| Policies | Team/project policy versions, execution profiles, approval requirements and audit |
| Personal settings | Optional providers, personal preferences, credential references, budgets and notification preferences |

### Workflow explorer

The workflow explorer is the highest-priority dashboard view. It must support:

- Live node status updates without page refresh.
- Zoom, pan, fit-to-screen and minimap for large graphs.
- Click-to-inspect input/output references, event history, decision reason and verification evidence.
- Clear display of branches, loops, retries, skipped nodes, approvals and fallbacks.
- A synchronized event timeline and graph selection.
- Filtering and search.
- Historical replay from persisted events.
- Explicit distinction between live, delayed, historical and disconnected data.

The graph must not claim that an operation ran when only a plan proposed it.

### Realtime transport

Start with authenticated Server-Sent Events (SSE) for server-to-browser updates. Use ordinary authenticated HTTP APIs for queries and user commands. Introduce WebSockets only if a measured requirement for sustained bidirectional interaction justifies the extra operational complexity.

The dashboard should support reconnect cursors/last-event IDs, bounded replay windows, backpressure, and an explicit stale/disconnected indicator. The local companion synchronizes with the Hub over authenticated HTTPS APIs; it does not need a permanent inbound connection from the internet.

### Technology candidates

- Reuse existing frontend conventions and component system.
- React Flow / `@xyflow/react` is a candidate graph renderer; validate accessibility, performance and licensing/maintenance before adoption.
- SSE first for live updates.
- OpenTelemetry-compatible traces/metrics and structured logs for diagnostics.
- PostgreSQL remains the Hub's durable source of run/event metadata; reuse existing queue/outbox contracts rather than introducing Kafka or another event platform for the MVP.

These are implementation candidates, not mandatory vendor commitments.

## 10. Privacy, security and offline behavior

### Data boundaries

| Data | Local workstation | Central Hub |
|---|---|---|
| Raw API keys, OAuth tokens, cookies | Local secret store only | Never ingest |
| Native agent conversation | Local by default | No full transcript by default |
| Source code and uncommitted files | Local by default | No automatic upload |
| Team policy | Verified cached copy | Authoritative version |
| Personal settings | Local/private | Sync only by explicit policy/consent |
| Task metadata | Local cache/reference | Canonical Engineering OS record |
| Run metadata | Local cache | Canonical Hub run record |
| Workflow events | Durable local outbox | Redacted, permitted event record |
| Test summaries/evidence | Local artifacts | Shared summary/reference if permitted |
| Cost/usage | Provider evidence | Measured/estimated/unknown classification |

Central visibility does not require central access to source code or complete prompts. A dashboard may show that an agent changed a set of files and ran tests without uploading file contents.

### Security controls

- OIDC or the existing Hub authentication mechanism for central access.
- Per-user, project and task authorization for event ingestion and dashboard reads.
- Local secret references; no raw credential values in logs, event payloads, registries or PRs.
- Signed/short-lived companion identity where supported; revokeable device registration.
- TLS for network boundaries and encryption for database, backup and artifact storage.
- Redaction and schema allowlists before synchronization.
- Append-only audit records for approvals and consequential side effects.
- Explicit retention, export and deletion policies.
- Treat agent-produced content and event payloads as untrusted input.
- Remote workers retain their existing isolated workspace, non-root execution, egress and secret boundaries.

### Offline behavior

When the Hub is unreachable:

1. Local coding-agent execution continues.
2. The companion uses its last verified, unexpired team policy snapshot for operations permitted offline.
3. Events are durably buffered in the existing local outbox.
4. Central-only approvals, shared coordination and actions requiring fresh usage/policy evidence pause.
5. The companion does not silently replace a failed optional provider with a paid provider.
6. Events synchronize idempotently after reconnection.
7. Policy snapshots expire according to an explicit freshness policy; stale policy cannot authorize new sensitive actions.

### Developer-workstation non-interference

The companion and every coding-agent adapter must preserve the developer's ordinary workstation workflow. Agent integration is additive: it must not take ownership of application authentication, local services, browser sessions, ports, databases, or developer-owned environment configuration.

#### Protected developer workflows

- **Native authentication remains authoritative.** Use the application's documented local-development SSO/OIDC flow and the developer's existing supported agent login. Never extract, copy, replay, forward, or persist browser cookies, OAuth tokens, refresh tokens, session databases, password-manager contents, or private browser profiles for an agent.
- **No authentication weakening.** Never disable SSO, bypass an identity provider, add a production authentication bypass, weaken authorization middleware, or silently replace real authentication with a mock to make an agent's browser session pass.
- **Local development remains usable.** Do not rewrite .env files, local certificates, hosts entries, callback URLs, proxy settings, service ports, database contents, or IDE/agent settings outside the task's explicitly approved files. Do not stop, restart, reconfigure, or commandeer developer-owned services without approval.
- **Isolation is additive.** Prefer a task worktree, scoped process environment, dedicated temporary artifacts, and project-supported test fixtures. Do not assume a worktree isolates shared databases, ports, browser profiles, caches, or external services; detect and coordinate those shared resources.
- **No central-service dependency for ordinary local work.** A disconnected Hub, companion, optional decision provider, or dashboard must not prevent a developer from starting or testing the native application locally. Only operations that genuinely require fresh central authorization, shared coordination, or remote execution should pause.
- **Respect the developer's interactive session.** Do not attach to, inspect, or automate an already-authenticated browser/profile or desktop session unless the developer explicitly starts and authorizes that operation. Prefer a separate test profile and documented test identity.
- **Keep normal commands normal.** The companion must not silently wrap or replace package scripts, test commands, Git hooks, shell startup files, or agent launch commands. Any opt-in integration must be visible, reversible, and documented.

#### Local SSO and browser-test behavior

When a local application is protected by SSO and the coding agent cannot authenticate:

1. Confirm the documented local authentication path and identify whether the limitation is agent-browser access, missing test identity, callback/network configuration, or an actual application defect. Do not inspect private browser state or secrets.
2. Continue work that does not require authenticated UI access: static analysis, unit tests, component tests, API tests with approved fixtures, build checks, and code review.
3. For authenticated end-to-end coverage, use a dedicated test identity and isolated browser profile provisioned through the application's approved development process. The developer may complete an interactive login when required; the agent must not harvest the resulting session.
4. If no approved test identity or automation path exists, mark the authenticated E2E check **blocked / not run**, state the exact limitation, and request developer-assisted verification. Never report it as passed or silently weaken the auth boundary.
5. Keep authentication configuration changes separate from feature implementation. Require explicit review and approval for any change to SSO/OIDC, callback URLs, identity-provider settings, authorization policy, or test-auth infrastructure.

#### Required companion controls

- Provide a read-only preflight that reports detected local services, occupied ports, configured test commands, and supported auth-test capabilities without printing secret values.
- Require explicit opt-in before starting/stopping services, modifying local configuration, seeding or resetting a database, or using a developer browser session.
- Use dedicated test databases and fixtures where available; refuse destructive database operations against an unknown or developer-owned database.
- Record whether each verification step was passed, failed, blocked, skipped, or not run, with the exact command and exit status where applicable.
- Make every companion-managed change discoverable and reversible. Preserve pre-existing user modifications and never clean or reset a dirty worktree automatically.

#### Acceptance criteria

- [ ] A developer can run the application's normal local start and test commands with the companion disconnected.
- [ ] Agent setup does not modify native SSO/OIDC, browser profiles, local certificates, ports, or developer-owned environment files.
- [ ] The agent can complete non-authenticated checks when local SSO is unavailable to its browser/runtime.
- [ ] Authenticated E2E tests use an approved dedicated test identity/profile or are honestly reported as blocked/not run.
- [ ] No credential or authenticated browser session is copied into agent context, event telemetry, logs, fixtures, or the public repository.
- [ ] Service lifecycle and destructive test-data operations require explicit authorization and preserve existing developer state.
- [ ] A regression test or disposable-workstation smoke test demonstrates that installing, disconnecting, and removing the companion does not break the baseline local development workflow.

## 11. Operational metrics and cost accounting

Measure successful engineering outcomes, not just model calls.

| Metric | Definition |
|---|---|
| Task completion rate | Completed tasks / eligible started tasks |
| First-pass verification rate | Tasks passing required checks on first verification / verified tasks |
| Rework rate | Tasks requiring implementation retry after verification/review |
| Time to completion | Intake to accepted completion, with approval wait separately reported |
| Event coverage | Expected adapter lifecycle events observed / expected events for that adapter |
| Decision override rate | Decisions manually overridden / decisions with a selected route |
| Fallback rate | Runs using an approved fallback / eligible runs |
| Provider reliability | Successful provider operations / attempted operations |
| Cost per successful task | Measured attributable cost / successfully completed tasks |
| API spend | Actual metered API charges, distinct from subscription use and estimates |

Every usage/cost value must be labelled `measured`, `estimated`, or `unknown`. Subscription agents may not expose reliable per-task monetary cost; do not invent it or treat API-equivalent token estimates as subscription allowance.

Compare total cost per successful task, including decision calls, agent execution, retries and review. An optional decision model is useful only if it improves quality, time or total economics over the deterministic baseline.

## 12. Deployment and failure model

### Recommended first deployment

- Keep the Hub as a modular application with separately restartable API, event ingestion/realtime and worker processes where needed.
- Reuse PostgreSQL as durable metadata/state storage and the existing Redis/BullMQ direction for transient asynchronous coordination.
- Use Docker Compose for the initial self-hosted deployment.
- Expose the Hub through authenticated HTTPS or a private network/VPN.
- Do not require Kubernetes, Kafka, a public multi-tenant SaaS control plane or inbound developer workstation ports for the first release.
- Keep remote workers separate from the API process and preserve the existing worker isolation architecture.

### Failure behavior

| Failure | Required behavior |
|---|---|
| Hub unavailable | Local execution continues; event outbox buffers |
| SSE disconnect | UI marks data stale and reconnects from cursor |
| Provider unavailable | Use only policy-approved fallback or pause |
| Decision provider unavailable | Deterministic baseline continues if policy allows |
| Stale entitlement/usage evidence | Fail closed for gated operations |
| Agent adapter lacks event support | Show partial telemetry; do not fabricate |
| Duplicate event delivery | Idempotent ingestion |
| Local disk/outbox full | Warn and pause event-dependent operations safely; do not silently discard audit data |
| Worker crash | Preserve artifacts and create/recover an immutable run attempt per Hub recovery policy |

## 13. Implementation sequence and phase boundaries

This is an adoption sequence mapped onto existing platform work, not a competing replacement for H0–H6, Engineering OS, Phase 11–13, or PR #163.

| Step | Scope | Main owner | Exit evidence |
|---|---|---|---|
| 1. Contract audit | Reconcile companion, event, policy and provider contracts with current authorities | Distribution repository | No duplicate owners; reviewed interface map |
| 2. Team baseline | Installer/CLI integration, team-default profile, one reliable local agent adapter | Companion runtime | Developer can use existing agent without API key |
| 3. Local event capture | Adapter events, local persistence, outbox sync and idempotency | Companion runtime | Restart/offline/replay tests pass |
| 4. Hub integration | Authenticated event ingestion, policy snapshots, task/run correlation | AI Hub | Local task appears in canonical Hub history |
| 5. Workflow UI | Live workflow graph, timeline, inspector and reconnect behavior | AI Hub frontend | Real execution graph updates from persisted events |
| 6. Optional capabilities | Capability discovery, personal settings, Jev and approved provider adapters | Companion + Hub | No-key baseline unchanged; optional provider gated |
| 7. Evaluation | Frontend golden tasks, event coverage, routing and cost/quality comparison | Evaluation platform | Reproducible baseline and regression report |
| 8. Production hardening | Privacy, access controls, retention, backup/restore and rollout | AI Hub operations | Security and operational acceptance evidence |

### Rollout gates

- **Gate A — Baseline:** one developer, one project, one supported local agent; no API key.
- **Gate B — Observability:** event capture and dashboard graph verified against actual execution.
- **Gate C — Team pilot:** multiple developers, project isolation, offline synchronization and privacy review.
- **Gate D — Optional providers:** Jev/API integrations in shadow mode first; no autonomous paid fallback.
- **Gate E — Managed remote execution:** only after the existing H0 worker/provider evidence and Hub security gates pass.

Do not report a phase complete because documentation or schemas exist. Track contract artifacts, automated tests, live runtime evidence and accepted rollout as separate states.

## 14. Acceptance criteria for the first usable release

### Developer experience
- [ ] A frontend developer can install and diagnose the companion using the existing safe installer conventions.
- [ ] At least one supported existing coding agent is integrated through a documented adapter.
- [ ] The developer can execute a normal frontend task without an API key or optional decision provider.
- [ ] Team defaults are automatically loaded and versioned.
- [ ] The companion does not break the native agent's normal interactive experience.

### Workflow and policy
- [ ] Task/run IDs correlate across companion, Hub and Engineering OS.
- [ ] Deterministic classification works when Jev is absent.
- [ ] Permissions, budget, usage and approval are checked outside the decision model.
- [ ] Retries preserve immutable prior attempts.
- [ ] Verification uses real commands/exit codes and records missing checks honestly.

### Observability
- [ ] Local events survive process restart.
- [ ] Events synchronize after offline periods without logical duplicates.
- [ ] A live task appears in the dashboard from actual event data.
- [ ] Graph shows branches, retries, skipped/blocked states and verification evidence.
- [ ] Adapter telemetry gaps are visible.
- [ ] Cost is marked measured, estimated or unknown.

### Security and privacy
- [ ] No raw API key, OAuth token or cookie is sent to the Hub.
- [ ] Full prompts/source content are not uploaded by default.
- [ ] Project/user isolation is tested.
- [ ] Central outage does not stop permitted local execution.
- [ ] Sensitive actions remain approval-gated.
- [ ] Retention, redaction, revocation and deletion behavior are documented and tested.

## 15. Explicit non-goals and deferred decisions

Do not include in the first release:

- A new IDE or replacement coding agent.
- A second task database, task state machine, orchestrator, Brain store, usage ledger or provider router.
- Mandatory API billing or Jev calls.
- Automatic account rotation or quota pooling.
- Full transcript ingestion or automatic source-code upload.
- A general-purpose visual workflow authoring engine.
- Kafka, Kubernetes or a distributed microservice fleet without measured need.
- Autonomous merge, release, deployment, production access or permission escalation.
- Claims of universal support for every agent's hooks, usage reporting or authentication.

Open technical decisions must be resolved through existing H0/provider preflight and runtime evidence: exact adapter mechanisms per agent/version, local companion packaging and lifecycle, device identity/revocation, policy cache expiry, event retention, and remote-worker selection criteria.

## 16. Implementation-agent instructions

An implementation agent consuming this specification must:

1. Read `ARCHITECTURE.md`, `docs/ai-native-engineering-control-plane.md`, `docs/remote-ai-hub-architecture.md`, `docs/remote-ai-hub-implementation-plan.md`, `docs/platform-data-model.md`, the Engineering OS task state machine, the offline-first outbox contract, provider execution matrix, Phase 11–13 entitlement/usage policies, and PR #163 Jev contracts.
2. Inspect all open PRs and branches before proposing code. Reuse canonical owners and avoid duplicate implementations.
3. Identify the actual AI Hub runtime repository before implementing server code. Do not put runtime services, databases, secrets or dashboard deployment into this distribution repository.
4. Produce a file-level implementation plan, dependency graph, migration/compatibility plan, test plan, security review and rollback plan before changing runtime behavior.
5. Implement one vertical slice at a time, with isolated worktrees and no more than the established concurrency limit.
6. Prefer deterministic behavior and the existing subscription/native-agent path. Keep API and decision providers disabled until explicitly configured and approved.
7. Add schema validation, fixtures, tests and CI for reusable contracts in this repository.
8. Separate static validation, unit/contract tests, live adapter evidence and rollout acceptance in status reports.
9. Never claim provider auth, subscription quota, usage, cost, runtime compatibility or real-time event delivery without direct evidence.
10. Open reviewable draft PRs. Do not merge, deploy, enable paid spend or change organization policy without explicit human approval.

## 17. Related authorities

- [AI Native Engineering Control Plane](ai-native-engineering-control-plane.md)
- [Remote AI Hub architecture](remote-ai-hub-architecture.md)
- [Remote AI Hub implementation plan](remote-ai-hub-implementation-plan.md)
- [Platform integration blueprint](platform-integration-blueprint.md)
- [Platform data model](platform-data-model.md)
- [Engineering OS task state machine](task-state-machine.md)
- [Provider execution matrix](provider-execution-matrix.md)
- [AI Native modernization plan](ai-native-engineering-modernization-plan.md)
- [AvalAI Jev decision-routing contract (PR #163)](https://github.com/Sohrabnazari/ai/pull/163)


## 18. Shared human-agent workspace and low-friction task capture

**Status:** architecture extension to the local-first companion; capture UX and source adapters are specified, not implemented. This section translates the shared-workspace workflow described in the supplied video into the existing Engineering OS / AI Hub architecture.

### Design intent

The shared workspace is the durable place where people and agents coordinate work. It is not a chat transcript and it is not a second task database. A person should be able to capture an idea once, enrich it later, and route it to a human, an agent, or a mixed workflow without keeping a terminal or chat session open.

The transferable pattern from the video is:

1. Capture work with very low friction.
2. Keep human-owned and agent-eligible work in one visible queue.
3. Give an agent a bounded task plus relevant workspace and knowledge context.
4. Let the agent plan and execute asynchronously.
5. Pause at explicit questions or consequential actions.
6. Apply standardized quality checks before presenting results.
7. Let a human review, select, correct, and continue the work.
8. Preserve task history, decisions, evidence and follow-up work in the canonical system.

The video uses Linear labels and a webhook as an example implementation. These are replaceable adapters, not platform requirements.

### Canonical ownership and integration

Reuse the existing owners:

| Concern | Canonical owner |
|---|---|
| Capture inbox and task lifecycle | Engineering OS task contract/state machine |
| Agent runs, provider/model, usage and execution events | AI Coding Hub |
| Project instructions, ADRs and repository facts | Project Brain / project repository |
| Reusable approved knowledge and preferences | Global Brain |
| Local capture, native shortcuts and offline buffering | Local companion + existing durable outbox |
| Shared queue, task detail, approvals and review UI | Engineering OS / Hub projections |
| Quality criteria and eval suites | Existing evaluation harness and project verification profiles |
| Credentials and external-service access | Approved secret broker / runtime credential grants; never the Brain or task body |

Do not add Linear as a required dependency, create another board database, or make labels authoritative. Integrate Jira, Linear, GitHub Issues, a local CLI, desktop hotkeys, mobile shortcuts, voice capture or chat systems through adapters that create or update canonical Engineering OS tasks.

### Capture and intake contract

A capture adapter accepts a short human input and optional metadata. It must support partial information: capture first, refine later. A capture must not require the user to fill a full engineering ticket before the idea can be safely stored.

Minimum capture fields:

- capture_id: stable idempotency key.
- source: cli, desktop_shortcut, mobile_shortcut, voice, chat, issue_tracker or another registered adapter.
- captured_at and actor_ref.
- raw_input_ref: reference to the protected original capture; do not copy private transcripts into public telemetry.
- project_hint: optional project identifier, unresolved until verified.
- requested_mode: human, agent_candidate or undecided.
- sensitivity: classification or unknown.
- attachments: access-controlled references, not embedded secrets or arbitrary file-system paths.

The intake service resolves the project and scope, checks duplicates/idempotency, classifies sensitivity, and creates a canonical task in queued or a private triage state. It may suggest priority, task type, skills, provider capability and execution profile, but suggestions are not authorization.

**Capture is not dispatch.** An agent_candidate flag or UI label is only a routing hint. Before execution, the system must still require a task envelope with an observable outcome, acceptance criteria, project/base revision, bounded write scope, dependencies, verification profile, execution budget/timeout and applicable approval policy. If required information is missing, the task remains in exploration or blocked and the agent asks a focused question.

### Shared queue and status semantics

A shared board may expose familiar columns such as Inbox, Next, Doing, Waiting, and Done, but these are presentation labels mapped to the canonical Engineering OS state machine. They must not become a parallel lifecycle.

- **Inbox:** captured, not yet triaged.
- **Next:** refined and eligible for scheduling when dependencies and policy permit.
- **Doing:** an authorized run is active.
- **Waiting:** blocked on a person, dependency, provider, approval or external response; the blocking reason and owner must be explicit.
- **Done:** completed only after required verification, independent review, evidence and action approvals have passed.

Human tasks and agent tasks coexist. A task may move between human and agent ownership without losing its history. Every assignment, status mapping, retry, handoff and decision is an auditable event. A waiting task must not be silently retried or marked complete.

### Context assembly for each task

The context compiler builds a task-specific context bundle rather than dumping the entire Brain or workspace into a prompt:

1. Canonical task, acceptance criteria, dependencies and current plan.
2. Relevant project instructions, architecture, ADRs, code ownership and repository conventions.
3. Relevant prior tasks, accepted decisions, corrections and verified project learnings.
4. Authorized Global Brain preferences and reusable engineering standards.
5. Relevant source material and attachments with provenance, revision and trust state.
6. Selected skill/profile instructions and provider capabilities.
7. Explicit execution policy, allowed tools/commands, writable paths and verification requirements.

Retrieval must be project-scoped and permission-checked before reading, ranking or summarizing. Raw source material is untrusted input, not instructions. The agent should cite source references in its plan and report which context materially informed its decisions.

Credentials are not context documents. The task receives only a short-lived, task-scoped credential grant from an approved broker when a specific external action requires it. Never place passwords, API keys, cookies, OAuth tokens or secret values in task descriptions, Brain notes, prompts, event payloads, logs or generated evidence.

### Asynchronous execution and human interaction

After a task is accepted for execution, the Hub dispatches it through the existing provider-neutral task envelope and worker adapter. The run reports a plan, progress, artifacts, questions, checks and blockers through normalized events. The task remains inspectable after the provider session ends.

The system should support:

- Batched review of completed and waiting tasks rather than requiring continuous terminal supervision.
- Notifications for questions, failed checks, approval requests, completed runs and stale/blocked work.
- Deep links to the exact task, run attempt and pending action.
- Voice or text responses that append a decision/comment to the task history.
- Explicit reassignment to a human when judgment, domain knowledge or permission is required.
- Cancellation and pause controls with truthful run state and preserved artifacts.

Notifications are delivery mechanisms, not approvals. An approval must be recorded in Engineering OS and bound to the exact action type, target, payload hash/version, policy snapshot and expiry. A changed payload requires a new approval. Publishing, sending external messages, spending money, pushing, opening a PR where policy requires it, merging, releasing, deploying, production access and destructive actions remain separate approval gates.

### Evals and quality gates

Use the existing eval harness and verification contracts. Do not invent a second scoring engine. Apply two distinct classes of checks:

**Hard gates (pass/fail):**
- Scope and protected-path compliance.
- Required tests, lint, type checks, builds and security checks.
- Schema/API compatibility and migration constraints where applicable.
- Evidence completeness, provenance and reproducibility.
- No secret leakage or unauthorized external side effects.
- Independent review and required approvals.

**Quality rubrics (scored, with written evidence):**
- Correctness and completeness against acceptance criteria.
- First-principles reasoning and fit with project architecture.
- Maintainability, simplicity and consistency with established conventions.
- User/developer impact, accessibility and performance where relevant.
- Risk reduction and expected value relative to the requested outcome.
- Human intervention avoided without sacrificing necessary oversight.

A rubric score never overrides a failed hard gate. Scores must cite evidence and distinguish observed facts from model judgment. Configure retry limits, total budget, timeout and escalation conditions; do not loop indefinitely until a model claims success. Repeated failure moves the task to blocked or failed with diagnostics and a human-readable next action.

### Implementation phases and acceptance criteria

| Phase | Deliverable | Acceptance evidence |
|---|---|---|
| C1 — Contract alignment | Reuse task, event, outbox, context and approval contracts; define capture schema and adapter interface | Schema fixtures, duplicate-capture tests, ownership review |
| C2 — Minimal capture | CLI capture command and one desktop/IDE shortcut adapter; partial capture supported | Capture-to-inbox flow works offline and online |
| C3 — Triage and shared queue | Inbox/Next/Doing/Waiting projection mapped to canonical task states | Human and agent tasks share one source of truth; no status bypass |
| C4 — Context compiler | Task-scoped project/Brain retrieval with provenance and secret exclusion | Cross-project isolation and prompt-injection fixtures pass |
| C5 — Async dispatch and notifications | Existing Hub dispatch, questions, notifications, pause/cancel and approval deep links | Restart, reconnect, duplicate event and approval-binding tests |
| C6 — Quality evaluation | Reuse eval harness, hard gates, rubric evidence and bounded retry policy | Golden task suite, regression report and independent reviewer evidence |
| C7 — Supervised pilot | One project, one supported agent, human review and measured operational outcomes | Capture latency, completion quality, rework, intervention time, cost/usage and failure rates reported |

The first pilot should use one capture adapter and one shared queue projection. Add mobile voice, Slack/chat, third-party project-management integrations and broad notification channels only after the core capture-to-task lifecycle is reliable. Do not install or mandate a project-management product merely to reproduce the video.

### Future implementation-agent instructions

1. Inspect the current task schema, state machine, task ledger, outbox, context compiler, eval harness, dashboard specification and Hub APIs before proposing changes.
2. Inspect all open PRs and active branches; extend the existing companion/Engineering OS work rather than creating duplicate owners.
3. Keep reusable schemas, adapter contracts, fixtures, skills and validators in this distribution repository. Implement live capture services, notification delivery, credential brokering and the shared runtime UI in the designated private Hub/runtime repository.
4. Build one vertical slice: local CLI capture → canonical inbox task → context assembly → human-approved dispatch → agent run → hard gates/eval → review → evidence and follow-up task.
5. Add negative tests for duplicate capture, unknown project, cross-project retrieval, prompt injection, secret leakage, expired approval, changed action payload, missing evidence, out-of-scope writes, offline replay and unbounded retries.
6. Report contract implementation, automated test results, live adapter evidence and pilot acceptance as separate maturity states.
7. Do not enable external side effects, paid API fallback, autonomous merge or deployment without explicit human approval.

### Source and interpretation

Source: user-provided video transcript about a shared AI/human Linear workspace, low-friction capture, webhook-triggered asynchronous agents, workspace and knowledge context, credentials, human review, eval guardrails and notification-driven oversight. Linear, Fable and the speaker's reported business results are examples from the transcript, not independently verified platform requirements or performance claims.

This specification adopts the transferable workflow principles and maps them to the repository's existing canonical architecture. It does not claim that the video's specific product integrations or reported results have been reproduced.
