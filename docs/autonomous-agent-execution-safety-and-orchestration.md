# Autonomous Agent Execution: Safety, Verification, and Orchestration

**Status:** source-derived architecture and future-implementation guide; documentation only  
**Audience:** engineering owner, AI Native platform architect, AI Coding Hub implementers, agent-runtime authors, security reviewers and future implementation agents  
**Purpose:** extract the reusable engineering practices from two supplied video transcripts and map them onto the existing AI Native Software Engineering architecture without creating duplicate platform components.

> This document records engineering patterns, not a claim that every feature described in the videos is available in every provider, plan, operating system or CLI version. Verify current provider documentation and the installed runtime before implementing version-sensitive behavior.

## 1. Executive direction

The two videos describe a shift from manually steering one coding session to managing a system of long-running, specialized and increasingly autonomous agent sessions.

The useful engineering conclusion is:

**Autonomy should increase only when the environment, permissions, verification, isolation and operational ownership can support it.**

A reliable operating model has distinct responsibilities:

1. The human owns product intent, architecture decisions, risk acceptance and irreversible approvals.
2. An advisor or orchestrator clarifies the task, designs the solution and decomposes approved work.
3. Specialist workers implement bounded tasks using explicit contracts and isolated workspaces.
4. The execution environment limits what a process and its child processes can read, write and access over the network.
5. Deterministic checks and independent reviewers verify the result using reproducible evidence.
6. CI applies consistent repository-level checks to every proposed change.
7. The existing Engineering OS and AI Coding Hub own durable task, run, policy, budget, approval and evidence state.
8. Humans retain approval for consequential external effects, merge, release and production deployment.

Do not optimize for the largest number of agents, maximum autonomy or generated lines of code. Optimize for accepted, maintainable changes with measured quality and controlled risk.

## 2. What the videos contribute

### 2.1 Video A — long-running autonomous coding sessions

The first transcript describes a progression from short, manually supervised coding sessions to many concurrent sessions that can run for hours, verify their work, and delegate to other sessions.

Its main engineering contributions are:

- Modern models may need less conversational steering, so instructions should be reviewed for usefulness rather than expanded with repeated warnings.
- Permission classifiers can reduce routine approval prompts, but they are not a security guarantee.
- Hard deny policies must remain authoritative for actions that must never occur.
- Tool-call permission checks do not constrain the behavior of code launched by an approved command. Filesystem and network restrictions must be enforced by the operating system or execution environment and inherited by child processes.
- Isolated, disposable execution environments reduce exposure to developer credentials and unrelated local data.
- Secrets required by a task should be injected through a protected runtime mechanism, not placed in prompts or model-visible transcripts.
- Long-running work needs explicit verification points, not just a final self-reported summary.
- Hooks can enforce checks at lifecycle boundaries; CI provides a consistent final gate across all branches and sessions.
- Review should be independent of implementation and scaled to the risk of the change.
- A coordinator can delegate to worker sessions and review their outputs without personally implementing every task.

The transcript mentions a particular hook exit code for blocking failed verification. Treat that as a provider/runtime-specific example, not a portable contract. Confirm the installed version's documented hook semantics and prove the behavior with a regression test before relying on it.

### 2.2 Video B — five levels of Claude usage

The second transcript presents five broad capability levels:

| Level | Capability described | Reusable engineering interpretation |
|---|---|---|
| 1. Enthusiast | Single-turn chat and basic assistance | Use AI for explanation, analysis and small bounded tasks |
| 2. Beginner | Projects, persistent context, connectors and deliverables | Maintain scoped project context and reusable knowledge |
| 3. Intermediate | Desktop work, file access, skills, scheduled tasks and computer use | Use approved workflows and scoped integrations for repeatable work |
| 4. Advanced | Coding sessions, plans, subagents, worktrees, verification and custom commands | Adopt the repository engineering lifecycle and isolated parallel execution |
| 5. Architect | Cloud routines, hooks, channels, headless execution, SDKs and coordinated agent teams | Operate event-driven, observable and policy-controlled agent workflows |

This is a capability ladder, not a mandatory maturity score or a requirement to adopt every product feature.

The engineering-relevant practices are:

- Store durable project knowledge in an explicit, scoped project context rather than relying on one long chat.
- Encode repeated procedures as versioned skills with clear inputs, outputs, dependencies and verification.
- Use planning and approval before material architecture or multi-file changes.
- Give subagents narrow responsibilities and independent context.
- Use a separate Git worktree for each concurrent writer.
- Give agents a way to exercise the application and inspect actual runtime behavior where UI correctness matters.
- Convert repeated manual operations into deterministic commands or event-triggered workflows.
- Use headless CLI or an SDK when a repeatable programmatic execution boundary is required.
- Treat communicating agent teams as an optional coordination mode, not the default for every task.
- Keep context, memory and usage bounded; do not silently promote unreviewed agent conclusions into canonical knowledge.
- Prefer an API or CLI when it provides a stable, scoped interface. Use computer interaction for workflows that genuinely lack a suitable programmatic interface.

