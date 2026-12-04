# Effect-TS contract-first service architecture

**Status:** reusable architecture and implementation guidance. This is an optional TypeScript stack profile, not a platform-wide mandate and not a running implementation.

**Source:** synthesized from the user-provided video subtitle transcript (439 lines). Statements about Effect API names and version behavior are source-derived and must be checked against the exact Effect release and official documentation before implementation.

## 1. Purpose and fit

The video demonstrates using Effect as a shared foundation for TypeScript services. Its central value is explicit effect semantics: an operation describes its success value, typed failure channel, and required dependencies. This makes application behavior and dependency boundaries more visible to developers, reviewers, and coding agents.

The architecture is useful when a TypeScript system has several interfaces over the same business capabilities:

- A browser application calling internal RPC operations.
- Public or partner-facing HTTP APIs.
- Remote MCP tools for external agents.
- CLIs used by developers, operators, and coding agents.
- AI operations that need provider substitution, structured outputs, retries, timeouts, and evaluations.
- Background operations that outlive a normal request.

Do not adopt Effect only because a video uses it. Compare it with the target project's existing framework, validation library, service composition, team familiarity, runtime support, bundle budget, and operational needs. Keep existing Hono/Bun, NestJS, Node.js, Laravel, or other application guidance authoritative unless an approved architecture decision selects Effect.

## 2. Design principles extracted from the video

1. **Make failure and dependency behavior explicit.** An operation should make its success type, expected failures, and required services inspectable.
2. **Define contracts before handlers.** Inputs, successful outputs, and expected errors are specified and validated at the boundary.
3. **Keep business logic behind interfaces.** HTTP, RPC, MCP, CLI, and AI adapters call shared tested services rather than reimplementing domain rules.
4. **Test data access independently.** Database queries and transaction behavior are tested against a disposable database with deterministic seed data.
5. **Generate documentation from contracts.** API descriptions and OpenAPI output should be derived from the same source used for validation and handler typing.
6. **Keep transport choices replaceable.** Moving an operation from RPC to HTTP API or MCP should require a new adapter, not a rewrite of the business capability.
7. **Separate short request work from durable work.** Long-running, scheduled, or resource-intensive work needs explicit lifecycle, progress, retry, cancellation, and recovery semantics.
8. **Treat agent interfaces as product interfaces.** MCP tools and CLIs need descriptions, schemas, authentication, authorization, error behavior, and compatibility guarantees.
9. **Evaluate AI operations like software.** Structured outputs, repeatable test cases, provider comparisons, and regression checks are part of delivery.
10. **Choose the simplest topology that satisfies the workload.** The video explicitly warns that its multi-service architecture can be overkill.

## 3. Suggested repository structure

The video begins with two top-level areas: deployable/executable applications and reusable packages.

```text
repository/
  apps/
    web/                 # React / Next.js user interface
    api/                 # Public or partner HTTP API
    rpc/                 # Internal UI-facing RPC runtime, if separately deployed
    mcp/                 # Remote MCP server
    cli/                 # Developer/operator/agent CLI
    operations/          # Long-running workflow API or worker, when justified
  packages/
    contracts/           # Schemas, API groups, RPC groups, MCP tool definitions
    domain/               # Domain policies and business invariants
    services/             # Application use cases and orchestration
    database/             # Schema, migrations, queries, transaction helpers
    integrations/         # External service/provider adapters
    ai/                   # Provider-independent AI operations and evaluations
    observability/        # Shared tracing/logging conventions, if justified
  tests/
    contract/
    integration/
    fixtures/
```

This is a conceptual layout, not a required folder generator. Start with only the packages and apps that have real consumers. Do not create a package for every abstraction or deploy an independent service for every interface.

### Package ownership

| Package | Owns | Must not own |
|---|---|---|
| contracts | Runtime schemas, input/output/error definitions, endpoint/RPC/tool metadata | Business persistence or transport-specific secrets |
| database | Data model, migrations, typed queries, transaction boundaries, query integration tests | HTTP handlers or UI state |
| domain | Business invariants and domain-level decisions | Framework request/response objects |
| services | Use cases, orchestration, dependency requirements | Duplicated transport contracts |
| integrations | External API/provider adapters, timeouts and retry policy | Domain policy decisions |
| ai | Reusable AI operations, provider layers, structured output schemas, eval fixtures | Provider credentials or a second agent orchestrator |

The exact package boundaries should follow cohesion and dependency direction. A small project may keep these as modules in one application until independent reuse or deployment is justified.

## 4. Contract-first API, RPC, MCP, and CLI

The video uses Effect Schema as the common validation/type foundation. Its examples define a boundary contract first, then implement a handler that receives validated input and returns the declared success/error shape.

