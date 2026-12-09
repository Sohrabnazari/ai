# NestJS backend engineering profile

**Status:** reusable implementation guidance. This guide does not install application code, dependencies, services, or infrastructure.
**Profile:** TypeScript + Node.js LTS + NestJS + PostgreSQL + Drizzle + node-pg-migrate + Redis.
**Scope:** backend APIs, including general-purpose commerce applications.

## 1. Purpose and boundaries

Use this guide when a target repository has selected NestJS or is evaluating it. It complements the framework-independent backend architecture guide and the repository-wide technology and language capability catalog.

The target repository's package manifest, lockfile, source, architecture decisions, CI, and deployment configuration remain authoritative. The profile is not a mandate to add every listed tool.

This is the detailed NestJS profile in the Production Engineering pack. The template also provides the cross-stack `polyglot-application-engineering` skill for Go, PHP, JavaScript/TypeScript, Laravel, Yii2, Phalcon, AngularJS, concurrency, distributed systems, RabbitMQ, Docker and DevOps. That playbook is not equivalent to a full framework-specific profile for every ecosystem. Python, Java, C#/.NET, Swift/iOS and Dart/Flutter have their own registered skills; Kotlin and Rust do not. Use [`registry/language-support-matrix.json`](../../../registry/language-support-matrix.json) to distinguish broad language guidance from deep framework specialization. Skill text is not a starter or a target-verified runtime.

## 2. Start with a modular monolith

For an initial real-world application, use one NestJS deployable with explicit feature modules. Do not create a microservice for every feature.

A reasonable starting layout:

~~~text
src/
  main.ts
  app.module.ts
  modules/
    identity/
    customers/
    catalog/
    inventory/
    cart/
    checkout/
    orders/
    payments/
    promotions/
    fulfillment/
  infrastructure/
    database/
    cache/
    observability/
  common/
test/
migrations/
~~~

Create a Nest monorepo with multiple apps and shared libraries only when multiple deployables, genuinely shared code, or independent ownership boundaries justify it.

Within a feature, use the smallest separation that makes rules testable:

~~~text
catalog/
  catalog.module.ts
  presentation/
    catalog.controller.ts
    dto/
  application/
    use-cases/
    ports/
  domain/
    entities/
    value-objects/
  infrastructure/
    persistence/
~~~

Do not impose every folder on trivial CRUD. Keep controllers thin, use Nest dependency injection, keep business invariants out of transport code, and keep ORM-specific details in infrastructure adapters. Avoid CQRS, event sourcing, generic repositories, mediators, and extra DI containers without a demonstrated need.

## 3. Runtime and language baseline

- Select an Active LTS or Maintenance LTS Node.js line. Verify the current official release schedule; do not use Alpha or unsupported releases in production by default.
- Align local version files, package metadata, CI, and Docker.
- Respect the repository's declared package manager and lockfile.
- Keep TypeScript strictness enabled where compatible with the existing codebase.
- Inspect the installed NestJS major before using examples; framework APIs and first-party packages evolve.
- Validate required configuration at startup. Never log environment values or secret contents.

