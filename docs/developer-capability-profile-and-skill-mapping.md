# Developer Capability Profile and Stack Coverage

**Status:** proposed reusable capability contract; documentation-only  
**Snapshot:** 2026-12-03  
**Audience:** engineering owner, architecture advisor, coordinator, implementation agents, skill authors and reviewers

## 1. Purpose

Turn the engineering profile discussed in the December 2026 developer-assessment conversation into reusable, project-adaptable guidance for AI coding agents.

The profile describes a product-minded software engineer with a frontend engineering specialization, full-stack implementation experience, growing architecture responsibilities, and an interest in AI-native engineering workflows. It is not a résumé, a certification, a fixed job title, or a claim that every listed technology has equal proficiency.

The purpose is to help a future agent:

- understand the engineering domains and technology families relevant to a task;
- select existing skills and specialists before proposing new ones;
- identify genuine coverage gaps in the reusable template;
- adapt to the target repository's actual stack rather than blindly imposing this profile;
- plan work at the correct architectural level;
- verify implementation with repository-native tools and evidence.

This document is an implementation handoff. It does not install skills, add runtime capabilities, or assert that every listed technology has been tested.

## 2. Profile summary

The best concise description is:

> Product-minded software engineer with a frontend specialization, full-stack delivery experience, strong interest in reusable architecture and developer productivity, and an emerging AI-native engineering practice.

Avoid describing the profile as an established Software Architect, Staff Engineer, DevOps specialist, or expert in every backend technology. Those are possible development directions, not demonstrated facts from this conversation.

### Working strengths evidenced by the discussions

- React and TypeScript application engineering.
- Component reuse, shared libraries, design systems and monorepo organization.
- Frontend performance and maintainability.
- API integration, data validation and client-side state/server-state management.
- Backend API and application development across Node.js and PHP ecosystems.
- Practical relational database and cache use.
- Refactoring, codebase exploration and developer workflow automation.
- Design-first problem solving, documentation and AI-assisted implementation.

### Growth areas, not proficiency claims

- Distributed systems internals and failure semantics.
- Cloud platform operations and infrastructure as code.
- Production observability, reliability and incident response.
- Large-scale system design and technical leadership.
- Deeper backend specialization and independent operational ownership.

Agents must treat these as learning/development topics unless a target repository or task supplies stronger evidence.

## 3. Profile-to-technology mapping

The detailed language/framework vocabulary and evidence-based project discovery procedure belong to the shared [Technology and Language Capability Catalog](frontend-engineering/technology-capability-catalog.md) and its [technology-stack-discovery skill](../skills/technology-stack-discovery/SKILL.md), introduced by stacked PR #201.

This document intentionally does not reproduce that catalog. It describes the developer profile and the task capabilities that should be selected from the catalog.

| Profile area | Relevant technology families | Existing or intended skill mapping |
|---|---|---|
| Frontend specialization | React, Next.js, TypeScript, JavaScript, HTML/CSS | Reuse `react-frontend-engineering`, frontend pack and frontend workflow; validate Next.js depth against the actual skill content |
| Frontend platform | Nx, monorepos, shared libraries, build systems | Reuse frontend pack and project-specific Nx guidance; do not hard-code Nx into generic rules |
| UI engineering | Tailwind CSS, Ant Design, MUI, Mantine, accessibility, design systems | Reuse React skill and frontend quality standards; add framework/library references only when they add actionable guidance |
| Client data and forms | TanStack Query, Axios, Zod, form and validation libraries | Reuse frontend engineering guidance; verify current package versions and project conventions |
| Backend TypeScript | Node.js, TypeScript, NestJS, Hono, Express fundamentals, REST APIs, authentication, RBAC, queues | Reuse `backend-stack-engineering`, the Production Engineering NestJS guide, `hono-bun-microservices`, and `nestjs-bullmq-background-processing` where registered; Express remains a framework option, not a reason for another broad skill |
| Backend PHP | PHP 8.x, Laravel, Yii2/Phalcon legacy maintenance, REST APIs, migrations, queues, authorization | Reuse `polyglot-application-engineering` and `laravel-database-performance`; add a dedicated Laravel skill only if a concrete workflow gap remains after inspecting current references |
| Data engineering | PostgreSQL, MySQL, Redis, SQL, migrations, transactions, caching | Reuse backend/database architecture guidance; add focused database capability only if existing materials are insufficient |
| Testing and quality | Jest, React Testing Library, Playwright, Selenium, linting, type checking | Reuse review-loop and supervised verification workflows; select checks from the target repository |
| Production engineering | Linux, Docker, CI/CD, release readiness, monitoring | Reuse the production-engineering pack and release-readiness skills; do not create a parallel DevOps team |
| Architecture and productivity | Modular design, monorepos, API boundaries, refactoring, performance, security | Reuse architecture-learning-lab, design-first playbook, shared engineering standards and Agent Intelligence |
| AI-native engineering | Agent roles, skills, worktrees, orchestration, context, independent verification | Reuse Agent Intelligence, multi-agent orchestration, review-loop and provider-neutral contracts |

