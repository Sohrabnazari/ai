# Design-First Workflow: Agent-Ready Artifact Templates

**Status:** reusable documentation templates; no runtime implementation is implied  
**Audience:** product/engineering owner, architecture advisor, coordinator, explorer, implementer, verifier and independent reviewer  
**Canonical workflow:** [Design-First AI-Native Software Engineering Playbook](design-first-ai-native-engineering-playbook.md)  
**Purpose:** turn the design-first workflow discussed in the project conversations and Matt Pocock's Skills v1.3 walkthrough into concrete artifacts that a future coding agent can create, validate and hand off without inventing a parallel task system.

## 1. Why this document exists

The playbook defines the lifecycle and authority boundaries. This companion provides the missing copy-ready artifact formats for its D2 design-workflow adoption step.

The motivating failure mode is simple: a short feature request rarely contains all the product decisions needed to implement it safely. If an agent fills those gaps silently, it can produce code and passing tests that implement the wrong behavior. A longer initial prompt does not reliably solve this: the requester may not know which edge cases or policy decisions are missing.

The workflow therefore separates:

- **Facts** — discoverable from repository code, schemas, tests, documentation or approved external evidence. Agents investigate these and cite the source.
- **Decisions** — product intent, trade-offs, policy, risk acceptance and irreversible choices. The accountable human decides these.
- **Implementation** — bounded work performed against an approved specification and acceptance contract.
- **Evidence** — actual test, review and operational results. Agents record these; they do not infer success.

The interview is not a ceremony for every change. Use it when uncertainty can materially change user-visible behavior, data, security, billing, architecture, operations or delivery risk. Trivial, reversible changes with clear acceptance criteria may use a short confirmation or proceed directly under existing policy.

## 2. Ownership and lifecycle

These artifacts are temporary, versioned work products. They do not become a second requirements database, task tracker, glossary service, ADR system, Brain or approval engine.

| Artifact | Owner / authority | Purpose | Canonical home |
|---|---|---|---|
| Design brief and unresolved decisions | Human owner; advisor facilitates | Establish outcome, constraints and decision state | Existing project artifact / issue |
| Repository fact report | Read-only explorer | Record verified facts and source locations | Task artifact/evidence |
| Domain glossary | Domain owner approves; advisor maintains draft | Define terms and avoid semantic drift | Project Brain or existing project docs |
| Prototype decision record | Human chooses; prototype agent facilitates | Resolve questions conversation cannot settle | Linked design artifact; prototype is disposable |
| Specification | Human approves; advisor authors | State intended behavior and acceptance contract | Existing issue/spec authority |
| Ticket DAG | Coordinator proposes; Engineering OS owns state | Break approved scope into bounded work | Engineering OS / issue tracker |
| Verification manifest | Verifier records | Connect criteria to actual checks and results | Engineering OS evidence |
| Review reports | Independent reviewers | Assess spec compliance and engineering quality | PR/task evidence |
| PR description | Coordinator/author drafts; human reviews | Explain change, evidence and merge danger | GitHub PR |
| Retrospective proposals | Agents propose; owner accepts | Prevent repeat failures | Existing standards, tests, skills or Brain proposal |

If an existing repository contract defines a different field name or artifact location, that canonical contract wins. These templates are semantic guidance, not authority to create duplicate state.

## 3. Operating rules for the design interview

### 3.1 Decision-frontier rounds

Model the feature as a tree of decisions. A decision becomes eligible to ask when its parent decision is settled and the answer could change the solution.

For each round:

1. Restate the outcome and the decisions already settled.
2. Ask all currently actionable, material questions in one numbered batch.
3. For each question, provide a recommended default, short rationale, consequence and any meaningful alternatives.
4. Separate questions that require human judgment from facts an explorer can verify in the repository.
5. Allow the human to answer with short choices, edit the recommendation, defer a non-blocking decision, or ask for evidence.
6. Apply answers, update the decision log and compute the next frontier.
7. Repeat until no blocking product/architecture/risk decisions remain.
8. Present a concise decision summary and ask the owner to confirm it before writing the implementation specification.

Do not ask speculative descendants before their parent is settled. Do not ask the human to repeat facts already available in the repository. Do not treat silence as consent. A recommendation is not an approved decision.

