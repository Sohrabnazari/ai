# Evidence-based engineering capability model

**Status:** reusable assessment and planning guidance  
**Audience:** career-intelligence agents, engineering advisors, technical reviewers, and future implementation agents  
**Scope:** software engineering capabilities across frontend, backend, architecture, data, platform/DevOps, quality, security, observability, and AI-native engineering.

This document defines how an agent should inventory and assess engineering capabilities without turning an informal conversation into unsupported proficiency claims. It complements the [engineering career growth path](engineering-career-growth-path.md), the [Career Intelligence workflow](../packs/career-intelligence/workflows/career-intelligence.md), the [React frontend skill](../skills/react-frontend-engineering/SKILL.md), and the [Production Engineering pack](../packs/production-engineering/README.md).

## 1. Purpose and boundaries

The model has three distinct uses:

1. **Private developer profile:** record an individual's verified and user-reported capabilities in their private Career Brain.
2. **Project capability profile:** record the technologies, architectural practices, and operational capabilities a project actually uses.
3. **Agent capability profile:** declare what an agent role is allowed and equipped to do, based on provider/runtime compatibility evidence.

Do not merge these records. A person's experience does not prove a project has a capability; a project dependency does not prove a person is proficient; an agent's configured tools do not prove they work in the current runtime.

The public repository contains only generic taxonomies, instructions, and blank templates. Never commit a completed personal profile, employer history, private project details, or confidential evidence.

## 2. Capability taxonomy

Keep programming languages distinct from frameworks, runtimes, libraries, platforms, tools, and engineering practices.

| Domain | Capability families | Examples to assess when relevant |
|---|---|---|
| Programming languages | Languages and query/scripting languages | TypeScript, JavaScript, PHP, SQL, Bash, Python |
| Frontend engineering | UI frameworks, rendering, state, design systems, browser platform | React, Next.js, HTML/CSS, Tailwind CSS, Ant Design, MUI, Mantine, TanStack Query, Zod, Nx, Storybook, accessibility |
| Backend engineering | Runtimes, web frameworks, API design, service boundaries | Node.js, Bun, NestJS, Hono, Express, Laravel, Cloudflare Workers, REST, OpenAPI, WebSockets, SSE, gRPC/Protobuf |
| Data engineering | Databases, caching, migrations, transactions, messaging | PostgreSQL, Redis, SQL modeling, node-pg-migrate, queues, RabbitMQ, Kafka (when justified) |
| Software architecture | Modularity, dependency management, integration and distributed design | Modular monoliths, monorepos, Clean Architecture, DDD-lite, microservices, event-driven design |
| Quality engineering | Test strategy, automation, static analysis, release gates | Jest, Vitest, React Testing Library, Playwright, contract/integration tests, CI |
| Security engineering | Application, identity, infrastructure, and supply-chain controls | Authentication, authorization/RBAC, OAuth2/OIDC, OWASP, threat modeling, TLS/mTLS, secrets, dependency review |
| Platform / DevOps / SRE | Runtime operations, deployment, infrastructure, reliability | Linux, Docker, Nginx, CI/CD, AWS, GCP, Kubernetes, Terraform, health checks, rollback |
| Observability | Diagnostics and production feedback | Structured logs, metrics, tracing, OpenTelemetry, Prometheus, alerting, incident response |
| Developer productivity | Automation and engineering workflow tooling | Git/CLI automation, shell scripting, codemods, cron/schedulers, n8n, repository tooling |\n| AI-native engineering | Agent workflows and controlled AI execution | Skills, agent contracts, context engineering, model routing, worktrees, evaluations, tool policy, evidence gates |
| Technical leadership | Technical direction and team enablement | Architecture reviews, ADRs, mentoring, code review, technical planning, risk and incident ownership |

This is a catalog, not a required stack. Add a capability only when it is relevant to the target role, project, or delivery. Cloudflare Workers, AWS/GCP, Kubernetes, Terraform, Kafka, and similar technologies are optional capability areas, not prerequisites. Do not infer proficiency from general software-engineering experience.

## 3. Evidence and proficiency are separate

