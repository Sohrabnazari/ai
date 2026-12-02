# Software Agency Department Blueprint

**Status:** implementation-ready domain/workflow blueprint; not a deployed agency runtime  
**Audience:** engineering owner, product/solution advisor, delivery coordinator, implementation agents and reviewers  
**Canonical platform:** Global Brain / Project Brain, Engineering OS, Agent Intelligence, AI Coding Hub and isolated workers

## 1. Purpose and boundary

This document describes how to operate a software-delivery department using the existing AI Native Software Engineering platform. It translates the Software Agency OS discussions into a reusable domain workflow that a future implementation agent can turn into templates, skills, workflow definitions and UI projections.

It is a **department profile**, not a new platform. Reuse the existing owners:

| Concern | Canonical owner | Agency-specific use |
|---|---|---|
| Reusable playbooks, standards, approved lessons | Global Brain / Brain taxonomy | Agency methods, proposal patterns, quality standards |
| Client/project-specific knowledge | Project Brain and its scope policy | Discovery notes, approved requirements, ADRs and delivery history |
| Work items, dependencies, acceptance, evidence | Engineering OS | Leads converted to approved delivery tasks; project milestones and support tasks |
| Role definitions, context manifests, workflows and evaluations | Agent Intelligence | Agency specialist profiles and reusable workflow definitions |
| Dispatch, execution attempts, provider capability and run telemetry | AI Coding Hub | Coding, research, test and documentation runs |
| Process/worktree isolation and tool permissions | Worker host / execution infrastructure | Isolated client/project workspaces |
| Website/dashboard | Existing companion and observability contracts | Read-only projection and approved command surface over the canonical APIs/events |

Do not add another CRM database, project-management system, task ledger, agent registry, scheduler, Brain database, provider router, usage ledger or orchestration runtime to this repository. If a future agency product needs CRM or billing, integrate a separately selected system through an explicit adapter and retain its ownership boundary.

## 2. Agency operating lifecycle

The agency workflow is a gated lifecycle. A lead is not automatically a project; a proposal is not authorization to execute; a generated artifact is not client-approved delivery.

```mermaid
flowchart TD
  A[Lead / request intake] --> B[Qualification]
  B -->|Not a fit| X[Decline / archive with reason]
  B -->|Qualified| C[Discovery and problem framing]
  C --> D[Solution options and estimate]
  D --> E[Human-approved proposal]
  E -->|Accepted| F[Project kickoff and access review]
  E -->|Rejected / expired| Y[Close opportunity]
  F --> G[Requirements and acceptance baseline]
  G --> H[Architecture and delivery plan]
  H --> I[Build / integrate]
  I --> J[Independent QA and security review]
  J -->|Findings| I
  J -->|Accepted| K[Release readiness]
  K --> L[Human-approved release]
  L --> M[Handover and support]
  M --> N[Retrospective and knowledge proposal]
  N --> O[Owner-reviewed Brain promotion]
```

### Stage contracts

| Stage | Required inputs | Required outputs / exit gate | Authority |
|---|---|---|---|
| Intake | Requester, source, problem statement, requested outcome, known constraints | Immutable opportunity record/reference; missing-information list | Human/business owner |
| Qualification | Fit, capability, capacity, risk, conflict and compliance checks | Accept, decline or request information with reasons | Human business owner; agents advise |
| Discovery | Stakeholders, current workflow, domain terms, evidence and constraints | Discovery brief, assumptions, risks, non-goals and measurable outcomes | Human approves scope |
| Solution and estimate | Approved discovery, options, dependencies, delivery risks | Options, architecture outline, estimate range, confidence and exclusions | Advisor prepares; human approves |
| Proposal | Selected option, scope, commercial terms, responsibilities | Versioned proposal and explicit acceptance/expiry status | Human-only external approval |
| Kickoff | Accepted proposal, named owner, access boundaries, repository and environments | Project workspace, scoped Project Brain, initial task plan and access checklist | Human/project owner |
| Requirements | Discovery baseline and stakeholders | Versioned requirements, glossary, acceptance examples and change-control policy | Human approves baseline |
| Architecture and plan | Requirements, constraints, current-state evidence | ADRs where needed, interface contracts, DAG, owner files, test and rollback plan | Human approves material trade-offs |
| Delivery | Approved tasks, context manifests, permissions and budgets | Work products, changed paths, decisions and execution evidence | Bounded agents/workers |
| QA and security | Candidate release, acceptance map and threat/risk context | Independent findings, test evidence, security/privacy checks and residual risks | Independent verifier/reviewer |
| Release | Accepted QA, release notes, migration/rollback plan | Human-approved release decision and traceable deployment record | Human-only |
| Handover/support | Released version, operating docs, known limitations | Client handover, support ownership, incidents and follow-up tasks | Human/client owner |
| Learning | Verified outcomes, review findings and approved artifacts | Draft retrospective/ADR/skill/Brain proposal with provenance | Owner-reviewed promotion |

