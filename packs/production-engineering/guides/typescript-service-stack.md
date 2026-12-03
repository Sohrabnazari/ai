# TypeScript service stack: Bun, Hono, Next.js, PostgreSQL, Redis, and observability

**Status:** reusable implementation guidance and reference configuration. Examples are starting points, not a preselected architecture for every project.

This guide extends the existing backend architecture fundamentals and production-engineering pack. It does not create an application directory, deploy infrastructure, or claim that the example stack has been executed in a target application.

## 1. Stack and language support

| Concern | Option | Responsibility | Decision rule |
|---|---|---|---|
| Language | TypeScript / JavaScript | Application code | Follow the target repository; preserve its language and module system |
| Backend runtime/toolchain | Bun | Runtime, package manager, test runner, scripts | Pin a tested version and validate native/Node-compatible dependencies |
| Backend HTTP | Hono | HTTP routing and middleware | Use the runtime adapter matching deployment |
| Frontend | Next.js | UI, SSR, routing and frontend server | Keep separately built/deployed when ownership or scaling is independent |
| Frontend runtime | Node.js LTS | Production Next.js server | Prefer supported Node deployment unless the exact Bun/Next combination is tested |
| Relational storage | PostgreSQL | Durable system-of-record data | Model constraints and transactions before relying on caches |
| Data access | Drizzle ORM + postgres.js or node-postgres | Typed SQL and migrations | Select driver after checking runtime, pool, TLS and deployment requirements |
| Cache / coordination | Redis | Cache, rate limits, sessions, queue backend | Define durability and access boundaries per workload |
| Application logs | Winston (optional) | Structured logs to stdout/stderr | Test compatibility and transports under the pinned Bun version |
| Error/performance monitoring | Sentry | Exceptions, traces, metrics and supported logs | Use runtime/framework-specific SDK packages |
| Containers | Docker multi-stage builds | Reproducible runtime images | Pin base image versions/digests and run as non-root |

Bun and Node.js are distinct runtimes. Bun implements a broad subset of Node.js APIs, but compatibility does not guarantee that every native addon, instrumentation hook or transport works unchanged. Test the actual dependency set on the pinned Bun version. The Bun package manager can be used independently from the production runtime of another service.

Do not force a monorepo, shared package manager or common runtime merely because both applications use TypeScript. Keep separate package manifests and lockfiles when applications are independently built.

## 2. Recommended boundaries

~~~text
repository/
  backend/                 # Bun + Hono API
    src/
      app/                 # Hono app composition and middleware
      config/              # validated environment configuration
      modules/             # feature-oriented modules
      infrastructure/      # Drizzle, Redis and external adapters
      server.ts
    drizzle/               # reviewed SQL migrations
    Dockerfile
  frontend/                # Next.js application
    app/
    components/
    lib/
    Dockerfile
    next.config.ts
  compose.yaml
~~~

Request flow:

~~~text
HTTP request
  -> Hono route + request validation
  -> application use case
  -> domain policy
  -> application port
  -> Drizzle / Redis / external adapter
~~~

Domain and application policy must not import Hono request/response objects, Drizzle query builders, Redis clients, Winston or Sentry SDKs. The composition root wires infrastructure adapters into use cases. Do not create empty layers or a DI container without a concrete need.

The Next.js frontend calls the API through a deliberate public origin or server-side proxy. Browser code must never connect directly to PostgreSQL or Redis.

## 3. PostgreSQL and Drizzle

Install dependencies in the backend package:

~~~bash
bun add drizzle-orm postgres
bun add -d drizzle-kit
~~~

Example connection module:

~~~ts
import postgres from "postgres";
import { drizzle } from "drizzle-orm/postgres-js";
import * as schema from "./schema";

const client = postgres(process.env.DATABASE_URL!, {
  max: Number(process.env.DB_POOL_MAX ?? 10),
  idle_timeout: 20,
  connect_timeout: 10,
});

export const db = drizzle({ client, schema });
~~~

Validate required environment variables before creating the connection. Do not use a blanket TLS setting without checking the target database's requirements. Configure pool size against the database connection budget and app replica count.

Suggested scripts:

~~~json
{
  "scripts": {
    "dev": "bun --watch src/server.ts",
    "start": "bun run src/server.ts",
    "test": "bun test",
    "typecheck": "tsc --noEmit",
    "db:generate": "drizzle-kit generate",
    "db:migrate": "drizzle-kit migrate"
  }
}
~~~

Migration policy:

1. Inspect current schema, relationships, indexes, constraints, data volume and transaction behavior.
2. Generate migrations from the reviewed schema.
3. Read and review generated SQL; generated SQL is not automatically safe.
4. Test migrations against a disposable database and representative data.
5. Run migrations as a controlled release step or one-off job, not independently from every API replica at startup.
6. Back up before destructive changes and define a rollback/forward-fix plan.
7. Test transaction and concurrency guarantees at the database boundary.