Use two independent fields when assessing a capability:

- **Proficiency:** the current depth of understanding or execution.
- **Evidence maturity:** what has actually been demonstrated and how independently it was checked.

### Proficiency scale

| Level | Meaning | Minimum interpretation |
|---|---|---|
| Not assessed | Insufficient information | Do not infer a level |
| Beginner | Understands basic concepts and can complete guided tasks | Needs support for non-trivial work |
| Intermediate | Can implement bounded tasks independently and explain trade-offs | Has practical evidence, but limited breadth or production ownership |
| Advanced | Can design and deliver complex work, debug failures, and review others' solutions | Repeated evidence across meaningful tasks |
| Expert | Demonstrates sustained deep expertise, sets sound direction, and handles novel high-impact problems | Requires multiple strong examples and peer/production evidence |

Do not use numerical scores such as 9/10 unless a separately defined, calibrated assessment instrument exists. Avoid upgrading a level because a technology appears in a package file, a tutorial was completed, or an AI-generated summary says it is advanced.

### Evidence maturity

| State | Evidence |
|---|---|
| Self-reported | User explicitly describes their experience; not independently checked |
| Learning | Course, reading, exercises, or guided practice |
| Practiced | A prototype, lab, or bounded implementation exists |
| Shipped | A feature or system was delivered to real users or an operational environment |
| Production-owned | The person owned operation, incidents, maintenance, performance, or reliability after release |
| Independently verified | A reviewer, test report, production record, or other independent artifact corroborates the claim |

Evidence maturity is not a replacement for proficiency. A person can be advanced in a technology without owning production operations, or have shipped a small feature without broad proficiency.

## 4. Assessment workflow for agents

1. **Resolve the subject and scope.** Determine whether the record is a person, a project, or an agent. Do not mix evidence across these scopes.
2. **Inspect existing sources.** Prefer the private Career Brain for personal history; inspect repository manifests, code, tests, CI and operational records for project capability; inspect runtime probes and adapter contracts for agent capability.
3. **Build an inventory.** Separate languages, runtimes, frameworks, libraries, databases, tools, practices and role responsibilities.
4. **Attach evidence.** Every material proficiency claim should reference a source, artifact, task, PR, test report, deployment record, or user statement. Preserve source date and confidentiality.
5. **Classify uncertainty.** Use unknown/not-assessed when evidence is missing or contradictory. Do not fill gaps with plausible assumptions.
6. **Assess proficiency and evidence independently.** Explain the reasoning briefly and state what evidence would justify a higher level.
7. **Identify gaps by target.** Compare against a user-confirmed target role or a project requirement; do not create a generic list of technologies to learn.
8. **Prioritize a small number of gaps.** Prefer one primary language/runtime/framework path and one complementary path. Avoid shallow parallel learning across many ecosystems.
9. **Create proof-oriented work.** Turn each important gap into a deliverable with acceptance criteria, tests, review, and a durable evidence reference.
10. **Reassess after delivery.** Update only the relevant record after the work is verified. Preserve previous assessments and provenance rather than silently rewriting history.

## 5. Evidence rules

Acceptable evidence can include:

- User-confirmed work history or a specific explanation of responsibility.
- A repository and code contribution with a clear ownership boundary.
- A merged PR, release note, or shipped feature.
- Test reports, CI runs, performance measurements, accessibility audits, security findings, or operational metrics.
- Architecture decisions, incident reports, runbooks, and peer review.
- A reproducible project or portfolio artifact, clearly labelled as a prototype when it is not production work.

Evidence quality rules:

- A dependency in package.json proves presence, not proficiency.
- A job title proves a title, not every responsibility associated with it.
- An AI-generated assessment is a hypothesis until checked against sources.
- Metrics require context, baseline, measurement method, and ownership.
- Confidential evidence stays in its authorized private scope; public profiles use sanitized references.
- Language proficiency (spoken/written human languages) is a separate field from programming-language proficiency.

## 6. Map capabilities to specialist agents

Use the existing Production Engineering roles rather than creating a new agent for every technology.

