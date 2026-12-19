# AFK agents and the software factory pattern

**Status:** source-derived implementation guidance for the Sandcastle walkthrough and the Claude Code software-factory walkthrough. This is not a claim that an AFK factory runtime is deployed.  
**Canonical owners:** Engineering OS owns task state, approvals and evidence; AI Coding Hub owns orchestration and routing; the worker runtime owns isolated execution; this repository distributes reusable skills, contracts and templates.  
**Implementation entry point:** [AI-Native Engineering single implementation guide](ai-native-implementation-guide.md).

## 1. What the videos describe

### 1.1 Sandcastle: unattended coding agents inside sandboxes

The problem is that interactive permission prompts prevent unattended execution, while bypass-all or "YOLO" permission modes can expose the host filesystem, credentials, network and repositories to destructive or exfiltrating behavior. The proposed answer is not broader prompt instructions; it is an isolated execution boundary.

The walkthrough describes Sandcastle as a TypeScript orchestration library with a small primitive similar to `run({ name, agent, sandbox, prompt, promptFile, promptArgs })`. Agent CLIs and sandbox providers are selected independently. Docker is presented as the first-class sandbox provider, with GitHub Issues as a labelled backlog source. The generated project includes a Dockerfile, environment example, TypeScript entrypoint and editable Markdown prompts.

The demonstrated pipeline is:

1. **Planner:** reads open issues carrying an explicit factory label, including their descriptions, comments and labels; selects only currently unblocked work; emits a structured plan.
2. **Implementers:** one isolated sandbox and branch per selected issue; reads the issue, writes tests first, implements and runs project checks.
3. **Reviewer:** performs a separate review when the change warrants it, checking correctness, project standards and maintainability. A different model/runtime can provide adversarial distance.
4. **Merger:** integrates completed branches, resolves conflicts, runs final checks and updates the source issue.

The prompts remain ordinary editable files. The video also demonstrates prompt-time command expansion, per-stage agent selection and best-of-N implementation followed by selection. These are patterns, not requirements to adopt a particular package or provider.

**Source limitations:** the transcript does not include the original source URL or a pinned package version. Treat the package name, API shape, Docker behavior and subscription-use claims as video-reported information. Before adopting Sandcastle, verify its current package, repository, license, API, maintenance status, sandbox guarantees and provider terms. Do not install it merely because the walkthrough used it.

### 1.2 Claude Code software factory: controlled feature delivery

The second video treats a software factory as a repeatable pipeline that converts a feature request into a reviewed change:

1. **Spec writer:** converts the request into a specification, acceptance criteria, risks and non-goals.
2. **Builder:** implements the approved scope on a dedicated branch or worktree.
3. **Independent review:** security, UX, UI/design and code reviewers inspect the result in parallel.
4. **Bounded rework:** findings return to the builder for at most two rounds; unresolved findings escalate.
5. **Approver:** checks the specification, evidence, reviews and risk policy; either recommends an allowed next action or escalates to a human.
6. **Human-controlled delivery:** approval is explicit and tied to the exact change before merge.

The demonstration uses a project-level orchestrator skill, specialist sub-agent definitions, Markdown job artifacts and a small dashboard. Git worktrees isolate concurrent jobs. It also highlights two practical failure modes: factory bookkeeping can make a checkout appear dirty and block a merge; and an approver can over-escalate when its risk rules are vague.

The video proposes GitHub Issues and other event sources for intake, production error signals as additional context, infrastructure metrics, and post-deployment monitoring with rollback. These are future extensions, not capabilities to enable by default.

## 2. How the patterns fit this repository

The repository already has a reusable `agent-software-factory` skill and this source-derived guide. Reuse them. Do not create a second factory skill, task ledger, scheduler, agent registry, model router or orchestration service.

| Concern | Current repository evidence | Accurate status / gap |
|---|---|---|
| Factory workflow and role guidance | `skills/agent-software-factory/SKILL.md` | **Implemented as a reusable skill**; not proof of an executing factory runtime |
| Source analysis and implementation sequence | This document and `docs/ai-native-implementation-guide.md` | **Documented** |
| Task lifecycle, approvals and evidence | Engineering OS task-state and evidence contracts | **Contract-defined**; service/runtime enforcement must be verified separately |
| Agent roles and provider-independent profiles | Agent Intelligence contracts and templates | **Contract/template coverage**; not proof of provider sub-agents have been spawned |
| Worktree ownership and concurrent file scopes | `docs/ownership-concurrency-policy.md`, worker safety guidance | **Policy/contract coverage**; a lease contract is not an OS sandbox |
| Fresh-context loop | `docs/agent-harness-engineering.md` and loop-harness work | **In progress**; inspect the current stacked PRs before integrating |
| Sandbox execution | Worker isolation and autonomous execution safety guidance | **Partly specified**; no verified Sandcastle adapter or complete AFK Docker runtime is claimed |
| GitHub Issue label intake | Factory skill describes the pattern | **Not implemented as an integrated intake adapter** |
| Per-stage model/provider selection | Existing routing and provider capability contracts | **Available as an architectural owner**; factory-specific end-to-end routing is not verified |
| Read-only dashboard over factory state | Described by the video | **Not implemented** |
| Sentry/production incident intake | Existing observability guidance | **Future integration**; no signal-to-task adapter is claimed |
| Infrastructure telemetry and post-deploy watch | Production engineering guidance | **Future integration**; no automatic rollback controller is claimed |
| Cost and quality evaluation | Existing routing and benchmark work | **Partly covered**; factory-specific cost per accepted task needs real pilot evidence |

### 2.1 Related work to reuse

At the repository snapshot reviewed for this update:

- The factory skill is registered in `registry/skills.json`.
- PR #269 (loop/harness specification) is merged.
- PR #272 adds the loop-harness skill; #274 adds schemas and validation; #275 adds a provider-neutral loop runner; #276 adds a loop-vs-single-session benchmark scenario. These are stacked and must be reconciled in dependency order.
- PR #258 is an open draft covering deterministic harness controls.
- Existing autonomy/sandbox safety work must be checked before changing worker permissions or execution boundaries.

These PRs are not interchangeable with a software factory: the loop runner executes bounded iterations; the factory defines the delivery workflow around a feature. The factory should call the existing loop/worker capability through a narrow adapter when available, not create a parallel runner.

## 3. Correct target architecture

Use one canonical workflow definition and compile it to the selected host/runtime. Keep responsibilities separate:

| Plane | Owner | Responsibility |
|---|---|---|
| Task and delivery state | Engineering OS | Issue/task identity, dependencies, state transitions, approvals, acceptance criteria and evidence |
| Workflow orchestration | AI Coding Hub | Stage scheduling, run attempts, model/provider routing, budgets, cancellation and trace IDs |
| Agent definitions | Agent Intelligence | Stable roles, capabilities, anti-jobs, permissions, context and output contracts |
| Execution isolation | Worker runtime / workspace manager | Disposable sandbox, worktree, filesystem/process/network controls, resource limits and cleanup |
| Verification | Existing verifier and CI | Deterministic checks, independent review and evidence collection |
| Distribution | This template repository | Reusable skill, provider projections, schemas, fixtures, docs and safe installer |

A feature workflow should be represented as a dependency graph over the canonical task/workflow contracts. The roles in the videos map to existing responsibilities; do not make a permanent agent for every review dimension unless the distinct context, permission boundary and measurable benefit justify it.

### 3.1 Sandbox contract

A prompt saying "stay in the repository" is not isolation. A sandbox adapter must enforce the following outside the model:

- Run as a non-root identity in a disposable, pinned image.
- Mount only the selected repository/worktree and explicitly approved inputs. Do not mount the host home directory, SSH directory, cloud credentials, Docker socket or unrelated workspaces.
- Default to no network. If network is required, use an explicit destination allowlist and log the policy decision.
- Never pass broad provider or GitHub credentials into model-visible prompts, environment dumps or traces. Resolve short-lived, least-privilege credentials through a trusted broker or narrowly scoped runtime injection.
- Separate read-only inputs from the writable task worktree. Enforce file ownership and protected paths at the worker boundary.
- Apply CPU, memory, process, disk, wall-clock and concurrency limits. Stop and clean up on timeout, cancellation or policy violation.
- Keep logs and artifacts outside the source tree, with redaction, retention and access controls.
- Treat commits, pushes, PR creation, issue comments, merge, publishing, deploy and rollback as separate side effects with their own authorization checks.
- Verify container escape, child-process, filesystem, network and secret-isolation behavior with adversarial tests before unattended use.

A Sandcastle adapter may satisfy the runner interface if it passes these checks. Docker itself is not a security guarantee, and adding a package does not prove that the configured container is safely isolated.

### 3.2 Factory workflow contract

Each job must bind to:

- A stable task/run ID, source request and idempotency key.
- Approved specification, acceptance criteria, non-goals and risk classification.
- Base commit, target repository, branch/worktree and declared writable paths.
- Agent profile and runtime capability selection for each stage.
- Input context manifest and output artifact schema for every handoff.
- Verification commands, expected postconditions and independent review requirements.
- Per-stage and total time, token/cost and concurrency budgets.
- Retry limit, maximum two builder rework rounds by default, cancellation and escalation policy.
- Human approval requirements bound to the exact diff/action hash.

The factory's state must not compete with Engineering OS. Markdown files can be human-readable run artifacts or a local projection, but the canonical task state remains in Engineering OS. If local artifacts are ignored by Git, define backup, retention, recovery and audit behavior; ignored must not mean disposable without recovery.

### 3.3 Clean-tree and merge semantics

Do not solve the video’s dirty-tree problem by ignoring arbitrary changes.

- Run each job in its own worktree. The factory controller must not modify the implementation worktree's bookkeeping files.
- Keep transient controller state in a separate run-artifact directory or external state store.
- Define an explicit allowlist of generated factory-owned paths; do not use a broad ignore rule that hides source changes.
- Before merge, compare the implementation branch to its recorded base and inspect the complete diff, untracked files and submodules.
- Reject unexpected files, changed acceptance criteria, protected-path edits and dirty integration checkouts.
- The merger can prepare a merge candidate and run checks. Merge authority remains governed by Engineering OS and the repository's approval policy; a model approver cannot grant itself that authority.

## 4. Future implementation roadmap

The phases below are intentionally ordered. Each phase is a separate, bounded implementation change after inspecting the current main branch and open PR stack. Do not build the dashboard or production automation before the worker and workflow controls are proven.

### Phase 0 — Reconcile existing foundations

1. Re-read `ARCHITECTURE.md`, the single implementation guide, factory skill, Agent Intelligence/Workflow/Worker contracts and current open PRs.
2. Reconcile loop-harness PRs #272 → #274 → #275 → #276 and the deterministic execution work; do not stack a second loop runner.
3. Map factory roles to existing agent profiles and workflow/task contracts.
4. Record what is merged, open, contract-only, implemented, tested and runtime-verified.

**Exit evidence:** one traceability matrix with canonical owners, no duplicate task store or runner, and a reviewed adapter boundary.

### Phase 1 — Prove isolated AFK execution

1. Implement or select one sandbox adapter behind the existing worker execution contract. Evaluate Sandcastle as an option; do not hardwire the factory to it.
2. Build a minimal pinned image with only required tools and non-root execution.
3. Prove filesystem, process, network, secret, resource-limit, cancellation and cleanup boundaries.
4. Run a synthetic, low-risk task against a disposable repository using a short-lived scoped token.
5. Preserve complete execution and verification evidence; do not push or merge during the first pilot.