**Choose one migration authority per schema.** The sample scripts above use Drizzle Kit. If the project selects `node-pg-migrate` instead, remove/disable the Drizzle Kit migration scripts for that schema and keep Drizzle only as the query layer. The `node-pg-migrate` getting-started guide lists Node.js 22.12+ as a prerequisite while allowing installation with Bun; for a Bun application, use a pinned Node.js one-shot migration job unless the exact Bun CLI execution has passed CI integration tests. Never run both migration systems against the same schema.

Use database constraints and transactions for invariants. An application-level "check then insert" is not a concurrency guarantee.

## 4. Redis: one instance or separate instances?

**Default:** one Redis deployment can serve multiple workloads when resource use, availability and trust boundaries are compatible. Separate key namespaces and ACL users by workload.

Example key conventions:

- `product:api:cache:*
- `product:api:rate-limit:*
- `product:api:session:*
- `product:web:cache:*
- `product:jobs:*

Use separate credentials/ACL users with only required command and key-pattern permissions. Key prefixes prevent accidental collisions; ACLs provide access control. A prefix by itself is not a security boundary.

| Situation | Recommendation |
|---|---|
| Next.js does not need Redis directly | Only the API connects to Redis |
| Next.js server needs a small cache/session store and workload is modest | Shared Redis deployment, distinct key prefix and ACL user |
| Queue traffic can exhaust cache/session capacity | Separate Redis deployment or independently provisioned queue service |
| Different persistence, retention, backup or eviction policies | Separate deployments |
| Different trust zones, tenants or operators | Separate deployments and credentials |
| Independent scaling, high availability or failure isolation is required | Separate deployments |

Do not use Redis logical database numbers as a security boundary. Do not expose Redis credentials, hostnames or ports through `NEXT_PUBLIC_*` variables. Redis is server-side infrastructure.

Treat data classes deliberately:
- Disposable cache: eviction is expected; no persistence may be appropriate.
- Sessions: define expiration, revocation, encryption/signing and persistence requirements.
- Rate-limit counters: define TTL and acceptable reset behavior.
- Queues: define delivery semantics, retry/dead-letter policy, persistence and recovery before sharing a cache instance.

## 5. Winston and Sentry together

Use separate responsibilities:

- **Winston:** application events and structured operational logs. Prefer JSON to stdout/stderr so Docker and the platform log collector can capture them.
- **Sentry:** unhandled exceptions, request tracing, performance, supported metrics and error-linked logs.

For Hono on Bun, use the official Hono SDK and matching Bun peer dependency:

~~~bash
bun add @sentry/hono @sentry/bun
~~~

Minimal Hono integration:

~~~ts
import { Hono } from "hono";
import { sentry } from "@sentry/hono/bun";

const app = new Hono();

app.use(
  "*",
  sentry(app, {
    dsn: process.env.SENTRY_DSN,
    environment: process.env.NODE_ENV ?? "development",
    tracesSampleRate: Number(process.env.SENTRY_TRACES_SAMPLE_RATE ?? 0.1),
  }),
);

app.get("/health/live", (c) => c.json({ status: "ok" }));

app.get("/debug/sentry", () => {
  throw new Error("Sentry integration verification");
});

export default app;
~~~

Use the Bun-specific Hono entry point and keep `@sentry/hono` and its runtime peer dependency on compatible versions. Hono middleware captures unhandled errors through Hono's error lifecycle; do not also capture the same exception manually in every route. For errors outside the Hono request lifecycle (for example, a background worker boundary), capture the actual Error object once.

Winston can write JSON logs independently:

~~~ts
import winston from "winston";

export const logger = winston.createLogger({
  level: process.env.LOG_LEVEL ?? "info",
  defaultMeta: { service: "api" },
  format: winston.format.combine(
    winston.format.timestamp(),
    winston.format.errors({ stack: true }),
    winston.format.json(),
  ),
  transports: [new winston.transports.Console()],
});
~~~

Example use outside the Hono request lifecycle:

~~~ts
import * as Sentry from "@sentry/bun";

try {
  await runBackgroundTask();
} catch (error) {
  logger.error("Background task failed", { err: error });
  // Capture once here because this failure is outside Hono's request handler.
  Sentry.captureException(error);
}
~~~

Do not implement a transport that calls `captureException(info.message)`: a string log line is not an exception and loses the original stack/context. Do not forward every Winston message as a Sentry issue. If Sentry log ingestion is required, implement and test an explicit supported log bridge; do not assume Winston is covered by Sentry's documented Bun integrations. Pino has a documented Sentry integration path and can be evaluated if native log correlation is a priority.

Operational rules:
- Add request/correlation IDs and stable service/environment/release fields.
- Redact authorization headers, cookies, passwords, tokens, DSNs, connection strings and sensitive request/response fields.
- Do not log full request bodies by default.
- Keep expected validation/authorization failures out of noisy exception reporting.
- Use lower trace sampling in production than in local development; choose rates from traffic, cost and diagnostic needs.
- Keep Sentry DSNs and auth tokens in server-side environment/secret storage. A public client DSN is not a substitute for secret management.

## 6. Multi-stage Docker images

### Bun + Hono backend

This example uses the official Bun Alpine image. Pin the exact Bun tag (and preferably its digest) in a real project. If the repository uses `bun.lockb`, adapt the lockfile copy; modern Bun projects normally use `bun.lock`.

~~~dockerfile
FROM oven/bun:1-alpine AS base
WORKDIR /app

FROM base AS build
COPY package.json bun.lock ./
RUN bun install --frozen-lockfile
COPY . .
RUN bun run typecheck
RUN bun test

FROM base AS production-deps
COPY package.json bun.lock ./
RUN bun install --frozen-lockfile --production

FROM base AS runner
ENV NODE_ENV=production
COPY --from=production-deps --chown=bun:bun /app/node_modules ./node_modules
COPY --from=build --chown=bun:bun /app/src ./src
COPY --from=build --chown=bun:bun /app/package.json ./package.json
USER bun
EXPOSE 3000
CMD ["bun", "run", "src/server.ts"]
~~~

The final image contains production dependencies and runtime source, not the build toolchain. Keep migration tooling in a separate release job/image if it is not needed at runtime.

### Next.js frontend

Enable standalone output in `next.config.ts`:

~~~ts
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
};

export default nextConfig;
~~~

Example for a frontend using npm and a committed `package-lock.json`:

~~~dockerfile
# Replace major aliases with an exact tested patch tag and digest for production.
FROM node:24-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

FROM node:24-alpine AS build
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
ENV NEXT_TELEMETRY_DISABLED=1
RUN npm run build

FROM node:24-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production
ENV NEXT_TELEMETRY_DISABLED=1
ENV HOSTNAME=0.0.0.0
ENV PORT=3000
RUN addgroup -S -g 1001 nodejs && adduser -S -u 1001 nextjs
COPY --from=build --chown=nextjs:nodejs /app/public ./public
COPY --from=build --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=build --chown=nextjs:nodejs /app/.next/static ./.next/static
USER nextjs
EXPOSE 3000
CMD ["node", "server.js"]
~~~

If the project has no `public/` directory, omit that COPY line. If it uses pnpm or Bun, use the matching frozen lockfile and install commands in the dependency/build stages; do not mix package managers. Alpine uses musl libc. If a native dependency or image-processing package fails on musl, use a compatible Debian slim image rather than adding arbitrary compatibility packages.

### Docker build hygiene

Add a `.dockerignore` in each app directory. Exclude at least:

~~~text
node_modules
.next
dist
coverage
.git
.env
.env.*
!.env.example
secrets
*.log
~~~

Never copy secrets into build context or bake them into image layers. Run application containers as non-root, use read-only filesystems where practical, expose only required ports, pin base images, scan images, and define graceful shutdown behavior.

## 7. Compose topology and service health

The following is a development/reference topology. Production secrets, network policies, backups, TLS, resource limits and availability must be designed for the deployment environment.

~~~yaml
services:
  api:
    build: ./backend
    environment:
      NODE_ENV: production
      PORT: "3000"
      DATABASE_URL: postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@postgres:5432/${POSTGRES_DB}
      REDIS_URL: redis://:${REDIS_PASSWORD}@redis:6379
      SENTRY_DSN: ${SENTRY_DSN:-}
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    expose:
      - "3000"
    networks:
      - app
      - data
    healthcheck:
      test: ["CMD", "bun", "-e", "fetch('http://127.0.0.1:3000/health/live').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"]
      interval: 15s
      timeout: 3s
      retries: 5
      start_period: 10s
    restart: unless-stopped

  web:
    build: ./frontend
    environment:
      NODE_ENV: production
      PORT: "3000"
      INTERNAL_API_URL: http://api:3000
    depends_on:
      api:
        condition: service_healthy
    ports:
      - "3001:3000"
    networks:
      - app
    restart: unless-stopped

  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: ${POSTGRES_USER:?set POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?set POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB:?set POSTGRES_DB}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U \"${POSTGRES_USER}\" -d \"${POSTGRES_DB}\""]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    command: ["redis-server", "--appendonly", "yes", "--requirepass", "${REDIS_PASSWORD:?set REDIS_PASSWORD}"]
    networks:
      - data
    healthcheck:
      test: ["CMD", "redis-cli", "-a", "${REDIS_PASSWORD}", "ping"]
      interval: 10s
      timeout: 3s
      retries: 5
    restart: unless-stopped
    # Add a named volume only when Redis data must survive container replacement.
    # For disposable cache-only Redis, omit persistence and the volume.

networks:
  app:
  data:
    internal: true

volumes:
  postgres_data:
~~~

The Redis password shown in this compact development example is passed as a server argument; for production, prefer a mounted Redis ACL/config secret and a managed secret store rather than exposing credentials in process arguments. PostgreSQL URL credentials containing reserved characters must be URL-encoded. The Compose service image tags shown are readable major-version aliases; pin exact tested patch tags and image digests for production. Compose interpolation values must be supplied through a protected local `.env` file or the deployment secret mechanism; never commit real values. For cache-only Redis, remove append-only persistence and do not add a volume. For durable queues or sessions, define and test persistence, backup and recovery.

The Compose example deliberately does not publish PostgreSQL or Redis ports to the host. Add local-only port mappings through a development override when needed. The API and web containers communicate using service DNS names; a browser cannot resolve `http://api:3000`. Use an external API origin or a Next.js server-side proxy for browser requests.

