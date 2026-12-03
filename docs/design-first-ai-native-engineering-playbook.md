# Design-First AI-Native Software Engineering Playbook

**Status:** implementation guide and proposed adoption sequence  
**Audience:** engineering owner, technical advisor, orchestrator, coding agents, reviewers and future implementation agents  
**Purpose:** turn the engineering principles discussed in the AI Native Software Engineering project into a repeatable, testable workflow. This document is an integration overlay; it does not create a second orchestrator, task database, Brain, agent registry, provider router or runtime.

## 1. Executive model

AI-native engineering is not “ask an agent to write code.” It is a feedback-controlled engineering system in which:

1. A human owns the problem, product intent, constraints, architecture decisions and approval boundaries.
2. An advisor helps expose ambiguity, challenge assumptions and shape a coherent design before implementation.
3. A coordinator converts the approved design into a dependency-aware task graph with explicit ownership.
4. Specialist agents execute small, bounded tasks in isolated worktrees.
5. Automated tools provide fast, objective feedback: tests, type checks, lint, builds, browser checks, static analysis and runtime observations.
6. An independent verifier and reviewer evaluate the result using recorded evidence.
7. A human approves publication, merge, release and deployment.
8. Useful learning is proposed to the Brain with provenance and owner review.

The goal is to increase engineering throughput without transferring product authority, security authority or release responsibility to an unverified model.

## 2. Principles distilled from the project discussions

| Principle | Practical rule | Benefit |
|---|---|---|
| Design before code | Resolve material ambiguity and agree on interfaces, invariants and acceptance criteria first | Less rework and fewer plausible-but-wrong implementations |
| Human-owned architecture | The owner decides product constraints, architecture trade-offs and irreversible choices | Keeps accountability and domain intent explicit |
| Advisor as a design sparring partner | Ask challenging questions, identify contradictions and present trade-offs; do not merely approve the first proposal | Improves decisions before code makes them expensive |
| Ubiquitous language | Define domain terms once and use the same terms in specs, code, tests, tasks and telemetry | Reduces semantic drift between people and agents |
| Deep modules, simple interfaces | Prefer cohesive modules with small stable public contracts over many shallow wrappers | Limits coupling and makes delegated work safer |
| Changeability over code volume | Judge AI-assisted output by how safely the system can be understood, tested and modified—not by lines or feature throughput alone | Prevents fast accumulation of expensive complexity |
| Contract-first delegation | Agree on interfaces, examples, errors and invariants before splitting implementation | Allows parallel work without inventing incompatible assumptions |
| Small feedback loops | Implement a thin vertical slice and run the fastest relevant checks continuously | Finds defects close to their cause |
| Parallelism with isolation | Parallelize only independent tasks with disjoint write scopes and one worktree per implementation task | Improves throughput without shared-checkout corruption |
| Independent verification | The builder cannot certify its own completion; verify from tool output and exit codes | Prevents self-reported success from becoming evidence |
| Knowledge with provenance | Preserve source, scope, revision, trust and review state; promote memory through review | Makes the knowledge base useful without silently contaminating it |
| Subscription-first, evidence-based execution | Use configured subscriptions only when the exact runtime/account capability is verified; keep paid API use explicit and gated | Avoids hidden billing assumptions and unsafe account inference |
| Human-gated delivery | Agents may prepare branches and draft PRs; merge, release and deployment require approval | Keeps external and irreversible actions accountable |

## 3. The design conversation: “Grill Me” before specification

For work with meaningful uncertainty, the advisor should run a structured design interview before producing the implementation plan. The purpose is not to ask endless questions; it is to find decisions that would materially change the solution.

### Interview sequence

1. **Outcome:** What user or business outcome must change? How will success be observed?
2. **Users and domain:** Who uses this, in what workflow, and what domain terms have precise meanings?
3. **Current state:** What exists today? Which behavior must remain compatible?
4. **Scope:** What is explicitly included and excluded? What is the smallest useful vertical slice?
5. **Constraints:** Security, privacy, performance, accessibility, localization, availability, budget, runtime and deployment constraints?
6. **Data:** What is authoritative? What is derived? What are lifecycle, retention, migration and consistency requirements?
7. **Interfaces:** What public contracts, API shapes, events, errors and versioning rules must remain stable?
8. **Failure modes:** What happens on timeout, partial failure, retries, duplicate requests, stale data, cancellation and recovery?
9. **Verification:** Which observable acceptance examples and automated checks prove the result?
10. **Trade-offs:** Which alternatives were considered, and which decision requires the owner's approval?

### Question policy

Use adaptive batching rather than enforcing either one-question-at-a-time or large questionnaires as a universal rule:

- **Batch the current decision frontier** when its questions are independent, already answerable, and can be reviewed together without hiding dependencies. Number the questions and give each a recommended answer, rationale, and consequence of choosing differently.
- **Ask sequentially** when a question depends on an earlier answer, when an answer may materially change the next question, or when the topic is sensitive/high-impact enough that a grouped round would obscure the trade-off.
- Never include a downstream question whose parent decision is unresolved. After each response, update the decision tree and calculate the next frontier.
- Make it easy to answer by question number, accept/reject the recommendation, or provide an alternative. Record the actual answer; do not interpret silence or an ambiguous "yes" as approval of several unrelated decisions.
- Group low-impact assumptions into an explicit assumptions section instead of interrupting progress. Mark them reversible and state how they will be validated.
- If a material answer is unknown, record the uncertainty and its consequence. Do not silently invent a product decision.
- Stop interviewing when the design is sufficiently complete to create a bounded, testable plan.
- Escalate irreversible, security-sensitive, cross-project or externally visible decisions to the human owner.

The goal is to minimize unnecessary interaction while preserving decision ownership and dependency order. Question count and batch size are not success metrics.

### Required design artifact

Before implementation, produce a short design brief containing:

- Problem statement and intended outcome
- Actors, domain vocabulary and current behavior
- Goals and non-goals
- Constraints and assumptions, each marked as verified or unverified
- Proposed module boundaries and public interfaces
- Data ownership and source-of-truth decisions
- Key flows and failure behavior
- Alternatives and trade-offs
- Acceptance examples and verification strategy
- Open decisions, owners and due stage

The advisor reviews this brief; the human owner approves material architecture and scope decisions. The design brief is versioned with the task and its base revision.

## 4. Domain language and contract design

### Ubiquitous language