The transcript also contains product availability, plan, model, performance and cost claims. Those claims are time-sensitive and are not adopted as platform requirements. Resolve actual capabilities from provider documentation and runtime evidence.

## 3. Existing architecture to reuse

The repository already has the primary components needed to implement these patterns. This document does not establish new owners.

| Requirement | Canonical existing owner / reference |
|---|---|
| Shared engineering rules and provider-neutral instructions | core/instructions/AGENTS.md, core/instructions/ |
| Design, task decomposition, worktree ownership and completion | docs/design-first-ai-native-engineering-playbook.md |
| Agent roles, capability profiles and compatibility | docs/agent-intelligence-architecture.md |
| Task lifecycle, dependencies, approvals and evidence | Engineering OS contracts and task-state architecture |
| Sessions, routing, retries, budgets and worker coordination | AI Coding Hub architecture |
| Isolated execution and local worker security | docs/supervised-local-agent-execution-worker.md |
| Hook-triggered verification and MCP automation | docs/claude-code-event-driven-mcp-automation.md |
| Agent-team patterns and event-driven automation | docs/ai-native-automation-and-agent-team-patterns.md |
| Human-facing terminal session visibility | docs/herdr-multi-agent-terminal-workspace.md |
| Provider-specific settings and safe installation | providers/, packs/, installer/ |
| Reusable workflows | skills/ and the skill registry |

The repository is the reusable distribution layer. Do not put private worker runtime state, credentials, personal Brain data, deployment state or application-specific code here.

## 4. Required operating controls

### 4.1 Keep instructions useful and maintainable

Instructions should contain durable information that cannot be reliably inferred from the repository or task artifacts:

- Hidden domain constraints and legacy behavior.
- Non-obvious repository conventions or operational dependencies.
- Security, privacy and approval boundaries.
- Links to the canonical specifications and workflows.

Avoid repeating the visible technology stack, generic coding advice, obvious directory descriptions or emphatic instructions that conflict with repository evidence.

When adopting a new model or provider runtime:

1. Capture the current instruction and skill versions.
2. Audit which instructions are still necessary for the new runtime.
3. Identify duplicated, obsolete or contradictory guidance.
4. Propose a minimal diff; do not delete hidden domain constraints merely because the model appears capable.
5. Run representative golden tasks and compare quality, tool use, omissions and regressions.
6. Obtain owner review before changing shared canonical instructions.

A model-specific prompt audit is a maintenance aid, not permission for an agent to rewrite its own policy.

### 4.2 Separate permission checks from execution isolation

These controls solve different problems and must be layered:

| Control | What it enforces | What it does not guarantee |
|---|---|---|
| Permission classifier / auto-approval | Whether a proposed tool action is considered acceptable under configured policy | Safety of every instruction or subprocess side effect |
| Hard deny policy | Actions and paths that must be rejected before normal approval logic | Complete containment of an allowed process |
| OS/container sandbox | Filesystem, process and network capabilities available to a command and its descendants | Correctness of code or authorization for external business actions |
| Isolated worker / disposable environment | Separation from the developer workstation, unrelated repositories and credentials | Safety of artifacts or external effects that leave the worker |
| Verification and CI | Whether implementation evidence satisfies defined quality and acceptance checks | Authorization to merge, publish or deploy |

Requirements:

- Default to least privilege and deny-by-default for sensitive filesystem paths and network destinations.
- Enforce restrictions below the agent layer, using the host OS, container runtime or equivalent isolation boundary.
- Ensure restrictions apply to child processes and scripts launched by approved commands.
- Do not treat a Git worktree as an OS security sandbox. A worktree isolates source changes, not host credentials, processes or network access.
- Do not mount SSH keys, cloud credentials, browser profiles, production secrets, Docker sockets or unrelated home-directory data into an untrusted worker.
- Keep explicit hard-deny rules for destructive or prohibited operations even when an approval classifier is enabled.
- Re-evaluate approvals when the exact command, target, branch, diff or external-action payload changes.

### 4.3 Handle secrets and network access outside model context