## 8. Health, security and operations

- Separate liveness from readiness. Liveness should not fail merely because PostgreSQL or Redis is temporarily unavailable; readiness should reflect dependencies required to serve the request.
- Use bounded connection pools, request timeouts, graceful shutdown and retry budgets.
- Do not retry non-idempotent writes without an idempotency strategy.
- Apply authentication and authorization at the API boundary; do not trust the frontend to enforce access.
- Use Redis ACL users/key patterns and PostgreSQL least-privilege roles.
- Keep PostgreSQL as the source of truth. Cache invalidation and Redis availability must not silently weaken data correctness.
- Add metrics for request latency/error rate, database pool saturation, query latency, Redis latency/evictions, queue depth, memory and container restarts.
- Test backup/restore, migration rollback or forward-fix, Redis loss, database loss, dependency timeout and graceful termination.
- Keep frontend and backend Sentry projects/releases distinguishable; source maps and release identifiers must match deployed artifacts.

## 9. Implementation plan for a future agent

| Phase | Work | Acceptance evidence |
|---|---|---|
| S0 — Inspect | Read README, architecture, package manifests, lockfiles, scripts, existing Docker/Compose, deployment and CI | Inventory with exact paths, versions and unknowns; no changes |
| S1 — Decide | Confirm runtime per service, package manager, API boundary, database driver, Redis workloads, logging and Sentry policy | Approved ADR; sample stack is not mandatory |
| S2 — Backend foundation | Add Hono app factory, validated config, Drizzle connection, migrations, Redis adapter and health endpoints | Unit/HTTP/integration tests; migration review; connection lifecycle tests |
| S3 — Observability | Add structured logs, request IDs, Sentry Hono/Bun middleware and redaction | Error-capture smoke test; no duplicate events; secret-redaction tests |
| S4 — Frontend boundary | Configure separate Next.js build, API proxy/origin, server-only environment and error monitoring | Browser cannot access internal service names or secrets; SSR/API integration tests |
| S5 — Containers | Add multi-stage images, non-root runtime, .dockerignore, health checks and private networks | Reproducible builds, image scan, container smoke tests and graceful shutdown |
| S6 — Operations | Validate migration, backup/restore, cache/queue failure, scaling and rollback | Runbook and disposable-environment evidence; production approval remains human-owned |