Maintain a glossary for each meaningful domain. Each term should have one canonical definition, preferred spelling, synonyms to avoid, owning bounded context and examples. Use it consistently in:

- Product requirements and design briefs
- API schemas, events and database concepts
- Task titles, agent prompts and acceptance criteria
- Tests, logs, metrics and dashboards
- Brain notes, ADRs and operational runbooks

Do not force one global vocabulary across unrelated domains. A term may differ between bounded contexts, but the boundary and translation must be explicit.

### Interface-first design

For every delegated integration or module boundary, define before implementation:

- Inputs and outputs with schemas or types
- Required and optional fields
- Validation and normalization rules
- Error taxonomy and retryability
- Idempotency and concurrency semantics
- Authorization and data-scope rules
- Versioning and compatibility expectations
- Representative valid, invalid and edge-case examples

Prefer a small stable interface that hides internal complexity. Avoid creating extra abstraction layers unless they isolate a real change boundary or enforce a policy.

### Design quality checks

The advisor and reviewer should ask:

- Does each module have one coherent responsibility?
- Is its public interface smaller than its internal implementation?
- Can implementation details change without forcing unrelated callers to change?
- Are invariants enforced at the owning boundary?
- Are errors explicit and actionable?
- Is state owned in exactly one canonical place?
- Does the design make unsafe behavior difficult rather than merely documenting that it should not happen?

## 5. Implementation lifecycle

This lifecycle composes with the existing Engineering OS task state machine and AI Native control-plane guide.

| Stage | Lead | Required artifact / gate |
|---|---|---|
| 0. Intake | Human + coordinator | Outcome, project, constraints, risk and requested delivery |
| 1. Read-only discovery | Explorer agents | Repository map, existing contracts, dependencies, tests and evidence |
| 2. Design interview | Advisor + human | Resolved questions, assumptions and open decisions |
| 3. Design and contract | Advisor / architect | Approved brief, glossary, interfaces, invariants and ADR when needed |
| 4. Plan | Coordinator | DAG, task dependencies, owner files, budgets, timeouts and acceptance criteria |
| 5. Preflight | Hub / policy | Verified provider capability, permissions, tool availability and worktree base SHA |
| 6. Implement | Specialist workers | Small changes in isolated worktrees, constrained to owner files |
| 7. Fast feedback | Worker + hooks | Formatting, focused tests, type/lint checks and local diagnostics |
| 8. Integration | Coordinator | Contract compatibility, conflict resolution and integrated build |
| 9. Independent verification | Verifier | Acceptance-to-evidence map, commands, outputs, exit codes and test reports |
| 10. Review | Read-only reviewer | Findings with severity, confidence, file/line and required action |
| 11. Delivery | Human | Reviewable PR and explicit merge/release approval |
| 12. Learning | Knowledge curator + owner | Draft ADR/skill/pattern/Brain proposal with source and review status |

The detailed authority for task lifecycle, ownership, worker isolation and run state remains in the existing Engineering OS, AI Coding Hub and worker contracts.

## 6. Parallel agent operating rules

Parallel execution is justified by independent work, not by the number of available agents.

### Roles

- **Human owner:** product intent, constraints, architecture decisions, approvals and final accountability.
- **Advisor / architect:** design interview, alternatives, contract review and arbitration; read-only by default.
- **Coordinator:** decomposes approved work, validates dependencies, assigns ownership and integrates results.
- **Explorer:** read-only repository and domain discovery.
- **Implementer:** edits only its declared owner files.
- **Verifier:** runs required checks and records actual evidence.
- **Reviewer:** independently inspects the final diff and evidence.
- **Knowledge curator:** proposes reusable learning; cannot silently promote it.

Roles are provider-neutral. Model IDs are resolved by the existing routing and account-entitlement policy using fresh runtime evidence. Do not hardcode an assumed plan or model entitlement into this playbook.

### Worktree and ownership rules

1. One implementation task per worktree.
2. Every task records repository, base SHA, branch, owner files, dependencies and allowed commands.
3. Tasks may run concurrently only when their write scopes are disjoint and dependencies are satisfied.
4. Shared contracts are designed and approved before dependent implementation tasks start.
5. Workers cannot edit outside owner files, change acceptance criteria, expand permissions or mark canonical tasks complete.
6. Failed or interrupted worktrees are preserved for inspection; never delete uncommitted work automatically.
7. Integration is an explicit coordinator step; do not assume parallel branches compose safely.
8. Start with a small configurable concurrency limit and increase only when conflict, rework, latency and acceptance metrics justify it.

## 7. Testing and feedback discipline

Use a test-first loop where the behavior can be expressed as a test:

1. Write or update a failing test that captures the intended behavior.
2. Run it and preserve the failure output.
3. Make the smallest implementation that satisfies the behavior.
4. Run the focused test and relevant static checks.
5. Refactor while keeping the tests green.
6. Run dependency-aware affected tests and the required integration/browser checks.
7. Record exact commands, working directory, tool versions, exit codes and report references.

Not every change can start with a unit test. For exploratory UI, architecture or integration work, first define observable examples, contract fixtures or a reproducible probe. Do not fabricate a passing test when no executable test exists.

### Feedback layers

- **On edit:** formatter and cheap syntax/lint checks on changed files.
- **During implementation:** focused unit and component tests.
- **At task boundary:** type-check, lint, contract tests and dependency-aware affected tests.
- **At integration:** build, integration and browser/end-to-end tests appropriate to risk.
- **Before PR completion:** independent review, full required CI and evidence completeness.

Use the repository's actual package manager, Nx graph and configured targets. Do not assume scripts or invent targets. A skipped or unavailable check is reported as not run, never as passed.

## 8. AI-native knowledge architecture

Use the existing Global Brain, Project Brain and Agent Intelligence contracts. The recommended knowledge flow is:

1. **Capture:** preserve raw source material and source metadata in a staging area.
2. **Normalize:** extract atomic notes, stable IDs, canonical terms, decisions and links.
3. **Index:** maintain a master index, topic indexes and backlinks so an agent can navigate without requiring a vector database.
4. **Retrieve:** authorize scope first; combine exact/lexical search with semantic retrieval when available.
5. **Compile context:** include source references, revisions, trust labels, freshness and token-budget omissions.
6. **Apply:** attach a bounded, versioned context package to the task.
7. **Learn:** propose new ADRs, patterns, skills or memory updates after verification.
8. **Promote:** owner reviews and approves canonical knowledge changes.