A technology appearing in this table does not mean it is installed, adopted, tested, or production-verified. PR #201's evidence model and target-repository discovery procedure are authoritative for those states.

## 4. Existing repository capabilities to reuse

The audit of `main` and the technology-discovery work in PR #201 found an established distribution architecture and a broad skills catalog. The implementation agent must inspect the current versions rather than recreating these assets.

| Existing capability | Canonical location | Reuse guidance |
|---|---|---|
| Shared agent rules | `core/instructions/AGENTS.md` and `core/instructions/*.md` | Keep engineering standards provider-neutral |
| Frontend pack | `packs/frontend/` | Reuse project setup and frontend workflow projection |
| React engineering skill | `skills/react-frontend-engineering/` | First choice for React-specific tasks |
| Frontend workflow skill | `skills/frontend-workflow/` | Ticket decomposition, worktrees, implementation and review |
| Review loop | `packs/review-loop/`, `skills/review-loop/` | Reuse verification and evidence gates |
| Architecture learning lab | `packs/architecture-learning-lab/`, `skills/architecture-learning-lab/` | Use for guided architecture exploration, not production authority |
| Agent Intelligence | `packs/agent-intelligence/`, `docs/agent-intelligence-architecture.md` | Role, capability, context and provider-compatibility ownership |
| Agent orchestration | `packs/multi-agent-orchestration/` and related contracts | Reuse bounded specialist delegation |
| Skill registry | `registry/skills.json` | Update only when a genuinely new distributable skill is accepted |
| Pack registry | `registry/packs.json` | Register installable packs only after manifest/schema/tests exist |

The shared instructions currently define general engineering, coding, security, testing and Git standards. They are not a substitute for technology-specific skills.

## 5. Coverage assessment and gaps

### Covered or partially covered

- **React / frontend:** an existing React skill and frontend pack provide a clear base. Confirm the actual skill content covers React version-aware patterns, Next.js App Router, TypeScript, accessibility, performance and testing before claiming complete coverage.
- **Nx / monorepos:** the frontend template has Nx-aware workflow guidance. It should remain repository-detected rather than hard-coded into generic core rules.
- **Review and testing:** the review-loop, supervised testing/review workflows and evidence contracts already cover the lifecycle. Extend them rather than creating another reviewer or verifier.
- **Architecture:** the architecture learning lab and Agent Intelligence architecture cover general design reasoning. Technology-specific architecture playbooks should be separate, optional skills only where they add actionable value.
- **AI orchestration:** existing agent, provider, context, workflow and evaluation contracts cover the platform-level problem. Do not create a second agent registry or orchestration runtime.

### Current coverage and remaining gaps

The merged repository now has a stronger baseline than the original profile audit. Re-check the current `main` branch and open PRs before acting; the following is a routing summary, not a runtime certification.