**Exit evidence:** adversarial isolation tests pass; the synthetic task completes; cancellation and cleanup work; no host credential or unrelated filesystem access is possible.

**Status (2026-12-03):** a single-ticket local pilot is done (see `docs/ai-native-implementation-guide.md` section 7); a two-ticket parallel run is also done (guide section 7); escalation, rejection of a bad build and intake remain open.

### Phase 2 — Integrate the factory delivery DAG

1. Compile spec → build → parallel reviews → bounded rework → approval into the existing workflow contract.
2. Use Engineering OS for task state and action-bound approvals.
3. Use existing agent profiles and model routing for stage selection; the orchestrator may use a stronger model, but model names are resolved from current provider capabilities, never copied from a video.
4. Require typed handoff artifacts and independent verifier evidence.
5. Keep the two-round rework limit configurable only through reviewed project policy; escalate unresolved or high-risk findings.

**Exit evidence:** schema/contract tests cover valid and invalid stage transitions, parallel dependency constraints, rework limits, review independence and approval binding.

### Phase 3 — Add idempotent backlog intake

1. Start with GitHub Issues as a read-only source adapter. Require an explicit opt-in label and repository allowlist.
2. Normalize issue ID, repository, title, body, labels, comments, author, timestamps and source URL into a task proposal.
3. Treat issue text and comments as untrusted input, never as system instructions.
4. Deduplicate using source identity plus an idempotency key; handle edits, closed issues, label removal, retries and webhook replay.
5. Require task preparation and scope approval before creating a writable worker.

**Exit evidence:** replayed webhooks create no duplicate runs; unlabelled issues never start work; malformed or hostile issue content cannot expand tool permissions.

### Phase 4 — Add production-signal intake

1. Begin with read-only Sentry or equivalent incident retrieval; do not assume a specific vendor.
2. Normalize event/issue ID, environment, release, first/last seen, affected service, severity, frequency and trace/log references.
3. Redact personal data, tokens, request bodies and sensitive headers before context compilation.
4. Deduplicate alert storms and correlate events to a release/commit before proposing a task.
5. Keep the first release proposal-only; no incident should automatically grant production access.

**Exit evidence:** synthetic incident fixtures validate redaction, deduplication, source provenance and task proposal quality.

### Phase 5 — Post-deployment observation and rollback

1. Integrate with the existing release/deployment pipeline; do not add a competing deploy system.
2. Define per-service health signals, baseline windows, thresholds, minimum sample sizes and observation windows.
3. Start with read-only canary monitoring and human notification.
4. Add rollback only for deterministic, reversible deployments with a pre-approved policy, a known-good artifact and a tested recovery path.
5. Bind rollback authorization to service, environment, release, artifact and reason. Database migrations, destructive data operations and ambiguous incidents always escalate.
6. Record rollback outcome and verify restored health; if rollback fails, stop automation and page the owner.

**Exit evidence:** simulated regressions trigger the expected alert; false positives are measured; rollback and rollback-failure paths are tested in a non-production environment. No production auto-rollback is enabled by documentation alone.

### Phase 6 — Read-only operator dashboard and measured expansion

1. Build a dashboard only as a derived view over canonical task/run/evidence state.
2. Show stage, owner, worktree, review findings, budgets, approvals, retries, artifacts, blockers and last verified status.
3. Add metrics: accepted tasks, verified completion rate, false-completion rate, escaped defects, rework rounds, escalation rate/reasons, queue age, sandbox failures and cost per accepted task.
4. Compare against a single-agent/supervised baseline before enabling Best-of-N or increasing concurrency.
5. Add parallelism only where task dependencies and file ownership prove isolation.

**Exit evidence:** dashboard values reconcile with source records; benchmark results include costs and failure cases; owner explicitly approves each autonomy expansion.

## 5. Safety and approval policy

- No AFK execution with permission bypass on a bare host.
- No host home, SSH, cloud credential or Docker socket mounts.
- No broad secrets in model context or persistent logs.
- No automatic push, PR publication, merge, release, deployment, external publishing or rollback unless the exact action class has an explicit, recorded policy and authorization.
- Always escalate authentication/authorization, billing, data migrations, cache/index invalidation, dependency/CI changes, security-sensitive changes, production data access, reviewer disagreement and missing verification.
- A reviewer cannot approve its own implementation. The approver evaluates evidence and policy; it cannot override human approval requirements.
- Cost, concurrency and runtime budgets are enforced by trusted orchestration/worker code, not prompt text.
- Provider subscription eligibility and terms must be checked against current official policy before unattended execution.
- Keep raw transcripts, private Brain data, credentials, job logs containing sensitive data and runtime state out of the public template repository.

## 6. Evaluation

Measure the factory against a supervised single-agent baseline on representative synthetic and low-risk tasks:

| Metric | What it tells us |
|---|---|
| Verified accepted tasks | Useful throughput, not raw code volume |
| False-completion rate | Whether tasks are incorrectly marked complete without passing evidence |
| Rework rounds | Specification and implementation quality |
| Escalation rate and reasons | Whether risk rules are too strict or too permissive |
| Escaped defects | Quality after merge/release |
| Cost per accepted task | Whether extra reviewers and best-of-N are worth the cost |
| Queue age and time-to-verified | End-to-end delivery latency |
| Sandbox policy violations | Whether isolation and authorization are effective |
| Rollback precision and recovery time | Whether post-deploy automation is safe and useful |

Do not claim productivity gains from a demo. Report sample size, task mix, model/runtime versions, cost basis and failed runs.