- Never place credentials, tokens, private keys or secret values in prompts, source files, command output, logs, traces or evidence artifacts.
- Inject a required secret only through a protected runtime facility with narrow scope and lifetime.
- Prefer short-lived, task-scoped credentials over long-lived developer credentials.
- Default worker network access to denied.
- Allow only documented destinations required by the task, such as a package registry or approved source-control endpoint.
- Record the policy decision and destination metadata, not secret values or sensitive request bodies.
- Fail closed when secret provenance, destination authorization or runtime isolation cannot be established.

A disposable machine is not sufficient by itself. A commit, PR, message, deployment or connector action that leaves the machine can have durable effects. Treat every outbound action as a separate authorization boundary.

### 4.4 Define verification before delegation

Every task must have observable completion criteria before implementation begins.

Map each criterion to an appropriate evidence source:

| Change type | Minimum relevant evidence |
|---|---|
| Pure logic | Focused unit tests and regression tests |
| API / contract | Schema or type validation, integration tests and error-path checks |
| Frontend / UX | Build, component tests and browser-level checks; screenshots where visual behavior matters |
| Authentication / authorization | Positive and negative access tests, identity-safe fixtures and security review |
| Data / migration | Migration validation, integrity checks, rollback or recovery evidence |
| Infrastructure / deployment configuration | Static validation, isolated plan or dry run, policy checks and explicit approval |
| Documentation | Link/format validation and factual consistency review |

Verification should occur at multiple boundaries:

1. After a coherent implementation step, run the cheapest meaningful check.
2. Before a task is marked complete, run its required task-level checks.
3. Before a session finishes, run the full task acceptance suite.
4. Before a PR is accepted, run repository CI against the exact proposed commit.
5. For high-risk changes, require independent review and human approval even when automated checks pass.

A hook is an enforcement mechanism, not evidence by itself. Store the actual command, runtime, exit status, relevant output or artifact reference, timestamp and failure classification. A skipped, unavailable or timed-out check must not be reported as passing.

### 4.5 Use CI as the consistent repository gate

Every proposed branch and PR should run the same repository-owned checks regardless of which agent, model, machine or session created it.

- Run formatting, lint, type checks, tests, builds and relevant security checks.
- Use affected-scope checks for fast feedback, followed by required full checks at the repository gate.
- Permit bounded automated repair for deterministic failures when the repair stays inside the approved task scope.
- Re-run the failed check after a repair and preserve both failure and success evidence.
- Do not let an auto-fix workflow modify protected policy, broaden permissions or silently alter unrelated files.
- Keep CI independent from a worker's self-reported status.

### 4.6 Separate implementation from review

The agent that implemented a change must not be its only reviewer.

Use a fresh, read-only review context that receives:

- The approved specification and acceptance criteria.
- The base and head commit identifiers.
- The complete diff and affected module context.
- Test, build, lint and security evidence.
- Known risks, assumptions and unresolved issues.

Scale review to risk:

| Risk | Expected review |
|---|---|
| Low: documentation, copy, isolated non-functional change | Automated checks; human review may be waived only under an approved repository policy |
| Normal product change | Independent review and required CI |
| High: authentication, authorization, security, privacy, data integrity, concurrency, financial logic or external side effects | Independent specialist review plus human approval |
| Critical / irreversible | Explicit human approval before action; no autonomous merge or deployment |

An automated reviewer can recommend approval or request changes. It cannot grant itself authority to merge, deploy or change the approval policy.

### 4.7 Orchestrate workers without creating competing authorities

The orchestrator should:

1. Read the canonical task and approved design.
2. Build a dependency graph and identify tasks that can safely run in parallel.
3. Assign one owner per task and disjoint write scopes.
4. Create or request one isolated worktree per concurrent writer.
5. Pass each worker the required context, constraints, acceptance criteria, tools and output contract.
6. Collect structured results and evidence.
7. Send incomplete or failed work back with a classified, actionable correction.
8. Integrate only after ownership, tests and independent review are satisfied.

Default to independent subagents for bounded tasks. Use communicating agent teams only when inter-agent discussion or shared discovery materially improves the task and the runtime supports it with verified limits. Agent teams must not bypass task ownership, worktree isolation, capacity limits or evidence requirements.

The orchestrator is responsible for coordination and judgment; it should not become an unbounded implementation worker for every child task.

### 4.8 Choose tools by interface and purpose

The second transcript recommends preferring CLI tools over loading large MCP tool surfaces. Adopt the underlying principle—use the narrowest reliable interface—but do not encode a universal ranking that confuses different categories.

