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

- Ask one high-value question at a time when the answer changes architecture, scope, security or acceptance.
- Group low-impact assumptions into an explicit assumptions section instead of interrupting progress.
- If a material answer is unknown, record the uncertainty and its consequence. Do not silently invent a product decision.
- Stop interviewing when the design is sufficiently complete to create a bounded, testable plan.
- Escalate irreversible, security-sensitive, cross-project or externally visible decisions to the human owner.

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
| D2 — Design workflow | Add design-interview brief, decision log, glossary and interface contract templates to the existing pack/skill system | D1 | Templates are linked from existing workflow; no duplicate registry |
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