1. **Backend TypeScript:** use `backend-stack-engineering` for TypeScript/JavaScript service design and the Production Engineering NestJS guide for Nest-specific architecture. Use `hono-bun-microservices` for Hono/Bun runtime and service concerns, and the BullMQ skill for queue processing. Do not create another general Node backend skill. Express fundamentals are covered as a framework option; add deeper Express guidance only when a real project exposes a gap.
2. **PHP / Laravel:** `polyglot-application-engineering` provides broad PHP/Laravel implementation guidance and `laravel-database-performance` covers a focused database-performance workflow. A dedicated Laravel application skill remains a possible future specialization, not an assumed requirement.
3. **Database engineering:** reuse PostgreSQL/MySQL/Redis references and existing transaction, migration, queue and performance guidance. A new database skill is justified only if these concerns cannot be maintained coherently in the current owners.
4. **Frontend depth:** verify React 19-era behavior, Next.js App Router and server/client boundaries, Nx boundaries/caching, TanStack Query cache/select/invalidation patterns, forms/validation, accessibility, Core Web Vitals and security against the actual installed versions.
5. **Quality and operations:** reuse Jest/RTL/Playwright/Selenium as detected, performance/load-testing guidance, Docker/Linux/CI and Production Engineering roles. Do not standardize by migrating a working project to a different test tool.
6. **System design and leadership:** strengthen requirements decomposition, modular monolith design, API/data contracts, ADRs, estimation, code review, mentoring, incident ownership and production reliability through the existing Architecture Learning Lab and Production Engineering capabilities.

A missing keyword is not a confirmed gap. A gap requires an actionable workflow that is absent from the current skills, guides, tests and open PRs.

A gap is confirmed only after inspecting existing skill contents, manifests, references, registry entries, tests and relevant open/closed PRs. A missing technology keyword alone is not sufficient reason to create a skill.

## 6. Recommended reusable skill architecture

Do not create one giant "full-stack" skill containing every language and framework, and do not create one permanent agent per language. Prefer a small number of focused, composable capabilities with progressive loading.

- **Frontend engineering:** keep `react-frontend-engineering` and the frontend pack as the primary owners; extend only for verified gaps in Next.js, Nx, data fetching, accessibility, performance or testing.
- **Backend TypeScript:** reuse `backend-stack-engineering`, the NestJS guide, `hono-bun-microservices` and the BullMQ specialist skill by task. Keep NestJS, Hono and Express as selectable framework profiles, not a forced multi-framework runtime.
- **PHP / Laravel:** reuse the polyglot skill and Laravel database-performance skill. A separate Laravel skill requires a demonstrated, maintainable workflow gap.
- **Data and messaging:** keep database, transaction, concurrency, Redis and broker guidance attached to the relevant backend or specialist capability; share language-neutral contracts and fixtures across implementations.
- **Production engineering:** reuse the registered Production Engineering pack and its roles; keep infrastructure actions approval-gated.
- **Architecture learning:** extend the existing lab with scenario-based exercises rather than creating another architecture advisor.

Current follow-up work to inspect before further edits includes PR #244 (backend skill composition/runtime compatibility), PR #245 (future technology-and-skill capability resolver), PR #246 (technology coverage audit) and PR #248 (application-platform composition). These are open proposals at this snapshot, not merged capabilities.

Each skill should define:

- Trigger conditions and explicit non-goals.
- Supported technology versions and how to detect them.
- Required repository discovery steps.
- Preferred implementation patterns and anti-patterns.
- Security and data-handling constraints.
- Testing and verification commands, discovered from the target repository.
- Expected deliverables and evidence format.
- Links to authoritative references and a review/update policy.

Skills teach bounded workflows; they do not claim that an agent has runtime access to a language toolchain, database, cloud account or deployment environment.

## Role progression and practical learning path

This is a reusable development pathway for a frontend-specialist engineer who wants broader software-engineering ownership. It is guidance for planning and evidence collection, not a job-title promise or a proficiency certification.