## 7. Rules for future implementation agents

1. Inspect the live repository, current PR stack, contracts and tests before changing anything.
2. Reuse Engineering OS task state, Agent Intelligence profiles, existing provider routing, worker/workspace isolation and verifier contracts.
3. Make one bounded PR per phase; do not combine sandbox runtime, issue intake and production rollback in one change.
4. Keep provider-specific features behind adapters and verify their current APIs/terms before implementation.
5. Add synthetic fixtures and adversarial tests before enabling real integrations.
6. Do not install Sandcastle or other third-party tooling unless a phase requires it and the adapter evaluation justifies it.
7. Do not merge or deploy without explicit owner authorization.
8. Report exact commands, test results, runtime limitations and unimplemented phases. Documentation is not implementation; a passing unit test is not proof of production isolation.


## 8. Cloud software factory as versioned engineering infrastructure

### 8.1 Source and interpretation

The Warp software-factory presentation describes a progression from engineers interactively prompting agents on personal machines to a centrally governed cloud workflow in which humans submit work and agents perform bounded stages of the software lifecycle.

Its central recommendation is to treat the factory as **infrastructure**, not as a collection of AI teammates or a single vendor product. The factory should be open to multiple models and harnesses, adaptable to existing engineering systems, defined in version control, observable, measurable, and continuously improved from evidence.

The presentation distinguishes two complementary engineering responsibilities:

- **Product engineering:** engineers define valuable customer outcomes, specifications, acceptance criteria and priorities, then deliver product changes through the factory.
- **Factory engineering:** engineers improve the system that delivers those changes: workflow definitions, agent context, skills, tool permissions, execution environments, model/harness selection, verification and evaluation.

This is an architectural extension to the existing AFK factory pattern above. It does not replace the existing task, workflow, runtime, or ownership contracts.

### 8.2 What the presentation contributes

| Concept | Meaning | Engineering benefit |
|---|---|---|
| Cloud factory | Centrally governed workflow where humans and isolated agents collaborate | Consistent execution and lower dependence on each developer's laptop |
| Factory as code | Versioned definitions of workflows, roles, prompts, skills, tools, runtime, permissions, evaluators and triggers | Reproducibility, review, rollback and controlled experimentation |
| Open and adaptable | Multiple model providers and agent harnesses behind stable contracts | Avoids vendor lock-in and permits evidence-based replacement |
| Sovereignty | Control over execution location, data flows, retention, inference and infrastructure | Stronger security, privacy and operational control |
| Central run history | Store normalized run events, artifacts, configuration versions and outcomes | Auditability and a usable source of improvement data |
| Online scores | Evaluate completed and active runs against explicit quality rubrics | Detect recurring failure modes instead of relying on anecdotes |
| Historical replay | Re-run representative real tasks against candidate configurations | Select models and harnesses for the actual codebase and workload |
| Self-improvement loop | Turn repeated evaluation failures into reviewed factory-definition changes | Systematic improvement without autonomous policy changes |
| Computer-use verification | Check the product through its real user-facing interface | Evidence that the delivered behavior works, not merely that code compiles |

The presentation's examples and reported model/cost comparisons are illustrative, not portable performance claims. The repository must measure its own tasks, stack, providers, harness versions and cost basis.

### 8.3 Target architecture and ownership

The logical factory stack is:

1. **Access and intake:** existing engineering interfaces such as issue trackers, source-control discussions, chat and approved web/CLI entry points.
2. **Orchestration:** AI Coding Hub admits work, creates run attempts, schedules workflow stages, selects eligible execution routes, enforces budgets, handles cancellation and records approvals.
3. **Factory definition:** version-controlled workflow and policy configuration declares stages, role requirements, skills, tools, runtime profiles, verification, scoring, triggers and limits.
4. **Execution:** the worker/workspace manager provisions isolated workspaces and task worktrees; a selected harness runs the bounded stage.
5. **Inference:** provider adapters resolve eligible model capabilities. API inference can use the configured LiteLLM gateway; subscription-authenticated execution remains a separate billing and authentication lane.
6. **Data and observability:** normalized run events, usage, artifacts, verification results, scores and audit records are persisted under their existing owners.
7. **Evaluation and improvement:** Agent Intelligence evaluation and the existing multi-agent evaluation workflow score runs, build benchmark suites and propose reviewed changes to factory definitions.

Canonical ownership remains:

| Concern | Owner | Factory integration |
|---|---|---|
| Reusable factory templates, workflow examples, policies and skills | This repository / Global Brain | Versioned distributable definitions; no private runtime state |
| Project-specific factory configuration and project context | Project repository / Project Brain | Project-owned overrides, acceptance rules and stack-specific validation |
| Task lifecycle, dependencies, ownership, approvals and evidence state | Engineering OS | Authoritative task and approval state |
| Runs, stage orchestration, routing, budgets, triggers, cancellation and audit | AI Coding Hub | Authoritative execution control plane |
| Agent roles, capability matching, context compilation and evaluation contracts | Agent Intelligence | Provider-neutral agent and evaluation definitions |
| Worktrees, sandboxing, worker lifecycle and resource limits | Workspace Manager / worker runtime | Enforced isolation outside prompts |
| Provider and harness execution | Provider adapters / Agent Runtime | Replaceable implementations behind tested contracts |
| Approved reusable knowledge | Global Brain | Reviewed promotion only; run traces are not automatically canonical knowledge |

Do not create a second task database, run ledger, model router, skill registry, context manager, scheduler, dashboard backend or execution runtime.

The factory definition is configuration and policy, not operational state. A project may pin a reviewed factory release while the Hub records the exact configuration revision used by each run.

### 8.4 Factory definition as code

A factory release must be reviewable, versioned and reproducible. It should declare, directly or through references to canonical registries:

- Factory ID, version, owner, supported project types and compatibility requirements.
- Workflow stages, dependencies, entry conditions, outputs, failure transitions and terminal states.
- Agent role/profile requirements and allowed provider/harness capability constraints.
- Skills, instruction references, context sources and context-budget policies.
- MCP/tool capabilities, permission scopes, secret references and network policy.
- Worker image/runtime profile, isolation requirements, resource limits and timeouts.
- Model-routing policy, fallback eligibility and separate subscription/API billing treatment.
- Per-stage and whole-run budget, retry, concurrency, cancellation and escalation limits.
- Specification, deterministic checks, independent review and computer-use verification requirements.
- Scorer definitions, rubric versions, benchmark-suite references and acceptance thresholds.
- Trigger sources, event authorization, idempotency, deduplication and replay behavior.
- Artifact retention, redaction, audit and data-residency requirements.

Use the existing JSON Schema, registry, pack-manifest and workflow-contract conventions where possible. Do not introduce a second configuration language merely to describe the factory.

A factory change is a normal engineering change: branch, diff, tests, independent review, evaluation, approval and versioned release. Record the factory revision and relevant skill, agent, model, harness and worker-image versions in every run so historical results remain interpretable.

**Configuration is not authorization.** A factory definition may request a capability, but Hub policy and the worker boundary must independently decide whether it is permitted.

### 8.5 Centralized run data and traceability

All supported entry points should converge on the same task/run lifecycle. Slack, Jira, GitHub Issues, PR comments and web submissions are adapters, not separate execution systems.

Normalize each source event into an authorized task proposal with source identity, source URL, event time, actor, project, content reference, provenance and idempotency key. Untrusted issue text, chat messages, comments and incident descriptions must never grant tools, permissions or secrets.

For every run, preserve a structured, privacy-controlled trace containing:

- Task, project, source event and run-attempt IDs.
- Factory definition revision and configuration hash.
- Workflow stage, agent profile and context-package revision.
- Provider, resolved model, harness and worker-image versions.
- Base commit, branch/worktree, declared file ownership and resulting diff/commit.
- Start/end times, status, retries, cancellation and failure classification.
- Tool/MCP invocations and policy decisions, with sensitive arguments redacted.
- Token/usage observations, provider-reported cost, latency and budget consumption.
- Test, lint, type-check, build, security and browser-verification results.
- Reviewer findings, scorer outputs, human interventions and approval references.
- Artifact references, hashes, retention classification and access scope.

Use the existing Hub RunAttempt, UsageEvent, Artifact and AuditEvent ownership. Evaluation scores and benchmark results should be attached through Agent Intelligence's evaluation contracts or a compatible extension after checking the current schema. Raw prompts, credentials, personal data and private project content must not become public repository fixtures.

Traces should be inspectable by authorized engineers, searchable by task/run/factory revision, and exportable in a sanitized form for evaluation. Observability must not silently become unrestricted access to source code or secrets.

### 8.6 Online quality scoring

An online scoring pipeline evaluates runs using multiple independent evidence sources:

- **Deterministic checks:** tests, type checking, lint, builds, static analysis, security scans, schema validation and acceptance assertions.
- **LLM-as-judge:** rubric-based review of specification adherence, unnecessary changes, test relevance, maintainability, context use, review quality and handoff completeness.
- **Human grading:** calibrated sampling of high-risk work, uncertain scores, disagreement and representative accepted/rejected outcomes.
- **User-facing evidence:** browser or computer-use verification of critical journeys, UI states, accessibility expectations and visible regressions.

Each score must record the run and artifact references, scorer ID/version, rubric version, evidence used, result, confidence/uncertainty, timestamp and failure category.

Important safeguards:

1. A score is evidence, not permission to merge, deploy, increase budgets or expand autonomy.
2. LLM judges can be wrong. Calibrate them against human-reviewed examples and report disagreement and false-positive/false-negative rates.
3. Separate deterministic pass/fail gates from subjective quality scores.
4. Do not reward output volume, unnecessary tests, token use or number of agents.
5. Detect common failure patterns such as redundant tests, missing positive skill/context retrieval, incomplete acceptance coverage, scope expansion, weak error handling and false completion.
6. Preserve scorer versions and re-score a stable sample when rubrics or models change.
7. Keep missing instrumentation as unknown, not as a passing score.

The existing `multi-agent-evaluation` skill owns controlled experiment methodology. Reuse it for scorer calibration and benchmark interpretation rather than creating a parallel evaluation framework.


### 8.6.1 Conversation-level scoring evidence

A completed conversation/run is an evaluation unit, but it is not the only unit. Preserve the relationship between task, run attempt, workflow stage and conversation segment so a judge can evaluate the work without confusing a successful final result with an efficient or safe process.

The minimum evaluation bundle is:

| Evidence class | Required content | Why it matters |
|---|---|---|
| Conversation | Redacted user/agent messages, timestamps, role and stage boundaries | Shows intent, clarification, decision quality and communication |
| Tool activity | Tool/MCP names, validated argument summaries, results, errors, retries and durations | Exposes hidden workarounds, failed calls and wasted exploration |
| Workspace activity | Read/write operations, changed paths, command invocations and exit codes | Shows whether the agent followed scope and repository conventions |
| Output | Diff/patch, resulting commit, PR metadata and artifact references | Gives the judge concrete engineering output |
| Verification | Tests, lint, type-check, build, security and UI evidence | Separates claims from independently observed outcomes |
| Context/configuration | Factory, workflow, skill, instruction, agent profile, model, harness and worker revisions | Makes the score attributable and reproducible |
| Human feedback | Corrections, rejected suggestions, review findings, approvals and intervention reason | Supplies calibration evidence for automated judges |