### Public HTTP API

Use API contracts when external consumers depend on stable behavior.

- Define method, path, input schema, success schema, and expected error schemas.
- Add descriptions and metadata needed for generated documentation.
- Compose endpoint groups into the application API.
- Implement handlers against the contract.
- Generate an OpenAPI-compatible specification from the same contract source.
- Render documentation through a maintained UI such as Scalar or Swagger UI when useful.
- Add compatibility tests and an explicit deprecation/versioning policy.

Do not expose internal implementation errors as public contract errors. Map infrastructure failures to stable, documented error categories without leaking SQL, stack traces, tokens, or provider details.

### Internal RPC

Use RPC for tightly coupled client/server communication where the same team owns both ends and frequent contract evolution is acceptable.

- Define each operation's payload, success, and error schemas.
- Group related operations.
- Implement server handlers using shared application services.
- Generate a typed client from the same group definition.
- Integrate with the frontend's data lifecycle.

RPC is not automatically superior to REST. Choose based on ownership, deployment topology, caching, observability, authorization, browser/network constraints, and compatibility requirements.

### Remote MCP tools

Use MCP when external agents need a discoverable interface to a product capability.

- Define each tool's name, description, input schema, output shape, and expected errors.
- Group related tools into a toolkit.
- Validate input before the handler executes.
- Reuse the same application services as HTTP/RPC handlers.
- Apply authentication, per-tool authorization, tenant/project scope, rate limits, audit records, and output redaction.
- Require explicit approval for consequential operations such as destructive writes, deployments, permission changes, or production actions.
- Test malformed input, unauthorized calls, scope escape attempts, timeout, cancellation, and tool error serialization.

A schema-valid MCP call is not necessarily authorized. Tool descriptions help agents choose tools; they are not a security policy.

### CLI for coding and operations agents

The video argues that CLIs remain a natural interface for agents that already work in terminals and need to inspect files, execute commands, and perform longer workflows.

- Organize commands as a discoverable tree with names, arguments, flags, and descriptions.
- Validate arguments and flags before invoking handlers.
- Provide machine-readable output (for example JSON) with stable schemas and documented exit codes.
- Keep human-readable output available without making agents parse unstable prose.
- Reuse API clients or application services rather than duplicating business logic.
- Use explicit authentication and narrowly scoped tokens.
- Make destructive or externally visible commands require an explicit confirmation/approval mode.
- Provide dry-run/plan commands for changes where practical.
- Treat installed CLI behavior as a compatibility surface; avoid unannounced breaking changes.

## 5. Shared service and database design

The video recommends building data access patterns first, then defining handler contracts and implementing business logic.

A future implementation agent should:

1. Inspect the existing database schema, migrations, indexes, constraints, query patterns, and transaction behavior.
2. Define typed query functions in the database package.
3. Test queries against a disposable database container with deterministic fixtures and seed data.
4. Keep connection acquisition and lifecycle at the runtime composition boundary.
5. Implement domain rules and use cases independently of HTTP/RPC/MCP/CLI.
6. Expose use cases through the required adapters.
7. Verify that every adapter enforces the same authorization and domain invariants.

Use database constraints and transactions for data invariants. A type-safe query API does not prove concurrency correctness, isolation, or migration safety. Test duplicate requests, races, rollback, locking, and idempotency where the use case requires them.

## 6. Frontend and typed failure behavior

The video shows two frontend choices:

- **RPC client + TanStack Query:** a familiar approach that provides caching, refetching, loading state, and query lifecycle management. The transcript notes that converting the operation to a Promise can lose the Effect typed error channel at that boundary.
- **Effect Atom:** an alternative reactive state model that can retain typed loading/success/failure states and integrate with RPC operations, query/mutation atoms, and reactivity keys.

Do not replace an established TanStack Query setup automatically. Evaluate Effect Atom against the actual UI architecture, bundle size, React integration, developer familiarity, SSR/hydration needs, caching semantics, optimistic updates, URL/storage synchronization, and testability. Preserve typed domain errors at the UI boundary even if the chosen query library uses Promise-based APIs; define a deliberate error mapping rather than relying on thrown unknown values.

The transcript mentions an Effect v4 bundle-size improvement. Treat that as a video-era claim, not a universal or current guarantee. Measure the exact version, import graph, tree-shaking, production build, and browser bundle before shipping Effect to the client.

## 7. AI operations and evaluations

The video describes an AI package with a common interface across providers. An AI operation declares input/output schemas and is independent of the selected model; a provider/model implementation is supplied through a replaceable layer.

Apply this pattern to application AI features:

- Define a named operation with a typed input and structured output schema.
- Keep prompt construction and business policy in versioned, reviewable source.
- Inject the provider/model adapter at the composition boundary.
- Treat rate limits, timeouts, transport failures, invalid structured output, and provider refusals as distinct failure categories.
- Apply bounded retries only where safe; define retry budgets and idempotency for side effects.
- Record provider/model/version, prompt/schema version, latency, usage/cost evidence, and outcome without storing secrets or unnecessary personal data.
- Build golden evaluation cases for normal, edge, adversarial, malformed, and refusal scenarios.
- Compare candidate providers/models and prompt changes against the same cases.
- Block release on defined regression thresholds; keep human review for high-impact AI decisions.

The reusable AI operation may be called from an API, RPC handler, MCP tool, CLI, or background workflow. Do not create a second model router or agent orchestrator inside the application; consume the platform's canonical provider-routing and entitlement boundaries where applicable.

## 8. Runtime lifecycle: Cloudflare Workers versus persistent Node services

The video highlights a real lifecycle difference and uses it to explain why the application composition root should own infrastructure resource creation.

| Concern | Cloudflare Worker / isolate model described in the video | Persistent Node/VPS process |
|---|---|---|
| Application/router | Construct once per isolate and reuse | Construct once at process startup |
| Database resource | Acquire for the request lifecycle where required by the platform/driver | Use a process-lifetime connection pool |
| Request completion | Close/release request-scoped resources | Release checked-out connections to the shared pool |
| Handler/business packages | Shared and runtime-independent | Shared and runtime-independent |
| Entry point | Worker-specific adapter | HTTP server/process adapter |

These are deployment-specific examples, not universal rules for every database driver or serverless platform. Verify the provider's current connection model, pooling proxy, request concurrency, resource limits, and cleanup semantics. Do not copy Cloudflare Hyperdrive or Durable Objects into a VPS deployment without a concrete requirement.

The video uses Durable Objects for coordinated state, scheduled work, and long-running task orchestration. The generalizable requirement is a durable workflow owner with explicit task state, progress, retries, cancellation, idempotency, and recovery—not a requirement to use Durable Objects.

### Long-running and resource-intensive work

Keep normal request/response operations short. When work outlives a request:

- Accept a command and return a durable operation/task identifier.
- Persist state transitions and progress in the authoritative task/workflow store.
- Support status lookup, cancellation where safe, bounded retry, timeout, and recovery.
- Use an existing platform scheduler/worker/orchestration owner instead of creating a parallel queue or task database.
- Offload CPU/memory-intensive work to an isolated container or serverless job only when measured workload requirements justify it.
- Treat progress events as observations; durable task state remains authoritative.

## 9. Security, reliability, and operations requirements

- Validate all untrusted inputs at every external boundary.
- Authenticate and authorize each API, RPC, MCP, and CLI operation.
- Enforce project/tenant scope server-side; never trust agent-supplied project identifiers without authorization.
- Keep credentials in the owning runtime's secret store, not schemas, examples, prompts, source files, or agent-visible output.
- Redact tokens, cookies, passwords, connection strings, personal data, and sensitive tool output from logs/traces.
- Use timeouts, bounded concurrency, retry budgets, cancellation, and backpressure.
- Do not retry non-idempotent mutations without idempotency protection.
- Distinguish expected domain failures from unexpected defects and infrastructure outages.
- Provide liveness/readiness checks, structured logs, traces, and metrics appropriate to the deployment.
- Test dependency outages, pool exhaustion, partial failure, process termination, duplicate delivery, and recovery.
- Pin dependencies and runtime versions; inspect licenses and supply-chain risk before adoption.

## 10. Comparison and adoption decision

Effect is an optional TypeScript application architecture profile. It does not replace the repository's provider-neutral AI Native Engineering platform architecture.

| Existing approach | Keep when | Consider Effect when |
|---|---|---|
| Hono + Bun + Zod/Drizzle | Existing Hono service is simple, maintainable, and its error/DI/validation model is sufficient | Multiple adapters need shared typed contracts, composable dependency layers, and explicit typed failures |
| NestJS | Existing Nest modules/DI/guards/interceptors fit the team's conventions and deployment | The team has a concrete need for Effect's typed error/dependency composition and is willing to adopt its programming model |
| TanStack Query | UI already has robust server-state caching and familiar query patterns | The team wants Effect-native reactive state and has measured browser/runtime compatibility |
| REST + OpenAPI | External consumers require stable, language-neutral contracts | Keep REST; Effect can generate the contract and implementation without changing the public protocol |
| RPC | Client and server are owned together and can evolve together | Effect RPC offers a coherent shared contract/client/server model |
| MCP / CLI | Agents need explicit product operations | Define these as adapters over the same services, not as separate business logic |

