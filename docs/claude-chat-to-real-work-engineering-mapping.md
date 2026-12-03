# From Claude Chat to Real Work: Engineering Workflow Mapping

**Status:** documentation-only, implementation-agent guidance  
**Source:** user-supplied subtitle transcript; original video URL and visual demonstrations were not supplied  
**Snapshot:** 2026-12-03  
**Audience:** engineering owner, architecture advisor, coordinator, skill authors, provider-adapter authors and future implementation agents

## 1. Purpose and interpretation

The video describes a transition from asking an AI assistant isolated questions to delegating repeatable work through a coding-agent environment. Its practical ideas are useful, but the examples are primarily creative/business workflows. This document translates the ideas into the existing AI Native Software Engineering architecture.

This is a source-specific mapping, not a second design system, context manager, skill registry, task store, orchestrator, scheduler, permission engine or Claude-only platform. The existing architecture and contracts remain authoritative.

The transcript's product statements are not treated as verified Claude Code documentation. In particular, the desktop Code tab, session-loading behavior, skill discovery/restart behavior, Skill Creator availability and background execution behavior must be checked against the installed provider version and current official documentation before any implementation depends on them.

## 2. Executive decision

Adopt the underlying engineering principles:

1. Classify work as **procedure-driven**, **outcome-driven**, or **hybrid** before selecting a workflow.
2. Give agents a short context entrypoint that points to canonical, task-relevant sources rather than one oversized instruction file.
3. Plan multi-step or consequential work before writing, using risk and uncertainty—not a rigid number of steps—to decide how much planning is needed.
4. Turn vague requests into a structured engineering brief with observable acceptance criteria, a quality bar, available tools, authority boundaries, verification and delivery requirements.
5. Convert proven, recurring procedures into reviewed, versioned skills with explicit activation conditions and evidence requirements.
6. Refine workflows using actual implementation, test and review evidence; do not silently rewrite agent policy from a conversation.
7. Keep autonomy bounded by task scope, permissions, budget, cancellation and human approval.

Do not adopt the video's blanket instruction to “work completely autonomously and do not ask me anything until you're all done.” An agent should proceed independently only within an approved scope. It must stop or escalate for missing blocking requirements, contradictory instructions, security concerns, destructive actions, permission expansion, external side effects or decisions reserved for a human.

## 3. Video-to-engineering crosswalk

| Video idea | Engineering interpretation | Canonical owner to reuse | Adoption |
|---|---|---|---|
| Move from chat to Claude Code | Use a runtime that can inspect the repository, edit files and invoke approved tools; the runtime does not itself define engineering authority | Provider adapters, AI Coding Hub and Engineering OS | Adopt the capability distinction; do not assume one provider is mandatory |
| SOP versus end goal | Choose procedure-driven or outcome-driven execution based on task characteristics | Skills, task contracts and workflow catalog | Adopt; include a hybrid path |
| “Claude knows me” context card | Keep stable context modular, scoped and linked to its source of truth | Global/Project Brain, context compiler and project instructions | Already substantially covered; reuse |
| Short CLAUDE.md as an index | Keep always-on instructions concise and retrieve detailed guidance only when relevant | Context Engineering Operating Model and provider projections | Already covered; reuse |
| Facts live once; notes point to facts | Preserve canonical ownership, provenance, freshness and conflict handling | Brain taxonomy, ADRs, repository configuration and context retrieval | Already covered; reuse |
| Plan before building | Separate discovery/design from implementation and approval | Design-First Playbook, Engineering OS and approval contracts | Already covered; reuse |
| Seven-part goal prompt | Normalize an informal request into a complete, testable engineering brief | Design brief, specification, vertical ticket and PR templates | Adopt the mapping below; do not create a competing spec format |
| Create a skill after a successful task | Extract a reusable procedure from demonstrated work and test it before promotion | Existing skills/, registry/skills.json, Agent Intelligence and governed retrospective | Clarify the promotion procedure; no parallel skill creator |
| Refine the result through feedback | Convert confirmed recurring failures and useful feedback into tests, standards or skill revisions | Review Loop, evidence contracts and governed retrospective | Already covered in principle; reuse |
| Run a long workflow in the background | Execute bounded tasks with observable state, cancellation and durable evidence | Engineering OS, AI Hub and isolated workers | Existing runtime work; do not create another background runner |

