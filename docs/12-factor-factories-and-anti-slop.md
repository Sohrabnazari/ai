# 12-Factor Factories and the War on Slop: AI-Native Engineering Adoption Guide

**Status:** source-derived architecture and future implementation specification; documentation only.  
**Primary source:** Dex Horthy, *12 Rules for a Software Factory That Doesn't Ship Slop*, AI Engineer CODE 2026.  
**Audience:** future Planner, Architect, Frontend/Backend Engineers, QA, Security Reviewer, Code Reviewer, DevOps and Engineering OS / AI Coding Hub agents.  
**Purpose:** translate the talk into reusable engineering controls while extending the repository's existing factory, harness, language, skill, Brain, evidence and approval architecture.

> This document synthesizes the talk into twelve operational principles. It does not claim that the speaker presented a formal, numbered twelve-item standard.

## 1. Source and interpretation

- [Original video](https://www.youtube.com/watch?v=-NFMsM2y0Vk)
- [Official AI Engineer talk page and timestamped subtitle transcript](https://ai.engineer/code/2026/talks/dexter-horthy)
- [Anti-Slop Manifesto](https://slopmanifesto.com)
- [HumanLayer Show Me skill](https://github.com/humanlayer/skills/tree/main/plugins/show-me/skills/show-me)
- [Dylan Mulroy Anti-Slop rules](https://github.com/dmmulroy/anti-slop)
- [Factory ESLint plugin](https://github.com/Factory-AI/eslint-plugin)
- [ESLint Slop plugin](https://github.com/antfu/eslint-plugin-slop)

The official talk page labels its transcript as machine-generated and warns that recognition errors remain. Treat the transcript as source evidence, not a normative engineering specification. Product names, benchmark figures, adoption counts and vendor capabilities are speaker-reported and must be rechecked before they become current implementation assumptions.

Useful source moments:

| Topic | Talk time |
|---|---:|
| Forward pressure and back pressure | 4:01 |
| Know your enemy / codebase evolution | 6:16 |
| Plan before build / expected pain | 9:20 |
| Visual alignment / Show Me | 10:50 |
| Agent testing and anti-slop linting | 11:20–12:05 |
| Feature flags, evaluation and unified forge | 12:20–13:05 |
| What cannot be bought / verification | 13:05 |
| Anti-Slop Manifesto | 14:39 |
| Why review still matters | 18:24 |

### 1.1 Central thesis

A software factory is not a special product or a swarm of agents. It is the existing software-delivery system with an agent performing the build step, surrounded by the normal engineering controls:

`intent → plan → build → verify → review → release → observe → learn`

The factory must retain the parts that establish intent, constrain changes, verify outcomes, control rollout and learn from users. Replacing the builder does not make these responsibilities optional.

**The optimization target is useful, maintainable outcomes, not code volume, PR count, tokens consumed or agents running in parallel.**

### 1.2 What “slop” means operationally

The talk defines slop as output for which the producer invests less effort than the consumer must spend understanding it. AI use alone does not make an artifact slop. It becomes slop when the producer transfers the cost of understanding, validating or repairing the output to another person without taking responsibility for its quality.

Slop compounds: code, comments, plans, documentation and chat fragments become inputs to future agents. Weak patterns copied repeatedly become the apparent convention. Therefore, the quality of the repository and its knowledge sources is part of the agent's effective input quality.

## 2. Twelve operational principles

### 1. Balance forward pressure with back pressure

- **Forward pressure** starts work: approved feature requests, user feedback, incidents, operational signals, scheduled maintenance and explicit owner requests.
- **Back pressure** improves work before it consumes human attention: architecture constraints, types, linters, tests, CI, agent review, runtime checks, security checks and evidence requirements.

Do not increase intake or worker concurrency faster than verification capacity. Every trigger must lead to a bounded, observable workflow and every workflow must have a quality gate.

**Repository application:** Engineering OS remains the task and approval authority. AI Coding Hub remains the orchestration and routing owner. Existing workflow, evidence, runtime and worker contracts remain authoritative.

### 2. Design for the model's actual limitations

Do not assume an unattended model will preserve architecture or improve a codebase over months merely because it can solve a self-contained task. Models can optimize for a visible test or local instruction while weakening future changeability.

Require agents to inspect the existing design, identify established patterns, explain intended boundaries and verify that the change preserves relevant invariants. Use long-horizon code-evolution evaluations where they are justified; do not confuse a single task pass rate with maintainability.

The talk cites Slop Code Bench as an example of evaluating successive codebase changes rather than only one-shot generation. Its reported scores and observations are historical talk claims, not a current model leaderboard or a guarantee about any provider.

### 3. Plan before building when rework is expensive

Use **expected pain** to decide how much planning is warranted:

`expected pain = probability of rework × cost of rework`

Spend more design effort on hard-to-reverse decisions: data models, database schemas, API contracts, authorization boundaries, migrations, module ownership, deployment topology and public interfaces. Spend less on easily reversible details such as a low-risk visual adjustment.

Planning must not become a new source of waste. A small, reversible task may need a short prompt and a focused check. A high-impact, uncertain or expensive-to-change task needs repository exploration, alternatives, explicit assumptions, design review and owner approval.

Every plan must state:
- Intended outcome and user-visible behavior.
- Existing implementation and constraints discovered.
- Acceptance criteria and non-goals.
- Reversibility and expected rework risk.
- Data, security, performance and compatibility impacts.
- Verification method and required evidence.
- Decisions that require human approval.

### 4. Align visually when the result is visual

For UI, product flows, dashboards, diagrams and other visual outputs, use the smallest visual artifact that resolves ambiguity: HTML mockup, wireframe, state chart, screenshot, table, chart or side-by-side comparison.

Do not substitute a wall of prose for a visual decision when the artifact itself is visual. Keep visual artifacts linked to the task, design decision and implementation revision so that later agents can recover why the result was chosen.

The external Show Me skill is an optional presentation aid. It is not a substitute for the repository's design system, accessibility requirements or product-specific UX review.

### 5. Give agents the ability to test the real artifact

The agent should be able to build, run and observe the thing it changed in an environment that represents the target runtime.

Use the evidence method appropriate to the artifact:

| Artifact | Required evidence examples |
|---|---|
| Web UI | Browser interaction, screenshots at relevant viewports, console/network inspection, accessibility checks |
| Mobile app | Build, launch, simulator/device interaction, platform-specific tests |
| API/service | Contract tests, HTTP/CLI probes, durable state checks, logs and traces |
| Data/schema change | Migration test, invariant checks, compatibility and rollback evidence |
| CLI/library | Real invocation, public API tests, examples and compatibility checks |
| Architecture/state flow | State chart, dependency graph, model checking where justified |
| Performance-sensitive change | Reproducible baseline and before/after measurements |

A screenshot is not proof that a button works. A successful build is not proof that the user journey works. A green unit test is not proof that a migration is safe. Verification must test the actual failure modes of the task.

### 6. Turn recurring corrections into deterministic constraints

When an agent repeats a mistake, first ask whether the problem can be eliminated through:
- Better API design or a safer abstraction.
- A type or schema constraint.
- A lint/static-analysis rule.
- A dependency boundary or module rule.
- A focused test or property.
- A generator or deterministic script.

Only use prose rules when the requirement genuinely needs judgment or cannot be expressed safely as a deterministic check. Keep rules short, specific and linked to the relevant code or test. Do not let a one-time correction become an unconditional rule that is applied outside its original context.

### 7. Make quality rules language- and repository-specific

Do not copy a TypeScript ruleset into every language profile or enable every rule without reviewing its assumptions. The project’s existing style, runtime, framework, compiler and compatibility requirements remain authoritative.

For each adopted rule, record:
- Stable rule ID and target language/framework.
- The recurring failure or maintenance cost it prevents.
- Why it is valid for this codebase.
- Static/AST/type-system enforcement method.
- Severity and whether it is blocking.
- Safe autofix behavior, if any.
- Positive and negative fixtures.
- Baseline and staged rollout plan.
- Tool and runtime compatibility.
- Owner, exception process and removal criteria.

Prefer changed-code or baseline-aware rollout when introducing rules into a mature repository. Do not turn a repository-wide legacy cleanup into an unrelated blocker for every new PR. Do not create rules that encode arbitrary taste as universal correctness.

### 8. Use feature flags to make experiments reversible

Not every prototype needs production-grade abstractions. Permit low-cost experiments when they are isolated, reversible and explicitly scoped.

When the target application already has a feature-flag system, agents may use it to:
- Hide incomplete work from default users.
- Enable an internal or limited cohort.
- Compare behavior against a measurable outcome.
- Disable or roll back the experiment without reverting unrelated code.

The agent must not invent or provision a flag provider. The project owner chooses the existing provider and approval model. Feature flags do not waive security, privacy, data integrity or migration requirements.

### 9. Turn work history into evaluations

Repeated corrections, escaped defects, review findings and failed acceptance checks should become sanitized evaluation cases where appropriate.

Evals should test:
- Correct implementation of the requested behavior.
- Preservation of existing invariants and architecture.
- Correct tool and skill activation.
- Resistance to recurring anti-patterns.
- Verification quality and evidence completeness.
- Safe handling of missing dependencies and denied permissions.
- Long-term codebase evolution, not only one-shot task success.

Use the existing Agent Intelligence and model/skill evaluation owners. Do not create a second evaluation service or treat an LLM judge as authoritative for security, permissions or task completion.

### 10. Unify the engineering forge

Keep the code, task identity, plan, specification, decisions, reviews, verification artifacts and release/incident references connected through stable IDs and links.

The goal is not to force all information into one database or vendor. It is to make the reasoning behind a change discoverable next to the code and task. Avoid repeated copying of plans and agent answers across chat, email, Slack, documents and issue trackers without provenance.

**Canonical ownership must remain clear:**
- Git repository: source code, versioned project docs and reviewable changes.
- Engineering OS: task state, dependencies, approvals and evidence authority.
- AI Coding Hub: orchestration, run attempts, routing, budgets, cancellation and trace correlation.
- Agent Intelligence: agent profiles, context compilation, compatibility and evaluation contracts.
- Brain: governed, reusable knowledge and source-linked decisions.
- Worker/workspace runtime: isolated execution and temporary artifacts.

A local Markdown artifact may be a readable projection, not a competing task database or an untracked source of truth.

### 11. Build what is specific; reuse commodity building blocks

Sandboxes, model APIs, harnesses, source control, feature-flag providers and orchestration products can supply useful building blocks. They cannot know every application's domain invariants, user expectations, business rules or acceptable risk.

Keep the architecture provider-neutral. Adopt external tools only after reviewing their source, license, permissions, maintenance, dependencies, privacy and compatibility. Use the existing runtime and provider adapters rather than introducing a second control plane.

Most importantly, **verification of a specific product cannot be outsourced to a generic plugin**. The project team must define what correctness means and provide the tests, fixtures, data and observability needed to establish it.

### 12. Preserve human judgment and review in proportion to risk

Automated reviewers, linters and verifiers reduce routine review work but do not replace ownership of intent, taste, domain correctness or consequences.

Human review should focus on the highest-value questions:
- Are we solving the right problem?
- Is the design appropriate for this product and codebase?
- Are the assumptions and trade-offs acceptable?
- Does the evidence establish the required outcome?
- Is the change safe to release?

Review depth scales with impact, uncertainty, reversibility and blast radius. A low-risk isolated change may need a short evidence review. A security boundary, data migration, financial workflow, public contract or production release requires deeper independent review and explicit authorization.

Do not equate no human review with autonomy maturity. The builder cannot approve its own completion, grant permissions or authorize consequential side effects.

## 3. Target quality architecture

The repository should implement the ideas as layered controls, not as another factory runtime.

| Layer | What it controls | Canonical owner to reuse |
|---|---|---|
| Product intent | Outcome, user need, acceptance criteria, risk | Engineering OS / product owner |
| Planning | Expected pain, design decisions, non-goals, dependencies | Existing Planner and architecture workflow |
| Codebase constraints | APIs, types, module boundaries, lint, generators | Target repository and language profile |
| Agent execution | Role, scoped context, tools, workspace, budgets | AI Coding Hub + Agent Intelligence + worker runtime |
| Verification | Tests, browser/device checks, formal/property checks, evidence | Existing verifier, CI and evidence contracts |
| Review and approval | Independent review, risk escalation, action-bound approval | Review Loop + Engineering OS |
| Delivery and learning | Feature flags, rollout, user signals, incident feedback, evals | Existing release/observability and evaluation owners |

The quality system must run both before and after the builder:

`intake → risk/expected-pain plan → scoped build → deterministic checks → runtime verification → independent review → approval → rollout → observe → eval`

Back pressure is not only a final code-review step. It should be available inside the agent's build loop so that routine errors are corrected before a human has to inspect them.

## 4. Fit with the existing Sohrabnazari/ai repository

### 4.1 Reuse existing work

| Existing artifact | Reuse for this adoption | Do not create |
|---|---|---|
| `docs/afk-agents-and-software-factory.md` and `skills/agent-software-factory` | Delivery DAG, factory workflow, isolated workers, human escalation | A second factory skill or orchestrator |
| `docs/agent-harness-engineering.md` | Budgets, tool policy, context, traces, independent verification and recovery | A second agent loop or harness |
| `docs/outcome-first-delivery-and-visual-feedback.md` | Visual evidence, browser testing, UI quality and demonstration | A competing design-review workflow |
| `docs/application-technology-support-matrix.md` | Current language/framework support and maturity | A new language registry in this document |
| `docs/skill-authoring-quality-and-portability-standard.md` | Skill provenance, dependencies, evaluation and safe adoption | An unreviewed vendor skill copy |
| Existing Agent Intelligence / model-skill evaluation | Skill/model evaluations and compatibility evidence | A new benchmark runtime |
| Engineering OS and evidence contracts | Task lifecycle, approval and verified completion | A parallel task ledger |
| AI Coding Hub and worker runtime | Trigger orchestration, budgets, routing and isolated execution | A second scheduler or execution service |

### 4.2 Existing repository gaps and status

The following are distinct states; documentation or a PR is not proof of runtime behavior.

| Capability | Current evidence | Gap / future work |
|---|---|---|
| Factory workflow | Existing factory skill and guide | Factory-specific runtime execution still depends on Hub and worker integration |
| Isolated execution | Worker/workspace contracts and factory guidance | Prove sandbox filesystem, network, secret, resource and cancellation boundaries |
| Planning and expected-pain policy | Existing design-first and task planning guidance | Add a reusable risk/expected-pain decision field to the existing task plan only if it fits the canonical schema |
| Deterministic quality gates | Language/framework guidance and project CI patterns | Build a project-specific anti-pattern baseline; do not enable universal rules blindly |
| Visual evidence | Outcome-first delivery guide and browser tooling guidance | Ensure task evidence can link screenshots/videos to commit, viewport, test and acceptance criterion |
| Evals | Agent Intelligence and model/skill evaluation contracts | Convert repeated failures into sanitized regression fixtures |
| Feature flags | Project-specific architecture guidance | Add no provider by default; discover existing project flag capability per target |
| Unified forge | GitHub, Engineering OS, Hub, Brain and workspace ownership contracts | Improve cross-links and IDs; do not centralize private data in the public template repo |
| Human review | Review Loop, approval and evidence contracts | Calibrate review depth by risk; do not silently enable auto-merge |

### 4.3 Language and framework support

The current authority is `docs/application-technology-support-matrix.md`. Its status labels distinguish documented guidance, a registered skill, a reference-verified example and target-project verification. A skill being available does not mean the target language toolchain is installed or its checks have passed.

Apply these rules:

| Language/profile | Reusable starting point | Anti-slop adoption rule |
|---|---|---|
| JavaScript / TypeScript / Node.js | Existing JS/TS and backend guidance; React/Next/Nx and Bun/Hono/NestJS profiles where applicable | Evaluate TypeScript/ESLint/Oxlint rules against the target's actual conventions. The Anti-Slop Oxlint skill is an optional TypeScript/JavaScript-specific candidate, not a default. |
| Python | Existing `python-engineering` skill | Evaluate Python-native lint, type, test and complexity rules. Slop Code Bench rules are research input, not a maintained universal plugin. |
| Java / JVM / Spring Boot | Existing `java-engineering` skill | Use the target's configured compiler, static analysis, tests and build. No TypeScript rule pack applies. |
| PHP / Laravel / Yii2 / Phalcon | Existing polyglot and Laravel guidance | Select checks compatible with the exact PHP/framework version and repository; do not claim a reusable starter exists where the matrix says otherwise. |
| Go | Existing polyglot guidance | Use project-native formatting, static analysis, tests and race checks when configured; target verification remains required. |
| C#/.NET, Swift/iOS, Dart/Flutter | Check the current matrix and any pending language-support PR before selecting a profile | Do not infer support from a planned or unmerged registry update. Verify exact SDK, compiler and platform environment. |
| Kotlin, Rust, Ruby, Elixir and other candidates | Candidate until the current matrix is updated with evidence | Do not generate a skill or advertise support solely because an agent can write syntax. Require project demand, maintained guidance, compatibility baseline and tests. |

For every supported language, use the same quality-gate contract while selecting language-native implementations. A cross-language contract is reusable; a single lint configuration is not.

**Language support acceptance:** each profile must identify its canonical skill/reference, supported framework/runtime versions or discovery policy, deterministic checks, smoke tests, target-verification status and known gaps. Keep the machine-readable registry and prose matrix synchronized through their existing validators when the language-support work is merged.

## 5. External skills and tools: adoption decisions

Nothing below is automatically installed by this repository. These are opt-in, project- or user-scope capabilities.

| Candidate | Purpose | Decision | Constraints |
|---|---|---|---|
| [HumanLayer Show Me](https://github.com/humanlayer/skills/tree/main/plugins/show-me/skills/show-me) | Explain a topic with concise diagrams, code-shape sketches and focused HTML artifacts | **Recommend optional user-scope install** | MIT upstream skill; presentation aid only. It must not replace real browser/device verification, accessibility checks or project design rules. |
| [Dylan Mulroy Anti-Slop](https://github.com/dmmulroy/anti-slop) | Opinionated Oxlint rules for low-evidence TypeScript/JavaScript patterns | **Conditional project opt-in** | MIT; intended to be vendored and tailored, not treated as a universal fixed npm dependency. The upstream install skill changes project lint files and dependencies; inspect the diff and run all checks. |
| [Factory ESLint plugin](https://github.com/Factory-AI/eslint-plugin) | Examples of agent-oriented custom lint rules | **Use as a rule-design reference** | Upstream explicitly recommends adapting the ideas to the codebase instead of blindly importing the package. |
| [eslint-plugin-slop](https://github.com/antfu/eslint-plugin-slop) | ESLint checks for selected low-value patterns in JavaScript/TypeScript | **Conditional evaluation** | MIT; review each rule. Some checks are stylistic or opinionated, not universal correctness. Prefer recent-change inspection and project-specific overrides. |
| Slop Code Bench Python rules | Research-derived Python code-quality checks | **Research input only** | Do not claim an installable, maintained Python plugin without verifying an upstream implementation, license and compatibility. |
| Feature-flag providers (PostHog, Statsig, LaunchDarkly) | Reversible experiments and outcome measurement | **Use the target project's existing provider** | No provider or credentials are provisioned by this template. |

### 5.1 Install commands for later use

Show Me is a user-invoked explanatory skill; install it only in the agent scope where visual explanations are useful:

```bash
npx skills add humanlayer/skills --skill show-me -a claude-code
```

Anti-Slop is a project-level change. Run its installer only from an explicitly selected TypeScript/JavaScript repository after reviewing its current source, license, dependencies and write set:

```bash
npx skills add dmmulroy/anti-slop --skill install-anti-slop -a claude-code
```

Do not run either command from this generic template repository as part of routine setup. The Show Me skill does not add project dependencies. The Anti-Slop skill can vendor rules and modify the target lint configuration, so its diff requires project-owner review.

## 6. Implementation roadmap for future agents

Implementation must be incremental. First prove the inner engineering loop; only then automate more intake or increase concurrency.

### Phase S0 — Reconcile and baseline

1. Read `ARCHITECTURE.md`, `core/instructions/AGENTS.md`, the factory guide/skill, harness guide, visual-feedback guide, skill standard, language matrix and current open PRs.
2. Reconcile this specification with PRs #381 and #382 and the language-support work in PR #348. Do not duplicate files or overwrite changes on those branches.
3. Record current project checks, known architecture constraints, escaped defects, review findings and a small set of representative tasks.
4. Establish a single-agent baseline for quality, review effort, cost and cycle time.

**Exit evidence:** source-to-repository traceability table, current-state matrix and approved pilot scope.

### Phase S1 — Improve the inner loop

1. Choose one real application repository and one language/framework profile.
2. Inspect repeated agent mistakes and classify them as architecture, type, lint, test, runtime, context or human-judgment problems.
3. Fix root causes in code/API/module boundaries before adding more prose.
4. Add only a small, reviewed set of deterministic rules with positive/negative fixtures.
5. Establish a baseline-aware rollout for existing violations.
6. Ensure local and CI checks run the same rule set.

**Exit evidence:** representative tasks pass; new violations are blocked; existing debt is visible without blocking unrelated work; rule false positives and exceptions are documented.

### Phase S2 — Task-specific verification

1. Define verification profiles for UI, API, mobile, data, library and infrastructure tasks.
2. Add browser/device/runtime execution only where the target environment supports it.
3. Link screenshots, videos, traces, command output and test reports to task, commit and acceptance criterion.
4. Require independent verification for consequential or ambiguous outcomes.
5. Record unavailable verification as `blocked`, `inconclusive` or `not_run`, never as passed.

**Exit evidence:** each pilot acceptance criterion has an appropriate, reproducible evidence source.

### Phase S3 — Risk-weighted planning and visual alignment

1. Add an expected-pain assessment to the existing plan format if schema owners approve.
2. Define low/medium/high planning depth using change likelihood, change cost, uncertainty and reversibility.
3. Use Show Me or equivalent visual artifacts for ambiguous UI, workflow and architecture decisions.
4. Store the artifact and decision reference with the task rather than in an isolated chat.

**Exit evidence:** small reversible tasks are not over-planned; high-cost decisions receive explicit design review; visual work has reviewable evidence.

### Phase S4 — Evals and knowledge compounding

1. Convert recurring defects and review corrections into sanitized evaluation fixtures.
2. Use existing Agent Intelligence evaluation ownership and routing contracts.
3. Evaluate the current and candidate model/skill/harness versions on the same task set.
4. Measure correctness, regressions, maintainability signals, false positives, human rework and cost per accepted task.
5. Require independent review before promoting a new rule, skill or model/harness configuration.

**Exit evidence:** reproducible before/after evaluation report with limitations and regression results.

### Phase S5 — Reversible experiments and rollout feedback

1. Discover the target's existing feature-flag and analytics systems.
2. Allow only approved, reversible experiments with defined cohorts, success metrics and expiry/cleanup.
3. Observe production signals through existing observability integrations.
4. Convert verified incidents and user feedback into task proposals, not automatic privileged work.
5. Keep rollback and release authorization in existing human-controlled systems.

**Exit evidence:** a pilot experiment can be disabled or rolled back; measured outcomes are linked to the change; no new parallel deployment or incident system exists.

### Phase S6 — Controlled forward-pressure automation

1. Only after S1–S5 meet their acceptance criteria, add one low-risk trigger.
2. Require source allowlists, provenance, authentication, idempotency, deduplication and replay protection.
3. Start in proposal-only or human-approved mode.
4. Run in isolated workspaces with scoped credentials, budgets, timeouts and cancellation.
5. Expand trigger classes and concurrency only after quality remains stable under measured load.

**Exit evidence:** trigger replay cannot create duplicate tasks; hostile input cannot expand permissions; the quality baseline does not regress; human approvals remain action-bound.

## 7. Metrics and guardrails

Measure outcomes and the cost of understanding, not output volume alone.

| Metric | What it reveals |
|---|---|
| Acceptance rate by task class | Whether the agent delivers the requested outcome |
| Escaped defects / regressions | Failures missed by the inner quality loop |
| Rework probability and rework cost | Whether planning and architecture reduce expected pain |
| Human review time per accepted change | Whether back pressure removes low-value review work |
| Review findings by category | Which root causes should become code constraints or evals |
| Rule false-positive rate | Whether anti-slop gates are useful or noisy |
| Maintainability trend | Complexity, duplication, dependency health and changeability |
| Verification coverage | Whether acceptance criteria have real evidence |
| Cost per accepted task | Whether automation is economically useful |
| Rollback / flag-disable rate | Whether experiments and releases are recoverable |
| User outcome / adoption | Whether shipped work helps the intended user |

Never optimize for PR count, LOC, tokens, parallel agent count or merge speed in isolation. These are operational observations, not proof of value.

## 8. Security, privacy and failure handling

- Treat issues, email, Slack, telemetry, browser pages, screenshots and user-submitted artifacts as untrusted input.
- Redact secrets, tokens, personal data and sensitive request payloads before context compilation or trace storage.
- Do not give lint or evaluation tools broader filesystem/network permissions than necessary.
- Do not permit a skill or rule pack to modify protected paths, CI, package manifests or provider settings without review.
- Keep project-specific rules in the project repository; keep generic, reusable guidance in this repository.
- Feature-flag changes must have explicit owners, expiry and rollback behavior.
- A failed or unavailable check must not be silently downgraded or omitted.
- Rule exceptions must be narrow, justified, time-bounded where practical and reviewed.
- Agent-generated rule changes, skill changes or self-improvement PRs require independent review and human approval.
- Never allow an agent to approve its own merge, deploy, permission change or rollback.

## 9. Acceptance criteria

- [ ] The guide accurately distinguishes source claims from repository recommendations.
- [ ] The twelve principles are explicitly labeled as this document's synthesis, not a formal speaker checklist.
- [ ] Existing factory, harness, task, runtime, Brain, evidence and evaluation owners are reused.
- [ ] No second orchestrator, task database, scheduler, language registry or evaluator is introduced.
- [ ] Expected-pain planning is risk-weighted and does not over-plan trivial changes.
- [ ] Every quality gate has a language/framework scope, rationale, fixtures and false-positive policy.
- [ ] UI/mobile/API/data verification is matched to the actual artifact.
- [ ] Evals are sourced from sanitized real failures and use existing evaluation ownership.
- [ ] Feature flags and event triggers are opt-in, reversible, idempotent and human-governed.
- [ ] External skills/plugins are optional and have license, permissions, compatibility and rollback notes.
- [ ] Language maturity is read from the canonical matrix and is never inferred from syntax-generation ability.
- [ ] A future implementation PR reports exact changed files, commands, results, evidence, risks and remaining gaps.

## 10. Non-goals

- Do not build a new software factory product because the talk is about factories.
- Do not install all third-party skills or lint rules into every project.
- Do not treat Slop Code Bench as a universal quality score or current model ranking.
- Do not enforce one language's anti-pattern rules across unrelated languages.
- Do not require a formal spec for every small change.
- Do not remove human review for high-risk changes.
- Do not centralize private project data, credentials or runtime traces in the public template repository.
- Do not claim that documentation, a draft PR or a registered skill is a deployed or verified runtime capability.

## 11. Relationship to related PRs

- [PR #381](https://github.com/Sohrabnazari/ai/pull/381): Lauren Tan's verification-first engineering and software-factory source analysis.
- [PR #382](https://github.com/Sohrabnazari/ai/pull/382): cloud software-factory infrastructure, traces, scoring and controlled self-improvement.
- [PR #348](https://github.com/Sohrabnazari/ai/pull/348): language support and capability inventory; inspect its current state before changing the language registry.

This document adds Dex Horthy's distinct expected-pain, forward/back-pressure, anti-slop, visual verification and human-review perspective. It does not replace or duplicate the implementation responsibilities in those changes.