**Decision gate:** write an ADR comparing the current stack, Effect, and the smallest viable alternative. Include team learning cost, dependency footprint, runtime compatibility, operational model, bundle impact, testing strategy, migration scope, and rollback. Adopt incrementally; do not rewrite a working service to match the video.

## 11. Future-agent implementation workflow

### Phase E0 — Inspect (read-only)

- Read README, AGENTS.md, architecture/ADRs, package manifests, lockfiles, scripts, CI, deployment files, and existing service modules.
- Record language/runtime/framework versions, package manager, current validation library, database driver, and deployment lifecycle.
- Map existing API/RPC/MCP/CLI interfaces and identify duplicated business logic.
- Identify existing task store, scheduler, queue, provider router, auth, secrets, and observability owners.
- Report unknowns; do not install dependencies or change architecture.

**Acceptance:** a source-backed inventory and a gap list with no modifications.

### Phase E1 — Decide

- Compare Effect with current libraries and frameworks using the adoption table.
- Confirm whether Effect is used for backend only or also in browser bundles.
- Define error taxonomy, service dependency boundaries, package structure, adapter contracts, and runtime lifecycle.
- Define auth/scope behavior for each interface.
- Define which workloads remain synchronous and which use the existing durable workflow owner.
- Record an ADR and obtain approval for consequential architecture/dependency changes.

**Acceptance:** approved ADR, dependency/version plan, boundary diagram, security review, migration and rollback plan.

### Phase E2 — Prove a vertical slice

- Pin the Effect and TypeScript versions after checking official docs.
- Implement one representative database query/use case and contract.
- Add one interface adapter (API or RPC) and an integration test.
- Generate and validate the API spec if HTTP API is selected.
- Measure build size, startup/runtime behavior, and developer feedback against the current baseline.
- Do not add MCP, CLI, AI, and background services until the first slice is independently reviewed.

**Acceptance:** passing type-check/tests/build, verified contract output, measured baseline comparison, and independent review.

### Phase E3 — Add interfaces only when needed

- Add MCP or CLI adapters over existing services when there is a concrete agent/operator use case.
- Add a second API/RPC adapter only when a consumer requires it.
- Add AI operations and golden evaluations for actual AI features.
- Add durable orchestration only for work that exceeds request lifecycle.
- Verify auth, permissions, compatibility, observability, cancellation, and recovery at every new boundary.

**Acceptance:** each adapter has schema/contract tests, authorization tests, operational limits, docs, and a clear owner.

### Phase E4 — Operate and evolve

- Monitor errors by typed failure category, latency, retries, cancellations, dependency saturation, and cost.
- Run contract and AI evaluation suites in CI.
- Review dependency and runtime upgrades.
- Maintain backward compatibility for public APIs and installed CLIs.
- Keep migration and rollback procedures current.

**Acceptance:** reproducible CI evidence, operational dashboards/alerts where applicable, tested recovery, and owner-approved release.

## 12. Acceptance criteria for a target implementation

- [ ] Existing project architecture and versions were inspected before choosing Effect.
- [ ] Effect adoption is justified by an ADR and not by preference or video popularity.
- [ ] Contracts define validated input, output, and expected errors.
- [ ] Shared business logic is reused by every exposed interface.
- [ ] Database queries, transactions, migrations, and concurrency behavior have integration evidence.
- [ ] OpenAPI output matches the source contracts when an HTTP API is used.
- [ ] RPC compatibility is explicitly scoped to the owning clients/servers.
- [ ] MCP tools have descriptions, schemas, authentication, authorization, scope checks, and audit behavior.
- [ ] CLI commands have stable machine-readable output, exit codes, auth, and compatibility policy.
- [ ] AI operations use structured schemas, bounded failure handling, provider abstraction, and golden evaluations.
- [ ] Long-running work has durable state, progress, cancellation/retry/recovery semantics, and a single canonical owner.
- [ ] Cloudflare/Node/serverless resource lifecycles are validated against the actual runtime and driver.
- [ ] Browser bundle and runtime impact are measured before adopting client-side Effect packages.
- [ ] Tests, independent review, rollback, and human approval requirements are satisfied.
- [ ] Documentation distinguishes proposed, implemented, tested, runtime-verified, and deployed states.

## 13. Source limitations and verification notes

The supplied subtitles are the basis for the architecture summary. They do not include the repository link mentioned by the speaker, exact dependency versions, benchmark data, complete code samples, or independent verification of the claims. The transcript's claims about Effect v4 bundle size, API package behavior, Atom features, Cloudflare lifecycle, and provider integrations must be checked against current official documentation and a pinned proof of concept before implementation.

This guide is an implementation specification for future agents. It does not install Effect, modify an application, deploy Cloudflare Workers, create an MCP server, or claim production readiness.
