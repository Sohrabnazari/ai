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
