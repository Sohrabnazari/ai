# Application Technology Support Matrix

**Status:** refreshed against the merged skill and documentation inventory on 2026-12-04. This matrix describes reusable repository guidance, not a guarantee that every target project can run every listed stack.

## Evidence and maturity

| State | Meaning |
|---|---|
| Documented | Guidance or an implementation playbook exists |
| Skill available | A distributable skill is registered in `registry/skills.json` |
| Reference verified | A runnable example or automated repository validation demonstrates a narrow use |
| Target verified | The target project's own build/tests/runtime checks passed with recorded evidence |
| Candidate | Reasonable option, not currently established as a supported reusable profile |
| Not implemented | No reusable runtime/service/template is provided |

These states are independent. A skill may be available while its technology is not installed in a target project. A reference example does not prove production readiness.

## Language and framework profiles

| Language / framework | Current reusable support | Canonical skill or reference | Remaining gap |
|---|---|---|---|
| JavaScript / TypeScript / Node.js | Documented; Fastify/TypeScript Architecture Learning Lab reference; backend stack guidance | `technology-stack-discovery`, `backend-stack-engineering`, Architecture Learning Lab | No general-purpose backend generator or complete cross-language conformance suite |
| Bun / Hono | Skill available; stack architecture and compatibility checks documented | `hono-bun-microservices` | Runtime/package compatibility must be smoke-tested per target; no production microservice runtime template |
| NestJS | Skill/reference guidance for modules, DI, data, security, observability and deployment | `technology-stack-discovery`, `backend-stack-engineering`, `nestjs-bullmq-background-processing` | No reusable generated NestJS starter with verified install/build/test/deploy pipeline |
| React / Next.js / Nx | Skill available; technology profile and optional Next.js/Nx adapters | `react-frontend-engineering`, `frontend-workflow` | Target versions/plugins and commands must be discovered; no implication of backend support |
| PHP / Laravel | Polyglot playbooks and Laravel database performance specialization | `polyglot-application-engineering`, `laravel-database-performance` | No complete Laravel service starter with shared contract conformance |
| PHP / Yii2 / Phalcon | Documented, version-sensitive legacy/framework playbooks | `polyglot-application-engineering` | Exact product/framework versions and extension APIs must be verified |
| Go | Documented language and concurrency playbook | `polyglot-application-engineering` | No Go service starter or verified deployment profile |
| AngularJS 1.x | Legacy maintenance guidance | `polyglot-application-engineering` | Not modern Angular support; migration is a separately approved project |
| Python | Skill available: packaging, typing, FastAPI/Starlette, Django/DRF, Flask, async, persistence, jobs, testing, security and deployment guidance | `python-engineering` | No universal Python service starter; target interpreter, dependencies and runtime checks must be verified per repository |
| Java / JVM / Spring Boot | Skill available: Maven/Gradle, Spring Boot, concurrency/virtual threads, JPA/Hibernate, testing, security and deployment guidance | `java-engineering` | No universal Java service starter; JDK/build/runtime compatibility must be verified per repository |
| Kotlin | Candidate | None dedicated | Requires a concrete project, version baseline, example and shared contract tests |
| C# / ASP.NET Core | Candidate | None dedicated | Requires a concrete project, version baseline, example and shared contract tests |
| Rust / Ruby / Elixir and others | Candidate | None dedicated | Add only when a real project justifies maintenance and verification |

## Infrastructure and integration

| Area | Current support | Maturity / limitation |
|---|---|---|
| PostgreSQL and migrations | Architecture Lab and backend stack references | Documented/reference use; not a universal generated database service |
| Redis | Backend stack, Hono/Bun and NestJS queue guidance | Documented; define workload, persistence, ACL and outage policy per project |
| RabbitMQ / AMQP | Polyglot capability matrix | Documented; delivery is at-least-once in practice; require idempotency and recovery |
| gRPC / Protobuf | Hono/Bun and backend stack guidance | Documented; runtime/library compatibility must be tested |
| Docker / Compose | Production Engineering, polyglot and backend stack guidance | Documented; target images/builds are not verified by the catalog |
| Kubernetes / Terraform / serverless | Deployment patterns are documented in broader engineering guidance | Project-specific candidate; not a default prerequisite or universal template |
| CI/CD | GitHub Actions and Production Engineering workflows | Reuse existing workflows; verify permissions, runners and actual check results |
| Observability | Logging, health, Prometheus/OpenTelemetry and Sentry patterns in stack guidance | Documented; no deployed monitoring stack is implied |
| WebSockets / SSE | Registered frontend SSE/EventSource skill; backend integration patterns | SSE frontend guidance exists; no complete reusable chat/WebSocket service |
| Object storage / media | Media Production skill and FFmpeg execution specification | Workflow guidance exists; provider and runtime adapter remain target-specific |

