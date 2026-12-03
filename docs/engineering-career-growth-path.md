# Software engineering career growth path (non-mobile)

This is a reusable, evidence-led development plan for an engineer whose strongest current capability is frontend engineering and who wants to grow toward frontend technical leadership and frontend-led full-stack ownership. It is a planning template, not a claim that a person already has every listed skill.

Mobile engineering is out of scope.

For a reusable evidence-based inventory of languages, frameworks, architecture, quality, security, operations, and AI-native engineering, use the [engineering capability evidence model](engineering-capability-evidence-model.md). Keep completed personal assessments in the private Career Brain.

## Target role sequence

1. **Senior Frontend Engineer** — independently deliver complex user-facing features, own frontend quality, performance, accessibility, testing, and production troubleshooting.
2. **Lead Frontend Developer / Frontend Tech Lead** — set frontend direction, define boundaries and standards, review designs and code, mentor engineers, and coordinate API/product contracts. This is a hands-on technical leadership path, not automatically a people-management role.
3. **Frontend-led Full-Stack Engineer / Senior Software Engineer** — own a vertical slice from UI through API, persistence, authorization, tests, deployment, and observability.
4. **Software Tech Lead** — take broader cross-stack architecture, delivery planning, technical risk, reliability, and team-level accountability after demonstrating production ownership beyond the frontend.

Keep frontend as the deepest specialization. Add backend capability through shipped, tested features rather than replacing the core specialization with several shallow framework skills.

## Role families to evaluate

Include:
- Software Engineering / Senior Software Engineer
- Software Tech Lead / Technical Lead (Software Engineer)
- Frontend Tech Lead / Lead Frontend Developer
- Senior Frontend Engineer / Frontend Developer
- Frontend-led Full-Stack Engineer
- Backend-adjacent roles using PHP/Laravel or Node.js/NestJS/Express when the responsibilities match the evidence

Exclude mobile development from this pathway. Treat roles centered on Java/Spring, .NET, Go, Python/LLM research, or dedicated DevOps as adjacent options—not automatic reasons to switch the primary learning track.

Job-ad counts are directional evidence only. Deduplicate repeated ads and do not treat a collected sample as a statistically representative market survey.

## Skill priorities

### Frontend — deepen, do not merely broaden

- React rendering, reconciliation, state boundaries, profiling, Suspense, and server/client boundaries.
- Next.js App Router, React Server Components, SSR/SSG/ISR, caching, streaming, metadata, and SEO.
- Advanced TypeScript and type-safe API contracts.
- Nx monorepo boundaries, shared libraries, task caching, affected builds, and CI.
- TanStack Query cache design, invalidation, optimistic updates, and server-state ownership.
- Form architecture with React Hook Form and Zod.
- Testing with Jest or Vitest, React Testing Library, MSW, and Playwright.
- Accessibility (WCAG/ARIA), Core Web Vitals, browser performance, web security, and production observability.
- Design systems, Storybook, reusable components, and documented frontend decisions.

### Backend — one primary path, one complementary path

**Primary investment: Node.js + NestJS**
1. Node runtime, event loop, asynchronous I/O.
2. HTTP and REST API design.
3. Nest modules, controllers, providers, and dependency injection.
4. DTO validation, guards, decorators, interceptors, and exception handling.
5. PostgreSQL schema design, migrations, ORM usage, and transactions.
6. Authentication, authorization, resource permissions, and API security.
7. Unit, integration, and end-to-end testing.
8. Redis caching and queues; RabbitMQ for durable asynchronous workflows.
9. WebSocket/SSE where a real product workflow needs live updates.
10. Docker, deployment, logs, health checks, and operational debugging.

**Complementary: PHP 8.x + Laravel**
- Modern PHP, Laravel application structure, Eloquent relationships and query optimization.
- Form Requests, Resources, middleware, Policies, authentication, and authorization.
- Transactions, concurrency, Redis queues/cache, and PHPUnit/Pest feature tests.
- Reimplement one bounded feature in Laravel to demonstrate transferable backend understanding.

**Express**
- Learn HTTP middleware, routing, error handling, validation, auth middleware, and API testing.
- Use it to understand Node's request lifecycle; do not maintain three equally deep backend tracks.

Suggested backend learning allocation while building the first production-like project: approximately 55% NestJS, 30% Laravel, and 15% Express fundamentals. Adjust after reviewing actual target advertisements.

### Software engineering and technical leadership

- Requirements decomposition, feasibility, trade-offs, and estimation.
- Modular monoliths, SOLID, dependency inversion, Clean Architecture, and pragmatic DDD.
- API contracts, versioning, OpenAPI, and cross-team integration.
- SQL modeling, indexes, query plans, ACID, isolation, race conditions, locking, and deadlocks.
- Idempotency, retries, backoff, dead-letter queues, and outbox/event-driven patterns.
- Docker Compose, Linux, Nginx, CI/CD, secrets handling, health checks, logs, metrics, and recovery.
- Code review, mentoring, technical debt management, ADRs, architecture diagrams, incident learning, and roadmap communication.
- AI-assisted development with explicit verification, test evidence, security review, and human accountability.

