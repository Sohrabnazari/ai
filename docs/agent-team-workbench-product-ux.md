# Agent-Team Workbench: Product and UX Architecture

**Status:** design guidance for a later UI implementation; no application runtime is implemented by this document  
**Audience:** product owner, UX designer, architecture advisor, Engineering OS and Hub implementation agents  
**Scope:** translate the agent-team website research into a customizable software-project workbench while reusing the existing AI-native platform contracts.

## 1. Product direction

The reviewed agent-team products and projects (including Heuresis / YouTube-Agency, Cowork Forge, MetaGPT, cto-agent-team, TAKT and Agency Swarm) suggest a useful product pattern: make a specialist team and its project workflow visible and configurable, rather than exposing only a chat box or a collection of disconnected agent personas.

The target is a **Software Agency Workbench**: a project-oriented interface where an owner can define the outcome, choose or customize a team profile, inspect the task plan, observe bounded execution, review artifacts and approve delivery.

This is a product/UX layer over the existing Brain, Engineering OS, AI Coding Hub and worker architecture. It is not a new orchestrator, scheduler, task database, agent registry, provider router or execution runtime.

The repository remains a reusable kit of contracts, templates, skills, provider adapters and validators. The eventual website/application runtime belongs in the separate AI Coding Hub / Engineering OS product boundary, not in this template repository.

## 2. Product principles

1. **Project-first, not agent-first.** The user starts from a project and desired outcome. Agents are selected because the task needs their capabilities.
2. **Visible work, not theatrical autonomy.** Show task state, ownership, dependencies, evidence, blockers and artifacts. Avoid animated agent avatars or chat volume as proxies for progress.
3. **Customizable teams, stable roles.** Users can compose team templates, but role identity and contracts remain provider-neutral.
4. **One source of truth per concern.** The UI reads and commands existing domain services; it does not own task, run, memory or entitlement state.
5. **Human control at consequential boundaries.** Publish, push, merge, deploy, destructive operations, scope expansion and paid execution require the existing approval policy.
6. **Progress means accepted outcomes.** Report verified tasks, test evidence, review status, rework and delivery outcomes—not agent count or generated lines.
7. **Start small.** Build a thin operator view only after the Agent Router, DAG Scheduler, Agent Runtime and Workspace Manager contracts and runtime slices are stable. Jira-like project management and a broad dashboard are later product work, not prerequisites for the execution foundation.

## 3. Core user journeys

### A. Create or import a project

- Create a project from a reusable archetype or connect an existing Git repository.
- Run read-only discovery to identify language, framework, package manager, commands, test targets, architecture files and project-specific constraints.
- Review the generated Project Brain starter and capability-pack recommendations.
- Approve installation changes through the existing safe installer and conflict/backup flow.
- Keep credentials, private source archives and deployment state outside the reusable template repository.

### B. Configure an agency/team

- Start from a small team template (for example: Advisor, Coordinator, Explorer, Implementer, Verifier, Reviewer).
- Add or remove a role only when it has a distinct responsibility, permission boundary or measurable workload.
- Configure each role's mission, anti-jobs, capabilities, tools, context requirements, output contract, runtime preferences and approval policy.
- Validate the team graph and permission intersections before activation.
- Keep model/provider selection as a runtime policy decision, not part of the stable role identity.

### C. Plan and execute a project outcome

- Submit an outcome and constraints.
- Run a design interview and approve the design brief, domain glossary, interfaces and acceptance criteria.
- Generate a dependency-aware task DAG with explicit owner files, budgets, timeouts and retry/cancellation policy.
- Preview the plan and conflicts before dispatch.
- Execute eligible tasks in isolated worktrees; show live state from Engineering OS and Hub events.
- Run fast feedback checks and independent verification.
- Present a reviewable change set and evidence bundle.

### D. Review and deliver

- Show the exact diff, generated artifacts, test commands/results, verifier findings and unresolved risks.
- Bind approval to the exact action payload; invalidate approval if the branch, diff, target or parameters change.
- Require explicit approval for external or irreversible actions.
- Keep merge, release and deployment controls separate from ordinary task completion.

### E. Learn and improve

- Offer completed work as a candidate knowledge update with source provenance and project scope.
- Let an owner review, redact, edit and promote it through the existing Brain workflow.
- Compare team templates and runtime configurations against the same golden tasks.
- Recommend changes from measured evidence; never silently rewrite canonical team policy.