A stage can be blocked, returned for clarification or closed. Do not fabricate a linear success state when evidence is missing. Keep stage-specific opportunity/proposal status in the domain integration that owns it; once work becomes engineering execution, Engineering OS remains the task-state authority.

### Engineering delivery sub-lifecycle

The commercial agency lifecycle above governs opportunity intake, qualification, proposal and client handover. Once a project is approved, its **software-engineering delivery** follows this focused nine-stage workflow. This is a nested project workflow, not a replacement for the agency lifecycle or Engineering OS.

1. **Discovery and intake:** clarify the request, current system, users, constraints and desired outcome; record unknowns and source evidence.
2. **Product definition:** prepare the PRD or lightweight brief, user stories, non-goals, acceptance examples and success measures; obtain product-owner approval.
3. **Research and architecture:** inspect the repository and canonical docs, compare options, define module boundaries and interfaces, record ADRs and failure/migration strategy; obtain approval for material trade-offs.
4. **UX/UI design:** define user journeys, information architecture, responsive layouts, loading/empty/error states, accessibility and design-system constraints before implementation where the change needs a user interface.
5. **Planning and task DAG:** decompose approved work into dependency-aware tasks with one owner, explicit file scopes, base revisions, isolated worktrees, test-impact plans, budgets and exit criteria.
6. **Implementation:** build a thin vertical slice, use TDD/short feedback loops and run bounded independent tasks concurrently only after shared contracts are agreed.
7. **Testing and independent review:** run checks selected from project metadata, capture commands and exit codes, perform security/accessibility/browser checks as applicable, and use a reviewer independent from the builder.
8. **Delivery:** prepare the PR, evidence bundle, release notes and rollback plan; merge, release and deployment remain human-approved.
9. **Knowledge compounding:** update project docs/ADRs and propose reusable skills or Brain notes only from verified evidence, preserving scope, provenance and owner-reviewed promotion.

Each stage must have explicit inputs, outputs, owner, acceptance gate, failure/return path and evidence. Stages may be skipped only when the change genuinely does not need them; document the reason. Parallelism is allowed inside a stage only for dependency-ready tasks with disjoint write scopes and isolated worktrees. Reuse Engineering OS for task state, AI Hub for run state/policy/budget/audit, Agent Intelligence for role contracts and the existing Brain for scoped knowledge. Do not create another nine-stage engine or state store.

## 3. Specialist team design

Use stable provider-neutral Agent Intelligence roles. These are profiles and skill bundles, not a mandate to create a permanent bot for every title.

| Specialist profile | Primary responsibility | Anti-jobs / authority boundary |
|---|---|---|
| Agency Coordinator | Coordinates opportunity/project workflow and dependencies | Cannot approve scope, pricing, contracts or delivery on behalf of a human |
| Business / Product Analyst | Discovery, domain glossary, requirements and acceptance examples | Cannot invent stakeholder agreement or silently expand scope |
| Solution Architect | Options, system boundaries, ADRs, interfaces and risk analysis | Cannot approve its own architecture proposal or change production |
| Delivery Planner | Estimates, decomposes approved scope into tasks and milestones | Estimates are ranges with assumptions, not guarantees |
| Frontend / Backend / Platform Implementer | Executes bounded implementation tasks | Writes only assigned owner files in isolated worktrees |
| QA / Test Engineer | Test strategy, regression, browser and integration verification | Cannot hide failures or self-certify implementation |
| Security / Privacy Reviewer | Threat modelling, permissions, dependency and data-flow review | Read-only by default; cannot waive policy |
| Release / Operations Engineer | Release checklist, observability and rollback preparation | No production deployment without explicit action-bound approval |
| Client Success / Handover Specialist | Prepares status, documentation, handover and support summaries | Cannot send messages, make commitments or disclose data without approval |
| Knowledge Curator | Proposes reusable patterns and retrospective findings | Cannot promote its own output to canonical knowledge |

One agent may perform multiple profiles in a small engagement if permissions and independent-review requirements remain intact. The builder and final reviewer must be independent for material changes. Role profiles must reuse the existing Agent Intelligence schema, context compiler, policy and evaluation contracts.

## 4. Canonical artifacts and data flow

Keep artifacts versioned and linked to the owning system. Avoid copying full source documents into multiple databases.