## 10. Acceptance checklist

- [ ] Existing project conventions and runtime/package versions were inspected before choosing this stack.
- [ ] Backend and frontend have explicit ownership and independently reproducible builds.
- [ ] TypeScript types and runtime validation exist at trust boundaries.
- [ ] Domain/application code is independent of Hono, Drizzle, Redis and observability libraries.
- [ ] Drizzle migrations are reviewed and run through a controlled release step.
- [ ] Redis data classes, key prefixes, ACLs, persistence and failure behavior are documented.
- [ ] Browser bundles contain no database/Redis credentials or internal service URLs.
- [ ] Sentry uses the correct runtime/framework SDK; exceptions are captured once and sensitive data is redacted.
- [ ] Winston (if selected) works under the pinned Bun version and writes structured logs to stdout/stderr.
- [ ] Docker images are multi-stage, pinned, non-root and contain no secrets or development dependencies.
- [ ] Compose dependencies have health checks; databases are not exposed publicly by default.
- [ ] Unit, integration, HTTP, migration, container and failure-mode checks have recorded commands and exit codes.
- [ ] Independent review and human approval gates remain in place.

**Status boundary:** this guide and its examples are reusable documentation. They do not mean a project has adopted the stack, built images, run migrations, passed compatibility tests or deployed services.