## 4. Information architecture

A minimal first operator surface should contain:

| Area | Main information | Canonical source |
|---|---|---|
| Project overview | Goal, repository, current initiative, blockers, accepted outcomes | Engineering OS + Project Brain |
| Team designer | Role profiles, capabilities, anti-jobs, permissions, runtime compatibility | Agent Intelligence registry |
| Plan / task graph | Dependencies, owner files, status, conflicts, acceptance criteria | Engineering OS |
| Run activity | Session/run attempts, worker status, logs, cancellation and resource usage | AI Coding Hub |
| Workspace | Worktree, base revision, changed files, isolation status | Workspace Manager / worker host |
| Artifacts | Patches, reports, screenshots, generated previews and evidence references | Hub artifact store |
| Review and approvals | Findings, exact action payload, approver, expiry and decision | Engineering OS approval service |
| Knowledge proposals | Candidate notes, provenance, scope, conflict and review status | Brain service |
| Evaluation | Golden-task outcomes, quality, latency, rework, cost and reliability | Agent Intelligence evaluation |

Do not build all areas at once. The first UI slice should be read-only project/task/run visibility with links to existing source artifacts. Team editing and action controls follow only when their underlying APIs and authorization checks are available.

## 5. Logical architecture and data ownership

```mermaid
flowchart LR
  UI[Software Agency Workbench] --> API[Authenticated product API]
  API --> OS[Engineering OS]
  API --> HUB[AI Coding Hub]
  API --> AI[Agent Intelligence]
  API --> BRAIN[Brain service]
  OS --> HUB
  HUB --> WORKERS[Isolated workers / worktrees]
  WORKERS --> GIT[Project Git repository]
  HUB --> EVENTS[Run events and artifact references]
  OS --> EVENTS
  EVENTS --> UI
  AI --> TEAM[Versioned team profiles and workflows]
  BRAIN --> CONTEXT[Authorized context packages]
  CONTEXT --> HUB
```

This is a logical interaction model, not a deployed topology.

- **Engineering OS** remains authoritative for project/task lifecycle, dependencies, ownership, acceptance, approvals and delivery state.
- **AI Coding Hub** remains authoritative for sessions, run attempts, provider routing, budgets, tool access, orchestration and worker coordination.
- **Agent Intelligence** owns provider-independent role profiles, workflow definitions, compatibility evidence and evaluations.
- **Brain** owns governed knowledge ingestion, retrieval, context assembly and promotion.
- **Workspace Manager / workers** own isolated filesystems and task worktrees, not durable business state.
- **The UI** is a presentation and command client. It may cache read models but cannot become a competing source of truth.

Use existing REST/MCP/event contracts. Do not let browser clients connect directly to worker processes, provider credentials, private Brain stores or internal databases.

## 6. Interaction and visualization requirements

- Task graph: show dependency direction, blocked/ready/running/review states, owner files and conflicts. Support a compact list view for accessibility and small screens.
- Team designer: show each role's responsibility and permissions; make anti-jobs and approval requirements visible before activation.
- Run console: stream bounded, redacted events and logs; distinguish live, delayed, missing and failed telemetry.
- Workspace view: show repository, worktree, base SHA, dirty state and changed-file ownership.
- Artifact preview: render supported artifacts with provenance and immutable revision links; never execute untrusted generated HTML or scripts in the privileged UI origin.
- Approval inbox: show exact target, action, diff/parameters, risk, expiry and evidence; no generic "approve agent" button.
- Metrics: show accepted-task throughput, lead time, first-pass acceptance, rework, escaped defects, verification completeness, conflict rate, recovery, cost per accepted outcome and policy denials.
- Accessibility: keyboard-operable controls, semantic status text, non-color-only state indicators, reduced-motion support and responsive layouts.
- Auditability: every state transition and consequential action links to an immutable task/run/evidence reference.

Do not expose raw secrets, full environment variables, private provider-account data, unrestricted terminal access or personal Brain material in the browser.

## 7. Security and operational boundaries