| Stage | Target role family | Capability emphasis | Evidence expected before claiming readiness |
|---|---|---|---|
| 1 | Senior Frontend Engineer | React, TypeScript, Next.js, Nx, browser fundamentals, API integration, accessibility, performance, testing | Own complex features end to end; explain rendering/data boundaries; improve measurable performance or maintainability; maintain reliable tests |
| 2 | Lead Frontend Developer / Frontend Tech Lead | Frontend architecture, shared libraries/design systems, standards, code review, mentoring, estimation, cross-team API contracts | Lead a bounded frontend initiative; document decisions; review/mentor; coordinate delivery without assuming a large people-management remit |
| 3 | Frontend-led Full-Stack / Senior Software Engineer | Independently deliver APIs, business rules, persistence, auth/RBAC, queues, observability and deployment | Ship a tested vertical slice spanning UI, API, database and deployment; demonstrate transaction and failure semantics |
| 4 | Software Tech Lead | Cross-stack architecture, system design, technical roadmap, risk/estimation, reliability, security, production ownership and team enablement | Own a system-level outcome across teams/services; make and document trade-offs; guide delivery and verify production outcomes |

### Recommended stack investment for this pathway

- **Keep frontend as the deepest specialization:** React, TypeScript, Next.js App Router, Nx, TanStack Query, forms/validation, component architecture, accessibility, performance and Playwright/RTL.
- **Use NestJS as the primary new backend learning/portfolio framework:** Node.js runtime, modules/DI, DTO validation, guards, PostgreSQL, migrations, auth/RBAC, tests, Redis and queues. Learn HTTP and Express middleware fundamentals first; do not split equal study time across Express, NestJS and Hono.
- **Keep PHP/Laravel as a complementary strength:** modern PHP, Eloquent, policies, migrations, transactions, queues and feature tests. Revisit Yii2/Phalcon only for an actual legacy target.
- **Build database and reliability depth:** PostgreSQL first, retain MySQL competence, then Redis and RabbitMQ/BullMQ as justified. Prioritize SQL/indexes, transaction isolation, idempotency, concurrency, retries and recovery over collecting broker/framework names.
- **Learn production fundamentals before platform complexity:** Docker/Compose, Linux, Nginx, CI/CD, logs/metrics/traces, health checks, backups and rollback. Kubernetes and Terraform are later, project-driven topics.
- **Treat Go, Python, Java/Spring and C#/.NET as conditional options:** learn them when a target role or project justifies the investment; do not switch the primary specialization merely because they appear in advertisements.

### Portfolio evidence for full-stack progression

A reusable enterprise operations or financial-workflow application is a suitable proving ground:

1. React/Next.js frontend with role-aware workflows, accessible forms, searchable tables and clear server/client data boundaries.
2. NestJS API with OpenAPI, validation, authentication and authorization.
3. PostgreSQL schema, migrations, constraints, indexes and auditable history.
4. A critical mutation protected by a database transaction, idempotency key and concurrency-safe balance/state validation.
5. Background work through Redis/BullMQ or RabbitMQ only where asynchronous delivery is justified; include retry and duplicate-delivery tests.
6. Docker Compose, CI, structured logs, health/readiness checks and a documented rollback approach.
7. Unit, integration, API-contract and end-to-end tests, including failure and concurrent-request scenarios.

A Laravel implementation of one bounded module can demonstrate cross-framework transfer, but do not build two complete systems merely to list two frameworks.

### AI-native benefit and agent handoff

The profile should help the coordinator choose a task-relevant skill set, not install every skill or broadcast the full profile to every worker. For each task, the planner should emit:

- target role/capability being exercised and the specific task outcome;
- detected project stack and evidence (manifest, lockfile, source, CI, tests);
- selected skills with registry versions and why each is relevant;
- missing tools or unsupported framework/runtime combinations;
- bounded agent roles, dependencies and non-overlapping `owner_files`;
- acceptance criteria, project-native commands and expected evidence;
- risks, approvals, fallback options and rollback requirements.

The verifier must report observed commands, versions, exit codes and artifacts. A skill being registered or installed is not proof that the agent can execute the toolchain or deliver a correct implementation.

## 7. Agent use of the profile

The profile is advisory metadata for task planning, not an authorization policy or a substitute for repository discovery.

