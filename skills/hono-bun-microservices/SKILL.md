---
name: hono-bun-microservices
description: Design, implement, secure, and verify TypeScript microservices built with Hono and Bun, including RPC, PostgreSQL migrations, Redis rate limiting, Docker, TLS, health checks, and observability. Use when a project uses or is evaluating Hono, Bun, gRPC/Protobuf or another service RPC transport together with PostgreSQL, Redis, Docker Compose, TLS, Prometheus or OpenTelemetry.
---

# Hono + Bun microservices engineering

Use this skill when a project uses or is evaluating Hono, Bun, gRPC/Protobuf or another service RPC transport, PostgreSQL, Redis, Docker Compose, TLS, Prometheus or OpenTelemetry.

## Required reading

Read the canonical implementation blueprint before making architecture or dependency decisions:

- `references/engineering-blueprint.md` (bundled with this skill; canonical implementation specification)
- `docs/hono-bun-microservices-engineering.md` (repository entry point)
- `packs/production-engineering/guides/backend-architecture-fundamentals.md`
- `packs/production-engineering/guides/express-to-hono-reservation-case-study.md`
- `packs/production-engineering/agents/backend-developer.md`
- Target project's `AGENTS.md`, architecture decisions, package manifests and deployment files.

The blueprint is a reusable specification, not evidence that any runtime or library combination is already implemented or verified.

## Workflow

1. **Inspect:** identify the actual runtime, package manager, lockfile, Hono adapter, current service boundaries, database schemas, auth model, Docker setup and existing observability. Read repository instructions before commands.
2. **Verify compatibility:** check official documentation and current supported versions. Prove Bun compatibility for the selected PostgreSQL driver, Redis client, `node-pg-migrate`, RPC transport and Alpine image. In particular, do not assume `@grpc/grpc-js` is production-compatible with Bun without an executable test.
3. **Design:** document service ownership, RPC contract, authentication context, error contract, deadlines, data ownership, migration strategy, Redis outage behavior, TLS identity and observability requirements. Use ADRs for consequential decisions.
4. **Plan:** split work into bounded tickets with non-overlapping `owner_files`, dependencies, acceptance criteria and rollback notes. Use the existing Production Engineering roles and task/evidence contracts.
5. **Implement:** keep Hono routes thin; use feature modules and explicit use cases; keep domain code framework-independent; isolate database and Redis adapters; never let the gateway access service-owned tables.
6. **Secure:** use TLS and mTLS where required, verify certificate SAN/CA, mount secrets at runtime, apply least-privilege database roles, avoid raw-token persistence, and require payment idempotency.
7. **Verify:** run unit, contract, integration, concurrency, TLS-negative, migration, container and observability tests. Test Redis outage and RPC timeout behavior. Capture exact commands, exit codes and evidence.
8. **Review:** request independent read-only code review and security review. Fix verified findings, record unresolved risks and request human approval for destructive migrations, secret changes, production deployment and protected merges.

## Non-negotiable implementation rules

- Hono's type-safe RPC pattern is not gRPC. Select the network protocol deliberately.
- Do not use Express middleware in Hono.
- Use `node-pg-migrate` only after confirming its Bun/Node execution path; run migrations as a one-shot release job, not concurrently at every replica startup.
- Use Redis atomic scripts or a proven atomic limiter; do not separate increment and expiry operations.
- Never use floating-point values as the canonical representation of money.
- Keep PostgreSQL authoritative for identity/payment records; Redis is ephemeral.
- Give services separate data ownership and least-privilege credentials.
- Use explicit RPC deadlines, bounded retries and idempotency.
- Distinguish liveness from readiness; metrics need bounded labels and redaction.
- Pin toolchain and container versions; do not copy obsolete lockfile or Docker examples blindly.
- Never claim a capability is implemented, tested, verified or deployed without evidence.

## Expected deliverables

For an implementation task, produce:

- repository and compatibility inventory;
- architecture decisions and service/RPC/data ownership diagram;
- phased tickets with file ownership;
- migration and rollback plan;
- source changes and tests;
- exact validation commands/results;
- independent review findings;
- operational health, metrics, trace and runbook evidence;
- remaining risks and human approval gates.

For a planning-only task, produce the specification and explicitly mark runtime implementation as not started.