- **CLI:** preferred when a stable, documented command already provides the required operation and can be safely scoped.
- **Direct API:** useful for deterministic service integration, typed contracts and operations that need programmatic control.
- **MCP:** use when a model needs a supported tool/resource interface that is not better served by an existing CLI or API. Keep server scope and tool permissions narrow.
- **Skills:** reusable procedures that explain when and how to use tools; skills are not a substitute for tool authorization.
- **Computer use:** reserve for GUI-only workflows or cases where no suitable API/CLI/connector exists. Require explicit application scope and verify the resulting state.
- **Headless CLI / agent SDK:** use as a replaceable execution adapter for automation. They must call the canonical Hub/Engineering OS lifecycle rather than introducing a second task store or policy engine.

Benchmark context overhead, reliability, latency, compatibility and security for the actual installed versions before changing the tool strategy.

### 4.9 Treat context and memory as governed engineering inputs

- Use project-scoped context and canonical repository instructions as the default source of truth.
- Retrieve only the context required for the task; preserve source, revision, scope, sensitivity and freshness.
- Keep large references progressively disclosed instead of loading every document into every session.
- Use compaction or session checkpoints to preserve active decisions, task state references and unresolved questions—not as a replacement for durable task state.
- Treat agent-generated memories and retrospective findings as proposals.
- Promote reusable knowledge only through the existing provenance, review and scope controls.
- Never store credentials, private client data or unrelated project content in shared memory.

### 4.10 Schedule and trigger only bounded workflows

Recurring and event-triggered automation should run through the existing Hub and task/event contracts.

Potential triggers include:

- A scheduled dependency or security audit.
- A GitHub pull-request event that starts a read-only review.
- A CI failure that starts a bounded diagnostic or repair task.
- An explicit API request that creates a known workflow.

Every automation requires an owner, purpose, scope, trigger, idempotency strategy, timeout, retry limit, budget, permissions, evidence contract, notification path and disable/rollback procedure.

Do not confuse a desktop schedule that requires an awake workstation with a cloud routine that runs independently. Resolve the actual execution location, persistence and failure behavior before adoption.

## 5. Recommended capability progression

Adopt capabilities in this order, based on evidence rather than a provider's product tier:

| Stage | Operating capability | Gate to advance |
|---|---|---|
| 0. Assisted | Human-led chat, exploration and small tasks | Output is useful and reviewed |
| 1. Contextual | Project-scoped instructions, references and reusable skills | Context is accurate, scoped and maintained |
| 2. Supervised execution | Repository-aware implementation with tests and review | Repeatable task evidence and no unresolved critical findings |
| 3. Isolated parallelism | Multiple workers with separate worktrees and ownership | No cross-task writes, clean integration and bounded resource use |
| 4. Verified autonomy | Long-running tasks in sandboxed workers with lifecycle checks | Repeated successful runs for the same task class; failures and side effects are contained |
| 5. Event-driven operations | Scheduled, API- or GitHub-triggered orchestration | Auditable runs, reliable recovery, budget enforcement, disable controls and human approval boundaries |

Progress is task-class-specific. A team may allow autonomous documentation checks while keeping production changes fully supervised. Passing one stage does not grant broader permissions for unrelated work.

## 6. Future implementation sequence

Future agents must inspect current repository state, open PRs and existing contracts before implementation. This guide is not authorization to create a parallel runtime.

### Phase A — Audit and map

- Read the root README, ARCHITECTURE.md, shared instructions and the canonical documents listed in section 3.
- Inspect current task, run, ownership, approval, worker, policy, usage, evidence and event contracts.
- Inspect open PRs and branches for overlapping work.
- Produce a gap matrix with existing owner, current state, missing behavior and evidence required.
- Do not implement capabilities already present in an existing contract or active PR.

### Phase B — Prove safe execution

- Select one low-risk task class and one supported worker runtime.
- Verify filesystem isolation, child-process restrictions, network policy and secret injection.
- Prove that sensitive paths and unapproved network destinations are inaccessible from the worker.
- Verify that a worktree is not mistaken for a security sandbox.
- Capture runtime version, host profile, policy and test evidence without storing secret values.

### Phase C — Prove verification enforcement

- Define task-specific acceptance criteria and required checks.
- Add or reuse lifecycle hooks only where they provide deterministic value.
- Test both passing and failing paths, including the actual blocking behavior of the installed runtime.
- Ensure the canonical task state cannot be marked complete when required evidence is missing or failed.
- Verify that hook failures, timeouts and unavailable tools remain visible.

### Phase D — Prove independent PR review and CI repair

- Run repository CI on every PR.
- Use a fresh read-only reviewer context.
- Test bounded auto-repair on a synthetic, low-risk failure.
- Confirm the repair cannot escape the approved write scope or change policy.
- Keep high-risk review and human approvals mandatory.