### 3.2 Question quality

A useful question is:
- Material: different answers lead to different behavior, architecture, risk or cost.
- Answerable: it gives enough context to make a decision.
- Bounded: it offers a recommended default and the few alternatives that matter.
- Non-duplicative: it is not already answered by an approved artifact.
- Timely: its parent decisions are already resolved.

Avoid vague questions such as "Any other requirements?" Prefer a concrete scenario and its consequences.

### 3.3 Example: pause versus skip

For a subscription feature, the word "pause" is not a complete specification. The owner may need to decide:
- Does a pause stop charges immediately or after the current billing period?
- What happens to an order already roasted, packed or handed to a carrier?
- Does a pause have a maximum duration?
- Is a resume date mandatory?
- Can a customer skip one delivery while billing continues?
- What happens to discounts, renewals, reminders and failed payments?

The glossary must make the distinction explicit. For example, **Pause** might mean no future charges or deliveries until a resume date, while **Skip** might mean one delivery is omitted and the subscription continues billing. These are illustrative decisions, not defaults to apply to another product without owner approval.

## 4. Copy-ready artifact templates

Use only the artifacts relevant to the task. Link related artifacts by stable issue/task IDs and repository revisions; do not paste large duplicated documents into every ticket.

### 4.1 Design brief

Create after intake and before detailed specification.

~~~markdown
# Design brief: <feature or change>

- Status: draft | awaiting_decisions | approved | superseded
- Owner: <human owner>
- Project/repository: <project and repository>
- Source request: <issue/conversation reference>
- Created: <date>
- Revision/base SHA: <revision, if repository-specific>

## Outcome
<What user/business outcome should change?>

## Problem and evidence
<Current behavior, who is affected, observed evidence and source references.>

## Users and workflows
<Actors, entry points, normal flow and important alternate flows.>

## Scope
### In scope
- <observable behavior>

### Out of scope
- <explicit exclusions>

## Constraints
- Product/business:
- Technical/platform:
- Security/privacy:
- Accessibility/localization:
- Performance/reliability:
- Delivery/deployment:

## Success measures
- <observable result and how it will be measured>

## Known facts
| Fact | Evidence/source | Revision/date | Confidence |
|---|---|---|---|

## Open decisions
| ID | Decision | Why it matters | Blocking? | Owner |
|---|---|---|---|---|

## Risks and assumptions
| Item | Type: risk/assumption | Impact | Evidence or validation needed |
|---|---|---|---|

## Approval
- Owner decision: approved | changes_requested | rejected
- Approved revision:
- Notes:
~~~

### 4.2 Decision log

Record decisions, not every conversational sentence. Keep rejected alternatives when they explain a meaningful trade-off.

~~~markdown
# Decision log: <feature>

| ID | Parent | Decision/question | Options considered | Recommendation | Owner answer | Rationale | Status |
|---|---|---|---|---|---|---|---|
| DEC-001 | ROOT | <question> | A / B / C | <default and why> | <approved choice> | <reason> | open/decided/deferred |

## Round history
### Round 1
- Settled:
- Newly opened frontier:
- Explorer tasks:
- Human questions:
- Answers received:

## Deferred decisions
| ID | Why safe to defer | Trigger that reopens it | Owner |
|---|---|---|---|

## Confirmation
- Unresolved blocking decisions: <count>
- Owner confirms summary: yes/no
- Confirmed revision/date:
~~~

Decision IDs are local references unless the owning system supplies canonical IDs. Never invent a global ID namespace.

### 4.3 Repository fact report

Explorers are read-only unless a separate task explicitly grants write scope.

~~~markdown
# Repository fact report: <feature>

- Repository:
- Base SHA:
- Explorer:
- Date:

| Question/fact | Finding | Evidence (path, symbol, test, command) | Revision | Confidence |
|---|---|---|---|---|

## Existing behavior and contracts
- Entry points:
- Domain modules:
- API/events:
- Persistence:
- UI:
- Authorization/data scope:
- Existing tests:
- Relevant architecture/ADR:

## Unknown or conflicting evidence
| Unknown/conflict | What was checked | Next evidence needed |
|---|---|---|

## Recommendation
<What the evidence implies; clearly separate observation from opinion.>
~~~

### 4.4 Domain glossary

