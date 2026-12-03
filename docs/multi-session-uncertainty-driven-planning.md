# Multi-Session, Uncertainty-Driven Planning

**Status:** proposed implementation guide; documentation only  
**Source:** user-supplied subtitle transcript describing the Wayfinder planning approach  
**Audience:** engineering owner, advisor, planning coordinator, implementation agents, Engineering OS and AI Coding Hub implementers

## 1. Purpose

This guide specifies how to plan work that is too large, uncertain, or decision-dependent to design reliably in one agent session. It adapts the useful ideas in the supplied Wayfinder walkthrough to this repository's existing AI-native architecture.

The central idea is to plan toward an outcome by progressively resolving uncertainty. The system maintains a durable map of decisions and work, identifies what can be decided now, records what remains unknown, and updates the next-ready set as evidence arrives.

This is an integration guide, not a proposal for a second task tracker or orchestrator. It must reuse:

- Engineering OS initiatives, tasks, dependencies, ownership claims, approvals and evidence.
- The canonical task state machine and task/evidence schemas.
- Existing design-first interviews, decision logs, prototypes, specifications and ticket templates.
- AI Coding Hub sessions/run attempts, model routing, budgets, cancellation and recovery.
- Existing worktree isolation and independent verification.

Do not create a parallel task database, scheduler, agent registry, memory system, provider router or issue tracker abstraction if an existing contract can be extended.

## 2. Problem and motivation

Single-session planning is effective when the destination and route are already reasonably clear. It becomes unreliable when:

- The work exceeds one session or the useful context window.
- Important decisions depend on research, experiments, stakeholder input or prototypes.
- New evidence changes earlier assumptions.
- The agent must hand work between different sessions, models, roles or people.
- Several independent investigations can proceed in parallel, while other decisions must wait.
- A large up-front specification would create false certainty or waterfall-style commitments.

The failure mode is not simply a large task. It is an unknown route to the destination. Splitting work into arbitrary small tasks does not solve this because those tasks may be based on unresolved assumptions.

## 3. Core model: destination, map, frontier and fog

A planning map represents one outcome or bounded initiative.

- **Destination:** the observable outcome or planning artifact the owner wants: a buildable specification, approved architecture, working vertical slice, or completed real-world outcome.
- **Map:** the durable parent initiative/epic and its linked decision and execution tasks.
- **Decision ticket:** a bounded unit of discovery, research, prototyping, discussion or preparation needed to make a decision.
- **Frontier:** the set of tickets whose prerequisites are satisfied and which can be worked on now.
- **Fog:** unresolved questions, assumptions, unknown constraints, evidence gaps and decisions that cannot yet be made.
- **Dependency:** an explicit relationship explaining why one ticket cannot be completed before another.
- **Session:** one bounded agent or human work period assigned to a ticket. The map survives sessions; sessions do not own the plan.

The map must distinguish **unknown** from **blocked**. Unknown means the answer has not been discovered. Blocked means a known prerequisite, approval, external action or policy condition is preventing progress.

### Planning loop

~~~mermaid
flowchart TD
  A[Outcome / destination] --> B[Inspect repository and existing context]
  B --> C[Grill: clarify intent and constraints]
  C --> D[Create map and initial tickets]
  D --> E[Calculate ready frontier and fog]
  E --> F{Ready tickets?}
  F -->|Research| G[Gather evidence]
  F -->|Prototype| H[Build disposable feedback artifact]
  F -->|Grilling| I[Resolve a focused decision]
  F -->|Task| J[Complete bounded preparation/action]
  G --> K[Record decision and update dependencies]
  H --> K
  I --> K
  J --> K
  K --> E
  E -->|All required decisions resolved| L[Choose destination artifact / implementation plan]
  L --> M[Create implementation tasks]
  M --> N[Execute, verify and review through canonical lifecycle]
~~~

The loop is iterative. It does not require every detail to be known before work starts. It requires the agent to make uncertainty visible and avoid silently converting assumptions into facts.

## 4. When to use it

Use ordinary single-session planning when the route is clear, the scope is bounded, and the work can be specified and verified without material external discovery.

Use multi-session planning when at least one of these conditions is true:

- The desired outcome is clear but the solution path is not.
- Multiple material decisions depend on research, prototypes or stakeholder answers.
- Work spans multiple agent sessions or handoffs.
- Dependencies are likely to change as evidence is discovered.
- Parallel investigation can reduce elapsed time without overlapping write scopes.
- The cost of committing to a premature design is material.

Do not force a map for trivial fixes, routine maintenance, well-understood feature tickets or tasks that fit comfortably in one design/implementation session. The coordinator should recommend the lightest workflow that fits the uncertainty.

## 5. Initial discovery and map creation

The coordinator begins with read-only repository inspection and existing-context retrieval. It must inspect the target project's instructions, architecture, related code, current tickets/PRs/issues, tests, and current branch/worktree state before proposing changes.

The advisor then conducts a focused design interview. Reuse the existing adaptive interview policy: batch independent questions at the current decision frontier; ask sequentially when one answer materially changes the next question.

The interview should establish:

1. Desired destination and observable definition of done.
2. Users, domain language and important workflows.
3. Current system behavior and compatibility requirements.
4. Constraints, exclusions and non-goals.
5. Known facts, assumptions, unknowns and risks.
6. Required evidence and acceptable confidence for consequential decisions.
7. Candidate prototypes or research that would reduce uncertainty.
8. Stakeholders, external actions and approvals required.
9. Desired final artifact: specification, architecture decision, implementation plan, or direct execution.
10. Human-owned decisions that the agent must not make.

The coordinator should create a parent initiative/map and an initial set of child tickets. The initial map is a hypothesis, not a frozen plan. It should include known work and explicit placeholders for material unknowns without inventing a complete decomposition.

## 6. Ticket kinds and semantics

The walkthrough describes four planning ticket kinds. Use these as a **planning classification**, not as a replacement for canonical task lifecycle states.

| Kind | Purpose | Typical output | Completion condition |
|---|---|---|---|
| Research | Discover facts from code, documentation, experiments or external sources | Findings with sources, confidence, implications and unanswered questions | Required evidence is captured and the question is answered or explicitly remains unknown |
| Prototype | Create a disposable, focused artifact to test an assumption or gather feedback | Prototype, screenshots/demo, measurements, trade-off record | The hypothesis is evaluated and the keep/rework/discard decision is recorded |
| Grilling / decision | Resolve a focused product, domain or architecture question with the owner | Decision record, alternatives and rationale | The authorized decision-maker has confirmed the decision |
| Preparation / action task | Perform a bounded real-world or repository preparation action | Configuration, stakeholder response, environment readiness or other artifact | The action is complete and evidence/owner confirmation is recorded |

A fifth classification may be useful for **implementation tasks**, but implementation tasks belong to the normal execution plan after the destination and implementation boundary are sufficiently understood. Do not mix decision tickets and implementation tickets in a way that makes planning progress look like shipped software.

Every ticket still uses the canonical task state machine: queued, preparing, exploring, awaiting plan approval, implementing, verifying, awaiting review, awaiting action approval, completed, blocked, failed or cancelled. Ticket kind is metadata; it is not a parallel status vocabulary.

### Minimum ticket contract

Each ticket should contain:

- Stable ID and parent initiative/map ID.
- Kind and concise question/outcome.
- Why it matters to the destination.
- Context and source links/revisions.
- Known facts, assumptions and unresolved questions.
- Definition of done and evidence required.
- Explicit dependencies with rationale.
- Owner and execution role.
- Access mode: read-only, prototype workspace, or scoped write.
- Exact owner files for any scoped source writes.
- Budget, timeout and permitted tools/actions.
- Output artifact and decision-update requirements.
- Risk classification and required human approvals.

Research and prototype work should default to isolated, disposable workspaces and read-only access to project source. A prototype must not silently become production implementation.

## 7. Dependency semantics and the moving frontier

Dependencies are first-class relations, not prose-only notes. The coordinator must distinguish:

- **Hard prerequisite:** ticket B cannot begin until ticket A is complete.
- **Evidence prerequisite:** B can start, but cannot be decided until A provides evidence.
- **Approval prerequisite:** a named human must approve a decision/action.
- **External prerequisite:** a person, vendor, environment or real-world action is required.
- **Informational relation:** useful context, but not a blocker.