### Phase E — Add orchestrated parallel execution

- Reuse the existing Engineering OS task graph and AI Coding Hub run lifecycle.
- Start with a small concurrency cap and disjoint worktree ownership.
- Test cancellation, timeout, worker crash, retry, partial completion and workspace cleanup.
- Require structured worker output and independent verification before integration.

### Phase F — Add event-driven automation

- Start with a read-only scheduled report or PR review.
- Add API and GitHub triggers only after idempotency, authorization, audit and recovery are proven.
- Introduce bounded repair only for deterministic and reversible failures.
- Expand to higher-impact workflows only after task-class-specific evidence and explicit owner approval.

### Phase G — Maintain and evaluate

- Audit instructions and skills after material model/runtime upgrades.
- Review recurring failures, rework, verification latency and code-quality trends.
- Propose small improvements through the existing governance and PR process.
- Keep runtime compatibility and provider feature claims tied to observed versions and evidence.

## 7. Acceptance criteria

A future implementation is acceptable only when:

- [ ] Existing architecture and active PRs were inspected; duplicate ownership was avoided.
- [ ] Every agent role has explicit responsibility, anti-jobs, inputs, outputs and permissions.
- [ ] Concurrent writers use isolated worktrees and non-overlapping ownership.
- [ ] OS/container isolation constrains filesystem, network and child processes.
- [ ] Secrets are not exposed in model context, logs, traces or artifacts.
- [ ] External effects have explicit authorization and idempotency controls.
- [ ] Every task has acceptance criteria and independently verifiable evidence.
- [ ] Required hook failures block completion according to verified runtime semantics.
- [ ] CI applies consistent checks to all PRs and repair runs are bounded.
- [ ] Review is independent of implementation and risk-scaled.
- [ ] Durable task, run, approval, usage and evidence state stays with the existing canonical owners.
- [ ] Scheduling, retries, budgets, cancellation, notifications and rollback are tested before unattended rollout.
- [ ] Runtime capabilities are marked verified only after execution evidence exists.
- [ ] Human approval remains required for merge, release, deployment, destructive actions and other consequential operations.

## 8. Measures and rollout policy

Measure engineering outcomes, not agent activity alone:

- Accepted PRs per task class.
- First-pass verification rate.
- Rework and regression rate.
- Time from task start to independently verified completion.
- CI failure and repair rate.
- Reviewer findings by severity.
- Workspace isolation and cleanup failures.
- Policy blocks, approval requests and denied external effects.
- Runtime cost/usage and concurrency, using authoritative source and confidence metadata.
- Maintainability signals such as change coupling, flaky tests and recurring defects.

Establish a baseline before changing autonomy or concurrency. Expand only when quality remains stable or improves and the failure modes are understood. A higher number of sessions or generated changes is not proof of higher engineering throughput.

## 9. Explicit non-goals

This document does not propose:

- A second orchestrator, task database, scheduler, agent registry, memory system or provider router.
- Automatic permission escalation based on model confidence or past success.
- Unrestricted local filesystem or network access for coding agents.
- Automatic merge, production deployment or irreversible external actions.
- Universal adoption of a particular model, plan, MCP server, desktop application or agent-team feature.
- Treating vendor feature demonstrations, marketing metrics or transcript estimates as verified engineering evidence.

## 10. Source limitations

The supplied subtitles do not provide complete source URLs, reliable version identifiers or reproducible benchmark artifacts. Some model names and product terms appear transcription-dependent. Therefore:

- Preserve the architectural ideas, not uncertain product spellings or version numbers.
- Verify current product features, permissions, hook semantics and SDK behavior against official documentation before implementation.
- Do not repeat claimed productivity multipliers, cost savings or model capability rankings as measured facts.
- Record provider/runtime version and test evidence for every adopted capability.

## 11. Related canonical documentation

- [Design-first AI-native engineering playbook](design-first-ai-native-engineering-playbook.md)
- [AI-native agent architecture and safe operations](ai-native-agent-architecture-and-safe-operations.md)
- [AI-native automation and agent-team patterns](ai-native-automation-and-agent-team-patterns.md)
- [Claude Code event-driven MCP automation](claude-code-event-driven-mcp-automation.md)
- [Supervised local agent execution worker](supervised-local-agent-execution-worker.md)
- [Herdr multi-agent terminal workspace](herdr-multi-agent-terminal-workspace.md)
- [Agent Intelligence architecture](agent-intelligence-architecture.md)
- [Platform integration blueprint](platform-integration-blueprint.md)
- [Platform implementation boundaries](platform-implementation-boundaries.md)
