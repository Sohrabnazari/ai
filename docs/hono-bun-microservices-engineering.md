# Hono + Bun microservices engineering blueprint

This is the repository-facing entry point for the reusable `hono-bun-microservices` skill.

The complete, installable implementation specification is maintained in the skill bundle:

- [Engineering blueprint](../skills/hono-bun-microservices/references/engineering-blueprint.md)
- [Skill instructions](../skills/hono-bun-microservices/SKILL.md)

Install the skill with:

```bash
npx skills add Sohrabnazari/ai --skill hono-bun-microservices -y -a claude-code
```

The skill and reference are documentation-only. They do not install dependencies or implement services. Future agents must inspect the target repository, verify current tool/runtime compatibility, create a phased plan, implement incrementally, and provide independent test evidence.

The blueprint explicitly covers Hono and Bun compatibility, the distinction between Hono RPC and gRPC, service boundaries, PostgreSQL ownership and `node-pg-migrate`, Redis-backed atomic rate limiting, TLS/mTLS, Bun Alpine containers, health checks, Prometheus/OpenTelemetry, security, payment idempotency, acceptance criteria, and rollback.
