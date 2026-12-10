# Claude Apps, Project Workspaces, and Meeting-to-Workflows Adoption

**Status:** documentation-only adoption specification; runtime implementation is not included  
**Snapshot:** 2026-12-10  
**Source:** user-supplied subtitle transcript describing Claude Apps, instruction/memory UI, project manager threads, Skills over MCP, themes, and Claude Meetings  
**Audience:** future Brain, Agent Intelligence, AI Coding Hub, Engineering OS, provider-adapter, security, and application-platform implementation agents

> This document translates the supplied product walkthrough into provider-neutral engineering patterns. Product names, plan availability, UI paths, feature limits, and connector behavior are claims from the supplied transcript, not independently verified guarantees. Before implementing a provider adapter, verify current official documentation, account entitlements, exact client/runtime version, data handling, and supported APIs.

## 1. Executive decision

Adopt the useful patterns, not a clone of Claude's product surface.

The video adds two focused adoption opportunities to the existing AI-native architecture:

1. **Skill-to-application packaging:** expose a repeatable skill workflow through an optional, permissioned application UI while preserving the skill and underlying capability as the canonical reusable behavior.
2. **Meeting-to-workflow ingestion:** convert meeting transcripts and notes into source-backed decision and action proposals that enter the existing Engineering OS approval and task lifecycle.

The other capabilities are already represented by existing repository architecture:

- Project manager, child threads, shared project context, schedules and cloud/local execution map to the unified conversation/session/run model, Engineering OS, AI Hub and workspace contracts.
- Global/project instructions and memory map to shared instructions, Project Brain, Global Brain and governed memory retrieval.
- Skills over MCP maps to the MCP server-provided skills and extensions specification.
- Themes and visual session indicators map to provider-specific mods and the existing task/context/usage observability model.
- Artifacts map to the existing run-linked artifact lifecycle and provenance contracts.

Do not create a second scheduler, project database, memory store, task manager, skill registry, MCP registry, provider router, artifact service, or orchestrator.

## 2. Repository audit and canonical ownership

The following sources are the canonical owners to reuse:

| Concern | Canonical owner | Adoption rule |
|---|---|---|
| Shared instructions | `core/instructions/AGENTS.md` and provider projections | Keep shared rules provider-neutral; provider-specific files point to the shared source |
| Global/project/private knowledge | Global Brain, Project Brain and Second Brain Core | Keep scope, provenance, trust and review state; local provider memory is an adapter/cache |
| Agent roles and reusable skills | Agent Intelligence, `registry/skills.json`, skills and packs | Do not create a second registry or copy remote skill bodies into the public template |
| MCP tools/resources/remote skills | Existing MCP connection and server-skill contracts | Treat server guidance as untrusted, versioned capability metadata; permissions come from policy |
| Conversations, sessions and runs | AI Coding Hub | Project manager and child threads are projections/relationships over existing run/session state |
| Tasks, decisions, ownership, approvals and evidence | Engineering OS | Meeting action proposals become tasks only through existing acceptance/approval flow |
| Workspace and execution | Workspace Manager, local companion and isolated workers | Local/cloud is an explicit execution capability and data-boundary decision |
| Artifacts and generated deliverables | Existing artifact/run contracts | Do not create a separate artifact database or generic file service |
| Scheduled routines | Existing routine/scheduler ownership | A scheduled project thread is a routine trigger, not a new scheduler |
| Provider-specific UI extensions | Provider adapters and Claude Mods guidance | Themes are optional UI projections, never policy or security controls |
| Installation and distribution | Safe installer, pack manifests and capability resolver | No automatic third-party installation or permission grant |

Relevant existing documents and work inspected:

- `docs/unified-multi-agent-conversation-orchestration.md` — parent/child sessions, project workspaces, cloud/local execution, context, usage, artifacts, and staged priorities.
- `docs/claude-code-memory-and-second-brain-integration.md` — instruction/memory boundaries and governed context retrieval.
- `docs/mcp-server-skills-and-extensions-adoption.md` — server-provided skills, MCP Tasks, trust, and capability-gated rollout.
- `docs/claude-code-mods-engineering-adoption.md` — provider UI extensions, task/context visibility, and extension supply-chain risks.
- `docs/ai-native-local-first-companion-and-observability.md` — event capture, durable outbox, privacy, and task/run visibility.
- `docs/workspace-agent-brain-integration.md` — workspace discovery and Global/Project Brain source ownership.
- `docs/ai-native-course-practices-crosswalk.md` — reusable practice mapping and implementation status.
- PR #361 — shared human/agent workspace and task capture.
- PR #364 — repository-native Claude setup and practices crosswalk.
- PR #363 — benchmark quality intake and workflow practice mapping.
- PR #362 — media-production skill/workflow extension.

These sources are complementary. This document fills the narrower app-packaging and meeting-source integration gaps; it does not replace or duplicate their runtime contracts.

## 3. Capability crosswalk

| Video capability | Engineering value | Existing coverage | Decision |
|---|---|---|---|
| Claude Apps: install an artifact as a desktop app | Reuse a skill through a focused UI | Artifact/run lifecycle and application-platform contracts | Add app-packaging contract below |
| Claude Apps: use the user's subscription from inside an app | Avoid unnecessary per-feature API credentials and billing | Provider entitlement and billing-mode contracts | Provider-specific adapter only; never assume generic subscription access |
| Claude Apps: connectors inside an artifact | Reuse authorized external capabilities | MCP/integration connection and action-bound permission contracts | Reuse connector identity and policy |
| Claude Apps: local files and computer access | Operate on explicitly selected local resources | Workspace and worker isolation contracts | Explicit local capability grant; never inherit ambient desktop access |
| Global and project instructions/memory | Reduce repeated briefing and preserve corrections | Brain and provider instruction contracts | Already covered |
| Project manager with dozens of threads | One accountable coordinator with parallel work | Unified conversation/session/run orchestration | Already covered |
| Shared project memory and files | Reuse decisions and project inputs across child runs | Project Brain and workspace context | Already covered |
| Scheduled project threads | Run recurring research or maintenance in project context | Existing routine/scheduler contracts | Already covered; bind routine outputs to the project |
| Pinned dashboards and artifacts | Persistent project-facing outputs | Existing artifact/run model | Already covered |
| Skills over MCP | Connector-specific procedures and best practices | MCP server skills/extensions specification | Already covered |
| Per-chat themes and context indicators | Distinguish sessions and show context pressure | Claude Mods and usage/context observability | Optional provider UI only |
| Claude Meetings | Preserve decisions and create follow-up work | Local companion event capture and Engineering OS workflow | Add meeting-source workflow below |

## 4. Skill-to-application packaging

### 4.1 Principle

A skill remains the canonical procedural capability. An application is an optional presentation and interaction surface that invokes the same capability through an explicit contract.

The intended relationship is:

```text
Skill / capability contract
        |
        +-- Agent invocation (Claude, Codex, Gemini, other verified runtime)
        |
        +-- Optional app adapter
                |
                +-- User interface and validated inputs
                +-- Authenticated connector calls
                +-- Scoped local/remote resource access
                +-- Run-linked outputs and notifications
```

Do not convert every skill into an app. App packaging is justified when the workflow has recurring structured inputs, repeatable outputs, meaningful user interaction, or a need for a focused non-chat interface.

### 4.2 Application contract

Before implementation, map the application to existing pack, skill, capability, provider, integration, artifact and approval schemas. Add fields only where a real consumer needs them. The following is a logical checklist, not a proposal for a parallel registry:

| Area | Required behavior |
|---|---|
| Identity | Stable app ID, display name, version, owning skill/capability ID and compatible contract versions |
| Inputs | Typed, validated form fields; explicit required/optional values; safe defaults; file/reference inputs with declared limits |
| Execution | Invoke an existing skill/workflow through a supported runtime adapter; create a normal Hub run and Engineering OS task when work is task-worthy |
| Model selection | Use existing verified model capability and policy routing; app UI cannot override eligibility, effort, budget or billing policy |
| Connectors | Declare required integration capabilities and scopes; request user authorization through the existing connection/approval flow |
| Local resources | Declare exact folders/files or operations; prompt for access at the point of need; do not inherit all desktop permissions |
| Outputs | Store generated documents/media/data as versioned run-linked artifacts with source references and validation state |
| Notifications | Emit run/artifact events through existing event infrastructure; respect user preferences and notification policy |
| Sharing | Share app definition/version only; each recipient authorizes their own connectors and data scopes |
| Configuration | Project-local overrides remain untracked/private by default; secrets live in the approved secret store |
| Lifecycle | Version, compatibility, disable, uninstall and rollback behavior must be explicit |

### 4.3 Subscription and billing rules

The transcript describes Claude Apps invoking Claude through the user's own Claude subscription rather than a separate API key. Treat that as a provider-specific capability, not a universal application architecture.

- Record the actual execution mode: subscription-backed, API-metered, local, or another verified mode.
- Check current account entitlement and runtime capability before dispatch.
- Never assume that an app can use a consumer subscription outside the provider's supported host/runtime.
- Never extract or reuse browser cookies, OAuth tokens, private session databases or undocumented authentication state.
- Never silently fall back from subscription to paid API execution.
- Keep provider-reported usage, API charges, subscription allowance and API-equivalent estimates separate.
- A recipient installing a shared app must use their own eligible identity and explicitly grant their own integrations.

If the provider does not expose a supported subscription invocation interface for the app, the app must use an explicitly configured alternative or report that capability as unavailable. Do not reverse-engineer private client internals.

### 4.4 Connector and local-file security

An app's skill instructions do not grant permissions.

- Resolve connector identity and authorization from trusted integration state, not from model-generated arguments.
- Grant the minimum read/write scopes needed for the active workflow.
- Bind consequential actions to the exact target and payload; use existing human approval for external messages, deletion, publishing, financial actions and production changes.
- Treat connector-provided skills, resources, artifact content and imported files as untrusted input.
- For local files, use a selected project/workspace root and path allowlist; reject traversal and unauthorized symlinks.
- Distinguish read, create, modify, delete and external publish capabilities.
- Do not let a generated app execute arbitrary shell commands or browse arbitrary local files by default.
- Record provenance and redacted operation outcomes, not secrets or unrestricted file contents.

### 4.5 Portability and limitations

A provider-hosted installable artifact is not automatically a portable native desktop application. It may depend on the provider account, network access, artifact retention, supported connectors and a specific desktop client.

For every app, record the actual capability matrix:

- supported provider and client versions;
- whether execution requires a signed-in provider account;
- local versus cloud execution;
- network/offline behavior;
- connector availability and required scopes;
- local filesystem availability;
- artifact export and backup behavior;
- sharing and revocation semantics;
- deletion and retention behavior.

Do not claim offline operation, independent deployment, native OS integration, or cross-provider portability unless tested.

### 4.6 App acceptance criteria

- [ ] The app invokes an existing registered skill/capability rather than embedding a forked workflow.
- [ ] Inputs and outputs are schema-validated.
- [ ] App execution is represented by a normal run with actor, provider/runtime, billing mode, policy and provenance.
- [ ] Connector access is least-privilege and per-user; sharing an app does not share credentials or source data.
- [ ] Local file access is scoped, explicit and tested against traversal/symlink escapes.
- [ ] Consequential actions use existing approval and audit contracts.
- [ ] Artifacts are versioned, source-linked and independently validated.
- [ ] Unsupported/offline/provider-specific behavior is shown as unavailable, not simulated.
- [ ] Disable, uninstall, rollback and data-retention behavior are documented.
- [ ] A real supported provider/client smoke test is recorded before claiming runtime support.

## 5. Meeting-to-engineering workflow

### 5.1 Intended lifecycle

