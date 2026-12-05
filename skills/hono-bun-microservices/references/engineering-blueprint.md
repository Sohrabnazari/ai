# Hono + Bun microservices engineering blueprint

## Contents

- [Purpose](#1-purpose)
- [Existing repository ownership and reuse](#2-existing-repository-ownership-and-reuse)
- [Technology and compatibility decisions](#3-technology-and-compatibility-decisions)
- [Service boundaries and request flow](#4-service-boundaries-and-request-flow)
- [Suggested project structure](#5-suggested-project-structure)
- [PostgreSQL ownership and migrations](#6-postgresql-ownership-and-migrations)
- [Redis usage and rate limiting](#7-redis-usage-and-rate-limiting)
- [RPC security and TLS](#8-rpc-security-and-tls)
- [Docker and Bun Alpine](#9-docker-and-bun-alpine)
- [Health, metrics, logs and traces](#10-health-metrics-logs-and-traces)
- [Authentication and payment safeguards](#11-authentication-and-payment-safeguards)
- [Implementation phases for future agents](#12-implementation-phases-for-future-agents)
- [Testing and acceptance criteria](#13-testing-and-acceptance-criteria)
- [Known limitations and correction of earlier illustrative snippets](#14-known-limitations-and-correction-of-earlier-illustrative-snippets)
- [Rollback and failure handling](#15-rollback-and-failure-handling)

**Status:** Proposed reusable implementation specification  
**Scope:** Generic backend engineering guidance for future project agents  
**Runtime implementation:** Not included in this change  
**Reference stack:** TypeScript, Hono, Bun, gRPC/Connect-style RPC, PostgreSQL, Redis, Docker Compose, Prometheus and OpenTelemetry

## 1. Purpose

Provide a repeatable, evidence-first way to design, implement, secure, test and operate a Hono-based microservices system. This guide extends the existing Production Engineering pack and its Express-to-Hono reference; it does not create another backend architecture framework or a product-specific application.

The example topology is:

- **Main application / API gateway:** Hono HTTP API; validates inbound requests, authenticates/authorizes, applies rate limits, and coordinates service calls.
- **Auth service:** owns identity/session/token persistence and token introspection or authentication operations.
- **Payment service:** owns payment orchestration and payment records.
- **PostgreSQL:** durable service-owned data.
- **Redis:** ephemeral cache, rate-limit counters, and other explicitly temporary coordination data.
- **Observability:** structured logs, metrics, traces, health endpoints and actionable alerts.

Treat this topology as an example, not a mandate. Start with a modular monolith unless independent deployment, scaling, security, ownership or reliability requirements justify service boundaries.

## 2. Existing repository ownership and reuse

This capability belongs with the existing owners:

| Existing owner | Reuse |
|---|---|
| `packs/production-engineering/` | Backend roles, lifecycle, security, deployment, incident response and observability policies |
| `packs/production-engineering/guides/backend-architecture-fundamentals.md` | Feature modules, use cases, ports/adapters, dependency inversion and testing |
| `packs/production-engineering/guides/express-to-hono-reservation-case-study.md` | Hono route boundaries and incremental migration |
| `packs/production-engineering/agents/backend-developer.md` | Thin handlers, framework-independent domain, repository ports and evidence |
| `core/instructions/` and `core/contracts/` | Shared engineering rules and task/evidence contracts |
| New `hono-bun-microservices` skill | Stack-specific discovery, implementation and verification checklist |

Do not duplicate the Production Engineering pack, add a product-named directory, or install a runtime service from this documentation-only capability.

## 3. Technology and compatibility decisions

| Concern | Candidate / guidance | Required validation |
|---|---|---|
| Language | TypeScript, strict mode | Type-check the actual target configuration |
| HTTP framework | Hono | Confirm the selected adapter/runtime and middleware compatibility |
| Runtime | Bun on an Alpine-based official image | Pin a supported Bun image/version; run build and integration tests inside the image |
| Package manager | Bun; commit `bun.lock` and use frozen installs | Confirm lockfile format and Bun version in the target repo |
| Service RPC | gRPC with protobuf, or Connect-compatible RPC | Prove server/client interoperability and deadlines on the selected runtime |
| PostgreSQL client | A maintained PostgreSQL driver behind a repository adapter | Validate Bun compatibility, pool lifecycle, transactions and shutdown |
| Migrations | `node-pg-migrate` (package name) | Its published guide lists Node.js 22.12+ as a prerequisite while documenting Bun as an install option. Prefer a pinned Node.js migration job for Bun applications until the exact Bun migration runtime passes CI integration tests |
| Redis | A maintained Redis client behind a cache/limiter adapter | Validate reconnect, timeout, TLS and shutdown behavior |
| Container orchestration | Docker Compose for local integration | Health-gated startup, persistent volumes and internal-only data ports |
| Metrics | Prometheus scrape endpoint; OpenTelemetry for traces | Low-cardinality labels, trace propagation and exporter compatibility |

### Important runtime and API distinctions

1. **Hono RPC is not gRPC.** Hono's RPC/type-safe client pattern shares TypeScript route types across compatible application boundaries. It is not a general cross-language distributed RPC protocol. Use it for a suitable TypeScript client/server contract; use gRPC/Protobuf or a compatible RPC protocol when independent services need a network contract.
2. **Bun gRPC compatibility is improving and must be version-scoped.** Bun 1.4 release notes report `@grpc/grpc-js` and ConnectRPC compatibility improvements, including servers behind Envoy and clients behind AWS ALB. Bun's Node.js compatibility reference lists HTTP/2 client and server support, but does not certify every gRPC feature. Prove the exact client/server, TLS/mTLS, HTTP/2, deadlines, streaming, load-balancer and Alpine deployment combination. If a required feature fails, isolate only that transport in a supported Node.js process or choose a compatible transport; do not migrate the entire application runtime by default. See [Bun 1.4 release notes](https://bun.com/blog/bun-v1.4) and [Bun Node.js compatibility](https://bun.com/docs/runtime/nodejs-compat).
3. **Do not use the obsolete `bun.lockb` example.** Newer Bun versions use `bun.lock`; inspect the target repo and pin the toolchain rather than copying an old lockfile convention.
4. **Use `node-pg-migrate`, not an assumed `pg-migrate` package/CLI.** Its [getting-started guide](https://salsita.github.io/node-pg-migrate/getting-started) lists Node.js 22.12+ as a prerequisite and documents Bun as an installation option. These are different claims: default to a pinned Node.js migration job for Bun-hosted services until running the CLI under the selected Bun version is proven in CI. Select exactly one migration authority per schema; do not combine Drizzle Kit and node-pg-migrate migrations for the same tables.
5. Package choices are candidates, not pre-approved dependencies. Check current official documentation, maintenance, security advisories, license, runtime support and project conventions before adding packages.

## 4. Service boundaries and request flow

```text
Client
  |
  v
Main Hono API / BFF
  |-- request validation, correlation ID, rate limit
  |-- auth RPC (token introspection / identity claims)
  |-- payment RPC (authorized payment command)
  |
  +---- Auth service ---- Auth-owned PostgreSQL database
  |          |
  |          +---------- Redis (optional token/session cache)
  |
  +---- Payment service - Payment-owned PostgreSQL database
             |
             +---------- Redis (only idempotency coordination/cache where justified)

Prometheus <--- /metrics from each scrape-enabled service
Health probes ---> /health/live and /health/ready
OpenTelemetry ---> correlated traces across gateway and RPC boundaries
```

- The main app is an API gateway/BFF, not a shared data-access layer for every service.
- Each service owns its tables, migrations, credentials, and domain invariants. Prefer separate databases and database roles; at minimum enforce schema and role isolation. Do not let the gateway query service-owned tables.
- A service call crosses a versioned contract. Define protobuf/IDL or typed HTTP contract, error mapping, deadlines, authentication identity propagation, compatibility rules and contract tests.
- Avoid synchronous call chains that multiply availability dependencies. Set explicit timeouts, bounded retries only for safe/idempotent operations, circuit breaking where justified, and clear failure mapping.
- Do not make the payment service depend on auth database access. The gateway passes a verified identity/authorization context; the payment service still enforces payment-specific authorization and invariants.

## 5. Suggested project structure

Use a workspace/monorepo only when it matches the target repository. A possible layout:

```text
apps/
  api-gateway/
    src/app/
    src/routes/
    src/clients/
    src/middleware/
  auth-service/
    src/modules/identity/{domain,application,infrastructure,presentation}/
    migrations/
  payment-service/
    src/modules/payments/{domain,application,infrastructure,presentation}/
    migrations/
packages/
  contracts/
    proto/
    generated/
  observability/
  config/
infra/
  docker/
  compose/
  prometheus/
```

Keep route handlers thin. Use feature modules and explicit use cases. Keep domain code independent of Hono, gRPC libraries, PostgreSQL clients, Redis clients and Docker. Inject repository and service ports at the composition root. Do not introduce a DI container, CQRS, event sourcing or a generic repository without demonstrated need.

## 6. PostgreSQL ownership and migrations

- Use a separate database role and least-privilege grants for each service. Prefer separate databases when operationally practical.
- Use `node-pg-migrate` with migrations owned by the service that owns the schema. Keep migration files versioned beside that service.
- Run migrations as a **one-shot release/CI job**, not independently on every service replica at startup. Gate deployment on successful migration completion and provide a tested rollback/forward-fix plan.
- Use transactions for multi-row invariants. Choose constraints, indexes, isolation and locking based on actual concurrency requirements; an application pre-check alone does not prevent races.
- Use `NUMERIC(p,s)` for money, never JavaScript floating-point values as the canonical payment amount. Define currency and rounding rules explicitly.
- Payment commands require an idempotency key with a unique database constraint and a deterministic replay response. Persist state transitions and audit metadata.
- If a database write must reliably publish an event, use a transactional outbox or another justified consistency mechanism. Do not claim a DB transaction also commits a Redis write or remote RPC.
- Keep credentials in secret mounts or a secret manager, not source, image layers, Compose committed defaults or logs.

## 7. Redis usage and rate limiting

Redis is not the source of truth for users, payment state, balances or completed transactions.

Use it for explicitly disposable data such as short-lived cache entries, rate-limit state, ephemeral coordination and selected session/token caches. Define TTL, eviction, outage behavior, key namespace, privacy and invalidation rules.

For rate limiting:

1. Apply limits at the public gateway and optionally at sensitive service boundaries.
2. Choose a policy deliberately (fixed window, sliding window, token bucket) and document the trade-offs.
3. Use an atomic Redis Lua script or a proven Redis-backed limiter so increment and expiry cannot race. A separate `INCR` followed by `EXPIRE` is not an atomic policy.
4. Define keys by trusted client identity, route class and/or authenticated user. Do not trust arbitrary `X-Forwarded-For`; configure known proxy hops and derive the client IP only from trusted infrastructure.
5. Return HTTP 429 with a stable error shape and appropriate `Retry-After` metadata.
6. Decide fail-open versus fail-closed per route risk. For payment/auth abuse controls, fail-open must be an explicit security decision; Redis outage must not silently remove critical controls.
7. Test concurrent requests, expiry, Redis restart/outage, multiple gateway replicas and spoofed forwarding headers.

Do not use Express middleware in Hono. Use Hono middleware or a framework-neutral limiter adapter with a Redis implementation.

## 8. RPC security and TLS

- Use TLS for service-to-service transport. For internal services with strong workload identity requirements, prefer mutual TLS (mTLS).
- The server certificate must include the service DNS name in Subject Alternative Name (SAN). Clients verify the chain against a trusted CA and verify the expected server identity.
- For mTLS, clients present a certificate and servers verify it against the trusted client CA. Define certificate issuance, rotation, expiry alerts and revocation/replacement procedures.
- Never use insecure credentials in production. Never disable certificate verification to make local tests pass.
- Mount private keys and certificates at runtime through secret volumes/secret management; never bake private keys into Docker images or commit them.
- Propagate request/correlation IDs and trace context across RPC calls. Set per-call deadlines; classify transport errors separately from domain errors.
- Use authenticated service identity and authorization policy. TLS encrypts/authenticates the peer; it does not replace application authorization.

## 9. Docker and Bun Alpine

- Pin the Bun image to a tested version and preferably an immutable digest for release builds. Avoid `latest`.
- Use multi-stage builds when they reduce shipped files; install from the committed lockfile with frozen-lockfile semantics supported by the pinned Bun version.
- Run as a non-root user where the base image supports it. Copy only required runtime artifacts; use a `.dockerignore`.
- Do not put secrets in `ARG`, `ENV`, build context or image layers.
- Keep PostgreSQL and Redis data in named volumes for local development. Expose their ports only when host access is needed; production data services should not be publicly exposed.
- Compose `depends_on` is not a readiness guarantee unless health conditions are used. Add database/Redis health checks and service readiness checks.
- Provide graceful shutdown: stop accepting traffic, drain in-flight HTTP/RPC work, close RPC clients/servers, Redis clients and database pools.
- Test the exact final image architecture and runtime. Alpine/musl compatibility and native dependencies must be checked, not assumed.

## 10. Health, metrics, logs and traces

Expose separate health semantics:

- `GET /health/live`: process/event loop is alive; should not fail just because a downstream dependency is temporarily unavailable.
- `GET /health/ready`: service can safely receive traffic; check only required dependencies with short timeouts.
- `GET /metrics`: Prometheus text exposition where enabled and access-controlled appropriately.

Instrument:
- HTTP request count, latency histogram and status class;
- RPC request count, latency, deadline exceeded and transport error;
- PostgreSQL pool saturation, query latency and connection failures;
- Redis latency, command errors and connection state;
- rate-limit decisions;
- payment state transitions and business outcomes using non-sensitive labels.

Use bounded labels (route template, service, method, status class). Never label metrics with user IDs, tokens, email, payment IDs or raw URLs. Logs must be structured, correlated and redacted. Traces should cross gateway and RPC boundaries without recording credentials or sensitive payment data. Define retention, access control, alert ownership and runbooks.

## 11. Authentication and payment safeguards

- Store token hashes rather than raw bearer tokens when opaque tokens are persisted. Cache only the minimum verified claims and use short, explicit TTLs.
- Prefer local JWT signature verification when the architecture and revocation model permit it; use auth RPC introspection when centralized revocation/session checks are required. Document the selected trust model.
- Do not accept user identity from the request body. Derive it from authenticated context and verify authorization again at the payment boundary.
- Validate amount, currency, precision, ownership, payment state transitions and idempotency.
- Do not return internal RPC, database or provider error details to clients.
- Do not cache payment success as the authoritative payment record. PostgreSQL remains authoritative.

## 12. Implementation phases for future agents

| Phase | Work | Exit evidence |
|---|---|---|
| 0. Discovery | Inspect repo instructions, package manager, runtime, existing services, data model, auth, payment and deployment topology | Inventory, constraints, unknowns and ADRs |
| 1. Compatibility spike | Prove Hono + Bun, chosen RPC transport, PostgreSQL driver, Redis client, migrations and Alpine image | Minimal executable spike, pinned versions, CI evidence |
| 2. Contracts and boundaries | Define service ownership, RPC IDL, errors, identity propagation, deadlines and compatibility | Reviewed contracts and architecture decision |
| 3. Persistence | Add per-service schemas/roles, migrations, indexes, transactions, idempotency and outbox if needed | Migration tests, rollback/forward-fix plan, DB integration tests |
| 4. Security | TLS/mTLS, secret mounts, authZ, token handling and Redis failure policy | Certificate verification tests, negative auth tests, threat review |
| 5. Reliability | Redis-backed rate limits, timeouts, retries, circuit breaking only where needed | Concurrency, outage and multi-replica tests |
| 6. Observability | Health/readiness, metrics, traces, structured redacted logs, alerts and runbooks | Scrape/trace smoke tests and operational review |
| 7. Delivery | Compose/local stack, production image, graceful shutdown, CI and staged deployment plan | Reproducible build, integration suite, rollback evidence |

Agents must not skip discovery or choose a tool solely because it appeared in this reference conversation. Preserve established project decisions unless an ADR justifies change.

## 13. Testing and acceptance criteria

A future implementation is acceptable only when relevant checks are executed and evidence is attached:

- [ ] TypeScript strict typecheck, lint, unit tests and production build pass.
- [ ] Hono route tests cover validation, auth, authorization, error mapping and rate limiting.
- [ ] RPC contract tests cover success, invalid input, unauthenticated calls, deadlines, unavailable peers and incompatible contracts.
- [ ] TLS tests reject untrusted CA, wrong SAN, expired certificates and missing client certificates when mTLS is required.
- [ ] PostgreSQL integration tests cover migrations from empty/current schema, constraints, transaction rollback, concurrency and idempotent payment replay.
- [ ] Redis tests cover TTL, atomic rate-limit behavior, concurrency, restart/outage and chosen fail-open/closed behavior.
- [ ] Compose health checks gate readiness; liveness does not flap on downstream outages.
- [ ] Prometheus can scrape metrics; labels are bounded and contain no personal/payment identifiers.
- [ ] OpenTelemetry traces connect gateway and RPC spans; logs are structured and redact secrets.
- [ ] Final Bun Alpine images build and run as non-root, contain no secrets, and shut down gracefully.
- [ ] Independent read-only review, security review and rollback review are complete.
- [ ] No production deployment, destructive migration, credential rotation or protected merge occurs without human approval.

Report documentation, implementation, tests, independent verification and deployment as separate states. A documented plan is not an implemented or production-ready service.

## 14. Known limitations and correction of earlier illustrative snippets

The conversation's initial sample snippets are learning sketches, not production-ready code. Future agents must correct these issues rather than copy them:

- Do not use `@hono/postgres` as a presumed official adapter.
- Do not assume Bun supports every Node gRPC library; run a compatibility spike or separate the transport runtime.
- Do not install `express-rate-limit` into a Hono service.
- Do not use floating-point `FLOAT` for monetary values.
- Do not share one database user/schema across independently owned services by default.
- Do not query an assumed `users.token` column or store raw tokens without designing the auth model.
- Do not generate a self-signed certificate without service SANs and trust configuration and call it production TLS.
- Do not run schema migrations concurrently in every replica's startup path.
- Do not treat a shallow `/health` response as readiness or a Prometheus counter alone as complete observability.
- Do not expose Postgres/Redis ports publicly by default.

## 15. Rollback and failure handling

- Keep schema changes backward-compatible across rolling application versions; use expand/migrate/contract for breaking schema changes.
- Prefer forward fixes for production data migrations; destructive down migrations require explicit data-loss review and backup/restore evidence.
- On RPC failure, fail predictably with bounded deadlines; do not retry non-idempotent payment commands without idempotency protection.
- On Redis failure, apply the route-specific limiter/cache/session policy and emit an actionable alert.
- On certificate rotation failure, retain a tested overlap window for old/new trust roots and document recovery.
- Roll back application images independently from database migrations only when schema compatibility permits.
- Require human approval for production rollout, data-destructive operations, secret changes and merges.