## 4. Select the execution mode

The distinction between an SOP and an end goal is the most useful operational idea in this transcript. It should influence how an agent interprets the task and which existing skill/workflow it loads.

### 4.1 Procedure-driven execution

Use this mode when the process is known, repeatable and materially important.

Examples:
- Run the repository's release-readiness checklist.
- Add a new API endpoint following the established module pattern.
- Triage a bug using the team's reproduction and regression-test procedure.
- Prepare a pull request using the repository's required evidence format.

The task packet should identify:
- The canonical procedure or skill and its revision.
- Preconditions and required inputs.
- Ordered steps and decision points.
- Invariants that must not be changed.
- Allowed tools and side effects.
- Expected output and evidence.
- Exception and escalation behavior.

The agent may optimize harmless mechanics, but must not silently skip a required step or alter a domain invariant. If the procedure conflicts with current repository evidence or higher-priority policy, pause and report the conflict.

### 4.2 Outcome-driven execution

Use this mode when the desired result is clear but there is no approved procedure, or when discovery is part of the task.

Examples:
- Reduce the startup time of a service without changing its external behavior.
- Design an approach to support a new authentication provider.
- Investigate and fix a production-reported defect when the root cause is unknown.
- Propose a maintainable migration from a legacy module.

The task packet should define:
- The problem and why it matters.
- The desired observable outcome.
- Constraints, exclusions and non-functional requirements.
- The quality bar and acceptance criteria.
- Relevant repositories, tools and sources to inspect.
- The decisions the agent may make.
- The decisions reserved for the human owner.
- Verification, delivery and escalation requirements.

The agent may choose an implementation approach within those constraints. Creative freedom is not authority to expand scope, change architecture ownership, weaken security, add dependencies or bypass approval.

### 4.3 Hybrid execution

Use hybrid mode when a known procedure is the default but real work may expose conditions requiring judgment.

Example: follow the standard database-migration procedure, but if repository inspection reveals a data-integrity or backward-compatibility issue not covered by the procedure, stop at the decision boundary and request an owner decision.

The agent must distinguish:
- **Procedure:** steps it is required to follow.
- **Decision point:** an allowed choice with documented constraints.
- **Escalation:** a decision or action outside its authority.

Do not add an `execution_mode` field to task schemas merely because this document names these modes. A future implementation agent must first inspect the canonical task schemas, workflow catalog and consumers. Add metadata only if it materially improves routing, is backward-compatible, and can be evaluated across supported providers.

## 5. Seven-part engineering brief

The video's seven-part goal prompt maps naturally to the existing design brief, specification, ticket and PR contracts. It should be a synthesis checklist, not a new permanent artifact or prompt database.

| Part | Required content | Existing artifact |
|---|---|---|
| 1. Outcome and motivation | Problem, affected users/systems, why now, desired observable result | Design brief and specification |
| 2. Quality bar | Correctness, security, performance, accessibility, maintainability, compatibility and measurable acceptance criteria | Specification, test seams and engineering standards |
| 3. Tools and context | Repository/base revision, instructions, existing implementation, commands, approved tools and required source discovery | Repository fact report, task packet and context compiler |
| 4. Decision authority | Fixed constraints, permitted choices, prohibited actions, approval boundaries and escalation triggers | Task policy, autonomy/approval contracts and ticket permissions |
| 5. Verification | Tests, static checks, builds, independent reviews, evidence format and what is explicitly not verified | Vertical ticket, review report and evidence contract |
| 6. Delivery | Required files/artifacts, branch/worktree, PR target, report format and handoff location | Ticket completion contract and reviewer-first PR template |
| 7. Completion contract | Restated objective, bounded autonomy, stop conditions, cancellation and truthful completion rules | Task state machine, autonomy policy and completion contract |

### 5.1 Copy-ready prompt skeleton

Use this as a prompt-composition aid when the user gives an informal or voice-dictated request. Convert it into the canonical task artifacts when the work requires them.

~~~text
OUTCOME
What needs to change, for whom, and why? Describe the observable result.

QUALITY BAR
Define correctness, security, performance, accessibility, maintainability,
compatibility and measurable acceptance criteria. State explicit exclusions.

TOOLS AND CONTEXT
Inspect the target repository, current branch/base revision, instructions,
architecture, existing implementation, tests, package scripts and approved tools.
Discover additional tools only when they materially help. Do not guess commands
or tool capabilities.