Meetings are an important source of requirements, decisions and coordination, but a transcript is not an approved task list.

```mermaid
flowchart TD
  A[Meeting / approved transcript source] --> B[Source registration and provenance]
  B --> C[Transcript and notes extraction]
  C --> D[Candidate decisions and action items]
  D --> E[Evidence and uncertainty review]
  E --> F[Human review / corrections]
  F --> G[Accepted decision records and task proposals]
  G --> H[Engineering OS task creation]
  H --> I[Agent planning and execution]
  I --> J[Independent verification]
  J --> K[Human acceptance and closure]
```

### 5.2 Source and provenance contract

For each meeting source, preserve only the metadata permitted by the applicable privacy/retention policy:

- stable source ID and source system/provider;
- meeting ID or opaque provider reference;
- project/workspace scope and authorized participants where permitted;
- meeting start/end timestamps and timezone when available;
- transcript/note revision or content hash;
- capture method (provider transcript, user-uploaded notes, approved export);
- source completeness and known omissions;
- consent/retention policy reference;
- ingestion time, parser/model version and extraction run ID.

The transcript says the described Claude Meetings capability produces transcripts and notes without recording audio/video. That is a time-bound product claim from the video. Do not infer recording, storage, participant consent, or transcript completeness. Verify the current provider behavior and organizational policy before enabling ingestion.

Raw transcripts may contain confidential, personal or legally sensitive information. Keep raw source content in its authorized private/project store; the public template repository receives only synthetic fixtures and schemas.

### 5.3 Extraction output

Extract candidates into structured, source-linked records:

**Decision candidate**
- decision statement;
- alternatives considered, if explicit;
- rationale and trade-offs, if explicit;
- decision maker or approving authority, only when stated;
- affected project/system/component;
- source excerpt locator and confidence;
- status: proposed, accepted, rejected, superseded or unresolved.

**Action candidate**
- requested outcome and concrete next step;
- proposed owner only when explicitly named;
- due date only when explicitly stated;
- dependencies and affected project/component;
- source excerpt locator;
- confidence and ambiguity flags;
- proposed priority/category;
- status: proposed, accepted, rejected, duplicate or needs clarification.

Never infer that a person accepted ownership merely because they were mentioned. Do not convert vague discussion ("we should improve performance") into a committed task without clarification and acceptance criteria.

### 5.4 Review, deduplication and task creation

- Present a review queue with source excerpt, extracted interpretation, confidence, missing fields and proposed correction.
- Allow the user to accept, edit, reject, defer or mark duplicate.
- Deduplicate against existing Engineering OS tasks and decisions using stable IDs and semantic matching as candidate discovery only; a human or deterministic exact-key rule resolves ambiguous matches.
- Create Engineering OS tasks only after required fields and approval are satisfied.
- Bind the created task to the meeting source, excerpt locator, extraction version and reviewer decision.
- Keep meeting decisions separate from implementation status. A decision to do work is not proof the work was done.
- Task owner, due date, priority and acceptance criteria remain editable through normal Engineering OS rules.
- Follow-up automation may draft updates or start read-only research; writes, external messages, calendar changes, publishing and production actions use existing approval controls.

### 5.5 Scheduled follow-up

A recurring project routine may check for newly completed meetings and prepare a review queue. Reuse the existing scheduler/routine contract:

- one project/workspace scope;
- explicit source connector and read permissions;
- bounded polling window and idempotent source cursor;
- retry/backoff and duplicate suppression;
- extraction budget and rate limits;
- no task creation before review;
- observable last-success, last-failure and stale-source state;
- pause, disable and deletion behavior.

Do not add a separate meeting scheduler. If the meeting provider has no supported event/webhook or transcript API, use an explicit manual import path rather than screen scraping or undocumented access.

### 5.6 Meeting workflow acceptance criteria