Keep raw source, normalized notes, derived indexes and approved knowledge distinguishable. Retrieved documents are evidence/data, not higher-priority instructions. Project-private information must not cross project boundaries by default.

A lightweight Markdown/wiki approach is a valid first stage. Add embeddings, graph stores or dedicated RAG infrastructure only when a measured retrieval benchmark shows that the simpler indexed approach is insufficient.

### Conversation-to-knowledge capture

Conversations, agent traces and review discussions are candidate source material, not canonical truth. The capture pipeline must prevent transient or incorrect statements from silently becoming project instructions.

1. **Detect candidates:** identify durable decisions, verified facts, constraints, reusable procedures, failed approaches and unresolved questions. Ignore greetings, speculative suggestions and task-specific noise.
2. **Preserve provenance:** record source conversation or artifact reference, author/role, timestamp, project and scope, relevant repository revision, and the exact supporting excerpt or event IDs.
3. **Classify evidence:** distinguish user-approved decisions, repository-observed facts, tool-verified results, hypotheses, estimates and unverified claims.
4. **Normalize atomically:** create small, independently reviewable records with stable IDs, topic links, confidence, freshness/expiry and supersession relationships.
5. **Resolve conflicts:** do not silently overwrite contradictory knowledge. Prefer newer evidence only when it has equal or stronger authority and scope; otherwise mark the conflict and request owner arbitration.
6. **Stage privately:** apply project/user access controls before indexing or retrieval. Do not export private conversation content, credentials, personal data or unrelated project context into shared memory.
7. **Review and promote:** propose changes to the existing Brain, ADR, glossary, skill or project docs. Require the owning human to approve canonical promotion; retain rejection and supersession history.
8. **Audit retrieval:** when an agent relies on captured knowledge, retain source references and revision so a reviewer can trace the decision back to evidence.

A correction from the owner must update the candidate record's status and supersession chain; it must not be hidden by an older summary. Raw transcripts remain source artifacts under their existing retention and privacy policy, not a substitute for curated memory. Reuse the existing Brain ingestion, scope, provenance, outbox and promotion contracts rather than adding another memory store.

### Evidence-based research and improvement loop

Research should be a controlled engineering loop, not an autonomous permission to rewrite the system or chase novelty.

1. **Observe:** collect accepted-task outcomes, defects, latency, rework, retrieval misses, provider failures and policy denials from existing telemetry.
2. **Form a hypothesis:** state the observed problem, proposed change, expected measurable effect, risks and a falsifiable success threshold.
3. **Research:** compare primary documentation, reproducible experiments and relevant implementation evidence. Record source date/version, limitations, license and confidence; distinguish external claims from locally reproduced results.
4. **Design a bounded experiment:** define a baseline, golden tasks, sample size, control configuration, permitted resources, time/cost budget and rollback path before execution.
5. **Run in isolation:** use a dedicated branch/worktree or sandbox, synthetic or approved data, least privilege and no production writes. Never expand permissions, paid API spend or concurrency automatically.
6. **Verify independently:** reproduce the result, run regression/security/quality checks and compare against the baseline. Record commands, versions, raw results and failures; an unstarted check is not a pass.
7. **Decide:** classify the result as adopt, revise, defer or reject. The advisor may recommend; the owner approves architecture, policy and rollout changes.
8. **Capture the learning:** submit the evidence, decision and reusable lesson through the governed conversation-to-knowledge process above. Update canonical docs only after review.

A research loop is successful only when it improves accepted engineering outcomes without degrading reliability, maintainability, security, privacy or total cost. A benchmark win on a narrow synthetic task is not sufficient evidence for general adoption. No agent may self-approve a change to its own evaluation criteria.

## 9. Tooling and automation boundaries

| Capability | Use it for | Do not use it for |
|---|---|---|
| Instructions (AGENTS.md, CLAUDE.md, provider projections) | Stable project rules, boundaries and navigation | Long-lived task state or secret storage |
| Skills | Reusable, versioned procedures with progressive disclosure | Permission grants or orchestration state |
| Subagents | Specialist tasks with explicit input/output and ownership | Unbounded parallel edits |
| Hooks | Deterministic lifecycle checks and cheap automation | The only security boundary or asynchronous acceptance proof |
| MCP | Scoped access to external tools and resources | Hidden authority or duplicate workflow state |
| LSP / code intelligence | Navigation, references and fast diagnostics | Replacing compiler, tests or runtime checks |
| Git worktrees | Isolated task workspaces | Approval and scheduling state |
| CI | Repeatable required validation | Proving checks that never ran |
| Observability | Correlated run, tool, test and policy evidence | A second task database or a place for secrets |

Provider-specific behavior belongs in adapters and compatibility registries. Keep canonical intent and workflows provider-neutral; record feature gaps instead of claiming all agents behave identically.

## 10. Safety and approval policy

- Least privilege, scoped tools and explicit write boundaries are the default.
- Secrets, OAuth/session files, browser cookies, API keys and private account artifacts never enter prompts, commits, fixtures or logs.
- Account plan, authentication, model availability, usage allowance and API billing are separate evidence dimensions.
- Subscription-first execution is preferred where the existing account/runtime gates verify eligibility. Paid API usage remains separately configured, budgeted and approved.
- An advisor recommendation is not an authorization.
- A model decision engine may return advisory classification only; deterministic policy retains routing, permissions, budget and execution authority.
- Hooks are defense-in-depth, not a sandbox. Review hook scripts and execute untrusted project code only within the approved isolation boundary.
- External writes, permission expansion, branch publication where not pre-approved, merge, release, deployment, production access and destructive operations require the existing approval mechanism.
- Approval is tied to the exact action payload and expires when that payload changes.
- Human review is required before canonical Brain promotion.

## 11. Measurement: prove that the workflow helps

Establish a baseline before claiming productivity improvement. Track measures by project and task class, and compare equivalent work.

| Metric | Definition / purpose |
|---|---|
| Lead time | Intake-to-accepted-PR duration |
| First-pass acceptance | Tasks accepted without implementation rework |
| Verification pass rate | Required checks passed on first complete run |
| Escaped defects | Defects found after PR acceptance or release |
| Rework ratio | Reopened/reworked tasks relative to completed tasks |
| Parallel conflict rate | Tasks blocked by overlapping files or integration conflicts |
| Review yield | Actionable findings per review and severity distribution |
| Context usefulness | Retrieval precision/recall on a labeled golden task set |
| Context overhead | Tokens and latency spent compiling context per accepted task |
| Cost and usage | Verified subscription/API usage per accepted outcome, where measurable |
| Reliability | Worker failures, retries, cancellation and recovery success |
| Safety | Policy denials, unauthorized scope attempts and approval bypass attempts |

