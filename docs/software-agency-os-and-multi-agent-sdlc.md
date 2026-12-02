# Software Agency OS and Multi-Agent SDLC

**Status:** design specification and future implementation-agent guidance  
**Audience:** engineering owner, architecture advisor, AI Coding Hub implementers, agent-runtime authors and reviewers  
**Purpose:** consolidate the Software Agency OS, agent-team research and stage-gated SDLC discussions into one implementation-oriented design that reuses the existing AI Native platform.

## 1. Executive decision

Build the Software Agency as a **specialized engineering department on top of the existing AI Native platform**, not as a separate agent framework or independent orchestration product.

The agency provides:
- A reusable set of software-delivery roles and capabilities.
- A stage-gated workflow from idea to accepted delivery and reviewed knowledge.
- Structured task contracts and dependency-aware delegation.
- A human-facing project workspace for tasks, agents, artifacts, approvals, test results and previews.
- Provider/runtime adapters so the same role can run through the developer's supported native coding agent, a cloud worker or an approved local worker.

The existing platform remains authoritative:
- **Engineering OS:** initiatives, task DAG, ownership, leases, acceptance criteria and approvals.
- **AI Coding Hub:** run/session state, routing, policy, budgets, dispatch, retries, usage and audit.
- **Agent Intelligence:** role profiles, context manifests, skills, capability policy and evaluation.
- **Brain systems:** scoped knowledge, source provenance, retrieval and reviewed promotion.
- **Workspace Manager / worker runtime:** isolated worktrees, process execution and task artifacts.
- **Project repository:** source code, project instructions, ADRs and project-specific truth.

Do not add a second orchestrator, scheduler, task database, Brain, agent registry, provider router, usage ledger or event ledger.

## 2. Software Agency team model

Roles describe **responsibilities**, not permanent bot instances. The coordinator should instantiate or assign only the capabilities required by a task. A small project may combine roles; a large project may assign separate specialists. Never optimize for the number of agents.

| Role | Responsibility | Typical outputs | Anti-jobs |
|---|---|---|---|
| Human owner / Product owner | Owns outcome, priorities, constraints, risk acceptance and irreversible approvals | Approved brief, scope decisions, acceptance and release decisions | Delegating accountability to an agent |
| CTO / Architecture advisor | Challenges assumptions, facilitates design decisions, reviews system boundaries and trade-offs | Architecture brief, ADR proposals, interface decisions, risk register | Quietly changing approved scope or self-approving |
| Product manager | Clarifies users, problems, value, requirements and acceptance examples | PRD, user stories, non-goals, success measures | Inventing business decisions when evidence is missing |
| Project manager / Engineering coordinator | Plans stages, dependencies, owners, leases, schedule and blockers | Task DAG, assignments, status and escalation | Owning a second task state or bypassing policy |
| Research / Repository analyst | Inspects existing code, documentation, dependencies and external evidence | Repository map, evidence pack, options and gap analysis | Writing implementation code unless separately assigned |
| UX/UI designer | Defines flows, information architecture, interaction states and design system usage | User flows, wireframes/specifications, responsive and accessibility criteria | Treating mockups as implemented behavior |
| Frontend engineer | Implements accessible UI and client integration | Components, pages, client tests and visual evidence | Editing backend-owned contracts without coordination |
| Backend engineer | Implements domain services, persistence, APIs and integrations | Schemas, migrations, services, API tests and observability | Owning client-only UX decisions |
| QA / Test engineer | Defines risk-based verification, test strategy and reproducible defect reports | Test plan, automated tests, coverage and defect evidence | Marking unrun checks as passed |
| Independent reviewer | Reviews diff, architecture, security, maintainability and evidence independently | Findings, severity and review decision | Editing the implementation or approving its own work |
| DevOps / Release engineer | Prepares CI, deployment, rollback and operational readiness | Pipeline changes, release checklist, runbook and rollback plan | Deploying or changing production without approval |
| Knowledge curator | Proposes durable, scoped learnings with provenance | ADR updates, project knowledge proposals and reviewed notes | Promoting unverified agent output into canonical memory |