DECISION AUTHORITY
List fixed constraints, choices the agent may make, prohibited actions and
actions requiring human approval. Preserve existing architecture unless an
approved decision says otherwise.

VERIFICATION
Define the tests and checks to run, independent review perspectives, evidence
to record, and checks that are unavailable or out of scope. Never report a
check as passed unless it actually ran and passed.

DELIVERY
Specify expected files/artifacts, branch/worktree, PR requirements, report
contents and handoff destination. Do not push, merge, release or deploy unless
the exact action is explicitly authorized by existing policy and the owner.

COMPLETION
Restate the outcome and acceptance criteria. Work independently within the
approved scope. Ask only when a blocking decision or missing input is genuinely
necessary; otherwise record non-blocking assumptions. Stop and escalate when
a safety, permission, scope or approval boundary is reached.
~~~

The seven parts do not mean every task needs a long prompt. For a small, low-risk change, use the minimum sufficient task packet. For a high-impact change, expand the specification and decision record. The existing task lifecycle determines the required artifacts.

## 6. Context architecture: modular, canonical and on demand

The video recommends separate files for voice, audience, design, offers and personal story, with a short CLAUDE.md acting as an index. For engineering, translate this into the existing context layers:

| Context layer | Engineering content | Authority |
|---|---|---|
| Shared instructions | Safety, collaboration and provider-neutral engineering rules | `core/instructions/AGENTS.md` and platform policy |
| Project instructions | Commands, repository conventions, architecture constraints and local overrides | Target repository |
| Skills | Reusable procedures, domain guidance and checklists | Existing skill/pack system |
| Task packet | Objective, mode, scope, decisions, constraints, owner files and acceptance | Engineering OS |
| Persistent knowledge | Approved facts, preferences, decisions and lessons with provenance | Global Brain / Project Brain |
| Retrieved evidence | Exact source passages, code references and current revision | Canonical source and context compiler |

Rules:
- Keep each fact in one canonical place. Other documents link to it rather than copying mutable facts.
- Treat summaries as navigation aids, not proof.
- Preserve scope, source, revision, freshness and conflict metadata.
- Load only task-relevant context; do not inject every skill or memory into every session.
- Never let a user profile or personal preference override project instructions, security policy or an approved technical decision.
- Do not copy personal profile data into this public engineering repository.

This is already specified by the [Context Engineering Operating Model](ai-native-context-engineering-operating-model.md). This document adds no new memory or context subsystem.

## 7. Planning and bounded autonomy

Planning is primarily a human-control and risk-reduction mechanism. Use it when the task has material dependencies, architectural choices, multiple deliverables, uncertain requirements, broad file impact or consequential side effects.

The video's “three or more steps” is a useful personal heuristic, not a platform threshold. A one-step database deletion can require more review than a five-step documentation change.

Before implementation:
1. Inspect the repository, instructions, current branch and relevant implementation.
2. Separate observed facts, assumptions, unknowns and decisions.
3. Reuse existing architecture, contracts, skills and tools.
4. Define the smallest coherent implementation slices and dependencies.
5. Assign disjoint owner files to parallel writers.
6. Define verification and human approval gates.
7. Present the plan at the decision boundary required by the task's risk and existing policy.

Planning does not grant permission. A plan approved for implementation does not automatically authorize pushing, opening a PR, merging, deploying, changing credentials or expanding permissions.

Do not require three identical self-review passes. Prefer distinct evidence:
- Deterministic tests and static checks.
- Specification-compliance review.
- Independent engineering/security review where risk warrants it.
- Human review for consequential decisions.

## 8. Promote successful work into reusable skills

A successful session can reveal a reusable procedure, but a conversation is not automatically a trustworthy skill specification. Use the existing governed retrospective and skill system.

### 8.1 Candidate criteria

Propose a skill when:
- The work recurs or is expected to recur.
- The process has stable inputs, preconditions and outputs.
- The steps or decision rules can be explained to another agent.
- The procedure provides value beyond copying a single task's implementation.
- The procedure can be validated on representative examples.

Do not create a skill for a one-off task, a project-specific fact that belongs in Project Brain, a policy that belongs in shared instructions, or a workflow already covered by an existing skill.

### 8.2 Extraction procedure