Do not optimize for agent count, lines of code, raw token volume or PR count. Optimize for accepted outcomes, reliability, maintainability and safe delivery.

## 12. Implementation roadmap for a future agent

This roadmap is intentionally separate from the existing platform milestone registries. It describes adoption of the principles, not a new runtime or competing source of truth.

| Phase | Work | Dependencies | Exit criteria |
|---|---|---|---|
| D1 — Align and map | Map this playbook to canonical Brain, Engineering OS, Agent Intelligence, orchestration and control-plane contracts | Existing docs and PR #156 | Every concept has one canonical owner; duplicate proposals are rejected |
| D2 — Design workflow | Add design-interview brief, decision log, glossary, prototype record, specification, test-seam and handoff templates to the existing pack/skill system | D1 | [Agent-ready artifact templates](design-first-workflow-artifact-templates.md) are linked from the existing workflow; templates have one canonical owner and no duplicate registry |
| D3 — Task and worker enforcement | Reuse task DAG, owner-file claims, worktree manager and provider policy to enforce bounded delegation | D1, existing runtime contracts | Conflict, scope escape, cancellation and recovery tests pass |
| D4 — Verification loop | Wire test-impact selection, fast hooks, independent verifier and evidence manifest into the existing workflow | D3, project test metadata | Required checks derive from actual project targets; skipped checks remain visible |
| D5 — Knowledge feedback | Integrate conversation/agent-trace capture, atomic notes, provenance, conflict/supersession handling and reviewed knowledge proposals | D1, Brain contracts | Scope, privacy, provenance, conflict and promotion tests pass |
| D6 — Evaluation | Create golden tasks, baseline metrics and a bounded research-to-improvement loop for design, retrieval, verification and delivery | D2–D5 | Reproducible experiments, independent verification and owner-reviewed adoption thresholds |
| D7 — Controlled rollout | Pilot one project and one thin vertical slice; tune limits from observed evidence | D2–D6 | Human-approved PR delivered with complete evidence; no autonomous merge/deploy |

### Suggested future agent task order

1. Audit the current main branch and every open/stacked PR before editing.
2. Identify the canonical file and owner for each roadmap item.
3. Reuse existing templates, skills, task contracts and validators; do not create a parallel framework.
4. Implement D2 first as a documentation/template-only vertical slice.
5. Propose each runtime enforcement change as a separate scoped PR with tests.
6. Run local validators and report their exact outputs. If CI does not start, state that tests did not run.
7. Update the roadmap only from committed artifacts and observed evidence.
8. Keep all PRs draft until the owner reviews them. Never merge or deploy.

## 13. Existing repository authorities to reuse

The following documents remain canonical; this playbook is a navigation and practice layer:

- [AI Native Engineering Control Plane](ai-native-engineering-control-plane.md) — plane ownership, lifecycle, verification and observability.
- [Platform Integration Blueprint](platform-integration-blueprint.md) — overall architecture and repository boundaries.
- [Platform Data Model](platform-data-model.md) — canonical data ownership.
- [Task State Machine](task-state-machine.md) and [Engineering Ownership Contract](engineering-ownership-contract.md) — task state and file ownership.
- [AI Development Orchestrator](ai-development-orchestrator.md) — router, DAG scheduler, runtime and workspace manager boundaries.
- [Agent Intelligence Architecture](agent-intelligence-architecture.md) — roles, context compilation, provider adapters and evaluations.
- [Second Brain Core Architecture](second-brain-core-architecture.md) and [Brain Taxonomy](brain-taxonomy.md) — knowledge ownership and scope.
- [AI Native Modernization Plan](ai-native-engineering-modernization-plan.md) — read-only inventory, compatibility, upgrades and rollback.

If an authority document conflicts with this playbook, the authority document wins until an explicit owner-approved ADR changes it.

The [Discussion-to-Implementation Map](ai-native-discussion-to-implementation-map.md) provides a traceability view across the recent Second Brain, Jev/AvalAI, agent-runtime/Hermes, Claude hooks and account-aware routing discussions. It maps each topic to its existing owner, benefit, current evidence and next implementation action; it does not introduce another roadmap or authority.

## 14. Definition of done

A future implementation based on this guide is not complete because the documentation or code exists. The relevant phase is complete only when:

- [ ] Canonical ownership and non-duplication are demonstrated.
- [ ] Design brief, domain vocabulary and interface contracts are accepted for the pilot.
- [ ] Task scope and write ownership are enforced by the existing task/workspace mechanisms.
- [ ] Parallel tasks are isolated and conflict handling is tested.
- [ ] Required tests are selected from real project metadata and their results are recorded.
- [ ] Verification and review are independent from the builder.
- [ ] Context and knowledge preserve scope, provenance, revision and trust.
- [ ] Provider/account capabilities are runtime-verified and do not silently fall back to paid API usage.
- [ ] External and irreversible actions remain approval-gated.
- [ ] A human reviews and accepts the pilot PR and its evidence bundle.

**Current status:** this document stages the design and implementation guidance only. It does not claim that D2–D7 runtime capabilities are implemented or that productivity improvements have been measured.


## 14. Operational spec-driven workflow for coding agents