## Application and domain capability coverage

| Capability | Existing guidance | Actual implementation status |
|---|---|---|
| Authentication / authorization | `authentication-authorization-engineering` | Design/implementation blueprint only; no reusable auth server runtime |
| Billing / subscriptions | `subscription-orchestration` and capability catalog | Guidance only; no payment gateway runtime |
| CMS / blog / comments / likes | Application capability catalog | Domain documented; no reusable CMS service/template |
| Notifications / email / SMS / push | Application capability catalog and Production Engineering guidance | Domain documented; no universal delivery runtime |
| Booking / reservations / tickets | Application capability catalog and Architecture Learning Lab examples | Domain documented; no reusable booking service |
| E-commerce / orders / inventory / coupons | Application capability catalog and NestJS commerce guidance | Domain documented; no complete commerce backend |
| Forum / social / community / Q&A | Application capability catalog | Domain documented; no reusable community service |
| Chat / collaboration / presence | Application capability catalog and real-time guidance | Partial documentation; no full chat platform runtime |
| News / RSS / location aggregation | Application capability catalog | Domain documented; external API adapters are not implemented |
| Marketplace / job / real estate / rental | Application capability catalog | Domain documented; no reusable marketplace runtime |
| Video / music / live media | Media Production skill and capability catalog | Media processing guidance exists; no streaming platform runtime |
| Project management / CRM / HR / ERP | Application capability catalog | Domain documented; no reusable business application runtime |

## Testing, security and operations

| Area | Reusable support | Rule |
|---|---|---|
| Unit/integration/contract/E2E | Production Engineering and project-specific skill guidance | Use configured tools and commands; never install Jest/Cypress/Puppeteer/Selenium indiscriminately |
| Browser testing | React/frontend guidance; Playwright and existing project tools | Prefer the target's established runner; verify real user journeys |
| API testing | OpenAPI/contract guidance and manual API exploration | Postman/manual calls do not replace automated contract tests |
| Performance/load testing | `performance-engineering` | Plan safe workloads, authorization, traffic limits, percentiles and reproducible evidence |
| Authentication/security | `authentication-authorization-engineering` and Production Engineering security policy | Use maintained protocol libraries; test authorization and tenant isolation |
| Password storage | Authentication blueprint | Prefer Argon2id for new systems; bcrypt only where justified; never reversible password encryption |
| Rate limiting | Backend stack guidance | Distributed atomic policy and outage behavior must be designed; Redis is optional |
| CSRF, headers, validation | Framework-native security guidance | CORS is not authorization; sanitization is not a substitute for validation/output encoding |
| Secrets/encryption | Production Engineering security guidance | Managed key lifecycle; do not use client-side CryptoJS as a server key-management solution |
| CI/CD, containers, rollback | Production Engineering and polyglot playbooks | Require actual build/deploy evidence and human approval for production changes |

## Recommended initial technology strategy

Keep the initial supported implementation surface narrow:

1. **Frontend:** reuse React/TypeScript/Next.js/Nx guidance and the existing frontend pack.
2. **Backend:** use the Architecture Learning Lab's Fastify/TypeScript reference for the baseline; treat Hono/Bun and NestJS as supported specialist guidance profiles selected by project evidence.
3. **PHP:** retain Laravel/Yii2/Phalcon guidance, but do not claim a production-ready PHP template until a fresh starter passes the same contract and security gates.
4. **Go:** retain its polyglot playbook; add a runnable Go template only when a concrete project requires it.
5. **Python, Java/Kotlin and C#:** keep as candidates until there is demand, a maintained profile and contract-tested example.

## Template availability gate

A backend/full-stack/microservices template may be marked available only when it has:

- Versioned runtime/framework profile and compatibility range.
- Minimal runnable generated project.
- Explicit package manager, build, lint, type-check and test commands.
- Secure configuration/secrets contract.
- Database migrations and disposable integration fixtures when persistence is used.
- OpenAPI/event contract conformance tests.
- CI and clean installation validation.
- Safe installer dry-run/apply/rollback behavior.
- Independent review and documented support/upgrade policy.

Do not convert a documented skill into an available project template without these artifacts and passing evidence.