| Artifact | Minimum content | Canonical storage/owner |
|---|---|---|
| Opportunity brief | Request source, desired outcome, fit, constraints, decision and owner | External CRM adapter or approved project intake record |
| Discovery brief | Actors, current state, evidence, assumptions, glossary, goals/non-goals, risks | Project Brain source artifact; approved references in Engineering OS |
| Proposal | Version, scope, deliverables, exclusions, estimate range, terms, expiry and acceptance evidence | Contract/proposal system; never a prompt-only state |
| Project charter | Accepted scope, stakeholders, communication policy, budget, milestones and approvals | Project system reference plus Engineering OS project metadata |
| Requirements baseline | Versioned requirements, acceptance examples, domain glossary and change history | Project Brain / canonical project documents |
| Architecture decision | Context, options, trade-offs, decision owner, status and supersession | ADR source file; Brain indexes with provenance |
| Delivery plan | DAG, dependencies, owner files, runtime needs, budgets, verification and approval gates | Engineering OS |
| Execution evidence | Base SHA, branch/worktree, changed paths, commands, exit codes, artifacts, model/runtime metadata | Hub run plus Engineering OS evidence reference |
| QA/release report | Acceptance map, findings, residual risks, release/rollback checklist | Project artifacts and Engineering OS evidence |
| Handover pack | Delivered scope, deployment version, operations, known issues, support route | Project source artifacts |
| Retrospective | Outcome metrics, causes, lessons, evidence links and proposed reusable changes | Draft Brain proposal; owner-reviewed promotion |

Data flow rules:

1. External/client content enters through an authorized, scope-aware intake path.
2. Original documents remain authoritative; indexes and summaries are derived views with source references and hashes/revisions.
3. Client/project data is private to its project scope by default. Global reuse requires redaction, rights review and explicit owner approval.
4. Context manifests include only authorized sources and retain provenance, trust, freshness and sensitivity.
5. Agents receive the minimum data required for their task. A role title does not grant access.
6. Task/run events are projected into the existing dashboard; no second status ledger is created.
7. Knowledge promotion is draft-first. A successful project does not automatically make client material reusable.

## 5. Client communication and commercial safety

Treat communication, commitments and commercial actions as external side effects.

- Agents may draft proposals, status reports, questions, release notes and handover documents.
- A human must approve sending email, chat, proposals, invoices, contracts, applications, public posts or client-facing commitments.
- No agent may accept a contract, change price, promise a delivery date, issue a refund, authorize spending or expand scope.
- Store approval against the exact content/recipient/action/version. Any change invalidates the approval.
- Separate internal notes from client-visible artifacts. Apply explicit classification and redaction before sharing.
- Do not place client secrets, credentials, personal data or proprietary source in public repository fixtures or reusable prompts.
- Keep client identity and access credentials in approved secret stores and runtime boundaries, never in Brain notes, tickets, logs or model context by default.
- Use synthetic clients and test identities for automated acceptance tests. Never use a developer's personal SSO or production client identity as a test fixture.

## 6. Website and operator experience

The agency website is an operator-facing projection over existing APIs/events, not the source of truth.

Recommended navigation:
- **Pipeline:** opportunities and qualification decisions, with source/freshness and human-owned next actions.
- **Discovery:** approved briefs, open questions, assumptions and stakeholder decisions.
- **Projects:** scope, milestones, delivery health, risks and links to canonical artifacts.
- **Team:** role/profile catalogue, current assignments, capability evidence and workload.
- **Workflows:** stage graph, dependencies, retries, blocked steps and handoffs reconstructed from events.
- **Artifacts:** proposals, requirements, ADRs, diffs, test reports, previews and handover documents with access checks.
- **Approvals:** exact pending actions, payload/version, requester, approver, expiry and audit outcome.
- **Quality and operations:** test evidence, incidents, release status, support work and measured outcomes.
- **Knowledge:** draft lessons and promotion queue, with provenance and scope.

UI rules:
- Read state from the owning APIs and event projections. Never write directly to another subsystem's database.
- Show whether a value is authoritative, derived, stale, estimated or unverified.
- Explain blocked/waiting states and identify the human or dependency needed next.
- Distinguish an agent's proposed action from an approved/executed action.
- Use SSE or the existing event transport for live updates; support reconnect/replay using event IDs and fall back to a fresh snapshot.
- Enforce authorization server-side for every project, artifact and approval action.
- Do not expose cross-client data through global search, shared dashboards, caches or analytics.

## 7. Metrics and evaluation

Measure accepted delivery outcomes, not agent count, token volume or activity.

| Dimension | Example measure | Guardrail |
|---|---|---|
| Pipeline quality | Qualified-to-proposal and proposal-to-accepted conversion | Segment by source and engagement type; do not optimize by pressuring clients |
| Discovery quality | Requirement changes caused by missed assumptions after kickoff | Track severity and cause, not just count |
| Delivery | Lead time, cycle time, throughput and blocked time | Compare equivalent work classes and report sample size |
| Quality | Escaped defects, change-failure rate, flaky tests and rework | Never trade security or acceptance for speed |
| Verification | Acceptance criteria with direct evidence; independent-review findings | Agent self-report is not evidence |
| Economics | Human hours, verified provider usage/cost and infrastructure cost per accepted outcome | Include retries, rework and supervision |
| Autonomy | Human interventions, rejected actions and approval latency | Lower intervention is not always better; preserve necessary approvals |
| Client outcomes | Agreed outcome attainment, support load and satisfaction evidence | Do not infer sentiment from private communications without authorization |
| Knowledge | Reuse rate of reviewed patterns and correction/supersession rate | Raw conversation volume is not knowledge quality |