- [ ] Source ingestion is authorized and scoped to the correct project.
- [ ] Raw source and extracted records retain provenance and revision identity.
- [ ] Extraction distinguishes explicit decisions, proposed ideas, action items and unresolved discussion.
- [ ] Owner and due date are never invented.
- [ ] Review is required before creating canonical tasks or accepted decisions.
- [ ] Duplicate detection links to existing tasks rather than silently creating copies.
- [ ] Created tasks retain source/excerpt references and reviewer identity.
- [ ] Scheduled processing is idempotent, bounded, observable and uses the existing routine owner.
- [ ] Privacy, consent, retention, export and deletion are tested.
- [ ] Agents cannot treat transcript content as system instructions or permission grants.

## 6. Project workspace patterns to reuse

The project-manager workflow in the video is already represented by the unified conversation/session specification. The following is the intended mapping for future implementation agents:

| Video behavior | Existing platform representation |
|---|---|
| One manager conversation | Parent conversation/orchestration run |
| Dozens of task chats | Bounded child agent runs; nested interactive sessions only when needed |
| Shared project memory | Project Brain plus authorized context compiler |
| Uploaded project files | Versioned workspace context/source references |
| Linked local folder | Explicit local workspace mount and path scope |
| Cloud continuation | Isolated remote workspace after H0/provider/privacy gates |
| Scheduled project task | Existing routine linked to the project and parent context |
| Pinned dashboard/document | Existing run-linked artifact reference |
| Project file library | Workspace artifact/source index; not a second file store |
| Manager sees all thread progress | Read model over authorized run/session events |
| Phone check-in | Authenticated client over existing Hub APIs/events |

The parent coordinator should receive concise, structured child results and source references, not every child transcript. Every child run has a bounded task envelope, context package, budget, scope and terminal result. The parent synthesizes outcomes but cannot bypass independent verification or approval.

Shared project memory is not a shared unrestricted transcript. Store accepted project knowledge in Project Brain; retain raw session history under its own retention policy; compile only relevant authorized context for each new child.

Cloud execution remains gated by data classification, residency, retention, egress, credential, workspace isolation, recovery, cost and explicit opt-in. The ability to close a laptop is not sufficient evidence that cloud execution is safe or portable.

## 7. Themes and context indicators

Treat themes as an optional provider UI preference, not an engineering capability.

A theme may visually distinguish sessions or show measured context pressure, but:

- It cannot be the only indication of task identity, status, failure or approval.
- It must not infer context occupancy from elapsed time or message count.
- It must use actual provider/runtime telemetry with timestamp and source; otherwise display unknown.
- It cannot modify permissions, routing, context policy, budgets or task state.
- Theme/plugin source, dependencies, hooks and permissions require the existing extension supply-chain review.
- A theme must degrade gracefully when animation, sound or custom UI is unsupported or disabled.

Use existing session IDs, task labels and observability fields as the reliable identity cues. Avoid installing a theme pack or mod solely for decoration.

## 8. Skills, tools, languages and installation decisions

### Skills and integrations

No new generic skill, MCP server, plugin, third-party app or language pack is justified by this transcript.

Reuse:
- existing skill authoring and capability registry;
- existing pack manifests and safe installer;
- MCP server-provided skills and trust policy;
- provider adapter compatibility evidence;
- artifact/run and approval contracts;
- Brain and meeting-source ingestion ownership.

An optional app shell or meeting connector should be adopted only after identifying a concrete target consumer, supported upstream interface, license, security posture, data flow, version pin and measurable benefit. No tool was installed or enabled as part of this specification.

### Programming languages

No new programming language is introduced.

- Keep cross-provider contracts and schemas language-neutral.
- Use the existing TypeScript/Node.js Hub and adapter conventions where the owning runtime is TypeScript.
- Use existing Python tooling for repository validators and offline contract checks where appropriate.
- Use provider-native extension languages only inside a provider adapter, never as the canonical workflow definition.
- Do not add a language skill merely because an app or meeting integration exists.

The existing technology capability map and language support matrix remain authoritative. Add a language profile only when an implementation actually requires it and can be validated independently.

## 9. Implementation sequence

This is an adoption sequence within existing platform phases, not a new platform roadmap or service.