At the 2026-12-03 research snapshot, Node.js 26, 24, and 22 are LTS lines and Node.js 27 is Alpha. This is a dated snapshot, not a permanent version pin. Re-check the [official release schedule](https://nodejs.org/en/about/previous-releases).

## 4. NestJS application conventions

- Use modules to define feature ownership and dependency boundaries.
- Use controllers for transport, request parsing, validation binding, and response mapping.
- Use providers/services/use cases for application behavior.
- Use guards for authentication/authorization, pipes for validation/transformation, interceptors for cross-cutting behavior, and exception filters for consistent error mapping.
- Use Nest dependency injection rather than manually constructing services.
- Choose one consistent runtime validation approach per API boundary. TypeScript types disappear at runtime.
- Document public APIs with OpenAPI where a stable HTTP contract is needed.
- Use official NestJS Agent Skills for version-specific API patterns and known framework pitfalls.

Do not put SQL queries, payment-provider calls, or inventory calculations directly in controllers.

## 5. PostgreSQL, Drizzle, and migrations

PostgreSQL is the durable source of truth for relational application data. Drizzle provides typed schema/query access through the node-postgres driver.

Example profile:
- Query layer: Drizzle ORM.
- Driver: pg / node-postgres.
- Migration authority: node-pg-migrate.
- One migration directory and one migration-history table per database/schema owner.

Illustrative package roles (verify compatibility and versions first):

~~~bash
pnpm add drizzle-orm pg
pnpm add -D node-pg-migrate @types/pg
~~~

Respect the target project's package manager. Example scripts:

~~~json
{
  "scripts": {
    "migration:create": "node-pg-migrate create",
    "migration:up": "node-pg-migrate up",
    "migration:down": "node-pg-migrate down",
    "migration:dry-run": "node-pg-migrate up --dry-run"
  }
}
~~~

node-pg-migrate supports JavaScript, TypeScript, and SQL migrations, transactions, dry runs, and PostgreSQL advisory locking. Check the installed CLI help and TypeScript loader configuration before adopting exact scripts.

**Migration execution policy**
- Local single-process development may run pending migrations before starting the API.
- Production deployments should run one migration job/task before starting or scaling application replicas.
- Do not let every replica run migrations independently at bootstrap. Advisory locks are an extra safeguard, not a substitute for deployment ordering.
- Prefer backward-compatible expand/migrate/contract changes for rolling deployments.
- Test migrations against an empty database and the previous supported schema.
- Review destructive migrations, backfills, lock duration, and rollback limitations before production execution.

Drizzle Kit migrations are a valid alternative if Drizzle is selected as the sole migration authority. Do not run Drizzle Kit and node-pg-migrate against the same schema as competing migration systems.

## 6. Redis responsibilities

Use Redis for justified ephemeral or coordination workloads:
- cache entries with explicit TTL and invalidation;
- session or refresh-token state when required by the auth design;
- distributed rate-limit counters;
- background queues;
- short-lived coordination when atomic SQL or a transaction is not better.

Keep users, orders, payments, prices, and authoritative inventory in PostgreSQL.

For Nest rate limiting, @nestjs/throttler provides the guard/policy layer. Its default storage is in-memory; multiple replicas need compatible shared Redis storage. Verify adapter compatibility, atomicity, and maintenance. Configure proxy trust correctly and ensure user-based tracking runs after authentication has populated the user identity.

## 7. Authentication and application security

Start with the smallest correct customer/admin model:
- password authentication or a documented identity provider;
- short-lived access tokens and refresh-token rotation, or secure server-side sessions;
- explicit roles and server-side authorization checks;
- Argon2id for a new system where supported; bcrypt where compatibility or policy requires it;
- rate limits and generic errors on login, registration, and password reset.

Add OAuth2/OIDC, SSO, 2FA, organizations, or fine-grained permissions only when required.

Security rules:
- Validate all input at runtime; whitelist DTO fields and reject unknown fields where appropriate.
- Use Helmet and restrictive CORS appropriate to the frontend origin.
- CSRF controls matter for cookie-authenticated flows; do not blindly apply cookie assumptions to bearer-token APIs.
- Verify JWT signature, issuer, audience, expiry, and intended algorithms. Enforce authorization at the resource/action boundary.
- Use Node's native crypto module or managed key/encryption services for server-side cryptography; do not use CryptoJS as the default server-side security layer.
- Keep secrets, private keys, TLS certificates, DSNs, and database URLs outside source control and container images.
- Redact authorization headers, cookies, passwords, payment data, and personal information from logs and error reports.

## 8. gRPC and service-to-service security

gRPC is optional. Use it only when a real service boundary exists and protobuf contracts provide value over simpler in-process calls or HTTP.

For separately deployed services:
- Define and version .proto contracts.
- Use TLS for production traffic across service trust boundaries.
- Use mutual TLS when both client and server workload identities must be authenticated.
- Store private keys and certificates in a secret manager or runtime-mounted secret, never in the image or repository.
- Set deadlines/timeouts, propagate correlation/trace context, and map transport errors deliberately.
- Use idempotency keys for commands that create payments, refunds, orders, or other side effects.
- Retry only safe operations or operations protected by idempotency.
- Add a standard gRPC health service if clients/orchestrators depend on gRPC health checks.

Do not introduce gRPC between Nest modules in the same process.

## 9. Logging, errors, metrics, and traces

These concerns are related but not interchangeable.

| Tool | Responsibility | Guidance |
|---|---|---|
| Nest built-in logger | Baseline application/system logging | Prefer it when structured stdout logging meets requirements. |
| Winston | Structured logs and custom transports/formatting | Add only when needed; integrate through Nest LoggerService or a maintained adapter. |
| Sentry (@sentry/nestjs) | Error and performance monitoring | Initialize early, configure sampling, redact sensitive data, verify release/source-map behavior. |
| Prometheus Node client | Numeric counters, gauges, histograms | Expose a private scrape endpoint; use bounded labels and avoid user/order IDs as labels. |
| OpenTelemetry | Distributed traces and context propagation | Add when multiple services or async workflows need end-to-end traces. |
| Grafana | Dashboards and alert visualization | Optional consumer of Prometheus data; not an application runtime dependency. |

At the 2026-12-03 research snapshot, the official Node.js Prometheus client is published as @prometheus-io/client, formerly prom-client. Verify the current package name and Nest compatibility before installation.

Every request should carry a correlation/request ID. Distributed traces should use standard trace context rather than treating a random request ID as a trace. Never put high-cardinality identifiers or sensitive values in metric labels.

NestJS Observe is another first-party observability option. Current Nest CLI versions may scaffold it during `nest new`, but it remains unlinked and sends nothing until explicitly linked; use `--no-observe` when intentionally excluding it. Evaluate it before enabling it; do not automatically combine Observe, Sentry, Winston, Prometheus, and multiple tracing agents.

## 10. Health checks and graceful shutdown

Use @nestjs/terminus or a project-approved health implementation.

- Liveness asks whether the process itself is alive. It should not fail just because PostgreSQL or Redis is temporarily unavailable.
- Readiness asks whether this instance can serve its required traffic. Check only dependencies critical to that service's request path.
- Keep health endpoints out of ordinary business metrics where possible.
- Enable shutdown hooks and allow in-flight requests/jobs to finish within a bounded grace period.
- Do not make an optional downstream service render unrelated public endpoints unready.

A common contract is /health/live and /health/ready; preserve the target platform's existing endpoint contract if one exists.

## 11. Docker and deployment

Use multi-stage builds with a build stage and a minimal runtime stage.

- Pin a supported Node.js LTS base image and keep local/CI/container versions aligned.
- Install from the lockfile with the repository's package manager.
- Keep development dependencies, build tools, and package caches out of the final runtime image when not needed.
- Run as a non-root user.
- Add a liveness health check and graceful shutdown behavior.
- Keep PostgreSQL and Redis on private networks.
- Test native dependencies before choosing Alpine. Alpine uses musl rather than glibc; use a compatible Debian-slim or other minimal base if required.
- Inject configuration/secrets at runtime.

For production deployment, run the migration job as a separate ordered step, then roll out application replicas. Do not rely on every container to run DDL at startup.

## 12. Testing and CI

Use the project's existing test runner. A typical NestJS backend uses:
- unit tests for domain rules and use cases;
- Nest testing-module tests for dependency injection, guards, interceptors, and modules;
- HTTP E2E tests with Supertest;
- integration tests against real PostgreSQL and Redis instances;
- migration tests from clean and previous supported schemas;
- concurrency tests for inventory reservations and checkout;
- contract tests for OpenAPI and gRPC where present.

CI should run relevant scripts for lint, typecheck, unit/integration/E2E tests, migration checks, dependency/security checks, and Docker build. Do not claim a check passed unless its command actually ran and exited successfully.

## 13. General commerce domain guardrails

For a shopping platform that may sell different kinds of products:
- Product types may include physical, digital, and service; subscription/bundle support can be later extensions.
- Product variants own SKU and variant-specific attributes.
- The server calculates prices, discounts, taxes, and totals; never trust frontend totals.
- Inventory reservation and release must be transactionally safe and concurrency-tested.
- Order lines snapshot product name, SKU, unit price, quantity, discount, and relevant fulfillment data.
- Payment operations use idempotency keys; webhook signatures are verified and duplicate events are safe.
- Fulfillment differs for shipping, digital entitlement, and service completion.

Start with catalog, pricing, inventory, cart, checkout, orders, and payment boundaries as modules in one application. Split services only when independent scaling, deployment, security, or team ownership makes the cost worthwhile.

## 14. Official references

- [NestJS documentation](https://docs.nestjs.com/)
- [NestJS Agent Skills](https://github.com/nestjs/agent-skills)
- [NestJS validation](https://docs.nestjs.com/techniques/validation)
- [NestJS rate limiting](https://docs.nestjs.com/security/rate-limiting)
- [NestJS gRPC](https://docs.nestjs.com/microservices/grpc)
- [NestJS logging](https://docs.nestjs.com/techniques/logger)
- [NestJS Sentry recipe](https://docs.nestjs.com/recipes/sentry)
- [NestJS Terminus](https://docs.nestjs.com/recipes/terminus)
- [Drizzle PostgreSQL](https://orm.drizzle.team/docs/get-started-postgresql)
- [Drizzle migrations](https://orm.drizzle.team/docs/migrations)
- [node-pg-migrate CLI](https://salsita.github.io/node-pg-migrate/cli)
- [Node.js release schedule](https://nodejs.org/en/about/previous-releases)
- [Prometheus Node.js client](https://github.com/prometheus/client_js)
- [Docker multi-stage builds](https://docs.docker.com/build/building/multi-stage)