| Work area | Existing role(s) | Required evidence/output |
|---|---|---|
| Frontend architecture and delivery | Frontend Lead, Frontend Developer, UI Engineer | Component/data boundaries, accessibility, performance, tests |
| Backend and API design | Backend Lead, Backend Developer, API Architect | API contracts, domain boundaries, auth, integration tests |
| Data and persistence | Database Architect, Database Engineer | Schema, migrations, transaction/concurrency design, query evidence |
| System architecture | Solution Architect | ADRs, trade-offs, dependency and failure boundaries |
| QA and verification | QA Engineer, Test Verifier | Test plan, executed commands, reports, exit codes |
| Application security | Application Security Engineer | Threat model, security checks, residual risks |
| Delivery and operations | DevOps Engineer, Infrastructure Engineer, SRE Engineer | Build/deploy evidence, health, logs/metrics/traces, rollback |
| Cross-cutting review | Code Reviewer, Independent Reviewer | Read-only findings tied to exact changed paths and evidence |

The coordinator assigns tasks based on required capabilities and verified runtime support. A role name is not proof that an agent has a tool, model, permission, or environment capability.

## 7. Implementation guidance for future agents

When using this model in a project:

- Read root instructions, architecture docs, manifests, lockfiles, existing patterns and CI before selecting a stack.
- Record the existing toolchain and supported versions; verify official compatibility for version-sensitive combinations.
- Prefer the project's current stack unless a documented requirement justifies change.
- Do not introduce microservices, Kubernetes, Kafka, a new ORM, or a second framework solely to demonstrate breadth.
- Use one isolated worktree per implementation task and non-overlapping file ownership for parallel work.
- Design contracts before parallel implementation; keep the advisor, reviewer and verifier independent from the builder.
- Require tests appropriate to risk: unit, integration, contract, end-to-end, security, performance and runtime smoke tests.
- Record actual commands, versions, exit codes and artifact references. A plan or schema is not an implementation.
- Require human approval for consequential architecture changes, permission changes, destructive migrations, pushes, merges, releases and production deployments.

## 8. Recommended use with existing repository assets

| Asset | How to use it |
|---|---|
| docs/engineering-career-growth-path.md | Role progression and learning sequence; adapt to evidence and user goals |
| packs/career-intelligence/templates/engineering-capability-assessment.template.md | Blank private assessment record |
| packs/career-intelligence/templates/career-profile.template.json | Canonical profile structure and skill evidence references |
| skills/career-intelligence/SKILL.md | Agent workflow for private profile and development planning |
| skills/react-frontend-engineering/SKILL.md | Frontend implementation/review behavior |
| Hono/Bun microservices specialization | Optional backend skill bundle when installed and applicable |
| packs/production-engineering/ | Specialist roles, workflows, policies, and quality gates |
| packs/agent-intelligence/ | Provider-independent role and workflow contracts |

The Hono/Bun skill is a specialized option, not a default backend stack. Its branch/PR state must be checked before assuming it is present in a released version.

## 9. Acceptance criteria

- [ ] The subject is explicitly classified as person, project, or agent.
- [ ] Programming languages are not conflated with frameworks, tools, or human languages.
- [ ] Proficiency and evidence maturity are recorded separately.
- [ ] Material claims link to evidence or are explicitly labelled self-reported/unknown.
- [ ] No skill is inferred solely from job title, package presence, tutorial completion, or AI opinion.
- [ ] Gaps are tied to a target role or project need.
- [ ] Learning tasks have a deliverable, tests, review, and evidence reference.
- [ ] Existing repository packs and specialist roles are reused.
- [ ] Personal records remain in the private Career Brain.
- [ ] Documentation, implementation, test, verification, and production states are reported separately.

## 10. Rollback and maintenance

This is guidance and a blank template; it does not change a target project's code or toolchain. If an installed copy is stale or conflicts with local policy, inspect the installer lockfile and local modifications before updating or rolling it back. Never overwrite user-edited private career records. Update this model only when a taxonomy or evidence rule changes materially, and preserve backward compatibility for existing profile records.