### Role identity and model assignment

- Use stable provider-neutral role IDs; do not make a role synonymous with Claude, Codex, OpenCode or a particular model.
- Resolve the actual runtime/model from verified capability, authentication, entitlement, usage and policy evidence at dispatch time.
- Keep the advisor role separate from the execution coordinator role. The conversational labels **Sol (CTO/advisor)** and **Luna (execution coordinator)** may be retained as optional display aliases, not as hard-coded platform identities.
- A lead agent may advise and review, while a separate coordinator manages task execution. The same model may fill both roles in a small workflow, but the permissions and responsibilities remain distinct.
- The builder never verifies or approves its own output. The reviewer/verifier must be independent for material changes.

## 3. Nine-stage agency SDLC

The agency-level lifecycle is:

**Discovery & intake → Product definition → Research & architecture → UX/UI design → Planning & task DAG → Implementation → Testing & independent review → Delivery → Knowledge compounding**

This is a **workflow template**, not a mandatory nine-agent pipeline. Tailor stages to the change: a documentation-only change can skip UX design; a cross-service product feature should not skip architecture and interface review.

| Stage | Purpose | Required inputs | Required outputs | Exit gate |
|---|---|---|---|---|
| 1. Discovery & intake | Understand the request, existing system and intended outcome | User request, project context, repository state | Intake brief, stakeholder/user, problem statement, constraints, initial risks | Owner confirms the problem and priority; unknowns are explicit |
| 2. Product definition | Define value, scope and observable success | Approved intake, user/domain evidence | PRD or lightweight brief, user stories, non-goals, acceptance examples, success metrics | Product owner approves scope and acceptance |
| 3. Research & architecture | Inspect existing implementation and choose a safe design | PRD, codebase, canonical docs, technical constraints | Repository findings, alternatives, architecture proposal, ADR/interface contracts, migration and failure plan | Owner approves material trade-offs and public contracts |
| 4. UX/UI design | Define user journeys and interaction behavior | Approved requirements, domain language, design system | Information architecture, flows, responsive states, accessibility and error/loading/empty-state specs | Product/design owner approves experience before UI implementation |
| 5. Planning & task DAG | Convert approved design into independently executable work | Approved PRD/design/contracts | Task DAG, dependencies, owners, file scopes, worktrees, test-impact plan, estimates and budgets | Every task is bounded, dependencies are acyclic, shared contracts are settled |
| 6. Implementation | Build the smallest useful vertical slice and then remaining tasks | Approved task contracts, base revision, context manifest | Code changes, migrations if authorized, tests, implementation notes and draft PR artifacts | Worker returns a diff and actual command/exit-code evidence within scope |
| 7. Testing & independent review | Verify behavior, security, quality and acceptance | Candidate diff, acceptance criteria, project test metadata | Test results, defect list, independent review, risk disposition and evidence bundle | Required checks pass or exceptions are explicitly accepted by the owner |
| 8. Delivery | Prepare and perform approved publication/release actions | Verified candidate, approvals, release policy | Draft/ready PR, release notes, deployment/rollback plan and operational handoff | Human explicitly approves merge, release and deployment; no agent self-approval |
| 9. Knowledge compounding | Preserve reusable, verified learning | Accepted PR, ADRs, test/incident evidence and source provenance | Updated project docs, proposed Brain notes, reusable skills/templates and retrospective | Owner reviews promotion; provenance, scope, privacy and supersession are preserved |

### Stage contracts

Each stage must use a versioned task/stage envelope containing:
- workflow, stage, task, project and correlation/parent references.
- Contract version, owner, assigned role and permitted runtime capabilities.
- Input artifact references with source, revision/hash, scope, sensitivity and freshness.
- Expected output schema and artifact references.
- Acceptance criteria and validation commands.
- Dependencies, timeout, retry policy, cancellation behavior and escalation owner.
- Tool permissions, write scope, network policy and budget.
- Approval requirement and immutable approval reference where applicable.