## Six-month implementation roadmap

Assumption: 8–10 focused hours per week. If available time differs, preserve the order and scale the duration rather than skipping the verification work.

| Month | Focus | Deliverable / exit evidence |
|---|---|---|
| 1 | HTTP/REST, Node async, SQL/PostgreSQL, Express fundamentals, PHP refresh | A small authenticated REST API with migrations, validation, and tests |
| 2 | NestJS modules/DI, DTOs, guards, auth/RBAC, OpenAPI, integration tests | Users, accounts, and permission APIs with documented contracts |
| 3 | Laravel refresh: Eloquent, policies, resources, transactions, queues, feature tests | Reimplement one bounded API capability in Laravel and compare trade-offs |
| 4 | Redis, RabbitMQ, idempotency, concurrency, Docker Compose, Nginx, CI, logging | Reliable asynchronous workflow and a reproducible local deployment |
| 5 | Next.js App Router, RSC boundaries, Nx, frontend tests, performance, accessibility | Production-quality frontend integrated with the API |
| 6 | End-to-end workflow, WebSocket/SSE, docs, architecture, deployment, interview preparation | Deployed case study with test evidence, diagrams, ADRs, and measurable outcomes |

### Weekly allocation (10 hours)

- 3.5h — NestJS/backend implementation
- 1h — PHP/Laravel (increase during Month 3)
- 2h — React/Next.js/Nx architecture
- 1.5h — SQL and system design
- 1h — tests, Docker, CI, and operational skills
- 1h — algorithms and interview practice

The allocation is a starting point. During a focused delivery week, shift time toward implementation and verification; do not let tutorial consumption replace shipped work.

## Portfolio project: enterprise operations and financial workflow

Build one coherent, production-like system rather than several disconnected CRUD demos.

**Suggested stack:** Nx monorepo, Next.js + React + TypeScript, NestJS, PostgreSQL, Redis, later RabbitMQ, REST/OpenAPI, WebSocket or SSE, Docker Compose, Nginx, CI, Jest/RTL/Playwright. A selected module can later be reimplemented in Laravel.

**Core capabilities**
1. Authentication and role/resource-based authorization.
2. Customer and account management.
3. Financial transaction and balance history.
4. Multi-step approval workflows.
5. Search, filtering, reporting, and audit logs.
6. Notifications and background report generation.
7. Live operation status.
8. Internationalization with RTL/LTR support where relevant.

**Backend proof point: safe financial transaction**
- Perform balance validation and ledger writes in an atomic database transaction.
- Use idempotency keys to make retries safe.
- Protect against concurrent withdrawals/overspending with appropriate locking or isolation.
- Persist audit events and reject unauthorized transitions.
- Test successful, rejected, duplicate, retried, and concurrent requests.

A functioning UI alone is not evidence of backend engineering. The project must demonstrate persistence, security, correctness under concurrency, tests, and deployability.

## Evidence required before changing role positioning

| Target | Evidence to collect |
|---|---|
| Senior Frontend Engineer | Complex feature ownership, frontend architecture, performance/accessibility outcomes, reliable tests, production troubleshooting |
| Lead Frontend Developer | Standards adopted by a team, architecture decisions, reviews/mentoring, cross-team delivery, improved delivery quality |
| Frontend-led Full-Stack Engineer | API design, authorization, relational data, transactions, backend tests, deployment and observability |
| Software Tech Lead | Cross-stack trade-offs, technical planning, risk management, incident/reliability ownership, mentoring and delivery outcomes |

Do not claim a framework as professional-level experience solely because a tutorial or prototype was completed. Record the project scope, your contribution, test evidence, and what reached production.

## What to defer

Until the primary path is evidenced, defer deep Go, Java/Spring, C#/.NET, Kubernetes, Kafka, microservices, broad multi-framework frontend learning, and deep AI/LLM research. Learn only enough adjacent technology to evaluate a specific role or solve a real project need.

## Job-ad review loop

For each advertisement:
1. Preserve the canonical URL and original description.
2. Classify the role family and seniority.
3. Separate must-have requirements from nice-to-haves.
4. Map each requirement to verified evidence, a learning gap, or an unknown.
5. Score role fit with the Career Intelligence scorecard; keep hard constraints separate.
6. Identify the smallest portfolio or work deliverable that closes the most important gap.
7. Revisit the plan when multiple distinct employers repeat the same requirement.

Never infer eligibility, relocation feasibility, language proficiency, or compensation. Use only user-confirmed constraints.

## Privacy boundary

This document is a generic public template. Store an individual's actual profile, employer history, achievements, job applications, salary expectations, work authorization, and private evidence in their private Career Brain—not in this repository, public fixtures, or public issues.
