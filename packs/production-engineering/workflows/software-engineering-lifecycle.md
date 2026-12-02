# Software engineering lifecycle

Use this lifecycle as the project-level plan. It complements, rather than replaces, the ticket execution loop in the review-loop pack. Opus selects the applicable phases for each project and records skipped phases with a reason. A project is not required to execute all phases for every change.

## Phase 1 — Intake and project framing

**Objective:** establish why the project or change exists and what success means.

- Capture business outcome, users, stakeholders, constraints, budget, timeline, and decision owner.
- Classify project type: greenfield, existing product, feature, bug fix, migration, security change, or operational work.
- Record scope, non-goals, assumptions, and risks.

**Deliverables:** project brief, scope statement, stakeholder/decision-owner list.

**Exit:** outcome and decision authority are explicit; scope is approved.

## Phase 2 — Discovery and current-state assessment

**Objective:** understand the real system before proposing changes.

- Read README, architecture, ADRs, project instructions, package manifests, CI, tests, and deployment docs.
- Inspect repository structure, module boundaries, integrations, data flows, and operational constraints.
- Separate observed facts from assumptions and unknowns.

**Deliverables:** codebase assessment, system context, unknowns and risk register.

**Exit:** relevant code paths and constraints are evidenced; critical unknowns have owners.

## Phase 3 — Requirements analysis

**Objective:** turn the desired outcome into verifiable requirements.

- Define functional requirements, user journeys, business rules, edge cases, and failure behavior.
- Define non-functional requirements: security, privacy, accessibility, performance, reliability, observability, and maintainability.
- Define acceptance criteria, constraints, out-of-scope behavior, and compatibility expectations.

**Deliverables:** requirements specification, acceptance criteria, traceability links.

**Exit:** requirements are testable and approved.

## Phase 4 — Feasibility and risk assessment

**Objective:** test assumptions before committing to implementation.

- Assess technical options, dependencies, platform limits, costs, delivery risks, and migration risks.
- Identify security, privacy, data integrity, vendor, and operational risks.
- Run time-boxed spikes for high-impact unknowns.

**Deliverables:** feasibility decision, risk register, spike evidence, go/no-go recommendation.

**Exit:** critical risks are mitigated, accepted, or explicitly block the work.

## Phase 5 — Architecture and technical design

**Objective:** define boundaries and contracts before parallel implementation.

- Define modules, ownership, data model, API/event contracts, integrations, and failure boundaries.
- Record material decisions as ADRs with alternatives and consequences.
- Define authn/authz, validation, error handling, logging, telemetry, caching, and migration strategy.
- Identify shared files and integration points that must be owned by one task.

**Deliverables:** architecture diagram, ADRs, API/data contracts, threat considerations, integration plan.

**Exit:** affected boundaries and contracts are stable enough to decompose into independent work.

## Phase 6 — UX and interaction design (when applicable)

**Objective:** define user-visible behavior before UI implementation.

- Map journeys, states, empty/loading/error states, responsive behavior, and accessibility requirements.
- Agree component reuse and design-system constraints.
- Validate prototypes or interaction specifications with stakeholders.

**Deliverables:** user flows, UI specification, component inventory, accessibility notes.

**Exit:** user-visible acceptance criteria are clear. Skip with a reason for non-UI work.

## Phase 7 — Backlog and delivery planning

**Objective:** create a dependency-aware, Jira-like delivery plan.

- Create initiative/project → epic → story → task/subtask hierarchy; use bug, spike, test, and chore types where appropriate.
- Give every task an ID, lifecycle phase, outcome, priority, size, acceptance criteria, dependencies, verification profile, and exact `owner_files`.
- Define task ownership and PR boundaries. One implementation task should normally produce one branch and one PR.
- Detect overlapping files, shared contracts, migrations, generated outputs, package locks, and external side effects before scheduling.
- Mark tasks as parallel, sequential, or blocked and record why.

**Deliverables:** approved backlog, dependency graph, milestone plan, ownership map, verification matrix.

**Exit:** Opus has reviewed the plan and the human owner has approved scope and execution policy.

## Phase 8 — Development environment and delivery setup

**Objective:** make implementation reproducible and safe.

- Confirm branches, worktrees, package manager, scripts, runtime versions, environment configuration, CI, and local test commands.
- Define secret handling, permissions, sandbox/network policy, and resource limits.
- Verify the project can build and run before changes, or record existing baseline failures.