A stage transition is not accepted because an agent says "done". The owning service validates required outputs and evidence, then the canonical state owner records the transition. Retries create traceable attempts; they must not erase failed attempts or duplicate side effects.

### Sequential gates with controlled parallelism

The stages are ordered, but tasks **inside a stage** may run concurrently when:
1. Dependencies are satisfied.
2. Each task has an explicit file/resource write scope.
3. Shared contracts have already been agreed.
4. Tasks use isolated worktrees or equivalent workspace isolation.
5. The Hub enforces concurrency, budget, timeout, cancellation and retry policy.

Prefer a sequential, understandable default with bounded parallelism for independent work. Never let several agents edit the same files in a shared checkout.

## 4. Agent-framework research: borrow patterns, keep the platform neutral

The framework discussion reviewed several different approaches. They solve different parts of the problem and should not be treated as mutually exclusive complete platforms.

| Reference | Useful pattern to study | Potential application | Main caution |
|---|---|---|---|
| YouTube-Agency | Agency/department architecture and role-oriented organization | Organize software delivery as a coherent specialist team with clear departments and handoffs | Do not copy a large fixed agent roster or couple roles to one framework |
| Cowork Forge | Lifecycle orchestration, durable artifacts and a visible work surface | Make project stages, deliverables and workflow state inspectable by humans | Verify what is durable state versus UI presentation; do not duplicate Engineering OS |
| MetaGPT | SOP-driven role collaboration and structured artifacts between roles | Encode repeatable stage inputs/outputs and explicit handoffs | SOP prompts alone do not enforce permissions, task ownership or verification |
| cto-agent-team | Dispatch, leases/ownership and verification-oriented execution | Inform coordinator behavior, worker claims and completion checks | Reuse existing Hub/Engineering OS lease and acceptance contracts |
| TAKT | Declarative team/topology and workflow configuration | Express role composition and task routing as versioned configuration | Keep configuration provider-neutral and validate it; avoid a second registry |
| Agency Swarm | Configurable agents, tools and inter-agent communication | Prototype specialist composition and tool-bound interfaces | Prevent unbounded agent-to-agent messaging, duplicated memory and uncontrolled tool access |

These are **research references and pattern sources**, not an adoption decision or a claim that their current upstream versions satisfy the platform's requirements. Before implementing any adapter, the implementation agent must re-check the exact upstream repository, license, maintenance status, security model, persistence behavior, API and version.

### Selection criteria

Evaluate candidates against the same golden tasks and score evidence for:
- Contract compatibility with Engineering OS and AI Hub.
- Durable state, idempotency, retries, cancellation and recovery.
- Dependency DAG support and safe bounded concurrency.
- Worktree/workspace isolation and explicit file ownership.
- Provider/model neutrality and local-runtime support.
- Least-privilege tools, network controls and action-bound approvals.
- Artifact provenance, event observability and auditability.
- Independent verification and reproducible evaluation.
- Developer experience, operability, upgrade burden and total cost.

Do not select a framework because it has the largest number of agents, most impressive demo, or most convenient UI. Prefer the smallest replaceable component that satisfies a demonstrated gap. Keep the current native-agent workflow as the baseline for comparison.

## 5. Human-facing Software Agency workspace

The website is the **operator and team experience**, not the workflow engine or source of truth. It should be a responsive web application integrated with the existing AI Hub and Engineering OS APIs. Next.js/React is a proposed implementation direction, not a reason to create a new backend authority.

### Primary information architecture

