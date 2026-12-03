# Ambition-driven agent execution for AI-native software engineering

**Status:** reusable workflow specification; runtime adoption not implemented  
**Source:** user-supplied subtitle transcript about altitude, depth, range, and self-efficacy  
**Audience:** engineering owner, advisor, planner, coordinator, specialist agents, verifier, and future implementation agents  
**Scope:** provider-neutral workflow guidance and an installable skill. This guide reuses existing platform owners and does not add an orchestrator, task store, agent registry, model router, language registry, or runtime.

## 1. Executive summary

The central lesson is to ask agents to pursue a meaningful, verifiable outcome rather than blindly execute the first task-shaped interpretation of a request. Apply ambition in three dimensions:

1. **Altitude — outcome over instruction.** Identify the result behind the requested artifact or task. Move up one level of abstraction only while the outcome remains concrete, bounded, and owner-approved.
2. **Depth — professional method over professional vocabulary.** Use the raw evidence, domain-standard tools, methods, and independent acceptance criteria that a competent specialist would use.
3. **Range — useful perspectives over a single viewpoint.** Consider adjacent disciplines and unknown alternatives. Bring in only the specialist roles whose perspectives can materially improve the result.

The supporting principle is **calibrated self-efficacy**: help humans and agents attempt worthwhile work through small, safe experiments, visible examples, and learning from failure. Ambition is not permission to ignore feasibility, budget, risk, policy, or human approval.

## 2. Why this matters to AI-native engineering

A task-only agent repeatedly waits for another instruction. An outcome-oriented workflow can identify the next safe action, perform it, verify the result, and escalate only when a decision or risk requires human input.

Expected engineering benefits (to be measured, not assumed):

- Less prompt-by-prompt supervision for stable, repeatable workflows.
- Better alignment between implementation and the actual product or operational objective.
- More expert-quality work through appropriate tools, raw evidence, and domain methods.
- Earlier discovery of alternative designs, hidden dependencies, and overlooked failure modes.
- More reliable acceptance through independent tests and reviewers.
- Better use of parallel agents when work is genuinely separable.
- More durable knowledge through reusable procedures and verified workflow evidence.

This is an overlay on the existing design-first lifecycle. It does not authorize agents to redefine product goals or make consequential decisions.

## 3. Three dimensions of ambition

### 3.1 Altitude: define the outcome behind the task

Before acting, translate the request through this ladder:

| Level | Question | Example |
|---|---|---|
| Requested action | What did the user ask me to do? | Fix a crash |
| Immediate result | What should change? | The crash no longer occurs |
| Operational outcome | What should remain true over time? | The application remains crash-free under supported workloads |
| User/business outcome | Why does that matter? | Users can complete critical workflows reliably |

The agent should state the outcome, observable signals, scope, constraints, and non-goals. It may propose a higher-level outcome, but must not silently replace the user's request.

**Outcome contract**

- Desired outcome and beneficiary.
- Observable success signals and baseline, when available.
- Scope, non-goals, constraints, and assumptions.
- Relevant time, cost, risk, and quality budgets.
- Acceptance tests, telemetry, or other evidence.
- Human decisions and approval boundaries.
- Stop conditions and escalation path.

Prefer durable workflows when the outcome is recurring. A durable workflow specifies its trigger, inputs, allowed actions, state, verification, retry policy, budget, and escalation. Do not build an autonomous loop for a one-off or poorly defined task.

Altitude is most useful when the outcome is definable and observable. It is less suitable when the goal is subjective, exploratory, or underspecified; use a bounded discovery/prototype phase instead.

### 3.2 Depth: work like a competent specialist

Do not equate role-playing language with expertise. A claim such as "act like a senior engineer" is not a method.

Before implementation, ask:

1. What would a strong practitioner in this domain do that the initial request omits?
2. What primary or raw evidence would they inspect first?
3. Which domain-standard tools and methods are appropriate?
4. What would independently demonstrate that the result is correct?

Then produce a short method plan and identify which parts are evidence-backed, assumptions, or experiments.

**Professional-method requirements**

- Inspect the real repository, runtime, configuration, interfaces, data, and existing conventions.
- Use authoritative source material and tools appropriate to the task.
- Prefer reproducible measurements over intuition or unsupported claims.
- Set an ambitious but measurable target when a baseline exists.
- Treat stretch targets as hypotheses. If a target appears infeasible, explain the evidence, constraints, alternatives, and remaining search space; never fabricate progress or insist that an impossible target is solved.
- Validate after meaningful changes, not only at the end.
- Preserve rollback and compatibility for risky changes.