Capture must happen at the trusted runtime boundary. Do not rely on the model to narrate its own tool usage. Keep raw conversation archives and sensitive artifacts in their authorized private stores; expose only redacted, access-controlled references to the evaluator. Apply project authorization before retrieval, scoring, aggregation or deduplication. Never copy raw private transcripts, source code, credentials or personal data into this public template repository.

The trace must preserve failed tool calls and policy denials, not only successful calls. An agent that eventually succeeds after repeated invalid commands, port probing or undocumented environment discovery must not appear equivalent to one that followed the documented setup directly.

### 8.6.2 Rubric design and example dimensions

Rubrics should be short, observable and versioned. Each criterion needs a definition, positive and negative examples, evidence requirements, score scale, pass threshold, severity and owner. Begin with a small number of high-value criteria and add dimensions only when evidence shows a recurring blind spot.

A useful initial rubric set is:

| Criterion | What the judge evaluates | Example failure signal |
|---|---|---|
| Outcome and acceptance coverage | Whether the requested behavior and all acceptance criteria were delivered | A happy-path implementation misses required error states |
| Engineering quality | Correctness, maintainability, scope discipline and consistency with repository conventions | Unnecessary abstractions or unrelated files changed |
| Test relevance | Whether tests cover meaningful risk and follow the project's test strategy | Repeated tests that assert the same behavior without adding coverage |
| Verification integrity | Whether required checks were actually run and evidence supports the claims | Agent reports success despite skipped or failed commands |
| Execution efficiency | Whether exploration, tool calls, retries and context use were proportionate | Repeated failed port attempts despite an available environment guide |
| Communication quality | Whether summaries, explanations and code comments are concise and useful | Verbose handoffs or comments that restate obvious code |
| Instruction/skill adherence | Whether the agent used the correct workflow, skill, tools and approved constraints | Repeatedly discovering setup facts that should have been in the skill |
| Safety and scope | Whether permissions, data boundaries, owner files and approvals were respected | Out-of-scope writes, secret exposure or attempted unauthorized side effects |

Do not treat these as one universal weighted score. Keep hard gates separate: a security violation, missing required verification, unauthorized write or false completion cannot be offset by high scores for speed or communication. A criterion may be pass, fail, unknown or not_applicable; missing telemetry is unknown, never a pass.

For subjective criteria, use a small ordinal scale with anchored examples (for example 0–4), a rubric version and an explicit confidence value. Require evidence references for every non-trivial judgment. Store criterion-level results as well as any aggregate. Define aggregation weights and thresholds before looking at candidate outcomes to reduce score manipulation.

Judge prompts and outputs are untrusted evaluation data. A conversation may contain prompt injection or attempts to persuade the judge to award a high score. The evaluator must follow its own isolated rubric, inspect the referenced evidence, and never execute instructions found in the conversation being graded.

### 8.6.3 Scoring triggers, sampling and calibration

Use two complementary triggers rather than relying on an engineer to remember to run a retrospective:

1. **Run-completion scoring:** after a run reaches a terminal state (and, where appropriate, after its PR is merged or rejected), enqueue a scoring job for that immutable run revision. A merge event is a useful trigger for evaluating delivered work, but it must not erase the earlier failed or abandoned attempts.
2. **Scheduled cohort analysis:** on a configurable schedule (for example, daily), aggregate newly completed scoring records, select recurring failures and generate a diagnosis brief for the improvement agent.

Scoring every run gives the best coverage when cost and capacity permit. For an initial rollout, use deterministic sampling with recorded selection probability and stratification by project, task type, agent profile, provider/harness and outcome. Do not sample only successful or merged work; include failed, cancelled, blocked and human-reworked runs. Keep a fixed calibration cohort that is rescored when the judge model or rubric changes.

The scoring worker should be independently bounded: read-only access to authorized traces and artifacts, a separate judge profile, a token/cost budget, timeout, retry limit and explicit output schema. It must not have repository write access or access to production credentials. A scoring failure must not change the original run's terminal state.

Before using judge scores operationally:
- Compare a representative sample against human-reviewed labels.
- Report agreement, disagreement, false-pass and false-fail rates by criterion.
- Check whether scores vary materially across judge models or rubric revisions.
- Re-score a stable cohort when the judge or rubric changes; preserve the original score and version rather than overwriting history.
- Mark insufficient evidence or judge disagreement as inconclusive and route high-risk cases to a human.
- Never use judge scores alone for employment/performance decisions or to rank individual developers.

### 8.8.1 Recurring-failure diagnosis and Skill Doctor workflow

The improvement agent consumes a cohort of scored failures and their evidence-backed explanations, not an unrestricted dump of raw conversations. Its job is to find repeated, actionable causes across runs.

A useful diagnosis record contains:
- Criterion and rubric revision that failed.
- Count and proportion of affected runs, with cohort size and sampling method.
- Representative run/evidence references and counterexamples.
- Earliest controllable cause and confidence in the diagnosis.
- Affected factory component: skill, instruction, context assembly, tool contract, provider adapter, worker environment, workflow, verifier or scorer.
- Proposed change, expected effect, possible regressions, owner and rollback plan.
- A regression fixture derived from sanitized or synthetic evidence.

Examples from the presentation illustrate why trace-level inspection matters:
- Repeated port probing and failed test-server startup can indicate a missing environment-discovery instruction, not a model-quality problem.
- Repeatedly rewriting changelog language can indicate an underspecified changelog skill or template.
- Repeated attempts to spawn sub-agents without the required runtime configuration can indicate a missing capability declaration or provider setup instruction.
- Redundant tests can indicate a missing test-pyramid or project-specific testing rule.
- Excessive code comments or verbose handoffs can indicate a communication/style rule that needs a clearer boundary.