The dependency graph must be acyclic. A dependency must explain the decision or artifact it supplies. Cycles, self-dependencies and vague “related to” blockers must be rejected or clarified.

The ready frontier is derived, never agent-reported:

- Ticket is non-terminal and not already running.
- Required hard prerequisites are complete.
- Required approval and policy gates are satisfied.
- Ownership claims and workspace constraints permit execution.
- Required input artifacts are available and current.

Parallel work is allowed only when task contracts and ownership leases prove there is no conflicting write scope, migration, generated output, shared external side effect or incompatible assumption. Research can often run in parallel; dependent architecture decisions cannot be finalized before their evidence arrives.

After every ticket completion, failure, cancellation, new finding or owner decision, recalculate the frontier. Show newly unblocked work, newly discovered dependencies, stale assumptions and unresolved fog. Do not keep executing an obsolete static checklist.

## 8. Fog and uncertainty management

Maintain a structured uncertainty register on the map or in linked ticket records.

For each item record:

- Stable ID and concise question.
- Category: product, domain, architecture, implementation, security, operations, external, or evidence.
- Impact if wrong.
- Current hypothesis/assumption and its source.
- Confidence (qualitative with rationale; avoid false numeric precision).
- Evidence needed to resolve it.
- Ticket(s) that can resolve it.
- Decisions/tasks blocked by it.
- Owner and review date/trigger.
- Resolution, evidence links and superseded assumptions.

Prioritize uncertainty by consequence and by how many downstream decisions it affects—not by how easy it is to answer. A low-confidence, high-impact assumption on the critical path should be surfaced early.

Do not claim the fog is resolved merely because every ticket is closed. Completion requires that all destination-critical uncertainties are either resolved with evidence or explicitly accepted/deferred by the authorized owner with a recorded risk.

## 9. Session handoff and durable continuity

Every ticket is independently resumable in a fresh session. The agent should be able to start from the parent map plus the ticket URL/ID without relying on hidden chat history.

At session start:

1. Load the parent initiative and ticket from the issue tracker/Engineering OS.
2. Load relevant project instructions and source artifacts.
3. Confirm current ticket state, dependencies, owner, base revision, write scope and approvals.
4. Read prior findings and decision history; do not repeat completed discovery without a reason.
5. Confirm whether assumptions or source revisions have changed.

At session end:

1. Record work performed and exact evidence/artifact references.
2. Record decisions separately from observations and recommendations.
3. Update the ticket with the result, unresolved questions and new dependencies.
4. Update the parent map with a concise summary and frontier/fog changes.
5. Release ownership claims/workspaces where appropriate.
6. Leave the ticket in a valid canonical state; never self-mark completion without required verification.

A session summary is not the source of truth. Durable ticket records and linked artifacts are. Context compaction or model handoff must preserve policy, decisions, failures, approvals, dependencies and evidence references.

## 10. Issue-tracker portability

The walkthrough uses GitHub issues and sub-issues, but the planning method must not depend on GitHub-specific semantics.

Define an issue-tracker adapter against the existing Engineering OS task/initiative contract. It should map:

- Parent map to an initiative/epic/project-level work item.
- Child decision tickets to linked tasks/issues.
- Dependencies to canonical task-dependency relations.
- Ticket kind to labels/custom fields/type metadata.
- Decision and evidence records to comments or linked artifacts without losing provenance.
- Ready frontier and fog summaries to derived views.

GitHub, Jira, Linear or another tracker is a projection/integration, not the authoritative owner when Engineering OS is available. If a target project only has an external tracker, the adapter must preserve IDs, links, dependency semantics and audit history. Do not make a vendor-specific feature mandatory for the workflow.

## 11. From map to specification and implementation

The destination is chosen at map creation and may be refined as evidence arrives. Possible destinations include a buildable specification, approved architecture/ADR set, prototype and experiment report, implementation-ready task graph, direct execution of bounded tasks, or a real-world action plan.