One term should have one meaning inside its bounded context. Do not force identical meanings across unrelated domains.

~~~markdown
# Project glossary: <domain>

| Term | Canonical definition | Preferred usage | Avoid | Bounded context | Example / counterexample | Status |
|---|---|---|---|---|---|---|
| <term> | <precise meaning> | <preferred wording> | <ambiguous synonyms> | <domain> | <example> | proposed/approved/deprecated |

## Translation across contexts
| Source context term | Target context term | Meaning difference | Translation owner |
|---|---|---|---|

## Change history
- <date>: <term/definition change, reason and approving owner>
~~~

A glossary entry is not approved merely because an agent wrote it. Keep proposed terms visibly distinct from owner-approved definitions.

### 4.5 Prototype decision record

Use for decisions that cannot be resolved efficiently in text, especially interaction, visual hierarchy, workflow sequencing and information density.

~~~markdown
# Prototype decision: <question>

- Parent decision ID:
- Owner:
- Prototype session:
- Disposable branch/worktree:
- Date:

## Question to resolve
<One decision, not a broad feature implementation.>

## Constraints
- Required content/states:
- Accessibility/localization:
- Device/viewports:
- Existing design system:
- What must remain unchanged:

## Variants
| Variant | Deliberate difference | Trade-off being tested |
|---|---|---|
| A | <description> | <trade-off> |
| B | <description> | <trade-off> |
| C | <description> | <trade-off> |

## Owner selection
- Selected variant or combination:
- Changes requested:
- Rationale:
- Unresolved concerns:

## Cleanup and promotion
- Prototype is disposable: yes/no
- Production code to retain: <explicit paths, or none>
- Approved design artifact/reference:
- Owner approval:
~~~

Prototype agents must not silently promote throwaway code into production. Keep the prototype separate from implementation tasks unless the owner explicitly selects reusable pieces.

### 4.6 Specification

The specification is the approved destination for implementation. It is a temporary projection of settled decisions, not a permanent parallel source of truth.

~~~markdown
# Specification: <feature>

- Status: draft | review | approved | implementing | accepted | superseded
- Owner:
- Source design brief:
- Decision log:
- Glossary revision:
- Repository/base SHA:
- Approved date:

## Problem
<Problem and evidence.>

## Desired outcome
<Observable user/business result.>

## Approved behavior
<Normative behavior, including important edge cases.>

## User stories
1. As a <user>, I want <capability>, so that <outcome>.

## Acceptance criteria
- AC-001: Given <context>, when <action>, then <observable result>.
- AC-002: ...

## Business/domain invariants
- <Invariant and owning boundary>

## State transitions
| Current state | Event/action | Next state | Guard/effect |
|---|---|---|---|

## Interfaces and contracts
- API/events:
- Schemas/types:
- Persistence:
- Authorization:
- Error/retry/idempotency:
- Compatibility/versioning:

## Domain language
<Link glossary and list the terms used.>

## Explicit exclusions
- <not included>

## Non-functional requirements
- Security/privacy:
- Performance:
- Accessibility/localization:
- Reliability/observability:
- Data migration/retention:

## Test seams
| Seam ID | Owning module/boundary | Observable contract | What it proves | What it does not prove |
|---|---|---|---|---|

Prefer the smallest seam that adequately proves the contract. One seam is a useful target, not a hard limit.

## Risks and rollout
- Risks:
- Migration:
- Feature flag:
- Deployment ordering:
- Rollback/recovery:

## Traceability
| Story/AC | Ticket(s) | Test/evidence reference |
|---|---|---|

## Open items
- <only non-blocking items explicitly accepted for deferral>

## Approval
- Owner: approved | changes_requested | rejected
- Approved revision:
~~~

### 4.7 Vertical implementation ticket

Tickets are independently verifiable slices of user-visible behavior or contracts, not separate frontend/backend chores unless the architecture requires independent work.

~~~markdown
# <ticket ID>: <vertical outcome>

- Specification/revision:
- Status:
- Depends on:
- Blocks:
- Agent role:
- Repository/base SHA:
- Worktree/branch:
- Owner files:
- Allowed tools/commands:
- Budget/timeout:
- Risk level:

## Objective
<One bounded outcome.>

## Included behavior
- <end-to-end behavior>