Examples of objective judges include unit/integration tests, type checking, static analysis, browser automation, accessibility checks, query plans, load tests, security scanners, production telemetry, and domain-owner review. Select tools based on the actual risk and acceptance criteria; do not install a tool merely to appear professional.

### 3.3 Range: deliberately explore other disciplines

Translate artifact nouns into the action or human outcome they serve.

Examples:

- "Build a dashboard" becomes "help an operator detect a problem and decide what to do."
- "Write a release note" becomes "help users understand the change, impact, and action required."
- "Create a quarterly review" becomes "help decision-makers understand cause and effect and choose under uncertainty."

Use the verb/outcome to identify relevant perspectives. A software delivery task may need product, architecture, frontend, backend, data, security, accessibility, QA, operations, documentation, or support perspectives. A task should not automatically use every role.

**Crew selection rules**

1. Start with one accountable coordinator and the smallest sufficient set of specialists.
2. Give each specialist a distinct question, input, output, and review boundary.
3. Use read-only parallel exploration for independent investigations.
4. Give write access only to bounded implementation tasks with disjoint file ownership and isolated worktrees.
5. Use an independent red-team or skeptical reviewer for high-impact work; it should challenge assumptions and seek failure modes, not rubber-stamp the builder.
6. Reconcile conflicting findings explicitly. The coordinator does not average away a security or correctness objection.
7. Do not spawn agents when coordination cost exceeds expected value.

Range is intended to reveal alternatives and unknown unknowns, not to maximize agent count or token usage.

## 4. Independent verification and outside judges

For consequential work, the implementing agent must not be the sole judge of its own output.

The verifier should receive:

- The approved outcome and acceptance criteria.
- Relevant source evidence and expected invariants.
- The exact diff or artifact revision.
- Required verification commands and environment constraints.
- A request to identify missing evidence, counterexamples, regressions, and unsupported claims.

Prefer deterministic tools for objective properties and a separate reviewer for contextual judgment. A second model is useful only when its context, role, and independence are meaningful; model diversity alone is not proof of independence.

Verification evidence must record actual commands, versions where relevant, exit codes, artifact references, failures, and limitations. A successful command is not enough if the test does not cover the claimed outcome.

The builder cannot mark work complete by assertion. Reuse Engineering OS task transitions, Review Loop, existing evidence contracts, and human approval rules.

## 5. Ambition calibration and safe experimentation

Ambition must be proportional to evidence, reversibility, and risk.

| Work class | Appropriate ambition | Required control |
|---|---|---|
| Read-only discovery | Broad exploration and alternative hypotheses | Source citations and privacy boundaries |
| Local prototype | Try a stretch approach in a disposable branch/environment | Budget, scope, and cleanup |
| Reversible implementation | Improve beyond the minimum when measurable | Tests, review, rollback |
| Production/data/security change | Optimize for correctness and controlled risk | Explicit owner approval and staged rollout |
| Subjective/creative outcome | Explore options and compare prototypes | Human preference/acceptance; do not invent objective certainty |

Use safe-to-fail experiments: isolate the change, define a hypothesis, cap time/cost, capture a baseline, and state what result would stop or redirect the experiment. Failure is useful evidence only when it is bounded, recorded, and does not harm users or data.

Self-efficacy techniques translate into engineering practice as follows:

- **Possibility:** present a credible stretch option alongside a minimum viable path.
- **Modeling:** use examples, reference implementations, prior verified work, and demonstrations to make unfamiliar approaches concrete.
- **Permission to fail:** prototype in isolated environments, keep changes reversible, and learn from explicit experiment results.

The human retains authority over why the work matters and whether the trade-off is worthwhile.

## 6. Integration with existing repository architecture

| Concern | Canonical owner to reuse | This guide adds |
|---|---|---|
| Product intent, ambiguity, design approval | Design-First AI-Native Engineering Playbook | Outcome ladder and explicit goal-beyond-task check |
| Durable plan and uncertainty | Engineering OS and multi-session planning | Outcome contract and bounded discovery |
| Agent roles and provider projections | Agent Intelligence | Altitude/depth/range decision procedure |
| Task dependencies, ownership, approvals | Engineering OS task contracts | No new task lifecycle; explicit outcome linkage |
| Parallel workspaces | Workspace Manager and ownership contracts | Range-based crew selection and anti-fan-out rules |
| Specialist procedures | Existing skills and capability resolver | Invoke only skills justified by the task |
| Long-running execution | Loop Harness | Durable outcome loop with stop conditions and budgets |
| Quality and acceptance | Review Loop and evidence contracts | Independent outside-judge selection |
| Multi-agent quality comparison | Multi-Agent Evaluation | Measure whether range improves accepted outcomes |
| Technology selection | Technology Stack Discovery and capability map | No separate language/framework registry |
| Knowledge promotion | Global/Project Brain governance | Promote only reviewed, generalizable lessons |

