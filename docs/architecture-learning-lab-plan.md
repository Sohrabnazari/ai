# Architecture Learning Lab — delivery plan

Status: eight-phase plan. Phase 1 artifacts are in examples/architecture-learning-lab/ and awaiting review.

## Delivery approach
Build one vertical slice at a time. Keep the same Order Management System domain, API, fixtures, and acceptance scenarios. TypeScript/Node.js is primary; PHP legacy/parity exercises are a separate track. Reusable capability assets stay in packs/ and skills/. The approved reference app lives in examples/architecture-learning-lab/.

## Eight phases
| Phase | Scope | Exit criteria |
|---|---|---|
| 1 | Foundation and domain contract | Domain invariants, state machine, OpenAPI, fixtures, scenarios, progress board reviewed |
| 2 | Traditional monolith | Working Node.js monolith, PostgreSQL migrations, shared scenarios pass |
| 3 | Layered and Hexagonal | Two variants, dependency rules tested, shared scenarios pass |
| 4 | CQRS | Command/query handlers, read model, consistency tests |
| 5 | Event-driven | Events, outbox, retries, idempotent consumers, recovery |
| 6 | Modular monolith and combinations | Module contracts; Hexagonal + CQRS and modular + events compared |
| 7 | Microservices | Service/data ownership, gateway, saga, partial-failure tests |
| 8 | PHP/Node.js legacy and evaluation | Legacy exercises, refactoring guides, reproducible benchmarks, charts, decision report |

## Phase details
### 1 — Foundation
Confirm examples/architecture-learning-lab as target; define domain, state machine, money, inventory, idempotency, errors, transactions; define OpenAPI, fixtures, scenarios, and weighted progress board; validate and obtain review before Phase 2.

### 2 — Traditional monolith
Implement the simplest complete Node.js application with straightforward routes, business logic, persistence, PostgreSQL migrations, fixtures, validation, tests, request lifecycle documentation, and baseline measurements.

### 3 — Layered and Hexagonal
Layered: presentation/application/domain/infrastructure. Hexagonal: inbound/outbound ports and adapters. Demonstrate replaceable adapters, isolated domain tests, and dependency-rule differences.

### 4 — CQRS
Separate command/query handlers and build reporting read model. One DB is sufficient initially. Demonstrate projection updates, stale reads, idempotency, and query purity.

### 5 — Event-driven
Separate domain/integration events; add transactional outbox. Demonstrate idempotent consumers, retries, dead-letter handling, ordering, replay limits, and recovery. Start in-process; introduce RabbitMQ only when needed.

### 6 — Modular monolith and combinations
Define Catalog, Inventory, Orders, Payments, Notifications, Reporting ownership. Prevent cross-module persistence access. Implement Hexagonal + CQRS and Modular + Event-Driven; compare complexity.

### 7 — Microservices
Extract only justified boundaries and give each service data ownership. Add gateway, auth, timeouts, retries, idempotency, observability, saga/compensation; test outages and duplicate/delayed messages.

### 8 — Legacy and evaluation
Build representative Laravel/plain-PHP and Express/Node legacy examples. Add characterization tests before refactoring. Analyze named repositories only when source is accessible; 404 is not proof a repo does not exist. Store raw benchmark samples/environment and generate charts from real data.

## Progress model
Roadmap progress = sum(ticket size × review-loop status weight) / sum(ticket sizes). A ticket is done only with required checks, evidence, and advisor review. Report implementation coverage separately; never mix planning progress with verified implementation coverage.

## Tickets
LAB-001 target boundary; LAB-002 domain contract; LAB-003 API/fixtures/scenarios; LAB-004 monolith; LAB-005 layered; LAB-006 hexagonal; LAB-007 CQRS; LAB-008 events/outbox; LAB-009 modular/combinations; LAB-010 microservices/saga; LAB-011 PHP legacy; LAB-012 Node.js legacy; LAB-013 benchmarks/charts/report.

Lock owner_files before parallel work. Do not run overlapping writers.