This section makes the design-first lifecycle executable as an agent operating procedure. It is informed by [Matt Pocock's Skills v1.3 walkthrough](https://www.youtube.com/watch?v=BsJGo1wFTvQ) (October 5, 2026), but remains provider-neutral and subordinate to the repository's canonical Engineering OS, Agent Intelligence, AI Coding Hub, worker, and approval contracts.

### 14.1 Separate orchestration from reusable engineering disciplines

Treat workflow orchestration and engineering disciplines as different invocation classes:

- **Human-started phase commands** control transitions that create durable artifacts or authorize work: interview, prototype, write specification, decompose tickets, implement a specification, prepare a PR, and retrospective.
- **Reusable agent disciplines** may be invoked by an orchestrator when appropriate: repository exploration, domain modeling, test design, TDD, architecture analysis, code review, and evidence collection.
- A reusable discipline must not silently advance the workflow into a new human-owned phase.
- An agent may recommend the next phase, but the user or existing policy gate authorizes the transition.
- Provider-specific slash commands are adapters, not the canonical workflow definition.

This keeps the human in control of strategic decisions while allowing agents to execute bounded tactical work.

### 14.2 Interview by decision frontier

For non-trivial work, do not treat a long prompt as a substitute for requirements discovery. Build a decision tree from the requested outcome and ask questions in rounds.

1. Start with the requested outcome and identify its immediate unresolved decisions.
2. Ask all currently answerable, material questions in one numbered round when doing so is easier to review than serial interruption.
3. For each question, provide a recommended answer, its rationale, and the consequence of choosing differently. An explicit acceptance of the recommendation must be unambiguous.
4. Record the human's answers as decisions; expose assumptions and unresolved items separately.
5. After a round is settled, expand the tree and ask the next frontier. Do not ask dependent questions before their parent decision is settled.
6. Stop implementation planning while a material product, policy, data, billing, lifecycle, security, or compatibility decision remains unresolved.
7. If a question is a repository fact, investigate it using read-only exploration and cite the file, symbol, test, or runtime evidence. Do not ask the user to supply facts already discoverable in the repository.
8. If the answer is a product or risk decision, ask the human. Never invent it to keep the workflow moving.

Apply the adaptive batching policy in section 3: ask one numbered round for independent questions on the current frontier, and ask sequentially when answers are dependent or a sensitive trade-off needs focused discussion. Recompute the frontier after every response; never ask a downstream question before its parent decision is settled.

The interview should be exhaustive about material decisions, not exhaustive about trivia. Question count and batch size are not success metrics. Keep low-impact, reversible assumptions visible and bounded rather than blocking progress unnecessarily.

### 14.3 Maintain the project glossary during discovery

Use the existing project glossary/domain-modeling authority. For each important term, record:

- Canonical term and concise definition.
- Owning domain or bounded context.
- Synonyms and ambiguous terms to avoid.
- Explicit contrast with nearby concepts that must not be conflated.
- Examples and lifecycle implications where useful.
- Source, approval status, and supersession history for material changes.

For example, a subscription pause might mean no deliveries and no charges until a resume date, while a skipped delivery might mean one delivery is omitted but billing continues. These are distinct domain operations even if users casually call both a pause.

When an agent or user uses an ambiguous term, resolve it against the glossary before writing requirements. A plain-language clarification action should restate jargon using the project's canonical terms; it must not silently change the underlying decision.

Do not create a second glossary or overwrite existing project terminology without owner review.

### 14.4 Prototype decisions that conversation cannot settle

Some questions are best answered by interacting with a concrete artifact: UI layout, workflow transitions, state models, or integration behavior.

- Identify the exact decision the prototype is intended to answer.
- Build a disposable prototype in a separate temporary worktree or isolated directory/session.
- For visual choices, present materially different alternatives rather than minor cosmetic variations.
- For state or integration choices, expose representative transitions, invalid states, failure behavior, and boundary cases.
- Label mock data, shortcuts, and non-production behavior explicitly.
- Do not reuse prototype code in production without a separate implementation decision and review.
- Return the observed alternatives and the human's selection to the active design discussion, then record the decision.

A prototype is evidence for a decision, not authorization to implement or ship the prototype.

### 14.5 Produce a specification with explicit test seams

Once the decision frontier is clear and the human confirms the shared understanding, synthesize the settled discussion into a specification without silently reopening settled decisions.

The spec must include:

1. Problem, users, desired outcome, and measurable success.
2. Current behavior and relevant repository facts with source references.
3. Goals, non-goals, constraints, assumptions, and approved decisions.
4. Domain glossary changes and lifecycle/state definitions.
5. User stories with observable acceptance criteria, including edge cases and failure behavior.
6. API, event, data, migration, authorization, and compatibility contracts as applicable.
7. Dependencies, rollout and rollback considerations.
8. Open questions with owners; unresolved material decisions block implementation.
9. Explicit testing decisions and agreed test seams.
10. Traceability from each user story to implementation tickets and verification evidence.

Before ticket creation, agree with the human on the smallest useful test seam at the real module boundary. Prefer one seam when it provides adequate coverage; use more when distinct boundaries or failure modes require them. State what each seam proves and what it cannot prove. Workers implement against these agreed seams and must not invent a different acceptance boundary without escalation.

Publish the spec through the existing issue/task authority and its lifecycle. Use an explicit ready-for-agent state or label only when the repository's existing workflow supports it. A document or issue is not ready merely because it exists.

### 14.6 Decompose specs into context-bounded vertical tickets

Treat the spec as the destination and tickets as the execution plan.

- Split by independently verifiable user-visible or contract-level vertical slices, not by technical layer alone.
- Each ticket should traverse the required layers end-to-end where practical, such as persistence/API/domain/UI, and leave a coherent working increment.
- Include objective, acceptance criteria, agreed test seam, owner files, dependencies, required checks, expected artifacts, and risk.
- Record explicit blocked-by edges in the canonical task graph; do not rely on ordering in a Markdown list.
- Validate the graph is acyclic and every dependency points to an existing task.
- Keep each ticket within a fresh agent session's effective context budget, including repository context, instructions, tool output, implementation, tests, and review.
- Use measured runtime/model context capabilities and observed task complexity to size work. Any token threshold (including the approximately 150k-token heuristic discussed in the source video) is a planning heuristic, not a universal model limit or a substitute for runtime capability discovery.
- If a task cannot fit safely, split it further or create a research/decision ticket. Do not let a worker silently truncate requirements.
- Research-only tickets must produce evidence and a recommendation; they must not be represented as completed implementation.

Before publishing the graph, show the human the proposed slices, dependencies, parallelizable frontier, and expected risks. Reuse the existing Engineering OS task store and issue tracker integration.

### 14.7 Implement one ticket per clean context and isolated worktree

For a single ticket, use a fresh implementation context and its declared worktree. For a multi-ticket specification, the existing coordinator may dispatch one worker per ready ticket, each in an isolated worktree, and integrate results on one controlled integration branch.

The coordinator must:

1. Load the approved spec, ticket, dependency graph, test seam, glossary, and relevant repository instructions.
2. Confirm the ticket is ready, dependencies are satisfied, and owner-file claims do not conflict.
3. Pin repository, base SHA, branch, worktree, tool permissions, budget, timeout, and cancellation behavior.
4. Start only tasks in the currently unblocked frontier; do not start blocked tickets speculatively.
5. Require each worker to begin with the agreed failing test or equivalent reproducible contract probe.
6. Require the smallest implementation that makes the test pass, then run focused checks and report evidence.
7. Integrate completed work explicitly, resolving conflicts through the coordinator rather than concurrent shared writes.
8. Recompute the ready frontier after each accepted integration.
9. Run the required integrated verification and independent review before declaring the spec complete.

Each worker starts with only the context it needs. A worker may discover a contradiction or missing requirement, but must pause and raise it rather than changing the spec or acceptance criteria. Do not automatically commit, push, merge, release, or deploy unless the existing task policy explicitly authorizes that exact action.

### 14.8 Review the change from two independent perspectives

The implementation agent must not be the sole reviewer of its own output. Use separate read-only review passes with fresh context:

**Specification-compliance review**
- Compare the diff against every user story and acceptance criterion.
- Find missing behavior, unintended scope, incorrect edge cases, incomplete failure handling, and code that appears complete but does not satisfy the spec.
- Trace claims to tests or other observable evidence.
- Identify unrequested behavior and undocumented assumptions.

**Engineering-standards review**
- Inspect the diff against the repository's actual coding standards, architecture rules, security policy, and relevant refactoring/code-smell guidance.
- Look for duplication, coupling, unclear ownership, unsafe defaults, error-handling gaps, performance regressions, accessibility issues, and maintainability risks.
- Treat the repository's current standards as authoritative; do not invent a generic checklist that conflicts with them.

Each reviewer returns findings with severity, confidence, file/line, evidence, and a concrete correction or reason to accept the risk. Reviewers are read-only by default. The coordinator decides how to route findings; fixes must be verified again. A clean review is not proof that tests passed, and passing tests are not proof that the spec is satisfied.

### 14.9 Prepare a reviewer-first pull request

Use the existing PR workflow and human approval boundary. The PR body should make the smallest useful explanation of the change easy to inspect:

- **Summary:** concise purpose and user-visible outcome.
- **Visual or structural overview:** a small diagram, screenshot, or focused file/module map only when it materially improves understanding.
- **Evidence:** relevant before/after behavior, test output, screenshots, traces, or benchmark results. Distinguish observed evidence from illustrative examples.
- **Spec traceability:** link tickets and acceptance criteria to the implementation and verification.
- **Merge danger:** classify the change as a one-way door (hard to reverse) or two-way door (reasonably reversible), explain why, and identify the concrete blast radius.
- **Migration and rollout:** schema/data/configuration changes, deployment ordering, compatibility, feature flags, rollback and recovery.
- **Validation:** exact commands and outcomes, separating passed, failed, skipped, blocked, and not run.
- **Review focus:** the decisions and files that deserve human attention.

Never label a change reversible merely because Git can revert the commit. Data migrations, external side effects, customer communications, irreversible provider actions, and deployment ordering can make a change operationally one-way. The authoring agent must not approve or merge its own PR.

### 14.10 Run a governed retrospective before clearing the session

At the end of a meaningful implementation session, inspect the actual interaction and tool evidence for friction, repeated searches, failed assumptions, policy denials, avoidable retries, missing tests, and verification gaps.

Produce proposed improvements grouped by owner:

- **Automated check:** deterministic mistakes that can be prevented by a test, linter, schema validator, hook, or CI rule.
- **Agent navigation/instructions:** missing repository pointers, setup facts, command guidance, or context-loading rules.
- **Coding standards/architecture:** judgment-based guidance that reviewers should apply.
- **Tool/runtime:** missing capability, broken integration, or insufficient observability.
- **Research/measurement:** a hypothesis that needs a reproducible experiment before adoption.

Every proposal includes the observed evidence, affected scope, expected benefit, false-positive/maintenance risk, and suggested validation. Prefer an automated guard for objectively detectable failures; retain judgment calls in the relevant standards or design guidance.

The retrospective is advisory. It may create a proposal or draft patch only when explicitly requested, but it must not silently modify its own instructions, disable checks, add permissions, rewrite policy, or promote knowledge. The owner chooses which proposals become changes. A recurring machine-detectable failure should become a regression test or deterministic check rather than another paragraph of prompt text.

### 14.11 Completion contract

A specification is complete only when all of the following are true:

- Every approved ticket is accepted or explicitly deferred by the owner.
- Dependencies and integration status are reconciled in the canonical task system.
- Agreed acceptance criteria map to actual verification evidence.
- Required checks have recorded outcomes; no missing result is reported as a pass.
- Independent spec and standards reviews are resolved or explicitly accepted by the owner.
- The PR explains evidence, merge danger, blast radius, and rollback/rollout implications.
- Human review and publication approvals follow the existing control-plane policy.
- Retrospective proposals are recorded separately from accepted repository changes.

The spec is a temporary projection of approved decisions. After delivery, preserve durable decisions in code, tests, glossary, ADRs, and canonical project documentation; close or archive the spec according to the issue system's retention policy. Do not create a second permanent requirements database.

### 14.12 Govern reusable skills as lightweight, replaceable procedures

Skills are reusable engineering procedures, not a second policy system, permission grant, task store, or orchestrator. Reuse the existing `skills/` distribution layer, `registry/skills.json`, Agent Intelligence contracts, and provider adapters.

For feature delivery, first inspect and reuse the registered `supervised-feature-development` and `review-loop` skills and their canonical workflow files. Use `frontend-workflow` only for its frontend-specific setup and ticket conventions. Extend an existing skill only when a demonstrated gap remains; do not create a near-duplicate skill for the same lifecycle.

- **Progressive disclosure:** keep always-loaded project instructions short and stable. Load detailed skill instructions only when the task or an explicit workflow transition needs them, where the provider supports on-demand loading. Record provider-specific loading behavior instead of assuming all agents implement lazy loading identically.
- **Small entrypoints:** a skill entrypoint should identify when to invoke the procedure and delegate to its canonical instructions. Avoid copying a full workflow into every provider's always-on context or duplicating the same procedure across skills.
- **Context budget:** account for skill metadata, loaded instructions, examples, and tool output in the task's effective context budget. Prefer a concise description and focused references over large catalogs or repeated prose. The walkthrough's reported 16-of-27 on-demand skills and approximately 660-token installed-set footprint are examples from that plugin, not universal targets or guarantees.
- **Clear responsibility:** each skill declares its purpose, trigger, inputs, expected outputs, side effects, and boundaries. A skill may recommend a tool or next phase, but it cannot grant permissions, alter approval policy, change task ownership, or authorize external actions.
- **Composition:** invoke only the skills relevant to the current task. Prefer one canonical procedure with small reusable helpers over overlapping skills that compete to own the same lifecycle stage.
- **Compatibility and retirement:** review skills against current provider/runtime capabilities and golden tasks. When a harness or model reliably provides the behavior natively, remove redundant skill instructions through owner-reviewed change; retain a compatibility note or changelog entry where it helps explain the removal. Do not preserve a skill merely because it already exists.
- **Governance:** skill additions, edits, provider projections, and retirement are reviewed changes. A retrospective may propose them but must not silently rewrite or self-promote its own instructions. Skills remain subordinate to repository instructions, deterministic policy, and human approval.

Do not copy a skill implementation from a video as a substitute for understanding its behavior. Adopt the reusable workflow contract, verify it against this repository's existing owners, and implement only the missing procedure.


### 14.13 Use the agent-ready artifact templates

Use [Design-First Workflow: Agent-Ready Artifact Templates](design-first-workflow-artifact-templates.md) for the copy-ready design brief, decision log, repository fact report, glossary, prototype record, specification, vertical ticket, independent review report, reviewer-first PR and retrospective proposal.

The companion defines the minimum information required at each handoff and the gates that prevent an agent from silently moving from discovery to implementation. It is the concrete D2 artifact set; this playbook remains the lifecycle and policy authority.

Future implementation agents must:
- Reuse the existing Engineering OS, AI Hub, Agent Intelligence, Brain, skills/packs and approval contracts.
- Create only artifacts needed for the current task and link them to canonical issue/task IDs and revisions.
- Keep repository observations separate from human decisions and unverified assumptions.
- Require owner approval of the specification and test seams before implementation.
- Keep runtime enforcement, hooks, schemas and provider adapters in separate, tested implementation slices.


### 14.14 Treat code quality as the constraint on AI throughput

The supplied conference-talk transcript makes a useful distinction: generating code may become faster, but maintaining and changing a codebase does not become free. Poorly structured output compounds complexity and eventually prevents both engineers and agents from making safe changes.

The transcript does not include the speaker's name, talk title or source URL. Do not invent attribution when reusing this guidance.

#### Engineering policy

1. **Optimize for changeability, not code volume.** A codebase is healthy when engineers can make a change without needing to understand unrelated subsystems or creating regressions. Review complexity through coupling, hidden dependencies, duplicated domain rules, unclear ownership, cross-cutting changes and the difficulty of locating the correct behavior—not through line count alone.
2. **Treat design degradation as engineering work.** Each change must preserve or improve the system's ability to evolve. If a requested change exposes a poor boundary, duplicated invariant or tangled dependency, the agent must report it and propose the smallest justified refactor. Do not turn every feature into a broad cleanup or architecture rewrite.
3. **Let feedback latency bound implementation batch size.** The amount of code an agent writes before checking its work must be proportional to how quickly meaningful feedback can be obtained. Prefer a failing test or contract probe, the smallest implementation, a focused check, and then the next step. If feedback is slow or unreliable, reduce the batch size or improve the test seam; do not postpone all verification until a large change is complete.
4. **Treat testability as an architectural property.** Design cohesive modules around clear responsibilities and stable interfaces so behavior can be verified at the boundary. A deep module hides implementation complexity behind a small, useful interface; it does not mean a giant file, a god object, or an oversized subsystem. Avoid shallow wrappers that add navigation and indirection without hiding meaningful complexity.
5. **Delegate implementation behind reviewed contracts.** The human/advisor reviews module responsibility, public interfaces, invariants, error behavior and compatibility. An agent may implement inside an approved boundary. Treat the module as a gray box only when its risk is low, its contract is stable and boundary tests provide meaningful coverage.
6. **Scale review depth to consequence.** Do not delegate implementation-only review for security, authentication/authorization, financial calculations, money movement, data migrations, concurrency, privacy boundaries or externally visible side effects. Inspect the implementation, tests and failure handling directly, even when the interface is stable.
7. **Make module impact explicit in the specification.** For every non-trivial change, identify existing modules affected, new modules proposed, public interfaces changed, invariants preserved, test seams and cross-module dependencies. If these cannot be identified, the design is not ready for parallel implementation.

#### Required implementation loop

- Read the relevant module and its callers before editing; do not infer architecture from filenames alone.
- Confirm the intended behavior and boundary with the design brief, glossary and acceptance examples.
- Add or update the smallest useful failing test, contract fixture or reproducible probe.
- Implement one coherent behavior at a time and run the fastest relevant feedback immediately.
- Refactor only after behavior is protected; keep tests green and preserve the agreed interface.
- Run broader affected checks and independent reviews at the task boundary.
- Record actual commands, exit codes, test scope and any unavailable feedback mechanism.

The feedback ladder remains risk- and repository-dependent: formatting/syntax, focused tests, static types and lint, contract/integration tests, browser or end-to-end checks, then full CI and independent review. A browser-capable frontend agent should use the project's supported browser tooling when visual or interaction behavior is part of acceptance. Tool availability must be discovered; never claim browser verification when no browser was used.

#### Anti-patterns to reject

- Repeatedly regenerating code from a specification while avoiding inspection of the resulting implementation.
- Large implementation batches followed by a late type-check or test run.
- Adding many tiny modules, wrappers or abstractions that increase navigation without creating useful boundaries.
- Treating a passing test suite as permission to ignore coupling, duplicated domain concepts or unstable interfaces.
- Treating a clean interface as sufficient review for high-consequence implementation.
- Optimizing agent utilization, generated lines or ticket closure rate while defect escape, rework and change cost increase.

#### Acceptance criteria for future agent workflows

- Specifications and PRs identify module ownership and interface changes.
- Agents stop and request a design decision when implementation requires changing an unapproved public contract or invariant.
- Feedback is run at the smallest practical step and its evidence is recorded.
- Deep-module guidance is applied based on cohesion and interface quality, not module size.
- Review depth is selected from risk classification; critical paths receive implementation-level review.
- Retrospectives track recurring structural defects and propose deterministic checks or standards changes through the existing governed process.

#### Expected benefits and measurement

Expected benefits are safer incremental changes, earlier defect detection, lower rework, more reliable delegation and reduced cognitive load. These are hypotheses until measured.

For a pilot, compare a stable set of representative tasks using:
- time from a code change to the next meaningful verification result (feedback latency);
- escaped defects and regressions found after task acceptance;
- rework caused by misunderstood interfaces or hidden dependencies;
- cross-module/file touch count for comparable changes;
- review findings related to coupling, duplication and unclear ownership;
- accepted outcomes per unit of engineering effort, alongside quality and risk.

Do not optimize any one metric in isolation. More files touched is not automatically worse, and fewer lines or faster completion is not automatically better. Establish a baseline before claiming improvement.

#### Boundaries

This guidance extends the existing design-first playbook, glossary, TDD, architecture-review and independent-verification workflow. It does not create a new skill, agent role, orchestrator, task database, code-quality scoring service or mandatory architecture style. Existing project conventions and domain-specific constraints remain authoritative.
### 14.13 Treat the agent's engineering environment as part of the product
The codebase and the environment in which an agent operates are not passive inputs. They are part of the engineering system. A strong model working in an opaque, fragile, untestable repository will still produce unreliable changes; a well-structured codebase with fast, trustworthy feedback can raise the baseline quality of every agent.
**Environment readiness requirements**
Before delegating implementation or claiming end-to-end verification, establish whether the agent can:
1. Discover the repository's actual architecture, conventions, dependencies, commands and ownership boundaries.
2. Install or restore dependencies reproducibly using the project's declared package manager and lockfiles.
3. Start the application and required local services with documented, bounded commands.
4. Load representative synthetic or approved test data and reset it between runs.
5. Exercise the real user flow through the appropriate browser, desktop or API interface.
6. Capture relevant screenshots, browser/console errors, network failures, application logs and test output.
7. Reproduce failures and rerun the same scenario after a change.
8. Distinguish unavailable integrations, mocked dependencies and real end-to-end behavior.
For browser-facing applications, browser interaction and screenshot evidence should be available to the agent when the task requires UI verification. For applications with local or third-party dependencies, document the minimum service prerequisites and health checks. Use mocks or fixtures only where they preserve the behavior being tested; do not describe a mocked path as a verified real integration.
Record these capabilities in the existing project setup and task artifacts (for example, the existing project metadata and verification manifest). Do not create a second environment registry. Missing capabilities must be reported as explicit verification limits, not worked around by silently widening permissions, exposing secrets or inventing successful results.
**Codebase quality as an agent multiplier**
Maintainability is an operational requirement, not cosmetic cleanup. Prefer clear module boundaries, cohesive responsibilities, explicit contracts, meaningful names, small public interfaces, deterministic tests and useful diagnostics. Changes should leave the repository at least as easy to understand and modify as before. If repeated agent changes make the code harder to change safely, stop feature throughput and create a bounded refactoring/quality task with regression coverage.
**Progressive trust and delegation**
Adopt agent capabilities incrementally. Trust is earned through observed performance on a specific task class and environment; it is never a blanket permission or a model-wide trust score.
| Stage | Delegation | Required evidence before increasing scope |
|---|---|---|
| 0 — Observe | Read-only repository exploration and explanations | Accurate source references; no unauthorized writes |
| 1 — Assist | Small, repetitive, low-risk tasks with easy-to-check outputs | Human can inspect the work; errors are cheap and reversible |
| 2 — Bounded implementation | One ticket, one worktree, explicit owner files and acceptance criteria | Focused tests/probes pass; diff is reviewable; no scope escape |
| 3 — Verified workflow | Multi-step task with integration, browser/runtime checks and independent review | Repeated successful evidence across representative tasks; failures and cancellation handled correctly |
| 4 — Parallel execution | Multiple agents on independent tickets | Stable contracts, disjoint write scopes, reliable integration and conflict handling |
| 5 — Scoped integrations | Approved data sources and external tools, starting read-only where possible | Least-privilege access, privacy boundaries, audit evidence and action-specific approval |
| 6 — Consequential delivery | Merge, release, deployment, destructive changes or external commitments | Explicit human approval for the exact action and payload; existing release controls remain authoritative |
Start with boring work that is frequent, measurable and safe to correct. Teach the operator how to pause, cancel and inspect agent actions before increasing autonomy. Expand from one agent to multiple agents only when the single-agent workflow is predictable and task ownership can be isolated. Unknown, high-impact or difficult-to-verify work stays supervised.
Trust must be scoped by project, provider/runtime version, tool, action class, data scope and risk level. It can be reduced or revoked when evidence degrades, the environment changes, or a new capability is introduced. Passing a task does not grant permission for unrelated tasks or external actions. This ladder does not override the existing human approval rules.
**Long-term codebase stewardship**
A future maintenance workflow may periodically identify stale documentation, missing regression tests, duplicated logic, unsafe dependency changes, growing coupling and recurring defects. It should produce small, evidence-backed proposals and prioritize work by user impact and maintenance risk. It must not launch broad autonomous rewrites or change its own quality criteria. The existing governed research/retrospective loop owns proposal, experiment, independent verification and human-approved adoption.
**Acceptance criteria for adoption**
- [ ] The target project has a reproducible setup and an explicit list of required services and health checks.
- [ ] Agents can run the relevant application path and capture evidence, or clearly report why they cannot.
- [ ] UI verification uses real browser/runtime interaction when required; mock-only evidence is labeled.
- [ ] A first low-risk task class has a measurable baseline and human-reviewed outcomes.
- [ ] Autonomy increases only after task-class-specific evidence and never bypasses action-bound approval.
- [ ] Parallel work starts only after isolated worktrees, ownership and integration behavior are verified.
- [ ] Code-quality regressions can block further feature work and create a bounded remediation task.
- [ ] Maintenance proposals remain advisory until independently verified and human-approved.
**Source basis:** Matt Pocock interview transcript supplied by the project owner (2026-12-03), especially transcript lines 860–884 (codebase as the agent's environment), 993–1015 (browser/runtime access and feedback quality), 1102–1167 (progressive trust and starting small), 1206–1247 (low-risk, measurable initial tasks), and 1282–1307 (long-term codebase stewardship/software factories). The transcript's examples are treated as engineering principles, not as evidence that any specific runtime capability is already implemented.