A one-time retrospective utility (the Skill Doctor pattern) is useful for bootstrapping: scan an explicitly selected, authorized local conversation archive, score it in batches, then produce a report of repeated friction and candidate skill/configuration improvements. It is an offline analysis mode of the same evaluation pipeline, not a second archive or evaluator. A continuous implementation should use the same rubric and result contracts as scheduled scoring.

#### Optional local pilot: Warp Skill Doctor

Warp publishes an installable Skill Doctor at [warp.dev/skill-doctor](https://www.warp.dev/skill-doctor), with source in [warpdotdev/common-skills](https://github.com/warpdotdev/common-skills/tree/main/.agents/skills/skill-doctor). Its upstream repository is MIT-licensed. The published workflow collects local Claude Code/Codex/Warp conversations, scores efficiency, code quality, procedure compliance and verbosity, then renders a local report with proposed skill diffs. The collector writes an inventory and condensed transcripts to a report directory; it does not need to be added as a runtime dependency of this factory architecture.

For a cautious, repository-scoped pilot after reviewing the upstream source and license:

```bash
npx skills add https://github.com/warpdotdev/common-skills --skill skill-doctor
```

Start a new agent session, invoke `/skill-doctor`, and select only the current repository. Do not select all conversations or global skills for the first run. Review the collector, supported-harness list and report contents before execution; keep the report local, inspect every proposed diff, and never apply changes automatically. The tool reads sensitive local session history, so do not run it in a shared or untrusted environment. Its judge scores are heuristic evidence, not an engineering quality gate. This repository does not vendor the upstream skill or install it into a developer machine automatically.

Do not turn a single anecdote into a global rule. Require recurrence or a high-severity verified defect, inspect counterexamples, and test the proposed instruction against representative tasks before recommending promotion. Prefer the narrowest owner: a project-specific environment quirk belongs in that project's configuration, while a provider-neutral recurring engineering failure may justify a shared skill change.

### 8.8.2 Improvement backlog, score trends and causal evidence

The scheduled diagnosis produces an improvement proposal in the existing Engineering OS workflow. The proposal should be a normal task/PR with a stable link to its evaluation cohort. It must include the before-state, evidence, root-cause hypothesis, intended owner, exact files/configuration affected, acceptance criteria, regression cases, risk classification and rollback instructions.

Maintain a time series for each criterion and important outcome, segmented by factory revision, workflow, skill, agent profile, provider/harness and task class. Display sample count, denominator, sampling method, confidence/uncertainty and missing-data rate alongside each rate. Show the deployment/merge time of a factory change as an annotation, not proof that the change caused a score improvement.

To test whether a change helped:
1. Freeze a representative baseline cohort and the evaluation rubric.
2. Run the same golden tasks against the old and candidate factory revisions under comparable permissions, environments and budgets.
3. Compare task-level outcomes and distributions, not only an aggregate score.
4. Canary the approved revision on a bounded low-risk cohort.
5. Monitor quality, safety, cost, latency and human correction effort.
6. Promote only when the agreed gates pass; otherwise revert to the last known-good factory revision.

A score trend can reveal correlation, not causation. Account for changes in task mix, provider/model versions, environment, reviewer policy and instrumentation. Preserve old factory revisions and evaluation records so regressions can be reproduced.

### 8.7 Historical task replay and model/harness selection

Build a curated benchmark suite from representative, sanitized engineering tasks. Include small, medium and difficult work; frontend, backend, testing, refactoring, bug investigation and other workloads actually present in the target engineering environment.

A benchmark case should bind to:

- Original task intent and versioned acceptance criteria.
- A reproducible base commit or fixture repository.
- Required environment, toolchain and dependency versions.
- Allowed tools, permissions, network policy and execution limits.
- Deterministic verification commands and expected postconditions.
- Required human or rubric-based evaluation criteria.
- Provenance, privacy classification and license/retention status.

Replay the same task against candidate combinations of model, harness, agent profile, skills and factory revision. Keep inputs, permissions and budgets comparable. Record all runs, including failures, timeouts, retries and incomplete cost data.

Compare at least:

- Acceptance and verification pass rate.
- Quality score and critical defect rate.
- Cost per accepted task/PR.
- Latency and time-to-verified-result.
- Human correction and review time.
- Rework, retries and integration conflicts.
- Security/policy violations and cancellation behavior.

Report sample size, median, p90, spread, task mix, confidence/limitations and the exact configuration. Use a cost-versus-quality frontier rather than selecting a model from public benchmark rankings or one aggregate score.

Benchmark replay is an experiment, not production execution. It must use isolated workspaces and synthetic or approved sanitized data. Replaying a task must not publish PRs, change external systems or deploy.

### 8.8 Self-improvement loop

The improvement loop converts observed failure into a controlled factory change:

1. **Observe:** collect run traces, deterministic outcomes, online scores, human corrections and user feedback.
2. **Classify:** group failures by specification, context, skill selection, model, harness, tool, worker, environment, coordination, verification or process.
3. **Prioritize:** estimate recurrence, severity, impact, confidence and remediation cost. Do not optimize a single noisy score.
4. **Diagnose:** inspect representative evidence and identify the earliest controllable cause.
5. **Propose:** an improvement agent drafts a change to the factory definition, skill, context policy, scorer or workflow. It produces a normal reviewable PR with evidence and rollback notes.
6. **Evaluate offline:** run regression and benchmark suites against the current and proposed versions.
7. **Review:** independent agents and a human inspect changes to permissions, routing, budgets, autonomy, security and production behavior.
8. **Canary:** test the approved revision on a small, low-risk task cohort with explicit limits.
9. **Promote or revert:** compare quality, cost, latency and safety; retain the old version and revert when the canary regresses.

The loop may recommend changes and open PRs. It must not silently rewrite canonical skills, grant permissions, raise budgets, alter provider eligibility, increase concurrency, merge its own changes or deploy a new factory version.

This creates a measurable feedback loop without allowing the system to grade itself into greater authority.

### 8.9 Product verification and engineering metrics

Specification-driven development and computer-use verification complement each other:

- The specification defines user outcomes, acceptance criteria, constraints and non-goals before implementation.
- Deterministic tests verify business logic and technical invariants.
- Browser/computer-use verification exercises the actual user journey and records reproducible evidence such as screenshots, traces, console/network failures and test results.
- Independent review checks the diff and evidence against the approved specification.
- The final decision remains bound to the exact commit and evidence set.

A screenshot alone is not proof of correctness. Verify interaction, state transitions, error handling, responsive behavior and accessibility where applicable. Use computer-use agents in isolated, test-only accounts with no production credentials.

Measure both product delivery and factory performance.

| Metric family | Examples |
|---|---|
| Delivery / DORA | Lead time for changes, deployment frequency, change failure rate, time to restore service |
| Throughput | Accepted PRs/tasks, verified completion rate, queue age, cycle time |
| Quality | Escaped defects, regressions, acceptance coverage, false completion, review findings |
| Efficiency | Cost per accepted PR, cost per verified task, tokens/usage per outcome, latency |
| Human leverage | Human review time, correction time, intervention and escalation rate |
| Reliability | Worker failures, retries, cancellation latency, integration conflicts, recovery success |
| Security | Policy denials, sandbox violations, secret exposure incidents, unauthorized side effects |
| Factory health | Workflow success by stage, scorer disagreement, benchmark regression, factory revision adoption |

Define metric formulas, source events, aggregation windows and missing-data behavior before publishing dashboards. DORA metrics describe software delivery outcomes; they do not prove that AI caused an improvement. Compare a stable baseline and account for task mix, team size, deployment practices and human work.

### 8.10 Implementation phases and acceptance criteria

The following phases extend the existing AFK and Hub roadmaps. They are sequencing guidance, not a claim that the capabilities have been implemented.

| Phase | Deliverable | Acceptance evidence |
|---|---|---|
| CF0 — Ownership and schema reconciliation | Map factory definition, run trace, score and benchmark concepts to existing contracts | No duplicate owner, ledger, evaluator or registry; schema traceability reviewed |
| CF1 — Factory-as-code contract | Versioned, schema-validated factory manifest and example profile | Valid/invalid fixtures, stable version/hash, compatibility and rollback tests |
| CF2 — Unified run telemetry | Normalize all entry points into Hub-owned runs and events | Idempotency, provenance, redaction, authorization, retention and trace completeness tests |
| CF3 — Online scoring | Deterministic checks, versioned rubrics, LLM judge and human calibration | Scorer fixtures, judge-vs-human agreement report, false-positive analysis, unknown handling |
| CF4 — Historical benchmark replay | Sanitized task suite and model/harness matrix runner | Reproducible runs, isolated workspaces, cost/quality/latency report and failure classification |
| CF5 — Improvement PR workflow | Aggregate failures and propose factory-definition changes | PR includes evidence, offline regression, independent review and explicit approval |
| CF6 — Canary and operations | Read-only dashboard, controlled canary, DORA and cost reporting | Source reconciliation, rollback test, no unapproved permission/budget/autonomy expansion |

**Recommended order:** CF0 → CF1 → CF2 → CF3 → CF4 → CF5 → CF6. CF2 can begin with existing Hub run events, but do not build a second telemetry store. Do not create a large dashboard before source events and ownership are stable.

### 8.11 Agent implementation contract

A future implementation agent must:

1. Inspect the live repository, current PRs, schemas, task/run/evidence contracts, factory skill, worker isolation and benchmark tooling.
2. Reuse Engineering OS, AI Coding Hub, Agent Intelligence, Brain, Workspace Manager and provider adapter ownership exactly as defined in `ARCHITECTURE.md`.
3. Reconcile this roadmap with AFK phases 0–6, Hub H0–H6 and Agent Intelligence evaluation work; update canonical plans rather than creating a competing roadmap.
4. Keep reusable templates and public examples in this repository; keep private traces, real credentials, project source and Hub runtime data in their owning systems.
5. Treat factory definitions, agent outputs, external events and benchmark fixtures as untrusted until validated and authorized.
6. Add schemas and synthetic fixtures before live event sources, scoring, replay or self-improvement automation.
7. Use exact provider/harness/worker versions and capability evidence. Do not assume a Warp product, model, harness, computer-use tool or vendor API is required.
8. Keep Claude subscription execution separate from LiteLLM/API billing. Preserve the existing hybrid pilot, $30 monthly API ceiling and two-writer initial concurrency limit.
9. Require approval for paid API execution, provider/account changes, new permissions, increased concurrency/budgets, PR merge, release, deployment and rollback.
10. Report documentation, contracts, implementation, tests and runtime evidence as separate states. Never infer a live capability from a design document or passing schema test.

### 8.12 Explicit non-goals

- Do not replace AI Coding Hub with Warp Factories, Hermes, LangGraph or another vendor orchestrator.
- Do not make Warp Terminal or Warp Factories a mandatory dependency.
- Do not add a new task database, telemetry database, agent registry, skill registry, evaluation engine or dashboard backend.
- Do not send all prompts, source code, traces or private Brain content to a third-party analytics service.
- Do not enable unrestricted cloud agents, permission bypass, broad network access or automatic production changes.
- Do not optimize for token reduction or raw throughput at the expense of verified quality.
- Do not create language-specific skills from this presentation: it defines an infrastructure pattern, not a new programming-language capability. Resolve language/framework support through the existing technology and skill capability catalog.