After a successful task, use the actual task artifacts, command results, diffs, review findings and test evidence to propose:

1. **Name and purpose:** the recurring job the skill performs.
2. **Activation conditions:** when the skill should and should not be used.
3. **Inputs and preconditions:** required repository state, task data, tools and permissions.
4. **Procedure:** ordered steps, decision points and known failure paths.
5. **Expected outputs:** files, reports, changes or evidence.
6. **Quality checks:** tests, validators and observable success conditions.
7. **Safety boundaries:** prohibited actions, sensitive data and approval requirements.
8. **References:** canonical instructions, architecture and source documents.
9. **Compatibility:** supported providers/runtimes and verified versions.
10. **Evaluation:** representative golden tasks, expected outcomes and regression cases.

A skill must state its trigger clearly. A useful procedure that never activates is not a useful skill. Conversely, an overly broad trigger causes irrelevant context loading and instruction conflicts.

### 8.3 Promotion lifecycle

`candidate → reviewed → tested → approved → versioned → evaluated → maintained`

- The agent may draft a candidate; it may not silently rewrite its own instructions.
- The owner reviews scope, overlap, security and maintenance cost.
- Test the candidate against at least one successful example and one relevant edge/failure case where practical.
- Register it through the existing skill registry and distribution process.
- Measure activation precision, completion quality, repeated clarification, context overhead and regression rate.
- Revise or retire it when the workflow or provider capability changes.

The existing [Design-First Playbook](design-first-ai-native-engineering-playbook.md) already defines skill governance and retrospective controls. This section makes the transcript's “turn the successful session into a skill” practice operational without introducing a second skill creator or registry.

## 9. Iteration and feedback loop

Use the following loop for both implementation and skill improvement:

1. Produce the smallest useful first version.
2. Compare it with the approved brief and acceptance criteria.
3. Collect specific feedback: what works, what fails, what is missing and what is unnecessary.
4. Classify each finding as a requirement change, defect, design preference, missing test, reusable procedure or new constraint.
5. Update the canonical artifact that owns the information.
6. Implement the next bounded change.
7. Re-run affected checks and independent review.
8. Record the outcome and remaining uncertainty.

Do not turn every subjective comment into a permanent global instruction. A confirmed recurring defect should usually become a regression test or deterministic guard. A stable project convention belongs in project instructions or documentation. A reusable procedure belongs in a skill. A durable cross-project decision belongs in the appropriate architecture/policy owner.

## 10. Architecture mapping and non-goals

| Concern | Existing platform owner | Required integration behavior |
|---|---|---|
| Instructions and safety | Core instructions and provider projections | Keep shared policy canonical and provider adapters thin |
| Task classification and state | Engineering OS | Reuse task lifecycle; add mode metadata only after schema/consumer audit |
| Planning and decomposition | Design-first workflow and Engineering OS | Convert the brief into approved specs and dependency-aware tickets |
| Context retrieval | Brain and context compiler | Load relevant scoped sources with provenance and freshness |
| Reusable procedures | Skills, packs and Agent Intelligence | Reuse, compose and evaluate existing skills |
| Execution and model selection | AI Coding Hub and provider adapters | Use verified runtime capability, permissions, budget and task risk |
| Isolation | Workspace Manager and task worktrees | One writer per file; disjoint ownership for parallel tasks |
| Verification | Review Loop and evidence contracts | Record actual commands, exit codes, findings and artifact references |
| Learning | Governed retrospective and Brain promotion | Propose changes; require owner review and preserve provenance |
| External actions | Existing approval and autonomy policy | Require action-bound authorization; no prompt may widen permission |

Non-goals:
- No new orchestrator, task database, scheduler, context manager, memory store or skill registry.
- No automatic installation of Claude Code, plugins, MCP servers or third-party skills.
- No changes to provider permissions or user settings.
- No automatic skill promotion based solely on a successful-looking response.
- No autonomous push, merge, release, deployment or external publication.
- No transfer of personal or project-private information into the public template repository.

## 11. Implementation sequence for future agents

This contribution is documentation only. A future implementation agent must re-audit the current default branch, related open and closed PRs, schemas, skill registry, workflow catalog, provider capabilities and tests before proposing code.