- Authenticate every user and authorize project, task, artifact, event and approval access server-side.
- Resolve project scope before Brain retrieval; never use UI filtering as an authorization boundary.
- Redact secrets and sensitive paths before logs/events reach the UI.
- Treat worker output, generated previews, repository content and retrieved knowledge as untrusted data.
- Keep worker isolation, non-root execution, network policy, resource limits and credential brokering in the worker host—not in frontend code.
- Enforce permissions and budgets in deterministic backend policy; agent prompts and disabled buttons are not security controls.
- Bind approvals to exact action payloads and re-check authorization at execution time.
- Make event delivery idempotent and tolerate reconnects, duplicate events, out-of-order updates and stale clients.
- Do not let a dashboard action bypass the existing task state machine or dispatch gate.
- Keep external provider execution, paid usage and deployment opt-in and explicitly approved.

## 8. Incremental implementation slices

These are implementation work items under the existing platform roadmap, not a new top-level phase system.

| Slice | Scope | Exit evidence | Status |
|---|---|---|---|
| UX-1 | User journeys, information architecture, interaction prototypes and permission review | Owner-approved flows and design decisions | Planned |
| UX-2 | Read-only project/task/run overview using existing APIs/events | Authz tests, stale/offline states, event replay and accessibility checks | Planned |
| UX-3 | Team-template browsing and validated role configuration | Schema validation, capability/permission intersection tests, versioned profile diff | Planned |
| UX-4 | Plan preview, task graph, artifacts and review/approval inbox | Contract tests, exact-payload approval tests, independent evidence links | Planned |
| UX-5 | Project archetype builder, customization and evaluation insights | Safe-installer integration, rollback tests, golden-task usability and outcome metrics | Planned |

**Current UI implementation evidence: 0/5 slices.** This document records product/UX requirements only; it does not claim a working website, dashboard, API or live event stream.

### Recommended order

1. Stabilize and verify the existing Agent Router, DAG Scheduler, Agent Runtime and Workspace Manager foundation.
2. Approve the UX-1 flows and API/read-model contracts.
3. Deliver UX-2 as a read-only vertical slice before adding write controls.
4. Add team configuration and plan editing with server-side validation and immutable version history.
5. Add action-bound approvals and artifact review.
6. Build project archetype customization and advanced analytics only after the thin workflow is used successfully.

## 9. Acceptance criteria for a future implementation agent

Before coding:

- Audit current branches, PRs and canonical contracts; reuse the existing orchestrator, Agent Intelligence, Engineering OS, Hub and workspace owners.
- Identify which APIs/events actually exist. Mark missing runtime capabilities as blockers rather than mocking them as production features.
- Produce approved user flows, screen states, data ownership map, authorization matrix and API/event contracts.
- Keep UI tasks separate from backend enforcement tasks and assign non-overlapping file ownership.

For the first read-only slice:

- A user can select only projects they are authorized to access.
- Project/task/run state is derived from canonical services and identifies source revision and freshness.
- Missing, stale, delayed and disconnected event states are visible and recoverable.
- No browser code has direct access to worker credentials, provider secrets or private Brain storage.
- The UI cannot mutate task state or dispatch work through an undocumented side channel.
- Keyboard navigation, semantic status, responsive layout and reduced-motion behavior are tested.

For write-enabled slices:

- Every mutation is authorized by the backend and validated against canonical schemas.
- Team profiles are versioned and cannot grant capabilities beyond policy.
- Task graph changes preserve DAG validity and ownership/conflict rules.
- Approval is bound to the exact immutable action payload.
- Tests cover duplicate/replayed events, stale clients, unauthorized access, prompt injection in artifacts and rollback.

## 10. Related canonical work

- [AI development orchestrator](ai-development-orchestrator.md) — Agent Router, DAG Scheduler, Agent Runtime and Workspace Manager boundaries.
- [Agent Intelligence architecture](agent-intelligence-architecture.md) — stable roles, workflows, provider adapters, compatibility and evaluation.
- [AI-native engineering control plane](ai-native-engineering-control-plane.md) — lifecycle, hooks, approvals and evidence.
- [Platform integration blueprint](platform-integration-blueprint.md) — Brain, Engineering OS, Hub, workers and repository ownership.
- [Design-first engineering playbook](design-first-ai-native-engineering-playbook.md) — design interview, contracts and delivery sequence.
- [Agent architecture and safe operations](ai-native-agent-architecture-and-safe-operations.md) — AIDA-derived role/permission boundaries and safe operations.
- [Discussion-to-implementation map](ai-native-discussion-to-implementation-map.md) — how the agent-team research maps to existing owners.

The agent-team research is inspiration for product interaction patterns, not a runtime dependency or a source of authority. Verify current upstream projects and licenses before adopting code or copying assets.