**Deliverables:** project profile, command catalog, CI baseline, workspace policy.

**Exit:** workers can reproduce the baseline without exposing secrets or sharing mutable workspaces.

## Phase 9 — Implementation

**Objective:** implement approved tasks in small, reviewable increments.

- The Opus lead schedules up to three Haiku ticket workers concurrently by default.
- Each worker receives one approved task and one isolated worktree based on the approved parent HEAD.
- Workers edit only their locked `owner_files`; disjoint paths are necessary but not sufficient for safe concurrency.
- Write a failing test first when the repository has a suitable test runner.
- Workers commit locally and report the worktree, branch, SHA, changed files, and command results. They do not publish or merge PRs.

**Deliverables:** task branches, commits, implementation tests, worker reports.

**Exit:** implementation matches the task scope and is ready for independent verification.

## Phase 10 — Code review and integration review

**Objective:** find defects and cross-task incompatibilities before publication.

- Run a separate read-only reviewer against each task diff and acceptance criteria.
- Review API compatibility, shared contracts, authorization, data migrations, performance, and regression risk.
- Resolve findings or record explicit accepted risks.
- Integrate only through reviewed PRs; do not silently combine unrelated task branches.

**Deliverables:** review findings, resolution evidence, integration compatibility report.

**Exit:** no unresolved blocker/high finding remains unless explicitly accepted by the owner.

## Phase 11 — Testing and quality assurance

**Objective:** independently verify behavior and non-functional requirements.

- Run targeted unit, integration, contract, and E2E tests as applicable.
- Run lint, typecheck, build, accessibility, security, performance, and migration checks according to the task's verification profile.
- Distinguish pre-existing failures from regressions.
- Capture actual command, exit code, test summary, artifact, and tested commit SHA.

**Deliverables:** verification evidence and QA report.

**Exit:** required checks pass on the exact commit under review; failures are fixed or explicitly accepted.

## Phase 12 — Release readiness

**Objective:** prove that the change can be released and recovered safely.

- Review release notes, versioning, configuration, feature flags, migrations, data backfills, and dependencies.
- Define rollout, monitoring, rollback, backup/restore, and support procedures.
- Confirm security, compliance, and operational approvals.

**Deliverables:** release checklist, rollout/rollback plan, release notes.

**Exit:** release owner approves readiness.

## Phase 13 — Deployment and rollout

**Objective:** release under controlled conditions.

- Deploy only through the approved pipeline and environment.
- Require human approval for production deployment.
- Verify health checks, critical user journeys, telemetry, and rollback triggers.
- Record deployment identity, version, timestamp, and outcome.

**Deliverables:** deployment evidence, smoke-test report, rollback record if used.

**Exit:** rollout is healthy or safely rolled back.

## Phase 14 — Monitoring and maintenance

**Objective:** maintain the system after release.

- Track incidents, errors, latency, saturation, cost, adoption, and SLOs.
- Triage bugs, vulnerabilities, technical debt, and operational follow-ups into the backlog.
- Reassess risks after material changes.

**Deliverables:** operational dashboard links, incident/bug tasks, maintenance backlog.

**Exit:** ownership and follow-up work are assigned; unresolved incidents have an explicit status.

## Phase 15 — Retrospective and knowledge extraction

**Objective:** convert verified work into reusable organizational knowledge.

- Record what changed, what worked, failures, trade-offs, and measurable outcomes.
- Propose reusable patterns, code samples, ADR updates, engineering-style improvements, career achievements, and blog ideas.
- Link every claim to task, commit, PR, test, or other evidence.
- Keep project-private details private; require human review before promotion or publication.

**Deliverables:** retrospective, verified knowledge proposals, updated project documentation.

**Exit:** knowledge proposals are reviewed and linked to their source evidence.

## Tailoring rules

- **Greenfield:** usually phases 1–9 before first release; then 10–15.
- **Existing feature:** reuse completed project phases; focus on 2–7 for the change, then 8–15 as applicable.
- **Bug fix:** use a lightweight intake, reproduce/discover, task plan, implementation, independent verification, review, PR, and post-release follow-up.
- **Spike:** time-box discovery and feasibility; do not represent prototype code as production-ready.
- **Documentation-only:** skip runtime implementation and testing only when the change cannot affect executable behavior; run link/format checks where available.
- Every skipped phase must have a reason. Never mark a phase complete solely because an agent generated its document.
