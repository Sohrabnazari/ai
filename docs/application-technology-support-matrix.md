# Application Technology Support Matrix

**Status:** refreshed on 2026-12-09. The machine-readable source is [`registry/language-support-matrix.json`](../registry/language-support-matrix.json). This matrix describes reusable repository guidance, not a guarantee that every target project can run every listed stack. Profile ids in the table are checked against that registry.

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

| Profile | Language / framework | Current reusable support | Canonical skill or reference | Remaining gap |
|---|---|---|---|---|
| `javascript-typescript-nodejs` | JavaScript / TypeScript / Node.js | Documented; skill available; Fastify/TypeScript Architecture Learning Lab reference | `technology-stack-discovery`, `backend-stack-engineering`, Architecture Learning Lab | No general-purpose backend generator or complete cross-language conformance suite |
| `bun-hono` | Bun / Hono | Documented; skill available | `hono-bun-microservices` | Runtime/package compatibility must be smoke-tested per target; no production microservice runtime template |
| `nestjs` | NestJS | Documented; skill available for modules, DI, data, security, observability and deployment | `technology-stack-discovery`, `backend-stack-engineering`, `nestjs-bullmq-background-processing` | No reusable generated NestJS starter with verified install/build/test/deploy pipeline |
| `react-next-nx` | React / Next.js / Nx | Documented; skill available; technology profile and optional Next.js/Nx adapters | `react-frontend-engineering`, `frontend-workflow` | Target versions/plugins and commands must be discovered; no implication of backend support |
| `php-laravel` | PHP / Laravel | Documented; polyglot playbooks and Laravel database performance specialization | `polyglot-application-engineering`, `laravel-database-performance` | No complete Laravel service starter with shared contract conformance |
| `php-yii2-phalcon` | PHP / Yii2 / Phalcon | Documented; skill available; version-sensitive legacy/framework playbooks | `polyglot-application-engineering` | Exact product/framework versions and extension APIs must be verified |
| `golang` | Go | Documented; skill available; language and concurrency playbook | `polyglot-application-engineering` | No Go service starter or verified deployment profile |
| `angularjs-1x` | AngularJS 1.x | Documented; skill available; legacy maintenance guidance | `polyglot-application-engineering` | Not modern Angular support; migration is a separately approved project |
| `python` | Python | Documented; skill available for packaging, typing, FastAPI/Starlette, Django/DRF, Flask, async, persistence, jobs, testing, security and deployment | `python-engineering` | No universal Python service starter; target interpreter, dependencies and runtime checks must be verified per repository |
| `java-jvm` | Java / JVM / Spring Boot | Documented; skill available for Maven/Gradle, Spring Boot, concurrency/virtual threads, JPA/Hibernate, testing, security and deployment | `java-engineering` | No universal Java service starter; JDK/build/runtime compatibility must be verified per repository |
| `csharp-dotnet` | C# / .NET / ASP.NET Core | Documented; skill available for SDK-style builds, ASP.NET Core, EF Core, async and deployment | `csharp-engineering` | No universal .NET starter. Unity, Xamarin and MAUI are outside the skill |
| `swift-ios` | Swift / iOS | Documented; skill available for SwiftUI, UIKit, SwiftPM and Xcode | `mobile-engineering` | No iOS starter. Signing, simulators and store release stay on the target |
| `dart-flutter` | Dart / Flutter | Documented; skill available for pub, widgets, state management and platform channels | `mobile-engineering` | No Flutter starter. Generated Android folders are touched only when the task requires platform configuration |
| `kotlin` | Kotlin | Candidate | None dedicated | Android/Kotlin is out of scope for `mobile-engineering` |
| `rust` | Rust | Candidate | None dedicated | Explicitly outside `mobile-engineering`; add a skill only for a real project |
| `ruby` | Ruby | Candidate | None dedicated | Add only when a real project justifies maintenance and verification |
| `elixir` | Elixir | Candidate | None dedicated | Add only when a real project justifies maintenance and verification |
| `data-ml` | Data and ML | Documented; skill available for pipelines, evaluation, reproducibility and privacy | `data-ml-engineering`, `python-engineering` | Does not train models or read production data |
| `devops` | DevOps / CI / containers / IaC | Documented; skill available for pipelines, images, IaC, observability and rollback | `devops-engineering`, `polyglot-application-engineering` | Guidance does not apply infrastructure or deploy |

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
5. **Python, Java and C#:** use the registered `python-engineering`, `java-engineering` and `csharp-engineering` skills. Kotlin stays a candidate. None of these skills is a universal service starter or a target-verified runtime.
6. **Mobile:** use `mobile-engineering` for Swift/iOS and Dart/Flutter. Android/Kotlin and Rust stay out of that skill.
7. **Data/ML and delivery:** use `data-ml-engineering` and `devops-engineering` as guidance. They do not authorize production data, deploys, or infrastructure apply.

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
