# Architecture Learning Lab

Status: Phase 8 capability specification. Reusable kit assets live here; the runnable learning application belongs in a separate target repository.

## Purpose

Build one repeatable learning project that implements the same Order Management System through multiple architectural styles. The learner should understand concepts, trace request and event flows, compare trade-offs, and recognize/refactor the same patterns in older PHP and Node.js backends.

## Repository boundary

- This repository owns the reusable capability pack, skill, prompts, and project-generation templates.
- A target application repository owns generated source code, project tickets, database migrations, test results, and benchmark data.
- Never put product-specific application code, real customer data, credentials, or copied legacy source code in this generic kit.
- Before generating a target project, inspect its README, architecture notes, package manifests, tests, and Git state.
- Do not modify an existing PHP or Node.js repository until the target and allowed scope are explicit.

## Concepts are orthogonal

| Concept | Architectural dimension | Question |
|---|---|---|
| Monolith | Deployment topology | Is the application deployed as one unit? |
| Microservices | Distributed deployment | Are independently deployable services separated by business capability? |
| Layered | Code organization | How is code separated into presentation, application, domain, and infrastructure? |
| Hexagonal | Dependency direction | How does business logic remain independent of external adapters? |
| CQRS | Read/write model | Do commands and queries use different models? |
| Event-driven | Communication | Do components react to events asynchronously or synchronously? |
| Modular monolith | Internal boundaries and deployment | Can modules remain isolated while sharing one deployment? |

Valid combinations include a hexagonal monolith, layered monolith, modular monolith with CQRS, event-driven monolith, and microservices using CQRS and events. Do not describe these as mutually exclusive choices.

## Reference application: Order Management System

Use one fixed domain and identical business rules for every implementation.

Capabilities:
- Users: identity and basic account ownership; authentication may be simulated.
- Products: catalog, price, and active/inactive state.
- Inventory: available quantity and reservation.
- Orders: create, inspect, cancel, and transition through defined states.
- Payments: deterministic authorization, capture, and refund simulator; no real provider.
- Notifications: in-memory or local fake delivery.
- Reports: order totals, status counts, and sales summaries.

Core invariants:
1. An order contains at least one line and each quantity is a positive integer.
2. Product prices are captured as immutable order-line snapshots at order creation.
3. An order cannot be created for an inactive product.
4. Inventory reservation cannot make available stock negative.
5. A failed payment does not produce a paid order.
6. A cancelled order cannot be paid.
7. Inventory is released at most once when a reserved order is cancelled.
8. Retrying the same command with the same idempotency key must not create duplicate orders or reservations.
9. Reports must define whether they are immediately consistent or eventually consistent.
10. All implementations must pass the same behavioral scenarios.

Specify the exact state machine, transaction boundary, rounding/currency rules, and failure semantics in the generated project before coding. Use one documented currency and integer minor units; never use floating-point arithmetic for money.

## Implementation matrix

| Version | Main purpose | Required demonstration |
|---|---|---|
| Traditional monolith | Establish baseline | Routes/controllers, business logic, persistence, one deployable unit |
| Layered monolith | Separate responsibilities | Presentation, application, domain, infrastructure; dependency direction |
| Hexagonal monolith | Isolate domain from IO | Ports, inbound/outbound adapters, replaceable persistence and notification adapters |
| CQRS monolith | Separate reads and writes | Command handlers, query handlers, read models/projections; one database is initially acceptable |
| Event-driven monolith | Decouple reactions | Domain events, handlers, outbox, retries, idempotency |
| Modular monolith | Enforce business boundaries | Orders, Catalog, Inventory, Payments, Notifications, Reporting modules with explicit contracts |
| Combined patterns | Demonstrate composition | Hexagonal + CQRS; modular + events; explain when complexity is justified |
| Microservices | Explore distributed systems | Service boundaries, API gateway, database ownership, messaging, saga/compensation and failure handling |

Do not build six unrelated products. Each version implements the same domain behavior and exposes the same externally observable API contract where appropriate.

## Technology strategy

Primary reference implementation:
- TypeScript and Node.js.
- A small HTTP framework such as Express or Fastify; choose one and keep the baseline simple.
- PostgreSQL for durable relational storage.
- Docker Compose for local dependencies.
- Vitest or Jest for unit and integration tests.
- OpenAPI for the external HTTP contract.
- Testcontainers or disposable Compose services for integration tests where practical.

PHP learning track:
- Include plain PHP and Laravel examples where they clarify common legacy structures.
- Explain framework conventions separately from architecture principles.
- Refactor representative controller-heavy, Active Record, service/repository, and direct-SQL examples.
- Keep the same domain invariants and acceptance scenarios. PHP parity can be a separate track rather than a forced line-by-line port of every TypeScript version.

Introduce Redis, RabbitMQ, OpenTelemetry, Prometheus/Grafana, and k6 only when a phase has a concrete learning objective. Avoid Kubernetes in the initial lab. Pin versions in the generated project after inspecting the target environment.

## Required learning artifacts per version

1. Short explanation and the problem addressed.
2. C4 context/container or equivalent architecture diagram.
3. Component/module diagram.
4. Request, command, query, or event sequence diagram.
5. Readable folder tree.
6. Dependency direction and data ownership explanation.
7. Automated tests for shared behavioral scenarios.
8. Worked change request to show cost of change.
9. Failure-mode exercise.
10. Comparison against the previous version.
11. ADR for material trade-offs.
12. Note explaining where the pattern appears in legacy PHP/Node.js.

## Comparison rules

Compare versions under the same workload, data set, hardware, runtime versions, and test environment. Record environment and exact commands.

Measure where applicable: p50/p95/p99 latency, throughput, error rate, CPU, memory, database query count, queue lag, retries, test runtime, change effort, deployment steps, and failure recovery.

Do not treat one local benchmark as a universal architecture ranking. Record raw results, repetitions, environment, limitations, and interpretation. Charts must be generated from recorded measurements, never invented values.

## Legacy analysis workflow

1. Read README, dependency manifests, entrypoints, routes, tests, and deployment files.
2. Map request lifecycle and data flow with file/line references.
3. Identify current architectural traits without inferring architecture from folder names.
4. Identify coupling, transaction boundaries, shared mutable state, side effects, and test seams.
5. Produce a baseline diagram and evidence-backed assessment.
6. Recommend the smallest safe refactoring that improves one boundary.
7. Add characterization/regression tests before changing behavior.
8. Refactor incrementally; preserve public behavior unless explicitly approved.
9. Compare before/after tests, complexity, performance, and operational risk.
10. Keep rollback path and stop when scope exceeds approved files.

## Definition of done

The lab is complete when all implementation versions pass the same behavioral contract, their architecture and trade-offs are documented, PHP/Node.js exercises are reproducible, and benchmark reports include raw data and environment details. A diagram or generated code without tests is not completion.