## Excluded behavior
- <explicit boundary>

## Acceptance criteria
- <testable criterion>

## Agreed test seam
- Seam ID:
- Expected failing test/probe:
- Verification command:

## Implementation notes
- Existing contracts to reuse:
- Relevant glossary terms:
- Migration/compatibility:
- Dependencies:

## Required evidence
- Failing-before evidence:
- Passing-after evidence:
- Static checks:
- Review references:

## Completion
- Result: accepted | blocked | needs_changes
- Changed files:
- Commands and exit codes:
- Risks/unresolved questions:
- Evidence references:
~~~

Ticket sizing must use the actual runtime's available context and the full task payload: repository instructions, retrieved sources, skill metadata, tool output, implementation, tests and review. The approximately 150k-token figure mentioned in the video is a planning heuristic, not a universal context limit. If a ticket cannot be completed safely in a fresh session, split it or create a research/decision ticket.

### 4.8 Independent review report

Run the two review perspectives separately with fresh context. Reviewers are read-only by default.

~~~markdown
# Review report: <PR/ticket>

- Reviewer role: spec_compliance | engineering_standards
- Reviewed commit/base:
- Specification revision:
- Review date:

## Findings
| ID | Severity | Confidence | File/line | Evidence | Impact | Required action |
|---|---|---|---|---|---|---|

## Spec-compliance review
- Missing acceptance criteria:
- Unrequested scope:
- Incorrect edge cases:
- Incomplete failure handling:
- Unsupported completion claims:

## Engineering-standards review
- Architecture/ownership:
- Security/privacy:
- Correctness/error handling:
- Performance/accessibility:
- Maintainability/code smells:

## Unverified assumptions
- <item>

## Verdict
APPROVED | APPROVED_WITH_WARNINGS | REJECTED

## Evidence boundary
<List the checks actually run and checks not run.>
~~~

A reviewer must distinguish a confirmed defect from a preference or an unverified concern. Findings need severity, confidence, evidence and an actionable correction.

### 4.9 Reviewer-first pull request

~~~markdown
## Summary
<What changed and why; link the approved spec and tickets.>

## Smallest useful overview
<Focused module map, screenshot or diagram only if it materially helps.>

## Behavior and evidence
- Before:
- After:
- Tests/checks:
- Exact commands and outcomes:

## Spec traceability
| Acceptance criterion | Implementation | Verification |
|---|---|---|

## Merge danger
- Door: one-way | two-way
- Reason:
- Blast radius:
- Data/API compatibility:
- Migration/deployment ordering:
- Rollback/recovery:

## Risks and reviewer focus
- <concrete risk or decision to inspect>

## Validation status
- Passed:
- Failed:
- Skipped:
- Blocked:
- Not run:

## Approval
- Human reviewer:
- Merge/release/deploy approval: separate action-bound approval required
~~~

A Git revert does not automatically make a change a two-way door. Data migrations, external side effects, customer communications, provider operations and deployment ordering may be operationally irreversible.

### 4.10 Retrospective proposal

Run after a meaningful implementation session and before discarding its context. Use actual transcript/tool/test evidence, not a narrative invented after the fact.

~~~markdown
# Engineering retrospective: <task/session>

- Task/PR:
- Repository/base/head:
- Date:
- Agent/runtime versions (if known):

## What happened
- Intended outcome:
- Actual outcome:
- Friction and retries:
- Failed assumptions:
- Missing or ineffective checks:
- Verification gaps:

## Proposed improvements
| Proposal | Owner category | Supporting evidence | Expected benefit | False-positive/maintenance risk | Validation |
|---|---|---|---|---|---|
| <change> | automated_check / instructions / standards / tool_runtime / research | <trace> | <measure> | <risk> | <test> |

## Decision
- Adopt | revise | defer | reject
- Human owner:
- Follow-up issue/PR:
- Validation result:
~~~

Retrospectives propose changes; they do not silently edit instructions, loosen permissions, disable checks or promote knowledge. Prefer deterministic tests/linters for objectively detectable failures and reserve standards documents for judgment calls.

## 5. Workflow gates and transition contract

The following gates define when a future implementation agent may move to the next stage. The existing Engineering OS and AI Hub remain authoritative for state and execution.