| Agent role | How to use the profile | Required boundary |
|---|---|---|
| Architecture advisor | Identify relevant domain constraints, compare options and expose unknowns | Read-only; human approves consequential design decisions |
| Coordinator / planner | Select skill references and split work by bounded ownership | No overlapping write scopes; dependencies explicit |
| Frontend engineer | Apply frontend/React/Next.js capability when detected | Edit assigned files only |
| Backend engineer | Select Node/Nest/Hono or PHP/Laravel based on repository evidence | Do not introduce another runtime or service without approval |
| Data engineer | Review schema, migrations, query/index and cache implications | Destructive or production data changes require approval |
| DevOps / production engineer | Inspect Docker, CI, deployment and observability setup | No production action without explicit approval |
| QA / verifier | Choose the smallest meaningful test layers and run project commands | Read-only verification; record actual exit codes |
| Security reviewer | Review auth, RBAC, secrets, dependencies, input validation and boundaries | Independent read-only review |
| Documentation engineer | Keep architecture and operational docs aligned with implementation | Do not describe planned work as implemented |

The coordinator should pass only task-relevant profile fragments to workers. Do not broadcast the entire profile or personal career context to every agent.

## 8. Task lifecycle and acceptance requirements

Use the repository's canonical Engineering OS and review-loop state machine. The following is a task-level checklist, not a new workflow engine.

### Understand and inspect

- Identify the requested outcome and affected user/system behavior.
- Inspect repository instructions, structure, manifests, versions, architecture, tests and CI.
- Find the relevant existing skill, pack, contract and prior implementation.
- Check open and closed PRs/issues before proposing repository changes.
- Record unknowns and conflicts.

### Design and plan

- Describe the current and desired state.
- Select only the technology skills justified by repository evidence.
- Define interfaces, data changes, failure modes, security and compatibility risks.
- Split independent tasks with non-overlapping file ownership.
- Define acceptance criteria and verification commands before implementation.
- Obtain human approval for consequential architecture or data changes.

### Implement and verify

- Use established patterns and small changes.
- Add or update tests at appropriate layers.
- Run formatting, lint, type checks, tests, build and security checks that the repository supports.
- Have an independent reviewer inspect the diff.
- Record exact commands, exit codes, test scope, failures and skipped checks.
- Never infer a passing result from code inspection alone.

### Submit and report

- Use a unique feature branch and focused commits.
- Open a PR only after repository audit and successful applicable validation.
- Do not push to protected/default branches, merge, deploy or perform destructive operations without authorization.
- Report changed paths, branch, commit SHA, PR URL, validation evidence, limitations and rollback notes.

## 9. Implementation phases for a future agent

This document does not authorize broad skill creation. The future implementation agent should proceed incrementally.

| Phase | Work | Exit criteria |
|---|---|---|
| C0 — Coverage inventory | Inspect every relevant skill, pack, manifest, registry, reference, test, issue and PR | Evidence-backed matrix of existing, partial, missing and unverified coverage |
| C1 — Frontend coverage | Audit React skill and frontend pack for TypeScript, Next.js, Nx, UI systems, data fetching, accessibility and performance | Gaps are documented; existing assets extended rather than duplicated |
| C2 — Backend coverage | Audit NestJS, Hono, Node.js and Laravel/PHP material | Decision on shared vs separate skills justified by workflows and tests |
| C3 — Data layer coverage | Audit PostgreSQL, MySQL, Redis, migrations, transactions and caching | Database guidance has clear ownership and project-detection rules |
| C4 — Quality and operations | Audit testing, Docker, Linux, CI/CD, release and production-engineering guidance | Existing QA/production packs reused; missing operational workflows specified |
| C5 — Agent capability integration | Determine whether the Agent Intelligence profile schema needs a stack-capability reference | Provider-neutral schema changes only if the current schema cannot express the requirement |
| C6 — Validation and distribution | Add fixtures, validators, installer/skill-registry updates and documentation navigation as needed | Skills install correctly; manifests and registries validate; target-project dry run is safe |

C0 is mandatory before C1–C6. A phase may conclude that no change is needed.

## 10. Dependencies, risks and safeguards

### Dependencies

- Existing shared engineering instructions and pack/skill schemas.
- Current React/frontend and architecture-learning skills.
- Agent Intelligence profile and compatibility contracts.
- Review-loop, evidence and evaluation infrastructure.
- Repository CI and skill installation validation.

