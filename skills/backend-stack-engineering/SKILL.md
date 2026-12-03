---
name: backend-stack-engineering
description: Design, implement, review, or containerize TypeScript and JavaScript backend systems using Bun or Node.js, Hono, PostgreSQL, Drizzle, Redis, Winston, Sentry, Docker, and independently deployed Next.js frontends.
---

# Backend stack engineering

Use this skill for backend architecture, runtime/framework selection, database/cache integration, observability, Docker packaging, and backend/frontend service boundaries. It is a decision and implementation workflow, not a mandate to use every technology listed.

## Read first

1. Read the target repository's README, AGENTS.md, architecture decisions, package manifests, lockfiles, scripts, CI and deployment files.
2. Inspect existing backend/frontend boundaries, language, runtime, package manager, framework, database, cache, logging, monitoring and Docker configuration.
3. Read the production-engineering pack's `guides/backend-architecture-fundamentals.md`.
4. Read `packs/production-engineering/guides/typescript-service-stack.md` (or the installed `.ai/vendor/packs/production-engineering/guides/typescript-service-stack.md`) for Bun/Hono/Next.js/PostgreSQL/Redis/Drizzle/Winston/Sentry/Docker reference decisions.
5. Check official documentation for the exact installed versions before using runtime-sensitive APIs. Treat examples as templates, not proof of compatibility.

## Decision rules

- Preserve the target language and package manager. TypeScript is preferred for new examples, but do not rewrite an existing JavaScript, PHP or other-language service without an approved migration.
- Bun and Node.js are distinct runtimes. Verify each native addon, instrumentation library, transport and process API under the pinned runtime.
- Hono is an HTTP framework, not an architecture. Keep routes thin and business rules in framework-independent use cases/domain code.
- Next.js and Hono may be independently built/deployed services. Define API origin, server-side proxy, authentication, CORS/CSRF and cookie boundaries explicitly.
- PostgreSQL owns durable relational truth. Drizzle belongs in infrastructure; inspect constraints, indexes, transactions and migration safety before implementation.
- Redis is not automatically required by both frontend and backend. Start with one deployment only when workloads and trust boundaries permit; use prefixes and ACLs. Separate deployments when independent scaling, persistence, resource or failure isolation is required.
- Keep Winston optional. If selected with Bun, test its transports on the pinned runtime. Use structured stdout/stderr logs; do not assume a Winston transport is a Sentry integration.
- Use the official Sentry SDK for the actual runtime/framework. Capture unhandled request exceptions once; do not turn arbitrary log strings into exceptions or report expected 4xx errors as incidents.
- Docker Alpine is an optimization only after native dependencies have been tested against musl. Use multi-stage builds, pinned images, non-root users, .dockerignore, health checks and no secrets in image layers.
- Do not run migrations automatically from every API replica. Use a controlled release step and record rollback/forward-fix behavior.
- Do not expose server-only environment variables, internal Docker service DNS, database or Redis credentials to browser code.

## Execution sequence

1. **Inspect:** inventory exact files, versions, commands, service topology and unknowns. Do not read secrets.
2. **Design:** record service boundaries, runtime/package-manager decisions, data ownership, cache semantics, observability, failure modes and deployment constraints.
3. **Plan:** split work into bounded tasks with disjoint owner_files, dependencies and acceptance evidence.
4. **Implement:** change one vertical slice at a time, reuse established patterns and add tests at the appropriate boundary.
5. **Verify:** run type-check, lint, unit/integration/HTTP tests, migration checks, container build/smoke tests and security scans as applicable.
6. **Review:** use an independent reviewer; inspect the actual diff and failure behavior.
7. **Deliver:** report exact commands, exit codes, changed paths, compatibility evidence, risks and remaining work. Ask before destructive migrations, pushes, merges or production deployment.

## Required outputs

For a non-trivial stack adoption, produce:
- Current-state inventory and unknowns.
- Architecture/service-boundary decision record.
- Runtime and dependency compatibility matrix.
- Database/Redis data ownership and failure policy.
- Observability and redaction policy.
- Docker/Compose deployment reference and rollback plan.
- Test matrix and acceptance evidence.

Never claim a runtime, dependency, Docker image, migration or deployment is verified unless the corresponding command or external evidence was actually observed.