| Gate | Required inputs | Exit condition | If unmet |
|---|---|---|---|
| Intake → discovery | Outcome, project, constraints, risk | Scope and owner are known | Ask for missing essential context |
| Discovery → interview | Repository map and sourced facts | Known facts separated from unknowns | Continue read-only investigation |
| Interview → specification | Decision log, glossary draft, prototype decisions if needed | No unresolved blocking decisions; owner confirms summary | Ask another frontier round or record an approved deferral |
| Specification → tickets | Approved spec and test seams | Stories/criteria trace to bounded tickets | Revise spec/decomposition |
| Tickets → implementation | Acyclic DAG, dependencies, owner files, worktree and preflight | Ticket is ready and write scope is safe | Block; do not implement speculatively |
| Implementation → verification | Diff, failing-before evidence, focused checks | Worker reports exact results | Fix or mark blocked; never infer pass |
| Verification → review | Acceptance-to-evidence map | Required checks have explicit outcomes | Resolve gaps or record approved exception |
| Review → PR ready | Independent reports and resolved findings | Spec and standards reviews complete or risks accepted | Return to implementation |
| PR → delivery | PR evidence and human approval | Existing publication/merge policy satisfied | Keep draft/open |
| Delivery → learning | Session and delivery evidence | Retrospective proposals are owner-reviewed | Keep proposals advisory |

No workflow transition grants a new permission. Approval must be bound to the exact action and payload through the existing control plane.

## 6. Context management and clean-session handoff

A ticket should be executable in a fresh session without depending on the full prior conversation.

Every handoff must include:
- Task ID, objective, status and dependencies.
- Approved specification and decision references with revisions.
- Relevant glossary terms and bounded context.
- Repository, base SHA, branch/worktree and owner files.
- Agreed test seam and acceptance criteria.
- Tool permissions, runtime capability evidence, budget and timeout.
- Required output/evidence format and escalation path.

Do not pass the entire transcript by default. Retrieve only relevant, authorized sources and preserve provenance. Summarize decisions without losing the source reference. When the context is insufficient, stop and retrieve the missing evidence instead of guessing.

## 7. Skill and automation integration

Implement these procedures in the existing skill/pack distribution and Agent Intelligence/provider-adapter architecture.

- Use concise skill entrypoints that delegate to canonical instructions.
- Load detailed procedures on demand where the provider supports it; measure actual context overhead.
- Keep role identity provider-neutral; provider-specific slash commands are adapters.
- A skill may produce an artifact or recommend a transition; it cannot own task state, grant permission or authorize external actions.
- Hooks should run cheap deterministic checks at relevant lifecycle boundaries. They are defense-in-depth, not the only acceptance or security boundary.
- Use the existing task graph, worktree manager, verifier, approval service and Brain. Do not add a new orchestrator, ticket store, glossary database, skill registry or memory service.
- Retire redundant skills only after owner-reviewed compatibility evidence on golden tasks.

Suggested conceptual commands such as `grill`, `to-spec`, `to-tickets`, `implement`, `review`, `pr` and `retro` are workflow names, not a requirement to add provider-specific commands with those exact names.

## 8. Implementation sequence for a future coding agent

The implementation agent must re-audit the current default branch, open/stacked PRs, canonical schemas, packs, skills, task lifecycle and runtime capabilities before editing. This document is a specification input, not permission to implement every phase at once.

| Step | Scope | Deliverable | Acceptance |
|---|---|---|---|
| D1 | Ownership audit | Traceability map from each artifact to one canonical owner | No duplicate authority or registry |
| D2 | Documentation/template slice | These templates linked from the playbook and existing workflow | Templates usable, links valid, owner review |
| D3 | Task/worker enforcement | Reuse DAG, owner-file claims, worktrees and policy | Dependency, scope, cancellation and recovery tests |
| D4 | Verification loop | Test-impact selection, deterministic hooks, independent verifier and evidence manifest | Actual project targets drive checks; skipped remains visible |
| D5 | Knowledge feedback | Provenance-preserving capture and reviewed proposals | Scope/privacy/conflict/promotion tests |
| D6 | Evaluation | Golden tasks and baseline metrics | Reproducible experiments and owner-approved thresholds |
| D7 | Controlled rollout | One project, one thin vertical slice | Human-approved PR with complete evidence; no autonomous merge/deploy |