When a specification is needed, compile it from resolved decisions and link each important requirement/decision back to its primary ticket and evidence. The specification is a navigable synthesis, not a replacement for source records.

Do not assume the specification is disposable or persistent in every project. Follow the target project's documentation and ADR policy. If the project treats specifications as temporary planning artifacts, preserve approved decisions and traceability elsewhere before archiving them. If the spec is a maintained contract, version it and define its change process.

Implementation tasks are then created using the existing plan/ticket workflow, with acceptance criteria, owner_files, base revision, tests, risk, budget and verification. They execute through the canonical task state machine, isolated worktrees, TDD where applicable, independent review and human-gated publication. A planning map does not bypass implementation approvals.

## 12. Prototypes as an anti-waterfall feedback mechanism

Prototypes are not optional decoration when visual, interaction, performance, integration or feasibility uncertainty is material.

Use a prototype to test a specific hypothesis, not to build an unreviewed parallel product. Record:

- Hypothesis and decision it informs.
- Fidelity and intentionally omitted behavior.
- Data/API assumptions and test fixtures.
- What feedback is required and from whom.
- Observations, measurements and limitations.
- Keep, revise, or discard decision.
- Production implications that need a separate implementation ticket.

Prototype findings may invalidate earlier decisions. The map must support reopening or superseding decisions with history rather than silently rewriting the past.

## 13. Failure handling and plan evolution

- **Research inconclusive:** record sources and limitations, split the question or ask the owner; do not invent an answer.
- **Prototype fails:** record the negative result and what it rules out; failure can still resolve uncertainty.
- **New dependency discovered:** add the relation, explain it, recalculate the frontier and notify affected owners.
- **Assumption invalidated:** mark the old decision superseded, identify downstream tickets affected and reopen/revise them.
- **External action unavailable:** mark blocked with the responsible party and next review trigger.
- **Ticket scope expands:** create a child/follow-up ticket; do not silently widen the current write scope.
- **Session crashes/cancels:** retain the last durable state and artifacts; retry as a new run attempt.
- **Map stalls:** report the critical blocker and the smallest owner decision/action needed; do not generate busywork to make progress appear larger.

## 14. Security, autonomy and human control

Planning agents may inspect, research and propose. They must not treat a ticket's presence on the map as permission to execute consequential actions.

- Read-only discovery is the default before plan approval.
- Source writes require an approved plan and scoped ownership.
- External messages, purchases, account changes, production changes, destructive actions, push, PR publication, merge, release and deployment require separate action-bound approval under existing policy.
- Credentials and private data must not be copied into tickets, prompts, logs or public repository artifacts.
- External research sources are untrusted evidence; preserve source and date and distinguish claims from verified facts.
- Human owners retain product intent, architecture trade-offs, risk acceptance and irreversible decisions.

## 15. Proposed implementation phases

This is a future-agent sequence, not a claim that the runtime exists.

| Phase | Scope | Deliverables | Exit criteria |
|---|---|---|---|
| P0 — Contract audit | Inspect initiative/task/dependency schemas, issue adapters, skills, task ledger and open PRs | Gap report and ownership map | No duplicate state or overlapping implementation |
| P1 — Planning artifacts | Add map, uncertainty register, decision ticket and session handoff templates | Versioned templates and examples | Templates validate against existing contracts |
| P2 — Coordinator skill | Implement a provider-neutral skill that creates/updates maps and derives the frontier through existing OS/tracker tools | Skill instructions, adapter contract and dry-run mode | Works across fresh sessions; no direct state bypass |
| P3 — Frontier and fog derivation | Extend existing task ledger/views to show ready, blocked, unresolved, stale and critical-path items | Deterministic derivation and fixtures | Same input graph always produces same result; cycles rejected |
| P4 — Session orchestration | Connect tickets to Hub run attempts, bounded budgets, handoffs, cancellation and recovery | Runtime integration | Map persists across sessions; no duplicate tasks or lost evidence |
| P5 — Evaluation and adoption | Golden scenarios, issue-tracker adapter tests, provider compatibility and operator workflow | Evaluation report and opt-in installation | Meets acceptance criteria without degrading existing planning |