| Area | What users need to see/do |
|---|---|
| Overview | Project health, current stage, active blockers, upcoming approvals and recent accepted outcomes |
| Projects | Brief/PRD, repository, architecture decisions, milestones, stage status and delivery health |
| Agency team | Human owners, agent role profiles, current assignments, verified capabilities and availability |
| Workflow | Live DAG/graph of stages and tasks, dependencies, loops, retries, blocked/failed paths and event timestamps |
| Task board | Task owner, lease, acceptance criteria, dependencies, worktree/branch, status, logs and handoff |
| Design & planning | PRD, research, ADRs, UX flows, interface contracts and approved task breakdown |
| Artifacts | Diffs, PRs, build/test reports, screenshots, design files and access-controlled website previews |
| Quality & review | Test matrix, check exit codes, independent reviewer findings, security risks and acceptance evidence |
| Approvals | Exact action payload, requested scope, policy reason, approver, expiry and decision history |
| Knowledge | Project-scoped decisions, provenance, freshness and proposed reusable learning |

### UI behavior requirements

- The workflow graph is reconstructed from canonical task/run/event records. Browser state is a projection, never an independent task database.
- Show the nine lifecycle stages at the project level and the task DAG beneath the active stage. Show loops, retries and failed paths rather than drawing only a happy-path progress bar.
- Distinguish proposed, ready, running, blocked, failed, cancelled, verified, awaiting-approval, approved and delivered.
- Every node, artifact, decision and approval links to its canonical source and event/evidence IDs.
- Use realtime updates through the existing event/outbox/realtime gateway contract; reconcile missed events from canonical APIs after reconnect.
- Show stale, unavailable or unverified telemetry explicitly. Never infer "healthy" from a missing event.
- Allow only mutations already supported by authorized owner APIs (for example assign, request approval or cancel). Re-check policy server-side and bind approvals to the exact action payload.
- Protect prompts, logs, personal data, private Brain content and secrets. Default to redacted summaries and permission-checked artifact previews.
- A team member must be able to use the baseline workflow with their existing supported coding agent; personal API keys, paid decision services, local models and advanced routing remain optional.
- Website previews and screenshots are artifacts from isolated project runs, not permission to publish externally.

### Benefits

- Gives engineers and stakeholders one traceable view from intake to accepted PR.
- Makes agent assignments, task ownership, blockers and verification visible instead of relying on chat history.
- Makes approvals explicit and reviewable.
- Makes website/UI work easier to inspect through previews and test evidence.
- Reduces status meetings and manual coordination without hiding failures or creating another source of truth.

## 6. Local and cloud execution are interchangeable worker profiles

The Software Agency must not assume every developer has the same provider account, paid plan, model or hardware.

- Native CLI agents remain the default team baseline when supported by the project.
- A cloud worker or local worker is selected only when runtime, model, authentication, entitlement, usage, policy and budget evidence permit that exact task.
- The previously discussed local profile—Claude as design/review lead and a local Qwen3 32B Q4 candidate through OpenCode with Ollama or llama.cpp—remains an optional benchmark configuration, not a required dependency.
- The hardware exploration used a **€3,500** budget, a **32B** target and **single-model concurrency**. The Mac mini M5 Pro 64GB and RTX 3090 workstation were comparison candidates; hardware selection and sustained model performance must be validated independently before procurement or runtime claims.
- Use the existing [Supervised Local Agent Execution Worker](supervised-local-agent-execution-worker.md) contract. Engineering OS owns the task; Hub owns run/policy/budget/audit; Workspace Manager owns the worktree; the local controller is only a bounded runtime bridge.
- No silent cloud/API fallback, account rotation, credential exposure, shared-checkout editing, autonomous merge or deployment. A local worker cannot verify or approve its own output.

This separation lets the agency use local compute when it is suitable without coupling the agency workflow to a particular Mac, GPU, model family or CLI.

## 7. Implementation plan for a future AI agent

This document does not create a new roadmap counter. Map implementation to the existing design-first D1–D7 roadmap and current Hub/Engineering OS milestones.