| Phase | Scope | Deliverable | Acceptance |
|---|---|---|---|
| 0. Documentation adoption | Link this mapping from canonical navigation and retain existing owners | This guide and traceability entry | No duplicate architecture or skill registry |
| 1. Workflow audit | Compare procedure/outcome/hybrid classification with current task and workflow contracts | Gap report with examples | No schema change unless a real routing gap is demonstrated |
| 2. Skill extraction pilot | Select one recurring, non-sensitive engineering workflow already performed successfully | Reviewed skill candidate using the existing registry | Clear trigger, inputs, steps, outputs, safety and version |
| 3. Golden-task evaluation | Compare baseline workflow with the candidate skill on equivalent tasks | Reproducible evaluation report | Quality, rework, activation precision and context overhead recorded |
| 4. Optional contract integration | Only if evidence supports it, add compatible task-mode metadata or routing behavior | Small schema/adapter change | Backward compatibility, provider conformance and regression tests |
| 5. Supervised rollout | Use one repository and a limited task class | Owner-reviewed pilot | No permission widening; independent verification and human approval preserved |

### Future-agent instructions

1. Read `ARCHITECTURE.md`, `core/instructions/AGENTS.md`, the design-first playbook, artifact templates and context-engineering model.
2. Inspect `registry/skills.json`, the relevant skill manifests and the workflow/task schemas before adding or changing anything.
3. Inspect existing open and closed PRs and branches for overlap; this guide is not authorization to create a duplicate implementation.
4. Start with one procedure/outcome/hybrid classification example and document the routing decision.
5. If extracting a skill, use evidence from a real successful task and test it on a separate representative task.
6. Keep changes small, use a unique feature branch, run relevant validators and tests, and obtain independent review.
7. Report documentation, implementation, tests, runtime evidence and deployment as separate states.

## 12. Acceptance criteria for this guidance

- The procedure-driven, outcome-driven and hybrid modes are unambiguous and include practical examples.
- The seven-part brief maps to existing artifacts instead of creating a competing specification format.
- Context layers preserve canonical ownership, provenance, scope and freshness.
- Planning is risk-based and does not imply authorization.
- Skill extraction requires a stable recurring procedure, explicit trigger, safety boundaries, review and evaluation.
- Feedback is routed to the correct owner: tests, project docs, shared standards, skills or Brain.
- No existing task, context, memory, permission, scheduler or orchestration authority is duplicated.
- All provider-specific behavior is marked for version/runtime verification.
- The document makes no claim that any runtime behavior, skill installation or productivity improvement has been implemented or measured.

## 13. Benefits and measures

| Practice | Expected benefit | Suggested measure |
|---|---|---|
| Execution-mode selection | Less ambiguity and better workflow/skill routing | Misrouted tasks, clarification count, rework |
| Structured engineering brief | Fewer generic implementations and missing requirements | Acceptance coverage, reopened tickets, scope drift |
| Modular canonical context | Less repetition and contradictory instructions | Context overhead, stale/conflicting facts, retrieval precision |
| Risk-based planning | Less architectural rework without unnecessary planning overhead | Plan revisions, escaped design defects, planning time |
| Governed skill extraction | Less repeated explanation and more consistent recurring work | Skill activation precision, golden-task pass rate, maintenance cost |
| Evidence-based iteration | Fewer recurring failures and more predictable delivery | Defect recurrence, review findings, regression rate |

These are hypotheses to measure. The video’s claimed time savings and background completion duration are anecdotes, not performance baselines or guarantees.

## 14. Related canonical documents

- [Design-First AI-Native Engineering Playbook](design-first-ai-native-engineering-playbook.md)
- [Design-First Workflow: Agent-Ready Artifact Templates](design-first-workflow-artifact-templates.md)
- [AI-Native Context Engineering Operating Model](ai-native-context-engineering-operating-model.md)
- [Claude Code: 32 Workflow Techniques Mapped to AI-Native Engineering](claude-code-32-techniques-engineering-mapping.md)
- [Claude Code Automation and Hooks Playbook](claude-code-automation-and-hooks-playbook.md)
- [AI-Native Engineering Discussion-to-Implementation Map](ai-native-discussion-to-implementation-map.md)

---

**Source limitation:** This analysis is based only on the supplied subtitles. The original video URL, screen demonstrations, referenced free skill, and current Claude Code documentation were not provided for independent verification. Claims about the creator's workflow, community size, productivity and tool behavior remain attributed to the video rather than established facts.