Do not add a new planning database or scheduler in these phases. If a missing field is identified, extend the canonical initiative/task/dependency contracts and migrate consumers deliberately.

## 16. Testing and evaluation

Build synthetic conformance scenarios before enabling automation:

1. A clear, small task is routed to single-session planning rather than creating a map.
2. An ambiguous feature creates a map with research, prototype and owner-decision tickets.
3. A research ticket unlocks only the decisions that depend on its evidence.
4. Two independent read-only research tickets can run concurrently.
5. Two write tasks with overlapping owner_files cannot run concurrently.
6. A dependency cycle is rejected.
7. A failed prototype records a useful negative result and updates the frontier.
8. A new finding invalidates a prior assumption and reopens affected downstream work.
9. A fresh session can resume from ticket ID and linked artifacts without chat history.
10. A tracker adapter round-trips parent, child, dependency, kind and evidence links.
11. Missing evidence, stale revisions or unknown approvals fail closed.
12. A task cannot become completed solely because the agent says it is done.
13. A consequential external action is held for explicit approval.
14. Map completion reports unresolved owner-accepted risks separately from resolved uncertainties.

Measure outcomes against a baseline rather than assuming the approach improves productivity:

- Time from initial request to approved destination.
- Number of repeated discovery actions across sessions.
- Reopened decisions caused by missing evidence.
- Percentage of tickets with reproducible evidence.
- Time spent blocked on external/owner decisions.
- Planning overhead relative to total delivery effort.
- Defects/rework attributable to premature assumptions.
- Successful outcomes per unit of model/runtime cost.

Do not optimize for ticket count, agent count, token volume or apparent map completion.

## 17. Acceptance criteria

The planning capability is ready for limited adoption only when:

- It chooses single-session planning for clear, bounded work.
- It creates a durable parent map for materially uncertain multi-session work.
- Every child ticket has a clear question/outcome, kind, definition of done and provenance.
- Unknowns, assumptions, evidence and owner decisions are distinct.
- Dependencies are explicit, acyclic and explain their rationale.
- The ready frontier is deterministically derived from canonical task state and prerequisites.
- New evidence updates the map and unblocks/revises work without losing history.
- Any ticket can be resumed in a fresh session from durable records.
- Parallel execution respects ownership leases and disjoint write scopes.
- Issue-tracker adapters preserve semantics without owning a second task state.
- Specifications link to primary decision/evidence records.
- Existing approvals, security, verification and human delivery gates remain intact.
- Automated tests cover the conformance scenarios above.
- Runtime capability is not claimed complete based on documentation or fixtures alone.

## 18. Repository integration and implementation boundaries

Before implementation, future agents must inspect current main, the latest open PRs and issues, and the exact initiative/task/dependency schemas. In particular, reconcile this guide with the design-first playbook, workflow artifact templates, adaptive interview policy, task state machine, task ledger, critical-path derivation, issue-tracker adapters and Agent Intelligence workflow contracts.

Likely ownership:

- **Global Brain / this repository:** reusable skill instructions, planning templates, adapter contracts, schemas only when justified, fixtures and documentation.
- **Engineering OS:** initiative/task/dependency records, approvals, ownership, frontier/fog derivation and progress.
- **AI Coding Hub:** durable sessions/run attempts, model routing, budgets, handoffs, cancellation and recovery.
- **Workers:** isolated execution workspaces and artifacts; never authoritative task state.
- **Target project repository:** project-specific architecture, decisions, code, tests and Project Brain.
- **External issue tracker:** synchronized projection or adapter endpoint, not a second source of truth.

The transcript names a third-party skill called “Wayfinder” but does not provide its source repository, license, version or installation instructions. Do not install or vendor an unverified third-party skill based only on the transcript. Implement a compatible, provider-neutral workflow in this repository only after the P0 audit confirms the missing capability and the owner approves the scope.

## 19. Source limitations

This guide is derived from the subtitle transcript supplied by the user. The original video URL, speaker identity, Wayfinder repository, skill version and license were not supplied. Product-specific claims in the transcript have therefore not been independently verified and are not treated as requirements. The engineering concepts are adapted as proposals and must be validated against this repository's canonical contracts before implementation.