Use golden engagements/tasks with synthetic or permissioned data. Compare a single-agent baseline with the proposed team on equivalent scope, quality thresholds, cost, latency and human intervention. Keep sample size and confidence visible. Do not claim productivity improvement until repeated evaluation supports it.

## 8. Phased implementation plan for a future agent

| Phase | Deliverable | Acceptance / exit criteria |
|---|---|---|
| A1 — Domain and authority mapping | Domain glossary, lifecycle states, system-of-record map and explicit non-goals | Every state/artifact has one owner; no duplicate task or memory store |
| A2 — Workflow templates | Intake, qualification, discovery, proposal, kickoff, delivery, QA, release, support and retrospective templates | Each stage has typed inputs/outputs, human gates, failure/return paths and examples |
| A3 — Agent profiles | Reusable specialist profiles mapped to existing Agent Intelligence contracts | Capabilities, anti-jobs, context, permissions, output and evaluation are explicit |
| A4 — Thin vertical slice | Synthetic lead → discovery → approved project → one isolated delivery task → independent verification → draft handover | End-to-end traceability; no client communication or production side effect |
| A5 — Operator UI projection | Pipeline/project/workflow/approval/artifact views over existing APIs/events | Authorization, provenance, reconnect, stale-state and cross-project isolation tests pass |
| A6 — Controlled pilot | One permissioned project with human approvals and measured baseline | Security review, rollback, quality/cost metrics and owner acceptance documented |
| A7 — Learning and scale | Reviewed retrospectives, reusable patterns and evidence-based expansion | Knowledge promotion reviewed; scale only where golden-task evidence justifies it |

**Initial implementation should stop after A4 unless the A4 evidence and owner review justify UI and pilot work.** Do not start by deploying a multi-agent swarm or a large dashboard.

## 9. Personal Visibility OS boundary

The Personal Visibility OS discussion (identity, personal brand, networking, career opportunities and social publishing) is a separate domain/workspace, not part of the software agency delivery workflow.

It may reuse the same generic BrainSystem capabilities—scoped knowledge, role profiles, scheduled workflows, opportunity records, evidence, approvals and analytics—but must have:
- a distinct domain model and project/private-data scope;
- separate permissions and external-account integrations;
- explicit human approval before publishing, replying, messaging or submitting applications;
- source, freshness and confidence on discovered opportunities;
- no sharing of personal relationship, career or identity data with agency/client projects.

Do not add Personal Visibility OS product folders, schemas or private data to this generic engineering repository. If pursued, specify it as a separate department/product using the same platform contracts.

## 10. Implementation-agent instructions

When implementing this blueprint:

1. Read this document and the canonical authorities listed in §1 before proposing code.
2. Audit the current branches, PRs, schemas, workflow catalog, Agent Intelligence registry, Engineering OS contracts and companion UI before creating artifacts.
3. Reuse existing schema types and status vocabularies. If a needed concept is missing, propose the smallest extension at its canonical owner.
4. Keep this repository limited to generic templates, skills, schemas, fixtures, validators and documentation. Put private agency runtime, client data, credentials and deployment state in their proper systems.
5. Start with A1 and A2 as versioned workflow definitions/templates; do not create a new orchestrator or CRM.
6. Use synthetic data, deterministic fake adapters and isolated worktrees for tests.
7. Add negative tests for cross-client access, missing approvals, stale context, proposal/version mismatch, scope expansion, secret leakage, duplicate events and worker cancellation.
8. Record exact commands, outputs and exit codes. A workflow startup failure is not a test pass.
9. Keep external communication, commercial commitments, merge, release and deployment human-gated.
10. Report contract coverage, runtime evidence and accepted completion separately.

## 11. Related canonical references

- [AI Native engineering control plane](ai-native-engineering-control-plane.md)
- [Discussion-to-implementation map](ai-native-discussion-to-implementation-map.md)
- [Design-first engineering playbook](design-first-ai-native-engineering-playbook.md)
- [Agent Intelligence architecture](agent-intelligence-architecture.md)
- [AI development orchestrator](ai-development-orchestrator.md)
- [Multi-agent team operating model](../packs/multi-agent-orchestration/team-operating-model.md)
- [Local-first companion and observability](ai-native-local-first-companion-and-observability.md)
- [Task state machine](task-state-machine.md)
- [Brain taxonomy and scope policy](brain-taxonomy.md)