**Ownership invariant:** this document and its skill are workflow guidance. Engineering OS remains authoritative for task state and approvals; AI Coding Hub remains authoritative for run orchestration and routing; Agent Intelligence owns agent/skill definitions; Workspace Manager owns worktree lifecycle; Brain owns governed knowledge; GitHub owns repository history and PR state.

## 7. Recommended agent decision procedure

Before execution, the coordinator answers:

1. Is the requested action the real outcome, or merely one proposed means?
2. Is the desired outcome sufficiently concrete to verify?
3. What evidence, raw material, and domain tools would a competent practitioner use?
4. What independent judge can validate the result?
5. Which other disciplines could reveal a material alternative or risk?
6. Is parallel work worth the coordination and cost?
7. What can be safely attempted without additional approval?
8. What must stop for owner input?

Select one execution pattern:

- **Single agent:** bounded, low-risk task with clear acceptance.
- **Sequential specialists:** dependent stages such as discovery → design → implementation → verification.
- **Parallel read-only exploration:** independent research, audits, or alternative proposals.
- **Parallel implementation:** only with agreed interfaces, disjoint owned files, and isolated worktrees.
- **Supervisor + independent judge:** high-impact or ambiguous work requiring explicit challenge and evidence.

If outcome, constraints, or approval are materially ambiguous, return to the existing design interview process rather than guessing.

## 8. Implementation plan for future agents

| Phase | Deliverable | Acceptance criteria | State |
|---|---|---|---|
| A0 | Audit and ownership mapping | Existing guides, skills, roles, schemas, branches, PRs, and issues checked; no duplicate owner | Required before each implementation |
| A1 | Provider-neutral guide and installable skill | Guide and skill are registered, linked, and consistent with canonical owners | Documentation proposal |
| A2 | Synthetic golden-task set | Tasks cover altitude, depth, range, outside judges, calibration, and stop conditions | Planned |
| A3 | Skill behavior evaluation | Positive, negative, boundary, and composability tests pass across supported agent runtimes | Planned |
| A4 | Workflow evidence integration | Existing task/run evidence can record outcome, judge, selected perspectives, and verification without a duplicate ledger | Conditional on schema gap |
| A5 | Controlled pilot | Compare single-agent and selected multi-agent runs on equivalent tasks; report quality, cost, latency, rework, and human effort | Planned |
| A6 | Adoption decision | Human-reviewed go/no-go based on reproducible evidence; update only the canonical owner if a real gap remains | Planned |

Do not add fields to platform schemas until A2/A3 show that current task and run contracts cannot represent the evidence. Do not implement a new scheduler, autonomy loop, agent-team runtime, or dashboard as part of this proposal.

## 9. Evaluation metrics

Use a fixed task set and compare against a single-agent baseline where possible:

- Acceptance rate based on independent verification.
- Escaped defects and severity.
- Requirement rework and missed constraints.
- Time to first verified result and total lead time.
- Integration conflicts and coordination overhead.
- Human interventions and decision latency.
- Cost per accepted outcome and per verified improvement.
- Evidence completeness and reproducibility.
- False-positive/false-negative rate of outside judges.
- Safety-policy violations and rollback frequency.

Report sample count, run-level outcomes, median, p90, range, and limitations. Do not claim productivity improvements from anecdotal examples or agent count.

## 10. Risks and mitigations

- **Goal drift:** keep the user-approved outcome and non-goals visible; ask before materially changing scope.
- **Overengineering:** require a measured reason for extra tools, services, agents, or abstractions.
- **False confidence:** distinguish hypotheses, test results, runtime evidence, and unknowns.
- **Agreeable self-review:** use independent tools and reviewers; preserve dissent and unresolved findings.
- **Coordination overhead:** use the smallest sufficient crew and compare with a single-agent baseline.
- **Unbounded autonomy:** enforce budgets, iteration limits, cancellation, stop conditions, and human approvals.
- **Unsafe stretch goals:** isolate prototypes and prohibit production or destructive actions without approval.
- **Skill/provider drift:** pin and test runtime compatibility; skill instructions never grant permissions.

## 11. Source limitations

Only the supplied subtitle transcript was available. No original video URL, downloadable skill, exact skill repository, or programming-language recommendation was provided. The historical anecdotes and performance claims are treated as the speaker's framing, not as evidence for an engineering implementation or measurable productivity claim.

This document describes a reusable method. It does not claim that a runtime, new agent, provider integration, local Brain installation, or production workflow has been implemented.
