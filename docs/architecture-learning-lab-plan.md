# Architecture Learning Lab — delivery plan

Status: Phase 8 proposal. The eight stages below describe delivery of the target learning project, not the repository's top-level AI-kit roadmap.

## Delivery approach

Build one vertical slice at a time. Preserve the same Order Management System domain, API behavior, fixtures, and acceptance scenarios across versions. Use TypeScript/Node.js as the primary reference implementation and add PHP legacy/parity exercises deliberately.

This AI-kit branch delivers the reusable skill, pack, prompts, and generation templates. It does not claim that the target application has been generated or that any architecture implementation has passed tests. The target repository must be selected before application code is written.

## Eight implementation phases

| Phase | Scope | Exit criteria |
|---|---|---|
| 1 | Lab foundation and domain contract | Target repo selected; PRD, domain invariants, state machine, OpenAPI contract, fixtures, shared behavioral tests and progress board agreed |
| 2 | Traditional monolith baseline | Working Node.js monolith; migrations; all baseline scenarios pass; request lifecycle documented |
| 3 | Layered and Hexagonal implementations | Two understandable variants; dependency rules tested; same scenarios pass |
| 4 | CQRS | Commands and queries separated; read model/projection demonstrated; consistency behavior tested |
| 5 | Event-driven architecture | Domain/integration events, outbox, retries, idempotent consumers and failure recovery demonstrated |
| 6 | Modular monolith and combinations | Explicit module boundaries; Hexagonal + CQRS and modular + events compared against simpler versions |
| 7 | Microservices | Service boundaries justified; independent deployability; database ownership; API gateway; saga and partial failure tested |
| 8 | PHP/Node.js legacy track and evaluation | Representative legacy exercises, incremental refactoring guides, reproducible benchmark data, charts and final decision report |

## Phase details

### Phase 1 — Foundation and domain contract
- Inspect target repository and identify existing conventions.
- Confirm whether the lab belongs in a new repository or a named directory in an existing repository.
- Write the PRD and domain glossary.
- Define order states, transaction boundaries, money representation, inventory semantics, idempotency, and error behavior.
- Define OpenAPI endpoints and shared fixtures.
- Create a language-neutral behavioral test catalog.
- Establish a weighted board with explicit evidence and status transitions.

### Phase 2 — Traditional monolith
- Implement the simplest complete Node.js application.
- Keep routing, business logic, and persistence visibly straightforward.
- Add PostgreSQL migrations, seed fixtures, validation, and error handling.
- Capture request lifecycle and identify coupling intentionally introduced by the baseline.
- Record baseline test, runtime, and complexity measurements.

### Phase 3 — Layered and Hexagonal
- Layered: presentation, application, domain, and infrastructure.
- Hexagonal: inbound/outbound ports and adapters around application/domain.
- Demonstrate repository and notification adapter substitution.
- Add tests that execute business rules without a real database.
- Explain where Layered and Hexagonal overlap and where dependency rules differ.

### Phase 4 — CQRS
- Introduce explicit commands and queries with separate handlers.
- Keep one database initially; separate databases are not required.
- Build a read model for reporting.
- Demonstrate projection updates, stale reads, and consistency windows.
- Test duplicate command delivery and query purity.

### Phase 5 — Event-driven
- Separate domain events from integration events.
- Add an outbox before relying on database-plus-broker dual writes.
- Demonstrate consumer idempotency, retries, dead-letter handling, ordering assumptions, and replay limits.
- Use RabbitMQ only when the learning objective needs a real broker; start with an in-process dispatcher.
- Test partial failure and recovery.

### Phase 6 — Modular monolith and combinations
- Define module ownership for Catalog, Inventory, Orders, Payments, Notifications, and Reporting.
- Prevent direct access to another module's persistence internals.
- Define synchronous module contracts and selected event contracts.
- Implement Hexagonal + CQRS and Modular + Event-Driven combinations.
- Compare complexity against simpler variants; do not assume combinations are better.

### Phase 7 — Microservices
- Extract only boundaries justified by ownership, deployment, scaling, or failure isolation.
- Give each service its own data ownership; do not share tables as an integration mechanism.
- Add API gateway, service authentication, timeouts, retries, idempotency, and observability.
- Demonstrate saga/compensation for cross-service workflows.
- Test service outage, duplicate messages, delayed messages, and inconsistent intermediate state.
- Compare deployment and operational burden against the modular monolith.

### Phase 8 — Legacy PHP/Node.js and evaluation
- Build representative legacy PHP examples: controller-heavy Laravel, Active Record/business logic mixing, and direct SQL/plain PHP.
- Build representative legacy Node.js examples: Express routes with mixed validation/business/data access and service modules with hidden side effects.
- Use characterization tests before refactoring.
- Map each example to the closest target architecture and explain the migration path.
- Run identical load and change scenarios where comparable.
- Store raw benchmark results as CSV/JSON with environment metadata.
- Generate charts from those files and write a decision report with limitations.

## Progress and evidence model

Track two different measures:

1. Roadmap progress: size-weighted ticket progress using review-loop status weights. Formula: sum(ticket size × status weight) / sum(ticket size). A ticket is not complete until required checks and evidence exist and an advisor has reviewed them.
2. Implementation coverage: count of architecture variants whose code, shared behavioral tests, documentation, and review evidence all pass.

Never mix planned, in-progress, and verified work into one unqualified percentage. Publish the phase table, weighted progress, verified implementation count, blockers, and evidence links together.

## Initial ticket sequence

1. LAB-001 — inspect target repository and agree project boundary.
2. LAB-002 — domain glossary, invariants, order state machine.
3. LAB-003 — OpenAPI contract and shared fixtures.
4. LAB-004 — baseline monolith and characterization tests.
5. LAB-005 — layered implementation.
6. LAB-006 — hexagonal implementation.
7. LAB-007 — CQRS implementation and consistency tests.
8. LAB-008 — event-driven implementation and outbox tests.
9. LAB-009 — modular monolith and combination exercises.
10. LAB-010 — microservices extraction and saga exercise.
11. LAB-011 — PHP legacy refactoring exercises.
12. LAB-012 — Node.js legacy refactoring exercises.
13. LAB-013 — reproducible benchmarks, charts, and final report.

Split tickets further after target exploration. Lock owner_files before parallel execution; do not run overlapping writers.

## Risks and controls

- Different behavior across variants: shared fixtures and contract tests are release gates.
- Overengineering: introduce infrastructure only when a phase teaches a specific concept.
- Misleading benchmarks: record raw samples, environment, repetitions, and limitations.
- Unsafe legacy refactors: characterization tests, small diffs, rollback, and no behavior changes without approval.
- Premature microservices: complete and evaluate the modular monolith first.
- False completion: require test output, changed-file evidence, and reviewer approval.