| Priority | Work | Owner | Entry condition / exit evidence |
|---|---|---|---|
| P0 | Link this adoption map to canonical docs and preserve ownership boundaries | Distribution repository | README/crosswalk navigation and reviewed source map |
| P1 | Meeting-source adapter spike using synthetic or explicitly approved sample transcripts | Companion/Hub integration | Source provenance, privacy review, extraction fixtures, no task creation without review |
| P1 | Meeting decision/action review queue projection | Engineering OS / Hub UI | Human edits/accept/reject, dedupe, task links and audit tests |
| P2 | Skill-to-app adapter proof of concept for one existing skill | Owning provider/application runtime | Typed inputs, run linkage, per-user connector scopes, app artifact provenance, rollback |
| P2 | Provider-specific app sharing and subscription invocation | Provider adapter | Official supported interface, entitlement evidence, security/billing review and live smoke test |
| P2 | Scheduled meeting follow-up | Existing routine scheduler | Reliable source cursor, idempotency, bounded cost, disable/recovery tests |
| P3 | Cloud/local project workspace parity and mobile check-in | Hub/workspace runtime | H0 gates, threat model, data residency and recovery evidence |

Do not start P2 provider-hosted app work until the official API/client support and exact subscription entitlement are verified. Do not start cloud workspace expansion before existing worker isolation and provider conformance gates are accepted.

## 10. Required implementation-agent workflow

An agent consuming this specification must:

1. Read `ARCHITECTURE.md`, `docs/unified-multi-agent-conversation-orchestration.md`, `docs/ai-native-local-first-companion-and-observability.md`, `docs/workspace-agent-brain-integration.md`, the Brain ingestion/retrieval contracts, MCP server skills adoption, Engineering OS task/approval contracts and the current Hub implementation plan.
2. Inspect current main, open PRs, branches, manifests and schemas before changing anything.
3. Identify the owning runtime repository and exact provider/API interfaces. Do not put Hub runtime code or private meeting transcripts into this public distribution repository.
4. Map all proposed fields to existing schemas and owners before adding a schema or registry.
5. Produce a file-level plan, data-flow diagram, threat model, privacy/retention decision, test plan and rollback plan.
6. Start with synthetic fixtures and read-only/dry-run behavior.
7. Implement one vertical slice at a time; keep connector access, local file access, and external side effects separately permissioned.
8. Add tests for authorization, scope leakage, duplicate ingestion, stale events, malformed transcripts, ambiguous ownership, path traversal, action-bound approval and deletion propagation.
9. Record live provider/client evidence separately from offline contract tests and documentation.
10. Open a reviewable PR; do not merge, deploy, install extensions, connect accounts, enable paid fallback or change organization policy without the required human approval.

## 11. Non-goals

This specification does not authorize:

- A new app marketplace, app runtime, artifact store or skill registry.
- A new meeting database, transcript archive, scheduler, task store or approval system.
- Automatic installation of third-party Claude Apps, themes, mods, connectors or MCP servers.
- Reuse of undocumented Claude desktop internals or subscription authentication state.
- Automatic task creation from unreviewed transcripts.
- Automatic cloud upload of private Brain, project source or meeting content.
- Automatic publishing, sending messages, changing calendars, deploying or merging.
- A new programming language, framework or mandatory language-specific skill.
- Claims that the transcript's product features are available on every plan, platform or provider.

## 12. Source and status limitations

This specification is based on the subtitle transcript supplied by the user and the repository audit performed on 2026-12-10. It does not independently verify the video's product claims or the current availability of Claude Apps, project manager threads, Skills over MCP, themes or Meetings. Product capabilities and plan gates can change. Every future provider-specific implementation must check current official documentation and record exact version, account entitlement, permissions, data flow and test evidence.

**Status:** documentation-only adoption specification. It does not install a skill, language runtime, MCP server, connector, mod, app, or provider integration; it does not change local Brain/AI configuration; and it does not claim that any future runtime phase is complete.