Do not combine D2 documentation with D3–D7 runtime work in one oversized PR. Each runtime slice needs its own tests, risk review and approval.

## 9. Definition of ready for implementation

A feature is ready for coding only when:

- [ ] The human owner and intended outcome are explicit.
- [ ] Repository facts have sources and are separated from assumptions.
- [ ] All blocking decision-frontier questions are resolved.
- [ ] Domain terms used in the feature are defined or explicitly scoped.
- [ ] Unresolvable interaction questions have an owner-selected prototype outcome, if needed.
- [ ] The specification is approved and revision-pinned.
- [ ] User stories and acceptance criteria are observable and testable.
- [ ] Test seams and their limits are agreed.
- [ ] Tickets are vertical, bounded and connected by a valid dependency DAG.
- [ ] Each ticket has owner files, permissions, budget, timeout and evidence requirements.
- [ ] Existing platform authorities and relevant runtime capabilities are verified.

## 10. Definition of done

A feature is done only when:

- [ ] Every approved ticket is accepted or explicitly deferred by the owner.
- [ ] The integrated result satisfies the approved specification.
- [ ] Required checks have actual recorded outcomes; none are silently skipped or invented.
- [ ] Independent spec and engineering reviews are resolved or risks explicitly accepted.
- [ ] The PR describes evidence, merge danger, blast radius, rollout and recovery.
- [ ] Human approval is recorded for merge, release or deployment as required.
- [ ] Durable decisions are preserved in the existing code/tests/glossary/ADR/Brain owner.
- [ ] Retrospective proposals are separate from accepted changes.

## 11. Benefits and success measures

| Practice | Expected engineering benefit | Measure |
|---|---|---|
| Decision-frontier interview | Fewer guessed requirements and late product corrections | Clarification rounds, reopened decisions, requirement-related rework |
| Repository fact-finding | Less human interruption and fewer invented assumptions | Repeated searches, unsupported claims, discovery time |
| Domain glossary | Less terminology drift across UI/API/data/tests | Terminology review findings, contract mismatches |
| Disposable prototypes | Faster resolution of ambiguous UX decisions | Prototype-to-decision time, post-implementation UX rework |
| Explicit spec and test seams | Shared definition of correctness | Acceptance criteria with linked evidence |
| Vertical context-bounded tickets | Lower context overload and better independent execution | Ticket reopen rate, context overhead, blocked time |
| Fresh isolated sessions/worktrees | Less cross-task contamination and file conflict | Conflict rate, recovery time, out-of-scope edits |
| Independent reviews | Fewer missed requirements and engineering defects | Actionable review findings, escaped defects |
| Reviewer-first PRs | Faster, safer human review | Review latency, clarification comments, rollback incidents |
| Governed retrospectives | Recurring failures become durable checks | Recurrence rate, accepted proposals, false-positive rate |
| Progressive skill lifecycle | Lower instruction overhead and less stale prompt policy | Loaded token overhead, golden-task success, skill maintenance cost |

These are hypotheses to measure, not promised productivity gains. Establish a baseline before claiming improvement.

## 12. Source and interpretation notes

This companion is derived from the project conversation and the supplied subtitle transcript describing Matt Pocock's Skills v1.3 workflow. The reported install counts, star counts, token thresholds and example task timings are claims made in that video, not independently verified platform guarantees.

The architectural interpretation is intentionally provider-neutral. Adopt the principles—human-owned decisions, progressive disclosure, bounded tasks, independent verification and governed learning—without assuming that a specific model, provider, command name or plugin is universally available.

Related canonical material:
- [Design-First AI-Native Software Engineering Playbook](design-first-ai-native-engineering-playbook.md)
- [AI-Native Engineering Discussion-to-Implementation Map](ai-native-discussion-to-implementation-map.md)
- [AI-Native Agent Architecture and Safe Operations](ai-native-agent-architecture-and-safe-operations.md)
- [AI-Native Automation and Agent-Team Patterns](ai-native-automation-and-agent-team-patterns.md)
- [AI Native Engineering Control Plane](ai-native-engineering-control-plane.md)
- [Matt Pocock Skills v1.3 walkthrough](https://www.youtube.com/watch?v=BsJGo1wFTvQ)
