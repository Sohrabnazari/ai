---
name: technology-stack-discovery
description: Inspect and classify languages, frameworks, libraries, tooling, and engineering practices in a target repository. Use before technology selection, frontend/backend implementation planning, framework upgrades, or stack compatibility reviews.
---

# Technology stack discovery

Use this skill to understand the target project's actual technology stack and select only relevant engineering guidance. This is a discovery and decision procedure, not a command to install every technology in the catalog.

## Read first

1. Read applicable project instructions and the repository README.
2. Read `docs/frontend-engineering/technology-capability-catalog.md` from this kit when available.
3. Read relevant architecture decisions, manifests, lockfiles, compiler/build/test configuration, and CI workflows.
4. Load a framework-specific skill only when the task and project evidence require it.

## Required behavior

- Inspect before changing. Never infer adoption from a suggested technology list.
- Separate detected, declared, used, configured, tested, runtime-verified, candidate, and unknown states.
- Separate catalog presence, agent/tool runtime availability, project adoption, and demonstrated task performance. Never infer human or agent proficiency, years of experience, or production use from a title, degree, course, résumé/profile keyword list, or technology catalog.
- Treat profile screenshots and skill lists as discovery inputs only. Preserve only visible evidence; never guess hidden or omitted skills.
- Record exact versions only when observed.
- Distinguish direct dependencies from transitive dependencies and project-local dependencies from globally installed tools.
- Preserve the project's package manager, framework, architecture, and established conventions unless a concrete need justifies change.
- Use official documentation for the exact installed version before relying on version-sensitive APIs.
- Do not install, upgrade, migrate, or replace technologies merely because they appear in the catalog.
- Explain the problem, alternatives, compatibility, maintenance/security impact, acceptance criteria, and rollback before proposing adoption.
- Ask for human approval before consequential architecture or production changes.
- Never expose secrets, environment values, tokens, or private machine state while inventorying.


## NestJS / Node.js backend discovery

When NestJS is detected or explicitly selected, inspect:

- `package.json`, the active lockfile, `.nvmrc` / `.node-version`, `engines`, and the declared package manager;
- `nest-cli.json`, `tsconfig*.json`, `src/main.ts`, `app.module.ts`, and real feature modules;
- HTTP adapter, validation, authentication/authorization, and API documentation;
- database driver, ORM, schema, migration directory/configuration, and scripts;
- Redis client and actual uses (cache, sessions, rate limits, queues, locks);
- `.proto` contracts and gRPC clients/servers, if any;
- logger, Sentry initialization, Prometheus metrics, tracing, health endpoints;
- tests, Docker/Compose, CI workflows, and deployment migration jobs.

Classify each item as detected, declared, used, configured, tested, runtime-verified, candidate, or unknown. An architecture proposal is not evidence that Redis, gRPC, Sentry, Prometheus, or any production integration exists.

### Official NestJS Agent Skills

Use the official [NestJS Agent Skills](https://github.com/nestjs/agent-skills) as the version-specific source for Nest APIs. They cover project setup, features, authentication, data, testing, and production; current skill IDs include `nestjs`, `nestjs-feature`, `nestjs-auth`, `nestjs-data`, `nestjs-testing`, and `nestjs-production`.

For an existing project, the documented installer is:

~~~bash
npx @nestjs/skills@latest add --agent all
~~~

This changes project skill directories. Do not run it without owner approval. Review compatibility, license, provider support, and file changes first. Keep this generic skill as the provider-neutral discovery/decision layer; do not copy or fork the official framework recipes.

For a new project, inspect the installed Nest CLI's `nest new --help` and select its `--skills` option deliberately. Do not assume defaults across CLI versions. Current CLI versions may also scaffold NestJS Observe without linking it; it sends nothing until explicitly linked. Use `--no-observe` when the project intentionally excludes that integration.

### Backend stack decision rules

- For Node.js projects, use an Active LTS or Maintenance LTS release; verify the current schedule and align local, CI, and container versions. For Bun projects, pin the exact Bun runtime separately from the package manager and verify every runtime-sensitive dependency.
- Preserve TypeScript strictness and the existing module system.
- Prefer a modular monolith before independent services.
- For PostgreSQL + Drizzle, select one migration authority. The example profile uses Drizzle for typed queries and `node-pg-migrate` for migrations; do not also apply Drizzle Kit migrations to the same schema.
- Use Redis for justified cache, sessions, rate-limit state, and queues; PostgreSQL remains the source of truth for durable commerce records.
- Nest's default throttler storage is in-memory. Multi-instance deployments need compatible shared Redis storage and tests for proxy IP and authenticated-user tracking.
- Distinguish Hono's typed `hono/client` RPC (HTTP API type sharing for TypeScript clients) from network RPC such as gRPC/Protobuf or ConnectRPC. Select network RPC only after real service boundaries and interoperability requirements exist.
- Bun 1.4 release notes report compatibility improvements for `@grpc/grpc-js` and ConnectRPC in specified proxy/load-balancer scenarios; this is not blanket certification for every gRPC feature or dependency version. Verify the exact client/server, HTTP/2, TLS/mTLS, deadlines, streaming and deployment path.
- For `node-pg-migrate`, distinguish Bun package installation from migration runtime support. Its published getting-started prerequisites specify Node.js 22.12+; use a Node migration job by default when the application runtime is Bun unless the exact Bun CLI/migration workflow has passed CI integration tests.
- Use gRPC only after real service boundaries exist. Secure production traffic with TLS and mTLS when mutual workload identity is required.
- Keep logs, error tracking, metrics, traces, and health checks distinct; avoid overlapping stacks without a reason.
- Run migrations once as an ordered deployment job before replicas. A local single-process prestart script is acceptable for development, not as a per-replica production migration strategy.
- Verify native module compatibility before choosing Alpine.

## Output

For a focused task, provide only a concise relevant inventory:

- language/framework/runtime and observed versions;
- relevant libraries and tooling;
- evidence state and source paths;
- project conventions to preserve;
- relevant skill(s) and validation commands;
- unknowns, risks, and any justified technology proposal.

Do not generate a full stack report for a trivial change. Do not describe a candidate as installed, supported in production, or verified without evidence.

## Agent boundaries

This skill does not own dependency manifests, project architecture, task state, provider routing, or deployment. The target repository remains authoritative for project adoption. This skill provides discovery and decision guidance only.