1. **Audit and reconcile:** inspect current main, all open PRs and stacked bases; read the canonical task, ownership, lease, event, Agent Intelligence, provider and local-worker contracts. Identify which parts of this design already exist.
2. **Contract mapping:** create a traceability table from each stage/role/UI action to its canonical owner, API/schema, event and approval rule. Resolve conflicts before adding code.
3. **Documentation and templates:** add stage/task contract examples, role profiles, stage exit criteria and one sample workflow using existing registries and schemas.
4. **Read-only workspace vertical slice:** use synthetic fixtures to render a project, nine-stage lifecycle, task DAG, event history, artifacts and blockers. Do not add mutation endpoints yet.
5. **Controlled workflow integration:** integrate only existing authorized APIs for assignment, task start/cancel, approval request and artifact navigation. Add policy and action-binding tests.
6. **One-project pilot:** run a small website or feature delivery through intake to draft PR. Keep parallelism low, use isolated worktrees, require independent verification and human approval.
7. **Evidence-based expansion:** benchmark native single-agent, coordinated native agents, optional framework adapters and local worker on equivalent golden tasks. Expand only when accepted outcomes improve without unacceptable cost, rework, conflicts or risk.

### Required tests and evidence

- Stage transition tests: missing input/output, rejected approval, timeout, retry, cancellation, duplicate event and stale event.
- DAG tests: cycle rejection, dependency ordering, concurrent disjoint ownership, conflicting file ownership and lease expiry.
- Permission tests: unauthorized project, tool, path, network, artifact and external action are denied.
- UI tests: all lifecycle states, retry loops, offline/reconnect, stale telemetry, missing evidence, access denial and responsive layouts.
- Workflow tests: one successful end-to-end synthetic project and representative failure paths.
- Independent review confirms that task state, run state, artifacts and approvals still come from their canonical owners.
- Benchmarks report median lead time, first-pass acceptance, rework, escaped defects, conflict rate, recovery, context/usage cost and human acceptance. Agent count and lines of code are not success metrics.

### Definition of done

- [ ] Each role and stage maps to one canonical owner and versioned contract.
- [ ] The agency works with the existing platform and does not create duplicate state or orchestration.
- [ ] The project workspace is a traceable projection of real task/run/event state.
- [ ] Stage gates, task ownership, retries, cancellation and permissions are enforced outside model prompts.
- [ ] Parallel workers use isolated worktrees and disjoint write scopes.
- [ ] Required checks and independent review have actual evidence.
- [ ] Provider and local-worker choices are optional and evidence-gated.
- [ ] Merge, release, deployment and knowledge promotion remain human-approved.
- [ ] A pilot demonstrates measurable accepted-outcome improvement before wider rollout.

## 8. Relationship to existing repository work

Reuse rather than recreate:
- PR #156 — AI Native control plane, local-first companion and workflow observability.
- PR #164 — design-first engineering playbook and discussion-to-implementation map.
- Merged PR #20 — provider-neutral multi-agent orchestration pack and team operating sequence.
- PRs #42, #53 and #59 — orchestration roles, task contracts, DAG and Workspace Manager boundaries.
- PR #48 — Agent Intelligence role/context/evaluation contracts.
- PR #87 — deterministic agent routing.
- PR #96 — offline operation and local-model readiness.
- PR #163 — optional Jev/AvalAI decision integration; it must not override deterministic policy.
- PR #165 — provider-neutral usage-to-capacity integration; capacity evidence does not itself authorize dispatch.
- Existing Second Brain, Engineering OS, task state, ownership, event, provider and supervised-local-worker documents.

**Repository boundary:** keep this public repository focused on reusable contracts, templates, examples, validators and documentation. The private AI Hub runtime, live dashboard deployment, local controller, credentials, provider sessions and personal Brain data belong in their existing runtime/private repositories.

**Implementation status:** design guidance only. This document does not claim that a Software Agency dashboard, multi-agent runtime, local model worker or nine-stage automation pipeline has been deployed or verified.


## 9. Commercial lifecycle, client boundaries and approval controls

The nine-stage SDLC starts at discovery/intake. For agency operations, qualify a request before committing delivery capacity or creating an engineering project. Treat the following commercial sub-states as domain workflow states owned by the approved CRM/proposal integration or project intake adapter—not as a replacement Engineering OS task state machine:

`new → qualifying → qualified / declined → discovery → solution_review → proposal_draft → proposal_approved → proposal_sent → accepted / rejected / expired → kickoff_ready`.

A proposal becoming `accepted` is the explicit gate for project kickoff. The state transition must reference the exact proposal version and acceptance evidence. An amended proposal invalidates earlier acceptance for the changed scope. Do not infer acceptance from an email reply, agent-generated summary or verbal note without an authorized human recording the decision.

### Commercial artifacts

| Artifact | Required information | Owner |
|---|---|---|
| Opportunity/intake | Source, requester, problem, desired outcome, constraints, qualification owner and decision reason | CRM/intake integration |
| Discovery brief | Stakeholders, current process, evidence, assumptions, domain glossary, risks, goals and non-goals | Project Brain source artifact |
| Solution/estimate | Options, dependencies, estimate range, confidence, exclusions and risks | Human-approved proposal workflow |
| Proposal | Immutable version, deliverables, exclusions, commercial terms, responsibilities, expiry and acceptance reference | Contract/proposal system |
| Project charter | Accepted proposal reference, scope baseline, stakeholders, milestones, communication policy and access scope | Project system + Engineering OS project reference |
| Change request | Requested scope delta, impact, revised estimate/date, affected acceptance and approval | Existing project/contract owner |

If no CRM or contract system is selected, keep this as a documented adapter boundary and use versioned files for the first synthetic prototype. Do not create a generic CRM database as part of this engineering kit.

### Client communication and commercial authority

Agents may prepare drafts and internal analysis. They must not independently:
- send client emails, chat messages, proposals, invoices or public updates;
- accept or amend contracts, pricing, refunds, delivery dates or commercial commitments;
- expand approved scope, authorize spending or promise service levels;
- publish source code, screenshots, previews or case studies outside the approved project audience.

Human approval is required before an external action. Bind approval to the exact recipient, content hash/version, action type and project scope. Any change to content, recipient, proposal version, amount, date or target invalidates the approval and requires a new decision. Keep internal notes separate from client-visible artifacts.

### Client-data isolation

- Each client engagement receives a distinct project identity, Brain scope, repository/workspace and authorization boundary.
- Cross-client retrieval is denied by default, including global search, dashboard aggregation, cached context, analytics and agent memory.
- Client source files, credentials, personal data and proprietary material are never added to public repository fixtures, shared prompts or global Brain knowledge by default.
- Original client artifacts remain authoritative; summaries and embeddings are derived and retain source IDs, revisions/hashes, sensitivity and retention policy.
- Secrets are held in approved secret stores and injected only into the minimum authorized runtime boundary. They must not appear in prompts, logs, tickets, memory or test snapshots.
- Reuse of a client-derived lesson requires rights review, redaction and explicit owner approval before promotion to shared Brain knowledge.
- Automated acceptance uses synthetic clients and test identities. Never use a developer's personal SSO or a production client account as a test fixture.

### Personal Visibility OS is a separate domain

The Personal Visibility OS (identity, personal brand, networking, career opportunities and social publishing) may reuse generic BrainSystem capabilities, but it is not an agency/client workspace. Keep personal identity, relationships, career records, social accounts and publishing permissions in a separate domain and data scope. Publishing, replying, messaging and job applications require explicit human approval. Do not add personal-data schemas, account credentials or product-specific folders to this generic engineering repository.

### Additional agency outcome measures

Alongside the SDLC metrics above, a pilot should report:
- qualification-to-proposal and proposal-to-acceptance conversion, segmented by opportunity source and engagement type;
- requirement changes caused by missed assumptions after kickoff;
- estimate range versus actual delivery effort, with sample size and scope changes shown;
- client-agreed outcome attainment, support load and escaped defects;
- human review/intervention time, approval latency, rework and verified provider/infrastructure cost per accepted outcome.

Do not optimize for conversion or lower human intervention at the expense of truthful qualification, client consent, security, quality or necessary approval gates.