### Risks

- Duplicating existing skills under different names.
- Treating a technology list as proof of proficiency or installed capability.
- Hard-coding one developer's preferred stack into generic project instructions.
- Overloading context with irrelevant skills.
- Applying outdated framework patterns without checking installed versions.
- Adding unnecessary dependencies, microservices or infrastructure.
- Allowing agents to change production data, permissions or deployment state.

### Mitigations

- Inspect before adding; extend canonical sources.
- Use project detection and explicit version metadata.
- Keep profile metadata optional and user/project scoped.
- Use retrieval and task relevance to select only needed skill references.
- Require tests and independent review.
- Keep privileged operations behind human approval.
- Keep personal Brain content, private career data, project source and credentials out of this public repository.

## 11. Validation strategy and acceptance criteria

The future implementation is accepted only when:

1. Every relevant existing skill and pack has been inventoried.
2. Each technology is classified as covered, partially covered, missing, not applicable or unverified, with evidence.
3. No duplicate skill or pack is introduced.
4. Skills declare triggers, supported versions, boundaries, implementation guidance and verification.
5. The profile does not override project-specific instructions or stack detection.
6. Any profile schema change is backward-compatible or includes a migration plan and fixtures.
7. Registries, manifests and schemas validate.
8. Skill installation and pack dry-run/install/rollback tests pass where affected.
9. Golden tasks cover at least one representative frontend and backend workflow before claiming end-to-end capability.
10. An independent reviewer checks the implementation and its claims.
11. Documentation distinguishes specification, implementation, tested and runtime-verified states.

### Suggested measurements

- Skill selection precision: relevant skills selected / all skills selected.
- Skill coverage: verified technology workflows / in-scope technology workflows.
- Duplicate guidance count.
- Task completion rate on fixed golden tasks.
- Defect escape and regression rate.
- Verification completeness.
- Context tokens spent on irrelevant skill material.
- Agent rework and human intervention rate.

Do not claim improvement until baseline and post-change runs use equivalent tasks and pinned tool versions.

## 12. Repository audit record

The December 3, 2026 audit inspected:

- Repository metadata and default branch.
- Root README, architecture and plan documents.
- Shared `core/instructions/AGENTS.md`.
- Skill and pack registries.
- Existing frontend pack and React/frontend workflow skill.
- Agent Intelligence architecture and implementation plan.
- Discussion-to-implementation map.
- Current branches, open PRs, closed PR search and open issues.

Findings:

- Default branch: `main`.
- Root `AGENTS.md` is absent; shared portable rules are in `core/instructions/AGENTS.md`.
- The repository already has extensive frontend, architecture, orchestration, review and production-related assets.
- The current main branch contains backend-stack, NestJS, Hono/Bun, BullMQ, polyglot PHP/Laravel and Laravel database-performance guidance. The original C0/C2 gap statements have been superseded; use the current skill registry and the open follow-up PRs rather than relying on this historical snapshot.
- Two unrelated PRs were open at audit time (#199 and #200). The existing discussion map and recent conversation-related PR work make a new generic discussion index or orchestration architecture unnecessary.
- PR #201 now supplies the shared technology catalog and discovery skill; this document is the complementary developer-profile and task-capability mapping, not a duplicate catalog.
- The repository contains an existing discussion-to-implementation map; this document is a focused developer capability specification and implementation handoff.

This audit is a snapshot, not a permanent statement of repository state. Re-run it before implementation. On 2026-12-03, the follow-up audit also found open PRs #244, #245, #246 and #248; none should be treated as merged until GitHub confirms that state.

## 13. Non-goals

- This is not a résumé or public professional bio.
- This does not certify proficiency in every listed technology.
- This does not prescribe a universal application stack.
- This does not install every language runtime, database or infrastructure tool.
- This does not create another task store, agent registry, context compiler, orchestrator or memory database.
- This does not implement runtime agents, cloud resources, CI pipelines or production deployment.
- This does not move personal Brain data into the public AI template.
